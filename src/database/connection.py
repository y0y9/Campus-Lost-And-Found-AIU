from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parents[2] / "campus_lost_found.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as connection:
        cur = connection.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                role TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS items (
                item_id INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                date_found TEXT NOT NULL,
                location_found TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                claim_id INTEGER PRIMARY KEY,
                item_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                claim_date TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS missing_reports (
                report_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                date_lost TEXT NOT NULL,
                location_lost TEXT NOT NULL,
                identifying_details TEXT,
                status TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS claim_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                old_status TEXT,
                new_status TEXT,
                performed_by INTEGER,
                timestamp TEXT NOT NULL,
                details TEXT,
                item_old_status TEXT,
                item_new_status TEXT
            )
        """)

        connection.commit()