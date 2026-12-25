import streamlit as st

CARDS = {"green": "#CBDDC4", "pink": "#F2C4C0",
         "mauve": "#D6C3DD", "blue": "#BBD3DE"}

css = "".join(
    f".st-key-card_{name} {{background:{color}; border-radius:20px; padding:1rem;}}"
    for name, color in CARDS.items()
)
st.html(f"<style>{css}</style>")

page = st.navigation([
    st.Page("pages/dashboard.py", title="Dashboard", icon=":material/home:", default=True),
    st.Page("pages/planning.py", title="Planning", icon=":material/calendar_month:"),
    st.Page("pages/review.py", title="Review", icon=":material/checklist:"),
    st.Page("pages/activities.py", title="Activities", icon=":material/directions_run:"),
    st.Page("pages/injuries.py", title="Injuries", icon=":material/healing:"),
])
page.run()
