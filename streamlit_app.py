import streamlit as st

st.set_page_config(page_title="Misi Siber Bandara", page_icon=":material/flight:", layout="wide")

pages = [
    st.Page("app_pages/game.py", title="Main kuis", icon=":material/sports_esports:", default=True),
    st.Page("app_pages/monitor.py", title="Monitor instruktur", icon=":material/monitoring:", url_path="monitor"),
]
st.navigation(pages, position="hidden").run()
