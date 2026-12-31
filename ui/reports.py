import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from services.report_service import ReportService
from ui.common import Page, fill_table, make_table, safe


class ReportsPage(Page):
    title = "Reports"

    def __init__(self, parent, service):
        super().__init__(parent, service)
        self.reports = ReportService(service.database)
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=10)
        self.date = tk.StringVar(value=date.today().isoformat())
        ttk.Label(bar, text="Date YYYY-MM-DD").pack(side="left")
        ttk.Entry(bar, textvariable=self.date, width=14).pack(
            side="left", padx=8)
        ttk.Button(bar, text="Show", command=lambda: safe(self.refresh)).pack(
            side="left")
        ttk.Button(bar, text="Export CSV", command=self.export).pack(
            side="left", padx=8)
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True)
        self.tables = []
        for name, columns in (
                ("Daily summary", ("Measure", "Value")),
                ("Served per hour", ("Hour", "Customers served")),
                ("All dates", ("Date", "Registered", "Completed",
                               "Emergency", "Average wait"))):
            frame = ttk.Frame(tabs)
            tabs.add(frame, text=name)
            self.tables.append(make_table(frame, columns))

    def refresh(self):
        day = self.date.get()
        summary, hourly, history = self.tables
        fill_table(summary, list(self.reports.daily(day).items()))
        fill_table(hourly, self.reports.per_hour(day))
        fill_table(history, self.reports.historical())

    def export(self):
        paths = safe(lambda: self.reports.export_csv(self.date.get()))
        if paths:
            messagebox.showinfo("Exported", "\n".join(map(str, paths)))
