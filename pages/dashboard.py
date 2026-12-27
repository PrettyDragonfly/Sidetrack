from datetime import date, timedelta

import streamlit as st

from sidetrack import database as db
from sidetrack import review

st.session_state.setdefault("weeks_back", 0)


def move(step):
    st.session_state.weeks_back += step


today = date.today()
monday = today - timedelta(days=today.weekday(), weeks=st.session_state.weeks_back)
sunday = monday + timedelta(days=6)
planned, done = review.get_week(monday)
training = [a for a in done if a["sport"] != "walking"]


def total(group, field):
    return sum(a[field] or 0 for a in training if a["group"] == group)


st.title("Sidetrack")
previous_col, label_col, next_col = st.columns([1, 3, 1])
previous_col.button("Previous", icon=":material/chevron_left:",
                    on_click=move, args=(1,))
label_col.markdown(f"##### Week from {monday:%d %b} to {sunday:%d %b %Y}",
                   text_alignment="center")
next_col.container(horizontal=True, horizontal_alignment="right").button(
    "Next", icon=":material/chevron_right:",
    on_click=move, args=(-1,),
    disabled=st.session_state.weeks_back == 0,
)

minutes = round(sum(a["duration_s"] or 0 for a in training) / 60)
col1, col2, col3, col4 = st.columns(4)
col1.container(key="card_green").metric("Sessions", len(training))
col2.container(key="card_pink").metric("Training time", f"{minutes // 60} h {minutes % 60:02d}")
col3.container(key="card_mauve").metric("Running", f"{total('Running', 'distance_m') / 1000:.1f} km")
col4.container(key="card_blue").metric("Swimming", f"{total('Swimming', 'distance_m'):.0f} m")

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
    symptoms = [s for s in db.get_symptoms(injury["id"])
        if s["date"] <= sunday.isoformat()]
    if symptoms:
        last = symptoms[-1]
        day = date.fromisoformat(last["date"])
        st.metric(injury["location"], f"{last['pain']}/10")
        st.caption(f"{last['moment']}, {day:%d/%m}")
    else:
        st.write(f"{injury['location']}: no entry yet")
