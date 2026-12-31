import tkinter as tk
from tkinter import ttk

from ui.common import Page, fill_table, make_table, safe


class HistoryPage(Page):
    title = "Customer History"

    def __init__(self, parent, service):
        super().__init__(parent, service)
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=10)
        self.search, self.date = tk.StringVar(), tk.StringVar()
        self.status = tk.StringVar(value="All")
        for label, variable in (("Search", self.search),
                                ("Date (YYYY-MM-DD)", self.date)):
            ttk.Label(bar, text=label).pack(side="left")
            ttk.Entry(bar, textvariable=variable, width=14).pack(
                side="left", padx=8)
        ttk.Combobox(bar, textvariable=self.status, state="readonly", width=12,
                     values=("All", "WAITING", "SERVING", "COMPLETED",
                             "NO_SHOW", "EXPIRED")).pack(side="left")
        ttk.Button(bar, text="Search",
                   command=lambda: safe(self.refresh)).pack(side="left", padx=8)
        self.table = make_table(self, (
            "Date", "Token", "Name", "Priority", "Status", "Wait (min)",
            "Service (min)"))

    def refresh(self):
        rows = self.service.history(
            self.search.get(), self.date.get(), self.status.get())
        dash = lambda value: "-" if value is None else f"{value:.1f}"
        fill_table(self.table, [(
            r["queue_date"], r["token_number"], r["customer_name"],
            r["priority_type"], r["status"], dash(r["waiting_time"]),
            dash(r["service_duration"])) for r in rows],
            [r["priority_type"] for r in rows])
