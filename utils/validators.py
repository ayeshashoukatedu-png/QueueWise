"""Input rules shared by the services."""
import re
from datetime import datetime

CATEGORIES = ("General Service", "Account Services", "Information Desk",
              "Technical Support", "Other")
PRIORITIES = ("Normal", "Emergency")


class QueueError(Exception):
    """A rule was broken. The message is safe to show to the user."""


def clean_customer(name, contact, category, priority):
    name, contact = " ".join(name.split()), contact.strip()
    if not 0 < len(name) <= 60:
        raise QueueError("Enter a customer name (1 to 60 characters).")
    if contact and not re.fullmatch(r"\+?\d[\d \-]{6,16}", contact):
        raise QueueError("Contact number: 7 to 17 digits, spaces or dashes.")
    if category not in CATEGORIES:
        raise QueueError("Select a service category.")
    if priority not in PRIORITIES:
        raise QueueError("Select a priority type.")
    return name, contact, category, priority


def check_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise QueueError("Enter the date as YYYY-MM-DD.") from None
