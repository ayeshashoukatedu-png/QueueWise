"""Colours, styles and reusable widgets."""
import tkinter as tk
from tkinter import messagebox, ttk

from database.db_connection import DatabaseError
from utils.validators import QueueError

NAVY, BLUE, BG, WHITE, RED, PINK = (
    "#14263f", "#2563eb", "#f1f5f9", "#ffffff", "#b91c1c", "#fee2e2")
FONT = "Segoe UI"


def apply_style(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 10), background=BG)
    style.configure("Title.TLabel", font=(FONT, 20, "bold"), foreground=NAVY)
    style.configure("TButton", padding=(14, 8), background=BLUE,
                    foreground=WHITE)
    style.map("TButton", background=[("active", NAVY)])
    style.configure("Treeview", rowheight=28, background=WHITE,
                    fieldbackground=WHITE)
    style.configure("Treeview.Heading", font=(FONT, 10, "bold"))


def safe(action):
    """Run an action and show rule or database errors in a dialog."""
    try:
        return action()
    except (QueueError, DatabaseError) as error:
        messagebox.showerror("QueueWise", str(error))


def make_table(parent, columns):
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=columns, show="headings")
    for name in columns:
        tree.heading(name, text=name)
        tree.column(name, width=105)
    tree.tag_configure("Emergency", background=PINK, foreground=RED)
    bar = ttk.Scrollbar(frame, command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True)
    frame.pack(fill="both", expand=True, pady=10)
    return tree


def fill_table(tree, rows, tags=None):
    tree.delete(*tree.get_children())
    for index, values in enumerate(rows):
        tree.insert("", "end", values=values,
                    tags=(tags[index],) if tags else ())


def show_token(parent, token, message):
    window = tk.Toplevel(parent, bg=WHITE, padx=60, pady=30)
    window.title("Token")
    tk.Label(window, text=token, font=(FONT, 48, "bold"), fg=BLUE,
             bg=WHITE).pack()
    tk.Label(window, text=message, font=(FONT, 12), bg=WHITE).pack(pady=10)
    ttk.Button(window, text="OK", command=window.destroy).pack()


class Page(ttk.Frame):
    title = ""

    def __init__(self, parent, service):
        super().__init__(parent, padding=25)
        self.service = service
        ttk.Label(self, text=self.title, style="Title.TLabel").pack(anchor="w")

    def refresh(self):
        pass
