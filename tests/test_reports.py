import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from database.db_connection import Database
from database.schema import initialize_database
from services.queue_service import QueueService
from services.report_service import ReportService
from utils.validators import QueueError


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "test.db"
        database = Database(self.path)
        initialize_database(database)
        self.time = datetime(2026, 12, 28, 9, 0)
        self.service = QueueService(database, lambda: self.time)
        self.reports = ReportService(database, self.folder.name)
        self.service.register("=Ali", "", "Other", "Normal")
        self.service.register("Sara", "", "Other", "Emergency")
        self.time += timedelta(minutes=6)
        self.service.call_next()
        self.time += timedelta(minutes=4)
        self.service.complete()

    def tearDown(self):
        self.folder.cleanup()

    def test_daily_statistics(self):
        report = self.reports.daily("2026-12-28")
        self.assertEqual(
            (report["Total registered"], report["Completed"],
             report["Waiting"], report["Emergency"], report["Normal"]),
            (2, 1, 1, 1, 1))
        self.assertEqual(report["Average waiting time"], "6.0 min")
        self.assertEqual(report["Average service duration"], "4.0 min")
        self.assertEqual(report["Busiest category"], "Other")
        self.assertEqual(self.reports.per_hour("2026-12-28"), [("09:00", 1)])
        self.assertEqual(len(self.reports.historical()), 1)

    def test_csv_export(self):
        records, summary = self.reports.export_csv("2026-12-28")
        data = pd.read_csv(records, encoding="utf-8-sig")
        self.assertEqual(list(data["customer_name"]), ["'=Ali", "Sara"])
        self.assertTrue(summary.exists())

    def test_empty_and_invalid_dates(self):
        self.assertEqual(
            self.reports.daily("2020-01-01")["Total registered"], 0)
        self.assertEqual(self.reports.per_hour("2020-01-01"), [])
        for action in (lambda: self.reports.daily("31-12-2026"),
                       lambda: self.reports.export_csv("2020-01-01")):
            with self.assertRaises(QueueError):
                action()

    def test_records_remain_after_restart(self):
        database = Database(self.path)
        initialize_database(database)
        restarted = QueueService(database, lambda: self.time)
        self.assertEqual(len(restarted.history()), 2)
        self.assertEqual(restarted.waiting()[0]["customer_name"], "=Ali")


if __name__ == "__main__":
    unittest.main()
