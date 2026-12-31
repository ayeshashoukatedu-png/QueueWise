import tkinter as tk
from tkinter import ttk

from ui.common import Page, safe, show_token
from utils.validators import CATEGORIES, PRIORITIES


class RegistrationPage(Page):
    title = "Register Customer"

    def __init__(self, parent, service):
        super().__init__(parent, service)
        form = ttk.Frame(self)
        form.pack(anchor="w", pady=20)
        self.values = [tk.StringVar() for _ in range(4)]
        labels = ("Customer name", "Contact (optional)", "Service category",
                  "Priority type")
        choices = (None, None, CATEGORIES, PRIORITIES)
        for i, (label, options) in enumerate(zip(labels, choices)):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w",
                                             pady=8, padx=(0, 20))
            if options:
                box = ttk.Combobox(form, textvariable=self.values[i],
                                   values=options, state="readonly", width=33)
            else:
                box = ttk.Entry(form, textvariable=self.values[i], width=36)
            box.grid(row=i, column=1)
        self.values[3].set("Normal")
        ttk.Button(form, text="Register and Issue Token",
                   command=self.submit).grid(row=4, column=1, sticky="w",
                                             pady=15)

    def submit(self):
        token = safe(lambda: self.service.register(
            *(v.get() for v in self.values)))
        if token:
            priority = self.values[3].get()
            for variable, default in zip(self.values, ("", "", "", "Normal")):
                variable.set(default)
            show_token(self, token, f"Registered ({priority})")
