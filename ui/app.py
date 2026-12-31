"""Main window with sidebar navigation."""
import tkinter as tk
from tkinter import messagebox, ttk

from ui.common import BG, BLUE, FONT, NAVY, WHITE, apply_style, safe
from ui.dashboard import DashboardPage
from ui.history import HistoryPage
from ui.queue_view import EmergencyPage, QueuePage
from ui.registration import RegistrationPage
from ui.reports import ReportsPage
from ui.settings import SettingsPage


class QueueWiseApp(tk.Tk):
    def __init__(self, service):
        super().__init__()
        self.service = service
        self.geometry("1100x680")
        self.minsize(1000, 620)
        self.configure(bg=BG)
        apply_style(self)
        self.update_title()
        sidebar = tk.Frame(self, bg=NAVY, width=200)
        sidebar.pack(side="left", fill="y")
        tk.Label(sidebar, text="QueueWise", bg=NAVY, fg=WHITE,
                 font=(FONT, 18, "bold"), padx=25, pady=25).pack()
        content = ttk.Frame(self)
        content.pack(side="left", fill="both", expand=True)
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)
        self.pages, self.buttons = {}, {}
        for page_class in (DashboardPage, RegistrationPage, QueuePage,
                           EmergencyPage, ReportsPage, HistoryPage,
                           SettingsPage):
            name = page_class.title
            page = page_class(content, service)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page
            self.buttons[name] = tk.Button(
                sidebar, text=name, anchor="w", bg=NAVY, fg=WHITE, bd=0,
                padx=20, pady=12, command=lambda n=name: self.show(n))
            self.buttons[name].pack(fill="x")
        self.show("Dashboard")

    def update_title(self):
        self.title("QueueWise - "
                   + self.service.get_setting("organization_name"))

    def show(self, name):
        for key, button in self.buttons.items():
            button.config(bg=BLUE if key == name else NAVY)
        self.pages[name].tkraise()
        safe(self.pages[name].refresh)

    def report_callback_exception(self, kind, error, trace):
        messagebox.showerror("Unexpected error", str(error))
