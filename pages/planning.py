from datetime import date, time, timedelta

import streamlit as st

from sidetrack import database as db
from sidetrack import review
from sidetrack.week_grid import render_week

SPORTS = ["Cheerleading", "Running", "Swimming", "Strength", "Hiking",
          "Skiing", "Rest / Rehab"]
STATUSES = ["planned", "done", "moved", "adapted", "skipped"]

db.create_tables()
st.title("Planning")

st.session_state.setdefault("plan_offset", 0)


def move(step):
    st.session_state.plan_offset += step


today = date.today()
monday = today - timedelta(days=today.weekday()) + timedelta(
    weeks=st.session_state.plan_offset)
sunday = monday + timedelta(days=6)

previous_col, label_col, next_col = st.columns([1, 4, 1])
previous_col.button("Previous", icon=":material/chevron_left:",
                    on_click=move, args=(-1,))
label_col.markdown(f"##### Week from {monday:%d %b} to {sunday:%d %b %Y}",
                   text_alignment="center")
next_col.container(horizontal=True, horizontal_alignment="right").button(
    "Next", icon=":material/chevron_right:", on_click=move, args=(1,))

planned, done = review.get_week(monday)
st.html(render_week(monday, planned, done))

with st.expander("➕ Add a session"):
    sport = st.selectbox("Sport", SPORTS)
    with st.form("add_session", clear_on_submit=True):
        day = st.date_input("Date", today, format="DD/MM/YYYY")
        cheer = sport == "Cheerleading"
        start = st.time_input("Start (optional)", time(19, 0) if cheer else None,
                              key=f"start_{sport}")
        end = st.time_input("End (optional)", time(21, 30) if cheer else None,
                            key=f"end_{sport}")

        focus, distance, pace = "", 0, ""
        if sport in ["Strength", "Running"]:
            focus = st.text_input("Focus")
        if sport in ["Running", "Swimming", "Hiking"]:
            distance = st.number_input("Target distance (m)", min_value=0, step=100)
        if sport == "Running":
            pace = st.text_input("Target pace (e.g. 6:00/km)")

        notes = st.text_area("Notes")
        if st.form_submit_button("Add session"):
            if end and (not start or end <= start):
                st.error("An end time needs an earlier start time.")
            else:
                db.add_session(
                    day.isoformat(),
                    start.strftime("%H:%M") if start else "",
                    end.strftime("%H:%M") if end else "",
                    sport, focus, distance or None, pace, notes)
                st.rerun()

if planned:
    with st.expander("✏️ Update a session"):
        by_id = {s["id"]: s for s in planned}
        session_id = st.selectbox(
            "Session", list(by_id),
            format_func=lambda i: f"{by_id[i]['date']} {by_id[i]['start_time']} - {by_id[i]['sport']}")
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
