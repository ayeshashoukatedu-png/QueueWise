import tkinter as tk
from tkinter import messagebox, ttk

from ui.common import (BLUE, FONT, NAVY, PINK, RED, WHITE, Page, safe,
                       show_token)


class DashboardPage(Page):
    title = "Dashboard"

    def __init__(self, parent, service):
        super().__init__(parent, service)
        grid = ttk.Frame(self)
        grid.pack(fill="x", pady=10)
        self.cards = {}
        for i, name in enumerate(service.summary()):
            card = tk.Frame(grid, bg=WHITE, padx=14, pady=10)
            card.grid(row=i // 4, column=i % 4, sticky="nsew", padx=4, pady=4)
            grid.columnconfigure(i % 4, weight=1)
            tk.Label(card, text=name, bg=WHITE, fg=NAVY).pack(anchor="w")
            self.cards[name] = tk.Label(card, bg=WHITE, fg=BLUE,
                                        font=(FONT, 18, "bold"))
            self.cards[name].pack(anchor="w")
        self.now = tk.Label(self, font=(FONT, 16, "bold"), pady=25)
        self.now.pack(fill="x", pady=10)
        self.next = ttk.Label(self, font=(FONT, 12))
        self.next.pack(pady=5)
        buttons = ttk.Frame(self)
        buttons.pack(pady=10)
        for text, command in (("Call Next Customer", self.call),
                              ("Complete Service", self.complete),
                              ("Skip Customer", self.skip),
                              ("Recall Current Token", self.recall)):
            ttk.Button(buttons, text=text, command=command).pack(
                side="left", padx=5)

    def act(self, action):
        safe(action)
        safe(self.refresh)

    def call(self):
        self.act(self.service.call_next)

    def complete(self):
        if messagebox.askyesno("Confirm", "Mark this service completed?"):
            self.act(self.service.complete)

    def skip(self):
        if messagebox.askyesno("Confirm", "Skip this customer?"):
            self.act(self.service.skip)

    def recall(self):
        token = safe(self.service.recall)
        if token:
            self.bell()
            show_token(self, token, "Please proceed to the counter")

    def refresh(self):
        for name, value in self.service.summary().items():
            self.cards[name].config(text=value)
        row = self.service.current()
        text, urgent = "No customer is being served", False
        if row:
            urgent = row["priority_type"] == "Emergency"
            text = (f"NOW SERVING  {row['token_number']}\n"
                    f"{row['customer_name']}  |  {row['service_category']}"
                    f"  |  {row['priority_type']}")
        self.now.config(text=text, bg=PINK if urgent else WHITE,
                        fg=RED if urgent else NAVY)
        queue = self.service.waiting()
        self.next.config(text="Next: " + (
            f"{queue[0]['token_number']} - {queue[0]['customer_name']}"
            if queue else "nobody waiting"))
