import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from sidetrack.database import execute

CLI = Path(sys.executable).parent / "gc-personal"
FIRST_DAY = date(2026, 3, 1)
OVERLAP = timedelta(days=7)
PAGE_SIZE = 100


def create_tables():
    execute("""
        CREATE TABLE IF NOT EXISTS activities (
            garmin_id INTEGER PRIMARY KEY,
            start_time TEXT NOT NULL,
            name TEXT,
            sport TEXT,
            duration_s REAL,
            distance_m REAL,
            calories REAL,
            average_hr REAL,
            max_hr REAL,
            training_load REAL,
            raw_json TEXT NOT NULL
        )
    """)
    execute("CREATE TABLE IF NOT EXISTS sync_log (day TEXT NOT NULL)")


def save_activities(activities):
    create_tables()
    for a in activities:
        raw = {k: v for k, v in a.items() if not k.startswith("owner")}
        execute(
            """INSERT OR REPLACE INTO activities VALUES
            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (a["activityId"], a["startTimeLocal"], a.get("activityName"),
             a.get("activityType", {}).get("typeKey"), a.get("duration"),
             a.get("distance"), a.get("calories"), a.get("averageHR"),
             a.get("maxHR"), a.get("activityTrainingLoad"), json.dumps(raw)),
        )


def last_sync():
    create_tables()
    day = execute("SELECT MAX(day) AS day FROM sync_log")[0]["day"]
    return date.fromisoformat(day) if day else None


def sync():
    previous = last_sync()
    start_date = previous - OVERLAP if previous else FIRST_DAY
    total = 0
    for _ in range(20):
        result = subprocess.run(
            [str(CLI), "activities", "--start-date", start_date.isoformat(),
             "--start", str(total), "--limit", str(PAGE_SIZE)],
            capture_output=True, text=True, check=True, timeout=60,
        )
        activities = json.loads(result.stdout)
        if not activities:
            break
        save_activities(activities)
        total += len(activities)
    execute("INSERT INTO sync_log VALUES (?)", (date.today().isoformat(),))
    return total


def get_activities():
    create_tables()
    return execute("SELECT * FROM activities ORDER BY start_time DESC")
