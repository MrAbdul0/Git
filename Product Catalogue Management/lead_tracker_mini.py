import psycopg
from datetime import date
import os
from psycopg.errors import UniqueViolation

def get_connection():
    conn = psycopg.connect(
        host = "localhost",
        dbname = "lead_tracker",
        user = "postgres",
        password = os.getenv("POSTGRES_PASSWORD"),
        port = 5432
    )

    return conn
class Lead:
    def __init__(
            self,
            prospect, 
            product, 
            last_contacted,
            lead_id=None, 
            phone_number=None):
        
        self.id = lead_id
        self.prospect = prospect
        self.product = product
        self.last_contacted = last_contacted
        self.phone_number = phone_number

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
                "phone_number": self.phone_number,
                "days_last_contacted": self.days_last_contacted(),
                "action": self.action()
        }

class LeadTracker:

    def __init__(self):
        self.create_table()

    def create_table(self):

        conn = get_connection()

        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    prospect VARCHAR(255) NOT NULL,
                    product VARCHAR(255) NOT NULL,
                    last_contacted DATE NOT NULL
                )
            """)

            conn.commit()

        finally:
            conn.close()

    def add_lead(self, prospect, product, last_contacted, user_id, phone_number=None):

        prospect = prospect.strip().lower()
        product = product.strip().lower()

        if not prospect:
            raise ValueError("Prospect name cannot be empty")

        if not product:
            raise ValueError("Product name cannot be empty")

        if not isinstance(last_contacted, date):
            raise ValueError("Last contacted has to be a date")

        if last_contacted > date.today():
            raise ValueError("Date cannot be in the future")

        conn = get_connection()

        try:

            existing_lead = conn.execute(
                """
                SELECT id FROM leads
                WHERE user_id = %s
                AND prospect = %s 
                AND product = %s
                """,
                (user_id, prospect, product)
            ).fetchone()

            if existing_lead:
                raise ValueError("This Lead already exists")

            conn.execute(
                """
                INSERT INTO leads (
                prospect, 
                product, 
                last_contacted,
                phone_number,
                user_id
            )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (prospect, product, last_contacted, phone_number, user_id)
            )

            conn.commit()
        except UniqueViolation:
            conn.rollback()
            raise ValueError("This Lead already exists")

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

        return "Lead added successfully!"

    def get_lead(self, lead_id, user_id):

        conn = get_connection()

        try:
            row = conn.execute(
                """
                SELECT id, prospect, product, last_contacted, phone_number
                FROM leads
                WHERE id = %s AND user_id = %s
                """,
                (lead_id, user_id)
            ).fetchone()

        finally:
            conn.close()

        if row is None:
            raise LookupError("Lead not found")

        return Lead(
            row[1],
            row[2],
            row[3],
            row[0],
            row[4]
        )
    
    def search_lead_by_prospect(self, prospect, user_id):

        prospect = prospect.strip().lower()

        if not prospect:
            raise ValueError("Prospect cannot be empty")

        conn = get_connection()

        try:
            rows = conn.execute(
                """
                SELECT id, prospect, product, last_contacted, phone_number
                FROM leads
                WHERE user_id = %s 
                AND prospect ILIKE %s
                """,
                (user_id, f"%{prospect}%")
            ).fetchall()

        finally:
            conn.close()

        if not rows:
            raise LookupError("Lead not found")

        return [
            Lead(
                row[1],
                row[2],
                row[3],
                row[0],
                row[4]
            )
            for row in rows
        ]

    def update_lead(self, lead_id, prospect, product, last_contacted, user_id, phone_number=None):

        prospect = prospect.strip().lower()
        product = product.strip().lower()

        if not prospect:
            raise ValueError("Prospect cannot be empty")

        if not product:
            raise ValueError("Product cannot be empty")

        if not isinstance(last_contacted, date):
            raise ValueError("Last contacted has to be a date")

        if last_contacted > date.today():
            raise ValueError("Date cannot be in the future")

        conn = get_connection()

        try:

            existing_lead = conn.execute(
                """
                SELECT id FROM leads
                WHERE user_id = %s
                AND prospect = %s
                AND product = %s
                AND id != %s
                """,
                (user_id, prospect, product, lead_id)
            ).fetchone()

            if existing_lead:
                raise ValueError(
                    "Prospect or product name cannot be the same as an existing Lead"
                )

            cursor = conn.execute(
                """
            UPDATE leads
            SET prospect = %s,
                product = %s,
                last_contacted = %s,
                phone_number = %s
            WHERE id = %s AND user_id = %s
            """,
            (prospect, product, last_contacted, phone_number, lead_id, user_id)
        )

            if cursor.rowcount == 0:
                raise LookupError("Lead not found")

            conn.commit()
        except UniqueViolation:
            conn.rollback()
            raise ValueError("Prospect and product combination already exists")

        except Exception: 
            conn.rollback()
            raise       

        finally:
            conn.close()

        return "Lead updated successfully!"
      
    def delete_lead(self, lead_id, user_id):

        conn = get_connection()
        try:
            cursor = conn.execute(
                """
                DELETE FROM leads
                WHERE id = %s 
                AND user_id = %s
                """,
                (lead_id, user_id)
            )

            if cursor.rowcount == 0:
                raise LookupError("Lead not found")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

        return "Lead deleted successfully!"

    def view_all_leads(self, user_id):

        conn = get_connection()

        try:
            rows = conn.execute(
                """
                SELECT id, prospect, product, last_contacted, phone_number
                FROM leads
                WHERE user_id = %s
                """,
                (user_id,)
            ).fetchall()

        finally:
            conn.close()

        return [
            Lead(
                row[1],
                row[2],
                row[3],
                row[0],
                row[4]
            )
            for row in rows
        ]
     

        
    




