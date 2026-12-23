import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "rebound.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_tables():
    conn = get_connection()
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS planned_sessions (
                id INTEGER PRIMARY KEY,
                date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                sport TEXT NOT NULL,
                focus TEXT,
                target_distance_m INTEGER,
                target_pace TEXT,
                notes TEXT,
                status TEXT NOT NULL DEFAULT 'planned'
            )
        """)
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database ready:", DB_PATH)
