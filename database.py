import sqlite3

def init_db():
    conn = sqlite3.connect("healthcare.db")
    c = conn.cursor()

    # users
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT,
        phone TEXT,
        password TEXT
    )
    """)

    # chats (simple)
    c.execute("""
    CREATE TABLE IF NOT EXISTS chats(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        session_id TEXT,
        message TEXT,
        reply TEXT
    )
    """)

    conn.commit()
    conn.close()