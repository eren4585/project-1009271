import sqlite3
def get_db():
    conn = sqlite3.connect("pharmacy.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
def init_db():
    conn = get_db()
    with open("schema.sql", encoding="utf-8") as f:
        conn.executescript(f.read())
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(medicines)")]

    if "expiry_date" not in columns:
        conn.execute("ALTER TABLE medicines ADD COLUMN expiry_date TEXT")

    conn.commit()
    conn.close()
if __name__ == "__main__":
    init_db()
        