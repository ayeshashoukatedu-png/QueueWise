import tempfile
import unittest
from pathlib import Path

from database.customer_repository import CustomerRepository
from database.db_connection import Database, DatabaseError
from database.schema import initialize_database


def sample(number=1, **changes):
    fields = {
        "token_number": f"QW-{number:03d}", "queue_date": "2026-12-28",
        "queue_order": number, "customer_name": "Ali",
        "service_category": "Other", "priority_type": "Normal",
        "registration_timestamp": "2026-12-28 09:00:00",
    }
    fields.update(changes)
    return fields


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.database = Database(Path(self.folder.name) / "test.db")
        initialize_database(self.database)
        self.repository = CustomerRepository()

    def tearDown(self):
        self.folder.cleanup()

    def add(self, fields):
        with self.database.transaction() as connection:
            return self.repository.create(connection, fields)

    def fetch(self, customer_id):
        with self.database.transaction() as connection:
            return self.repository.get(connection, customer_id)

    def test_create_update_delete(self):
        customer_id = self.add(sample())
        self.assertEqual(self.fetch(customer_id)["status"], "WAITING")
        with self.database.transaction() as connection:
            self.repository.update(connection, customer_id,
                                   {"customer_name": "Sara"})
        self.assertEqual(self.fetch(customer_id)["customer_name"], "Sara")
        with self.database.transaction() as connection:
            self.repository.delete(connection, customer_id)
        self.assertIsNone(self.fetch(customer_id))

    def test_records_survive_restart(self):
        customer_id = self.add(sample())
        reopened = Database(self.database.path)
        initialize_database(reopened)
        with reopened.transaction() as connection:
            self.assertIsNotNone(self.repository.get(connection, customer_id))

    def test_duplicate_token_same_date_rejected(self):
        self.add(sample(1))
        with self.assertRaises(DatabaseError):
            self.add(sample(2, token_number="QW-001"))
        self.add(sample(3, token_number="QW-001", queue_date="2026-12-29"))

    def test_only_one_serving(self):
        self.add(sample(1, status="SERVING"))
        with self.assertRaises(DatabaseError):
            self.add(sample(2, status="SERVING"))

    def test_blank_name_rejected(self):
        with self.assertRaises(DatabaseError):
            self.add(sample(customer_name="   "))

    def test_foreign_key_enforced(self):
        with self.assertRaises(DatabaseError):
            with self.database.transaction() as connection:
                self.repository.add_history(
                    connection, 999, "CALL", "2026-12-28 09:00:00",
                    "WAITING", "SERVING")

    def test_failed_transaction_rolls_back(self):
        with self.assertRaises(RuntimeError):
            with self.database.transaction() as connection:
                self.repository.create(connection, sample())
                raise RuntimeError("simulated crash")
        with self.database.transaction() as connection:
            self.assertEqual(
                self.repository.list_by_date(connection, "2026-12-28"), [])


if __name__ == "__main__":
    unittest.main()
