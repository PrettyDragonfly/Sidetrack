from datetime import date, time, timedelta

import pandas as pd
import streamlit as st

from rebound.database import create_tables, get_connection

SPORTS = ["Cheerleading", "Running", "Swimming", "Strength", "Rest / Rehab"]

create_tables()
st.title("Planning")

with st.form("add_session", clear_on_submit=True):
    day = st.date_input("Date", date.today(), format="DD/MM/YYYY")
    start = st.time_input("Start", time(18, 0))
    end = st.time_input("End", time(19, 0))
    sport = st.selectbox("Sport", SPORTS)
    focus = st.text_input("Focus (upper body, lower body...)")
    distance = st.number_input("Target distance (m)", min_value=0, step=100)
    pace = st.text_input("Target pace (e.g. 6:00/km)")
    notes = st.text_area("Notes")
    submitted = st.form_submit_button("Add session")

if submitted:
    if end <= start:
        st.error("End time must be after start time.")
    else:
        conn = get_connection()
        with conn:
            conn.execute(
                """INSERT INTO planned_sessions
                (date, start_time, end_time, sport, focus,
                 target_distance_m, target_pace, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (day.isoformat(), start.strftime("%H:%M"), end.strftime("%H:%M"),
                 sport, focus, distance or None, pace, notes),
            )
        conn.close()
        st.success("Session added.")

st.subheader("Week")
selected = st.date_input("Show week of", date.today(), format="DD/MM/YYYY")
monday = selected - timedelta(days=selected.weekday())
sunday = monday + timedelta(days=6)

conn = get_connection()
sessions = pd.read_sql_query(
    """SELECT date, start_time, end_time, sport, focus,
              target_distance_m, target_pace, notes
       FROM planned_sessions
       WHERE date BETWEEN ? AND ?
       ORDER BY date, start_time""",
    conn,
    params=(monday.isoformat(), sunday.isoformat()),
)
conn.close()

if sessions.empty:
    st.info("No session planned this week.")
else:
    st.dataframe(sessions, hide_index=True)
