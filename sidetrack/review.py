from datetime import timedelta

from sidetrack import database as db
from sidetrack import garmin

GARMIN_SPORTS = {
    "fitness_equipment": "Cheerleading",
    "running": "Running",
    "trail_running": "Running",
    "lap_swimming": "Swimming",
    "swimming": "Swimming",
    "strength_training": "Strength",
    "indoor_cardio": "Strength",
    "resort_skiing": "Skiing",
    "mobility": "Rest / Rehab",
    "pilates": "Rest / Rehab",
    "hiking": "Hiking",
}


def get_week(monday):
    db.create_tables()
    garmin.create_tables()
    first = monday.isoformat()
    last = (monday + timedelta(days=6)).isoformat()
    planned = db.get_sessions(first, last)
    done = db.execute(
        """SELECT * FROM activities
        WHERE substr(start_time, 1, 10) BETWEEN ? AND ?
        ORDER BY start_time""",
        (first, last),
    )
    for activity in done:
        activity["group"] = GARMIN_SPORTS.get(activity["sport"], "Other")
    return planned, done


def summarize(planned, done):
    sports = sorted({s["sport"] for s in planned} | {a["group"] for a in done})
    return [
        {
            "sport": sport,
            "planned": sum(s["sport"] == sport for s in planned),
            "done": sum(a["group"] == sport for a in done),
            "minutes done": round(sum(a["duration_s"] or 0 for a in done
                                      if a["group"] == sport) / 60),
        }
        for sport in sports
    ]


SPORT_NOTES = {"indoor_cardio": "Cardio"}


def describe(garmin_sport):
    label = GARMIN_SPORTS.get(garmin_sport)
    if label is None:
        label = (garmin_sport or "Other").replace("_", " ").title()
    return label, SPORT_NOTES.get(garmin_sport, "")
