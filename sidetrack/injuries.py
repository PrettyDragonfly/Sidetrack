from sidetrack import database as db
from sidetrack import garmin


def setup():
    db.create_injury_tables()
    garmin.create_tables()
    columns = [c["name"] for c in db.execute("PRAGMA table_info(symptoms)")]
    if "activity_id" not in columns:
        db.execute("ALTER TABLE symptoms ADD COLUMN activity_id INTEGER")


def log_symptom(injury_id, day, moment, pain, stiffness, swelling, notes, activity_id):
    db.execute(
        """INSERT INTO symptoms
        (injury_id, date, moment, pain, stiffness, swelling, notes, activity_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (injury_id, day, moment, pain, stiffness, swelling, notes, activity_id),
    )


def all_symptoms():
    return db.execute("""
        SELECT s.*, i.location, i.status, a.name AS activity
        FROM symptoms s
        JOIN injuries i ON i.id = s.injury_id
        LEFT JOIN activities a ON a.garmin_id = s.activity_id
        ORDER BY s.date, s.id
    """)


def activities_on(day):
    return db.execute(
        """SELECT * FROM activities
        WHERE substr(start_time, 1, 10) = ? ORDER BY start_time""",
        (day,),
    )


def update_injury(injury_id, location, description, start_date, status):
    db.execute(
        """UPDATE injuries
        SET location = ?, description = ?, start_date = ?, status = ?
        WHERE id = ?""",
        (location, description, start_date, status, injury_id),
    )


def activities_since(day):
    return db.execute(
        """SELECT * FROM activities
        WHERE substr(start_time, 1, 10) >= ? ORDER BY start_time DESC""",
        (day,),
    )
