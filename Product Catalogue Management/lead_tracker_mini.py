import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).with_name("leads.db")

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
        elif self.days_last_contacted() <= 3:
            return "Deliver first follow up message"
        elif self.days_last_contacted() <= 7:
            return "Deliver second follow up message"
        else:
            return 'Call now!'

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

    def update_lead(self, lead_id, prospect, product, last_contacted):
        prospect = prospect.strip().lower()
        product = product.strip().lower()
    
        if not prospect:
            raise ValueError('prospect cannot be empty')
            
        if not product:
            raise ValueError('product cannot be empty')
    
        if not isinstance(last_contacted, date):
            raise ValueError('Last contacted has to be a date')

        if last_contacted > date.today():
            raise ValueError("Date cannot be in the future")

        for item in self.leads:
            if item.id != lead_id:
                if prospect == item.prospect and product == item.product:
                    raise ValueError("prospect or product name cannot be the same as the existing Lead")

        try:
            lead = self.get_lead(lead_id)
        except ValueError as error:
            raise LookupError("Lead not found") from error

        with sqlite3.connect(DB_PATH) as conn:

            cursor = conn.execute("""
                UPDATE leads
                SET prospect = ?, product = ?, last_contacted = ?
                WHERE id = ?
            """, (prospect, product, last_contacted.isoformat(), lead_id))

        if cursor.rowcount == 0:
            raise LookupError("Lead not found")

        lead.prospect = prospect
        lead.product = product
        lead.last_contacted = last_contacted

        return "Lead updated successfully!"

    def delete_lead(self, lead_id):
        if not lead_id:
            raise ValueError("Lead id cannot be empty")
        if lead_id <= 0:
            raise ValueError("Lead ID must be a positive integer")
             
        try:
            lead = self.get_lead(lead_id)
        except ValueError as error:
            raise LookupError("Lead not found") from error

        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute("""
                DELETE FROM leads WHERE id = ?
            """, (lead_id,))

        if cursor.rowcount == 0:
            raise LookupError("Lead not found")

        self.leads.remove(lead)
        return "Lead deleted successfully!"

        

    def view_all_leads(self):
        container = []
        for lead in self.leads:
            container.append(lead)
        return container

        
    




