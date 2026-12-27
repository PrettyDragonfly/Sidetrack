from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from sidetrack import database as db
from sidetrack import injuries as tracker
from sidetrack.review import GARMIN_SPORTS

MOMENTS = ["At rest", "During activity", "After activity"]
COLORS = ["#2F6B57", "#C9707D", "#8E6FA3", "#4F86A0", "#D69A45"]

tracker.setup()
st.title("Injuries")

injuries = {i["id"]: i for i in db.get_injuries()}
active = [k for k, i in injuries.items() if i["status"] == "active"]


def label(injury_id):
    injury = injuries[injury_id]
    start = date.fromisoformat(injury["start_date"])
    suffix = ", resolved" if injury["status"] == "resolved" else ""
    return f"{injury['location']} (since {start:%d/%m/%Y}{suffix})"


symptoms = tracker.all_symptoms()

with st.container(key="card_blue"):
    st.subheader("📈 Pain over time")
    if symptoms:
        data = pd.DataFrame(symptoms)
        data["injury"] = data["injury_id"].map(label)
        daily = data.groupby(["date", "injury"], as_index=False)["pain"].max()
        x = alt.X("date:T", title="Date",
                  axis=alt.Axis(format="%d/%m", tickCount="day"))
        y = alt.Y("pain:Q", title="Pain", scale=alt.Scale(domain=[0, 10]),
                  axis=alt.Axis(values=list(range(11))))
        color = alt.Color("injury:N", title="Injury",
                          scale=alt.Scale(range=COLORS),
                          legend=alt.Legend(orient="bottom", direction="vertical",
                                            labelLimit=400))
        lines = alt.Chart(daily).mark_line().encode(x=x, y=y, color=color)
        points = alt.Chart(data).mark_point(size=90, filled=True).encode(
            x=x, y=y, color=color,
            shape=alt.Shape("moment:N", title="Moment",
                            legend=alt.Legend(orient="bottom")),
            tooltip=["date", "injury", "moment", "pain", "activity"],
        )
        st.altair_chart(
            (lines + points).properties(
                padding={"top": 25, "bottom": 5, "left": 5, "right": 5}
            )
        )
    else:
        st.info("No symptom logged yet.")

with st.container(key="card_pink"):
    st.subheader("📝 Log symptoms")
    if not active:
        st.info("Create an injury below first.")
    else:
        n = st.session_state.setdefault("log_count", 0)
        injury_id = st.selectbox("Injury", active, format_func=label)
        moment = st.selectbox("Moment", MOMENTS, index=1)
        first_day = date.fromisoformat(injuries[injury_id]["start_date"])

        activity_id, day = None, None
        if moment != "At rest":
            found = {a["garmin_id"]: a
                for a in tracker.activities_since(first_day.isoformat())}


            def describe(key):
                if key is None:
                    return "Not on Garmin"
                a = found[key]
                when = date.fromisoformat(a["start_time"][:10])
                sport = GARMIN_SPORTS.get(a["sport"], a["sport"])
                return f"{when:%d/%m} {a['start_time'][11:16]} {sport}: {a['name']}"


            activity_id = st.selectbox(
                "Activity", [*found, None],
                format_func=describe,
                key=f"activity_{injury_id}"
            )
            if activity_id is not None:
                day = date.fromisoformat(found[activity_id]["start_time"][:10])

        if day is None:
            day = st.date_input(
                "Date", max(date.today(), first_day),
                min_value=first_day,
                max_value=max(date.today(), first_day),
                format="DD/MM/YYYY", key=f"day_{injury_id}"
            )
        pain = st.slider("Pain (0-10)", 0, 10, 0, key=f"pain_{n}")
        stiffness = st.checkbox("Stiffness", key=f"stiff_{n}",
                                help="The joint feels tight or moves less well.")
        swelling = st.checkbox("Swelling", key=f"swell_{n}",
                               help="Visible or palpable puffiness.")
        notes = st.text_area("Notes", key=f"notes_{n}")

        if st.button("Save", type="primary"):
            tracker.log_symptom(injury_id, day.isoformat(), moment, pain,
                                int(stiffness), int(swelling), notes, activity_id)
            st.session_state.log_count += 1
            st.rerun()

with st.container(key="card_mauve"):
    st.subheader("🩹 Manage injuries")
    new_tab, edit_tab = st.tabs(["New injury", "Edit an injury"])

    with new_tab:
        with st.form("add_injury", clear_on_submit=True):
            location = st.text_input("Location (e.g. right knee)")
            description = st.text_area("Description")
            start = st.date_input("Start date", date.today(), format="DD/MM/YYYY")
            if st.form_submit_button("Create"):
                if location.strip():
                    db.add_injury(location.strip(), description, start.isoformat())
                    st.rerun()
                st.error("Location is required.")

    with edit_tab:
        if injuries:
            edit_id = st.selectbox("Which injury?", list(injuries), format_func=label)
            current = injuries[edit_id]
            with st.form(f"edit_{edit_id}"):
                new_location = st.text_input("Location", current["location"])
                new_description = st.text_area("Description", current["description"])
                new_start = st.date_input(
                    "Start date", date.fromisoformat(current["start_date"]),
                    format="DD/MM/YYYY")
                new_status = st.selectbox(
                    "Status", ["active", "resolved"],
                    index=["active", "resolved"].index(current["status"]))
                if st.form_submit_button("Save changes"):
                    if new_location.strip():
                        tracker.update_injury(
                            edit_id, new_location.strip(), new_description,
                            new_start.isoformat(), new_status)
                        st.rerun()
                    st.error("Location is required.")

if symptoms:
    with st.expander("History"):
        st.dataframe(
            symptoms[::-1], hide_index=True,
            column_order=["date", "location", "moment", "activity", "pain",
                          "stiffness", "swelling", "notes"])
