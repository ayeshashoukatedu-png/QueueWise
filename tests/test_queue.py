import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from database.db_connection import Database
from database.schema import initialize_database
from services.queue_service import QueueService
from utils.validators import QueueError


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        database = Database(Path(self.folder.name) / "test.db")
        initialize_database(database)
        self.time = datetime(2026, 12, 28, 9, 0)
        self.service = QueueService(database, lambda: self.time)

    def tearDown(self):
        self.folder.cleanup()

    def add(self, name, priority="Normal"):
        return self.service.register(name, "", "Other", priority)

    def serve(self):
        token = self.service.call_next()
        self.service.complete()
        return token

    def test_tokens_and_daily_reset(self):
        self.assertEqual([self.add("A"), self.add("B")], ["QW-001", "QW-002"])
        self.time += timedelta(days=1)
        self.assertEqual(self.add("C"), "QW-001")
        self.assertEqual(len(self.service.waiting()), 1)  # old ones expired

    def test_priority_and_fifo(self):
        for name, priority in (("N1", "Normal"), ("N2", "Normal"),
                               ("E1", "Emergency"), ("E2", "Emergency")):
            self.add(name, priority)
        self.assertEqual([self.serve() for _ in range(4)],
                         ["QW-003", "QW-004", "QW-001", "QW-002"])

    def test_skip_then_no_show(self):
        self.add("E", "Emergency")
        self.add("N")
        self.service.call_next()
        self.assertEqual(self.service.skip(), "WAITING")
        self.assertEqual(self.serve(), "QW-002")
        self.service.call_next()
        self.service.skip()
        self.service.call_next()
        self.assertEqual(self.service.skip(), "NO_SHOW")

    def test_waiting_time_and_recall(self):
        self.add("A")
        self.add("B")
        self.time += timedelta(minutes=10)
        token = self.service.call_next()
        self.assertEqual(self.service.recall(), token)
        self.time += timedelta(minutes=5)
        self.service.complete()
        self.assertEqual(self.service.summary()["Average wait"], "10.0 min")
        self.assertEqual(
            self.service.history("A")[0]["service_duration"], 5.0)

    def test_invalid_actions(self):
        for action in (self.service.call_next, self.service.complete,
                       lambda: self.add("  ")):
            with self.assertRaises(QueueError):
                action()
        self.add("A")
        self.add("B")
        self.service.call_next()
        with self.assertRaises(QueueError):
            self.service.call_next()


if __name__ == "__main__":
    unittest.main()
