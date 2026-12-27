import subprocess

import streamlit as st

from sidetrack import garmin
from sidetrack.review import describe

st.title("Activities")

if st.button("Sync with Garmin"):
    try:
        count = garmin.sync()
        st.success(f"{count} activities synced.")
    except subprocess.CalledProcessError as error:
        st.error("Garmin sync failed.")
        st.code(error.stderr[-1000:])
    except subprocess.TimeoutExpired:
        st.error("Garmin took too long to answer. Try again later.")

previous = garmin.last_sync()
st.caption(f"Last sync: {previous:%d/%m/%Y}" if previous else "Never synced.")

activities = garmin.get_activities()
rows = [
    {
        "date": a["start_time"][:16],
        "sport": describe(a["sport"])[0],
        "name": a["name"],
        "minutes": round((a["duration_s"] or 0) / 60),
        "km": round((a["distance_m"] or 0) / 1000, 2),
        "calories": a["calories"],
        "avg HR": a["average_hr"],
    }
    for a in activities
]

if rows:
    st.write(f"{len(rows)} activities")
    st.dataframe(rows, hide_index=True)
else:
    st.info("No activity yet.")
