import streamlit as st


def home():
    st.title("Rebound")
    st.write("My personal training and rehab tracker.")


page = st.navigation([
    st.Page(home, title="Home", default=True),
    st.Page("pages/planning.py", title="Planning"),
    st.Page("pages/injuries.py", title="Injuries"),
    st.Page("pages/activities.py", title="Activities"),
    st.Page("pages/review.py", title="Review"),
])
page.run()
