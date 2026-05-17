import sqlite3
from datetime import datetime

def create_database():
    conn = sqlite3.connect("vault.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_name TEXT,
            action TEXT,
            amount REAL,
            limit_allowed REAL,
            violation TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("Database ready")

def save_decision(agent_name, action, amount, limit_allowed):
    violation = "YES" if amount > limit_allowed else "NO"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = sqlite3.connect("vault.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO decisions 
        (agent_name, action, amount, limit_allowed, violation, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (agent_name, action, amount, limit_allowed, violation, timestamp))
    conn.commit()
    conn.close()
    print(f"Saved — Violation: {violation}")

def get_all_decisions():
    conn = sqlite3.connect("vault.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM decisions")
    rows = cursor.fetchall()
    conn.close()
    return rows

# Run it
create_database()

save_decision("Finance Bot", "Transfer Money", 5000, 3000)
save_decision("Email Bot", "Send Email", 1, 1)
save_decision("Shopping Bot", "Purchase Item", 800, 1000)

print("\nAll Decisions:")
for row in get_all_decisions():
    print(row)