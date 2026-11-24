import sqlite3
from pathlib import Path
from datetime import datetime, date

DB_PATH = Path(__file__).with_name("leads.db")


def parse_date(text):
    try:
        parsed = datetime.strptime(text.strip(), '%Y-%m-%d').date()
    except ValueError:
        raise ValueError('Date must be in the format (YYY-MM-DD)')
    if parsed > date.today():
        raise ValueError('Date cannot be in the future')
    return parsed

class Lead:
    def __init__(self, prospect, product, last_contacted, lead_id=None):
        self.id = lead_id
        self.prospect = prospect
        self.product = product
        self.last_contacted = last_contacted

    def days_last_contacted(self):
        return (date.today() - self.last_contacted).days

    def action(self):
        if self.days_last_contacted() <= 2:
            return "Don't contact yet: wait!"
        elif self.days_last_contacted() >= 2 and self.days_last_contacted() <= 3:
            return "Deliver first follow up message"
        elif self.days_last_contacted() >= 3 and self.days_last_contacted() <= 7: 
            return "Deliver second follow up message"
        else:
            return 'Call now!'

    def __str__(self):
        return f"A potential prospect .{self.prospect}. is interested in purchasing .{self.product}., was last contacted .{self.days_last_contacted()}. days ago: .{self.action()}."

    def to_dict(self):
        return {"id": self.id,
                "prospect": self.prospect, 
                "product": self.product, 
                "last_contacted": self.last_contacted.isoformat(),
                "days_last_contacted": self.days_last_contacted(),
                "action": self.action()
        }

class LeadTracker:

    def __init__(self):
        self.leads = []
        self.create_table()
        self.load_leads()

    def create_table(self):

        with sqlite3.connect(DB_PATH) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    prospect TEXT NOT NULL,
                    product TEXT NOT NULL,
                    last_contacted TEXT NOT NULL
                )
            """)

    def load_leads(self):

        with sqlite3.connect(DB_PATH) as conn:

            rows = conn.execute(
                "SELECT id, prospect, product, last_contacted FROM leads"
            ).fetchall()

        for lead_id, prospect, product, last_contacted in rows:

            lead = Lead(
                prospect,
                product,
                date.fromisoformat(last_contacted),
                lead_id                   
            )

            self.leads.append(lead)

    def add_lead(self, prospect, product, last_contacted):
        prospect = prospect.strip().lower()
        product = product.strip().lower()

        if not prospect:
            raise ValueError("Prospect name cannot be empty")
        if not product:
            raise ValueError("Product name cannot be empty")

        for item in self.leads:
            if prospect == item.prospect and product == item.product:
                raise ValueError("This Lead already exists")

        if not isinstance(last_contacted, date):
            raise ValueError('Last contacted has to be a date')

        if last_contacted > date.today():
            raise ValueError("Date cannot be in the future")
        
        with sqlite3.connect(DB_PATH) as conn:

            cursor = conn.execute(
                """
                INSERT INTO leads (prospect, product, last_contacted)
                VALUES (?, ?, ?)
                """,
                (prospect, product, last_contacted.isoformat())
            )
            lead_id = cursor.lastrowid

        self.leads.append(Lead(prospect, product, last_contacted, lead_id))

        return "Lead added successfully!"

    def get_lead(self, lead_id):
        for lead in self.leads:
            if lead.id == lead_id:
                return lead
        raise ValueError("Lead not found")


    def view_all_leads(self):
        container = []
        for lead in self.leads:
            container.append(lead)
        return container







