import tkinter as tk
from tkinter import messagebox, ttk

from ui.common import Page, safe


class SettingsPage(Page):
    title = "Settings"

    def __init__(self, parent, service):
        super().__init__(parent, service)
        self.organization, self.skips = tk.StringVar(), tk.StringVar()
        for label, variable in (("Organization name", self.organization),
                                ("Skips before NO_SHOW (1-10)", self.skips)):
            ttk.Label(self, text=label).pack(anchor="w", pady=(15, 3))
            ttk.Entry(self, textvariable=variable, width=36).pack(anchor="w")
        ttk.Button(self, text="Save", command=self.save).pack(
            anchor="w", pady=15)

    def save(self):
        def action():
            self.service.save_settings(
                self.organization.get(), self.skips.get())
            self.winfo_toplevel().update_title()
            messagebox.showinfo("QueueWise", "Settings saved.")
        safe(action)

    def refresh(self):
        self.organization.set(self.service.get_setting("organization_name"))
        self.skips.set(self.service.get_setting("max_skips"))
