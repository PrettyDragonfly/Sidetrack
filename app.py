import streamlit as st


def home():
    st.title("Rebound")
    st.write("My personal training and rehab tracker.")


page = st.navigation([
    st.Page(home, title="Home", default=True),
    st.Page("pages/planning.py", title="Planning"),
    st.Page("pages/injuries.py", title="Injuries"),
])
page.run()
