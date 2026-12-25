import streamlit as st

page = st.navigation([
    st.Page("pages/dashboard.py", title="Dashboard", default=True),
    st.Page("pages/planning.py", title="Planning"),
    st.Page("pages/review.py", title="Review"),
    st.Page("pages/activities.py", title="Activities"),
    st.Page("pages/injuries.py", title="Injuries"),
])
page.run()
