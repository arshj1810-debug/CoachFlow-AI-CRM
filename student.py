class Student:
    def __init__(self, id, name, course, status, fee_due, admission_date):
        self.id = id
        self.name = name
        self.course = course.strip().upper()
        self.status = self.normalize_status(status)
        self.fee_due = int(fee_due)  # Stored as integer to remove decimals
        self.admission_date = admission_date

    @staticmethod
    def normalize_status(status):
        """Flexible normalization supporting both spaced and hyphenated variations."""
        cleaned = status.strip().lower().replace("-", " ")
        status_map = {
            "new lead": "New Lead",
            "follow up": "Follow-up",
            "fee pending": "Fee Pending",
            "admission confirmed": "Admission Confirmed"
        }
        return status_map.get(cleaned, status.strip().title())

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "course": self.course,
            "status": self.status,
            "fee_due": self.fee_due,
            "admission_date": self.admission_date
        }

    def display(self):
        """Clean multi-line display layout."""
        print("-" * 35)
        print(f"ID            : {self.id}")
        print(f"Name          : {self.name}")
        print(f"Course        : {self.course}")
        print(f"Status        : {self.status}")
        print(f"Fee Due       : ₹{self.fee_due:,}")
        print(f"Admission Date: {self.admission_date}")
        print("-" * 35)