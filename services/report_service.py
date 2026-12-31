"""Daily and historical reports built from SQLite records."""
from pathlib import Path

import numpy as np
import pandas as pd

from utils.validators import QueueError, check_date

EXPORTS = Path(__file__).resolve().parent.parent / "exports"


class ReportService:
    def __init__(self, database, folder=EXPORTS):
        self.database = database
        self.folder = Path(folder)

    def _load(self, date=None):
        sql, values = "SELECT * FROM customers", ()
        if date:
            sql, values = sql + " WHERE queue_date = ?", (date,)
        with self.database.transaction() as connection:
            cursor = connection.execute(sql + " ORDER BY queue_order", values)
            names = [column[0] for column in cursor.description]
            return pd.DataFrame([tuple(r) for r in cursor], columns=names)

    @staticmethod
    def _average(series):
        values = series.dropna().to_numpy(dtype=float)
        return f"{np.mean(values):.1f} min" if values.size else "-"

    def daily(self, date):
        data = self._load(check_date(date.strip()))
        counts = data["service_category"].value_counts()
        busiest = ", ".join(sorted(counts[counts == counts.max()].index))
        return {
            "Total registered": len(data),
            "Completed": int((data["status"] == "COMPLETED").sum()),
            "Waiting": int((data["status"] == "WAITING").sum()),
            "Emergency": int((data["priority_type"] == "Emergency").sum()),
            "Normal": int((data["priority_type"] == "Normal").sum()),
            "Average waiting time": self._average(data["waiting_time"]),
            "Average service duration":
                self._average(data["service_duration"]),
            "Busiest category": busiest or "-",
        }

    def per_hour(self, date):
        """Completed customers grouped by the hour service finished."""
        data = self._load(check_date(date.strip()))
        done = data[data["status"] == "COMPLETED"]
        hours = done["service_completion_timestamp"].str[11:13]
        return [(f"{hour}:00", int(count))
                for hour, count in hours.value_counts().sort_index().items()]

    def historical(self):
        """One row per date: (date, registered, completed, emergency, wait)."""
        data = self._load()
        return [(date, len(day), int((day["status"] == "COMPLETED").sum()),
                 int((day["priority_type"] == "Emergency").sum()),
                 self._average(day["waiting_time"]))
                for date, day in reversed(list(data.groupby("queue_date")))]

    def export_csv(self, date):
        date = check_date(date.strip())
        data = self._load(date)
        if data.empty:
            raise QueueError(f"No records to export for {date}.")
        data = data.drop(columns=["queue_order", "skip_hold"])
        # Stop spreadsheet programs from running a name as a formula.
        risky = data["customer_name"].str.startswith(("=", "+", "-", "@"))
        data.loc[risky, "customer_name"] = "'" + data["customer_name"]
        summary = pd.DataFrame(list(self.daily(date).items()),
                               columns=["Measure", "Value"])
        records_path = self.folder / f"records_{date}.csv"
        summary_path = self.folder / f"summary_{date}.csv"
        try:
            self.folder.mkdir(exist_ok=True)
            data.to_csv(records_path, index=False, encoding="utf-8-sig")
            summary.to_csv(summary_path, index=False, encoding="utf-8-sig")
        except OSError as error:
            raise QueueError(f"Could not write the CSV file: {error}") from None
        return records_path, summary_path
