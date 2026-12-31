"""Registration, priority queue, status changes and waiting times."""
import heapq
from datetime import datetime

import numpy as np

from database.customer_repository import CustomerRepository
from services.token_service import next_token
from utils.validators import QueueError, check_date, clean_customer

FORMAT = "%Y-%m-%d %H:%M:%S"


def minutes_between(start, end):
    seconds = (datetime.strptime(end, FORMAT)
            - datetime.strptime(start, FORMAT)).total_seconds()
    return round(max(seconds, 0) / 60, 2)


class QueueService:
    def __init__(self, database, clock=datetime.now):
        self.database = database
        self.clock = clock  # tests pass a fake clock
        self.repository = CustomerRepository()

    def _now(self):
        return self.clock().strftime(FORMAT)

    def _log(self, connection, row_id, action, old, new):
        self.repository.add_history(
            connection, row_id, action, self._now(), old, new)

    def _expire_old(self, connection):
        today = self._now()[:10]
        rows = connection.execute(
            "SELECT customer_id FROM customers WHERE status = 'WAITING'"
            " AND queue_date < ?", (today,)).fetchall()
        for row in rows:
            self.repository.update(connection, row[0], {"status": "EXPIRED"})
            self._log(connection, row[0], "EXPIRE", "WAITING", "EXPIRED")

    def _ordered(self, connection):
        """Waiting customers in serving order, using a heap."""
        self._expire_old(connection)
        heap = [((r["skip_hold"], r["priority_type"] != "Emergency",
                r["queue_order"]), dict(r))
                for r in connection.execute(
                    "SELECT * FROM customers WHERE status = 'WAITING'")]
        heapq.heapify(heap)  # queue_order is unique, so keys never tie
        return [heapq.heappop(heap)[1] for _ in range(len(heap))]

    def _serving(self, connection):
        row = connection.execute(
            "SELECT * FROM customers WHERE status = 'SERVING'").fetchone()
        return dict(row) if row else None

    def _require_serving(self, connection):
        row = self._serving(connection)
        if row is None:
            raise QueueError("No customer is being served.")
        return row

    def register(self, name, contact, category, priority):
        name, contact, category, priority = clean_customer(
            name, contact, category, priority)
        with self.database.transaction() as c:
            self._expire_old(c)
            now = self._now()
            if contact and any(
                    r["customer_name"].casefold() == name.casefold()
                    and r["contact_number"] == contact
                    and r["service_category"] == category
                    and r["status"] in ("WAITING", "SERVING")
                    for r in self.repository.list_by_date(c, now[:10])):
                raise QueueError("This customer is already in the queue.")
            order = c.execute("SELECT COALESCE(MAX(queue_order), 0) + 1"
                            " FROM customers").fetchone()[0]
            token = next_token(c, now[:10])
            row_id = self.repository.create(c, {
                "token_number": token, "queue_date": now[:10],
                "queue_order": order, "customer_name": name,
                "contact_number": contact, "service_category": category,
                "priority_type": priority, "registration_timestamp": now})
            self._log(c, row_id, "REGISTER", None, "WAITING")
        return token

    def waiting(self):
        with self.database.transaction() as c:
            return self._ordered(c)

    def current(self):
        with self.database.transaction() as c:
            return self._serving(c)

    def call_next(self):
        with self.database.transaction() as c:
            if self._serving(c):
                raise QueueError("Complete or skip the current customer first.")
            queue = self._ordered(c)
            if not queue:
                raise QueueError("The queue is empty.")
            row, now = queue[0], self._now()
            # Only the called customer's skip hold is cleared. A global
            # UPDATE would release other skipped customers still waiting.
            self.repository.update(c, row["customer_id"], {
                "status": "SERVING", "service_start_timestamp": now,
                "waiting_time": minutes_between(
                    row["registration_timestamp"], now),
                "skip_hold": 0})
            self._log(c, row["customer_id"], "CALL", "WAITING", "SERVING")
        return row["token_number"]

    def complete(self):
        with self.database.transaction() as c:
            row, now = self._require_serving(c), self._now()
            self.repository.update(c, row["customer_id"], {
                "status": "COMPLETED", "service_completion_timestamp": now,
                "service_duration": minutes_between(
                    row["service_start_timestamp"], now)})
            self._log(c, row["customer_id"], "COMPLETE", "SERVING",
                    "COMPLETED")

    def skip(self):
        """Skipped customers go behind every non-skipped customer."""
        with self.database.transaction() as c:
            row = self._require_serving(c)
            count = row["skip_count"] + 1
            limit = int(self._setting(c, "max_skips"))
            status = "NO_SHOW" if count >= limit else "WAITING"
            order = c.execute(
                "SELECT MAX(queue_order) + 1 FROM customers").fetchone()[0]
            self.repository.update(c, row["customer_id"], {
                "status": status, "skip_count": count,
                "skip_hold": int(status == "WAITING"), "queue_order": order,
                "service_start_timestamp": None, "waiting_time": None})
            self._log(c, row["customer_id"], "SKIP", "SERVING", status)
        return status

    def recall(self):
        with self.database.transaction() as c:
            row = self._require_serving(c)
            self._log(c, row["customer_id"], "RECALL", "SERVING", "SERVING")
        return row["token_number"]

    def summary(self):
        with self.database.transaction() as c:
            self._expire_old(c)
            rows = self.repository.list_by_date(c, self._now()[:10])
        waits = np.array([r["waiting_time"] for r in rows
                        if r["waiting_time"] is not None], dtype=float)
        stat = lambda f: f"{f(waits):.1f} min" if waits.size else "-"
        emergencies = [r for r in rows if r["priority_type"] == "Emergency"]
        return {
            "Total today": len(rows),
            "Waiting": sum(r["status"] == "WAITING" for r in rows),
            "Completed": sum(r["status"] == "COMPLETED" for r in rows),
            "Emergency": len(emergencies),
            "Emergency served": sum(
                r["status"] == "COMPLETED" for r in emergencies),
            "Average wait": stat(np.mean),
            "Minimum wait": stat(np.min),
            "Maximum wait": stat(np.max),
        }

    def history(self, search="", date="", status="All"):
        sql, values = "SELECT * FROM customers WHERE 1 = 1", []
        if search.strip():
            sql += (" AND (customer_name LIKE ? OR token_number LIKE ?"
                    " OR contact_number LIKE ?)")
            values += [f"%{search.strip()}%"] * 3
        if date.strip():
            sql += " AND queue_date = ?"
            values.append(check_date(date.strip()))
        if status != "All":
            sql += " AND status = ?"
            values.append(status)
        with self.database.transaction() as c:
            return c.execute(sql + " ORDER BY customer_id DESC",
                            values).fetchall()

    def _setting(self, connection, name):
        return connection.execute(
            "SELECT setting_value FROM settings WHERE setting_name = ?",
            (name,)).fetchone()[0]

    def get_setting(self, name):
        with self.database.transaction() as c:
            return self._setting(c, name)

    def save_settings(self, organization, max_skips):
        if not organization.strip():
            raise QueueError("Organization name cannot be empty.")
        if max_skips.strip() not in [str(n) for n in range(1, 11)]:
            raise QueueError("Skip limit must be from 1 to 10.")
        with self.database.transaction() as c:
            for name, value in (("organization_name", organization.strip()),
                                ("max_skips", max_skips.strip())):
                c.execute("UPDATE settings SET setting_value = ?"
                        " WHERE setting_name = ?", (value, name))