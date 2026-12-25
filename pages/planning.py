from datetime import date, time, timedelta

import streamlit as st

from rebound import database as db

SPORTS = ["Cheerleading", "Running", "Swimming", "Strength", "Hiking",
          "Skiing", "Rest / Rehab"]
STATUSES = ["planned", "done", "moved", "adapted", "skipped"]
COLUMNS = ["date", "start_time", "end_time", "sport", "status", "focus",
           "target_distance_m", "target_pace", "notes"]

db.create_tables()
st.title("Planning")

sport = st.selectbox("Sport", SPORTS)

with st.form("add_session", clear_on_submit=True):
    day = st.date_input("Date", date.today(), format="DD/MM/YYYY")
    if sport == "Cheerleading":
        default_start, default_end = time(19, 0), time(21, 30)
    else:
        default_start, default_end = time(13, 0), time(15, 0)

    start = st.time_input("Start", default_start, key=f"start_{sport}")
    end = st.time_input("End", default_end, key=f"end_{sport}")

    focus, distance, pace = "", 0, ""
    if sport in ["Strength", "Running"]:
        focus = st.text_input("Focus")
    if sport in ["Running", "Swimming", "Hiking"]:
        distance = st.number_input("Target distance (m)", min_value=0, step=100)
    if sport == "Running":
        pace = st.text_input("Target pace (e.g. 6:00/km)")

    notes = st.text_area("Notes")
    submitted = st.form_submit_button("Add session")

if submitted:
    if end <= start:
        st.error("End time must be after start time.")
    else:
        db.add_session(day.isoformat(), start.strftime("%H:%M"),
                       end.strftime("%H:%M"), sport, focus,
                       distance or None, pace, notes)
        st.success("Session added.")

st.subheader("Week")
selected = st.date_input("Show week of", date.today(), format="DD/MM/YYYY")
monday = selected - timedelta(days=selected.weekday())
sunday = monday + timedelta(days=6)
sessions = db.get_sessions(monday.isoformat(), sunday.isoformat())

if not sessions:
    st.info("No session planned this week.")
    st.stop()

st.dataframe(sessions, column_order=COLUMNS, hide_index=True)

st.subheader("Update a session")
by_id = {s["id"]: s for s in sessions}
session_id = st.selectbox(
    "Session", list(by_id),
    format_func=lambda i: f"{by_id[i]['date']} {by_id[i]['start_time']} - {by_id[i]['sport']}",
)
current = by_id[session_id]

new_status = st.selectbox("Status", STATUSES,
                          index=STATUSES.index(current["status"]),
                          key=f"status_{session_id}")
new_day = st.date_input("New date", date.fromisoformat(current["date"]),
                        format="DD/MM/YYYY", key=f"date_{session_id}")

if st.button("Save changes"):
    db.update_session(session_id, new_status, new_day.isoformat())
    st.rerun()

confirm = st.checkbox("I want to delete this session", key=f"del_{session_id}")
if st.button("Delete", disabled=not confirm):
    db.delete_session(session_id)
    st.rerun()
