import sqlite3

conn = sqlite3.connect("practice.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prospect TEXT NOT NULL,
        product TEXT NOT NULL,
        last_contacted TEXT NOT NULL
    )
""")

cursor.execute(
    "INSERT INTO leads (prospect, product, last_contacted) VALUES (?, ?, ?)",
    ("abdulhaqq", "laptop", "2026-11-20"),
)
conn.commit()

cursor.execute("SELECT * FROM leads")
print(cursor.fetchall())

conn.close()