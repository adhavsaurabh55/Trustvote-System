import sqlite3
from config import DB_PATH

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS voters (
        v_id TEXT PRIMARY KEY,
        name TEXT,
        gender TEXT,
        photo TEXT,
        lok_sabha INTEGER,
        vidhan_sabha INTEGER,
        panchayat_samiti INTEGER,
        zilha_parishad INTEGER,
        gram_panchayat INTEGER,
        reg_date TEXT
    )""")
    
    # New table for officers
    conn.execute("""CREATE TABLE IF NOT EXISTS officers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        location TEXT NOT NULL,
        role TEXT NOT NULL
    )""")
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    # Optional: conn.row_factory = sqlite3.Row
    return conn
