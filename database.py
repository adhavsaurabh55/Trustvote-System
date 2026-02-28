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

    conn.execute("""CREATE TABLE IF NOT EXISTS officers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        location TEXT NOT NULL,
        role TEXT NOT NULL
    )""")

    # NEW: table to log every successful vote cast at a booth
    conn.execute("""CREATE TABLE IF NOT EXISTS voted_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        v_id TEXT NOT NULL,
        voter_name TEXT NOT NULL,
        election TEXT NOT NULL,
        booth_officer TEXT NOT NULL,
        region TEXT NOT NULL,
        voted_at TEXT NOT NULL
    )""")

    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn
