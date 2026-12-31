from ui.common import Page, fill_table, make_table


class QueuePage(Page):
    title = "Waiting Queue"
    emergency_only = False

    def __init__(self, parent, service):
        super().__init__(parent, service)
        self.table = make_table(self, (
            "Position", "Token", "Name", "Category", "Priority", "Registered"))

    def refresh(self):
        queue = self.service.waiting()
        rows = [(position, r) for position, r in enumerate(queue, 1)
                if not self.emergency_only or r["priority_type"] == "Emergency"]
        fill_table(self.table, [(
            p, r["token_number"], r["customer_name"], r["service_category"],
            r["priority_type"], r["registration_timestamp"][11:16])
            for p, r in rows], [r["priority_type"] for _, r in rows])


class EmergencyPage(QueuePage):  # inheritance: same table, filtered
    title = "Emergency Queue"
    emergency_only = True
