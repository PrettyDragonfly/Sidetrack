from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from rebound import database as db

db.create_injury_tables()
st.title("Injury tracker")

with st.expander("New injury"):
    with st.form("add_injury", clear_on_submit=True):
        location = st.text_input("Location (e.g. right knee)")
        description = st.text_area("Description")
        start = st.date_input("Start date", date.today(), format="DD/MM/YYYY")
        if st.form_submit_button("Create"):
            if location.strip():
                db.add_injury(location.strip(), description, start.isoformat())
                st.success("Injury created.")
            else:
                st.error("Location is required.")

injuries = {i["id"]: i for i in db.get_injuries()}
if not injuries:
    st.info("No injury tracked yet.")
    st.stop()

injury_id = st.selectbox(
    "Injury", list(injuries),
    format_func=lambda i: f"{injuries[i]['location']} ({injuries[i]['start_date']})",
)

current = injuries[injury_id]

with st.expander("Edit injury"):
    with st.form(f"edit_injury_{injury_id}"):
        new_location = st.text_input("Location", current["location"])
        new_description = st.text_area("Description", current["description"])
        new_start = st.date_input(
            "Start date", date.fromisoformat(current["start_date"]),
            format="DD/MM/YYYY",
        )
        new_status = st.selectbox(
            "Status", ["active", "resolved"],
            index=["active", "resolved"].index(current["status"]),
        )
        if st.form_submit_button("Save changes"):
            if new_location.strip():
                db.update_injury(injury_id, new_location.strip(), new_description,
                                 new_start.isoformat(), new_status)
                st.rerun()
            else:
                st.error("Location is required.")

st.subheader("Log symptoms")
with st.form("add_symptom", clear_on_submit=True):
    day = st.date_input("Date", date.today(), format="DD/MM/YYYY")
    moment = st.selectbox("Moment", ["At rest", "During activity", "After activity"])
    pain = st.slider("Pain (0-10)", 0, 10, 0)
    stiffness = st.checkbox("Stiffness")
    swelling = st.checkbox("Swelling")
    notes = st.text_area("Notes")
    if st.form_submit_button("Save"):
        db.add_symptom(injury_id, day.isoformat(), moment, pain,
                       int(stiffness), int(swelling), notes)
        st.success("Saved.")

symptoms = db.get_symptoms(injury_id)
if symptoms:
    st.subheader("Pain over time")
    chart = (
        alt.Chart(pd.DataFrame(symptoms))
        .mark_line(point=alt.OverlayMarkDef(size=80))
        .encode(
            x=alt.X(
                "date:T", title="Date",
                axis=alt.Axis(format="%d/%m", tickCount="day")),
            y=alt.Y(
                "pain:Q", title="Pain",
                scale=alt.Scale(domain=[0, 10]),
                axis=alt.Axis(values=list(range(11)))),
            color=alt.Color("moment:N", title="Moment"),
            tooltip=["date", "moment", "pain"],
        )
    )
    st.altair_chart(chart)
    st.dataframe(
        symptoms, hide_index=True,
        column_order=["date", "moment", "pain", "stiffness", "swelling", "notes"],
    )
