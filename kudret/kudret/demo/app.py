"""HavaSor's screen. Run: uv run streamlit run app.py

Two pages: the chat (chat_page.py) and the map (map_page.py).
The colours and the font are in .streamlit/config.toml. The one style rule below makes the cards white,
because the theme has no setting for that: Streamlit names a box after its key ("st-key-card...").
Streamlit runs the whole script again after every click, so the files are short and read top to bottom.
"""

import streamlit as st

st.set_page_config(page_title="HavaSor", page_icon="static/icon.svg", layout="centered")
st.logo("static/logo.svg", size="large")
st.html("""<style>
[class*="st-key-card"] {background: white}
.stChatMessage {background: transparent}
</style>""")

page = st.navigation([
    st.Page("chat_page.py", title="Sohbet", icon=":material/chat_bubble:", default=True),
    st.Page("map_page.py", title="Harita", icon=":material/map:"),
], position="top")
page.run()
