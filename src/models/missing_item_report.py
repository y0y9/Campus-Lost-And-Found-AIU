class MissingItemReport:
    def __init__( self, report_id, user_id, description, category, date_lost, location_lost, identifying_details, status="open",
    ):
        self.report_id = report_id
        self.user_id = user_id
        self.description = description
        self.category = category
        self.date_lost = date_lost
        self.location_lost = location_lost
        self.identifying_details = identifying_details
        self.status = status

    def __str__(self):
        return (
            f"Report ID: {self.report_id}\n"
            f"User ID: {self.user_id}\n"
            f"Description: {self.description}\n"
            f"Category: {self.category}\n"
            f"Date Lost: {self.date_lost}\n"
            f"Location Lost: {self.location_lost}\n"
            f"Identifying Details: {self.identifying_details}\n"
            f"Status: {self.status}"
        )