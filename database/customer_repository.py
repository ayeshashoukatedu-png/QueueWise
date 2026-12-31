"""CRUD operations for customers. All SQL values are parameterized.

Each method takes an open connection, so a service can combine several
calls into one transaction.
"""
COLUMNS = frozenset({
    "token_number", "queue_date", "queue_order", "customer_name",
    "contact_number", "service_category", "priority_type",
    "registration_timestamp", "service_start_timestamp",
    "service_completion_timestamp", "waiting_time", "service_duration",
    "status", "skip_hold", "skip_count",
})


def _check_columns(fields):
    # Column names cannot be parameters, so allow only known names.
    unknown = set(fields) - COLUMNS
    if unknown or not fields:
        raise ValueError(f"Invalid columns: {sorted(unknown)}")


class CustomerRepository:
    def create(self, connection, fields):
        _check_columns(fields)
        names = ", ".join(fields)
        marks = ", ".join("?" for _ in fields)
        cursor = connection.execute(
            f"INSERT INTO customers ({names}) VALUES ({marks})",
            tuple(fields.values()))
        return cursor.lastrowid

    def get(self, connection, customer_id):
        return connection.execute(
            "SELECT * FROM customers WHERE customer_id = ?",
            (customer_id,)).fetchone()

    def list_by_date(self, connection, queue_date):
        return connection.execute(
            "SELECT * FROM customers WHERE queue_date = ? ORDER BY queue_order",
            (queue_date,)).fetchall()

    def update(self, connection, customer_id, fields):
        _check_columns(fields)
        assignments = ", ".join(f"{name} = ?" for name in fields)
        cursor = connection.execute(
            f"UPDATE customers SET {assignments} WHERE customer_id = ?",
            (*fields.values(), customer_id))
        return cursor.rowcount == 1

    def delete(self, connection, customer_id):
        cursor = connection.execute(
            "DELETE FROM customers WHERE customer_id = ?", (customer_id,))
        return cursor.rowcount == 1

    def add_history(self, connection, customer_id, action, timestamp,
                    previous_status, new_status):
        connection.execute(
            "INSERT INTO queue_history (customer_id, action, action_timestamp,"
            " previous_status, new_status) VALUES (?, ?, ?, ?, ?)",
            (customer_id, action, timestamp, previous_status, new_status))
