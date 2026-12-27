import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "sidetrack.db"


def execute(query, params=()):
    DB_PATH.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(query, params)]


def create_tables():
    execute("""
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


def add_session(day, start_time, end_time, sport, focus, distance, pace, notes):
    execute(
        """INSERT INTO planned_sessions
        (date, start_time, end_time, sport, focus,
         target_distance_m, target_pace, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (day, start_time, end_time, sport, focus, distance, pace, notes),
    )


def get_sessions(first_day, last_day):
    return execute(
        """SELECT * FROM planned_sessions
        WHERE date BETWEEN ? AND ? ORDER BY date, start_time""",
        (first_day, last_day),
    )


def update_session(session_id, status, day):
    execute(
        "UPDATE planned_sessions SET status = ?, date = ? WHERE id = ?",
        (status, day, session_id),
    )


def delete_session(session_id):
    execute("DELETE FROM planned_sessions WHERE id = ?", (session_id,))


def create_injury_tables():
    execute("""
        CREATE TABLE IF NOT EXISTS injuries (
            id INTEGER PRIMARY KEY,
            location TEXT NOT NULL,
            description TEXT,
            start_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active'
        )
    """)
    execute("""
        CREATE TABLE IF NOT EXISTS symptoms (
            id INTEGER PRIMARY KEY,
            injury_id INTEGER NOT NULL REFERENCES injuries(id),
            date TEXT NOT NULL,
            moment TEXT NOT NULL,
            pain INTEGER NOT NULL,
            stiffness INTEGER NOT NULL,
            swelling INTEGER NOT NULL,
            notes TEXT
        )
    """)


def add_injury(location, description, start_date):
    execute(
        "INSERT INTO injuries (location, description, start_date) VALUES (?, ?, ?)",
        (location, description, start_date),
    )


def get_injuries():
    return execute("SELECT * FROM injuries ORDER BY start_date DESC")


def add_symptom(injury_id, day, moment, pain, stiffness, swelling, notes):
    execute(
        """INSERT INTO symptoms
        (injury_id, date, moment, pain, stiffness, swelling, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (injury_id, day, moment, pain, stiffness, swelling, notes),
    )


def get_symptoms(injury_id):
    return execute(
        "SELECT * FROM symptoms WHERE injury_id = ? ORDER BY date, id",
        (injury_id,),
    )


def update_injury(injury_id, location, description, start_date, status):
    execute(
        """UPDATE injuries
        SET location = ?, description = ?, start_date = ?, status = ?
        WHERE id = ?""",
        (location, description, start_date, status, injury_id),
    )
