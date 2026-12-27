from datetime import date, timedelta

import streamlit as st

from sidetrack import review

st.title("Planned vs done")

selected = st.date_input("Show week of", date.today(), format="DD/MM/YYYY")
monday = selected - timedelta(days=selected.weekday())
planned, done = review.get_week(monday)

if not planned and not done:
    st.info("Nothing for this week.")
    st.stop()

st.dataframe(review.summarize(planned, done), hide_index=True)

for offset in range(7):
    day = monday + timedelta(days=offset)
    key = day.isoformat()
    sessions = [s for s in planned if s["date"] == key]
    activities = [a for a in done if a["start_time"].startswith(key)]
    if not sessions and not activities:
        continue

    st.subheader(f"{day:%A %d/%m}")
    left, right = st.columns(2)
    left.caption("Planned")
    for s in sessions:
        left.write(f"{s['start_time']} {s['sport']} ({s['status']})")
    right.caption("Done")
    for a in activities:
        minutes = round((a["duration_s"] or 0) / 60)
        right.write(f"{a['start_time'][11:16]} {a['group']}, {minutes} min")
