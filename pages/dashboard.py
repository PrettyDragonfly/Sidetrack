from datetime import date, timedelta

import streamlit as st

from rebound import database as db
from rebound import review

monday = date.today() - timedelta(days=date.today().weekday())
planned, done = review.get_week(monday)
training = [a for a in done if a["sport"] != "walking"]


def total(group, field):
    return sum(a[field] or 0 for a in training if a["group"] == group)


st.title("Rebound")
st.caption(f"Week of {monday:%d/%m/%Y}")

minutes = round(sum(a["duration_s"] or 0 for a in training) / 60)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Sessions", len(training))
col2.metric("Training time", f"{minutes // 60} h {minutes % 60:02d}")
col3.metric("Running", f"{total('Running', 'distance_m') / 1000:.1f} km")
col4.metric("Swimming", f"{total('Swimming', 'distance_m'):.0f} m")

st.subheader("Planned vs done")
summary = review.summarize(planned, training)
if summary:
    st.dataframe(summary, hide_index=True)
else:
    st.info("Nothing planned or done yet this week.")

st.subheader("Latest pain")
db.create_injury_tables()
active = [i for i in db.get_injuries() if i["status"] == "active"]
if not active:
    st.info("No injury tracked.")
for injury in active:
    symptoms = db.get_symptoms(injury["id"])
    if symptoms:
        last = symptoms[-1]
        day = date.fromisoformat(last["date"])
        st.metric(injury["location"], f"{last['pain']}/10")
        st.caption(f"{last['moment']}, {day:%d/%m}")
    else:
        st.write(f"{injury['location']}: no entry yet")
