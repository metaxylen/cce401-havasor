"""HavaSor main screen. Run: uv run streamlit run app.py"""

import base64
import json
from pathlib import Path

import streamlit as st

from ask import CAN_ASK, EXAMPLES, YEAR, NotUnderstood, answer, run_tools, understand

HERE = Path(__file__).parent
GEO = json.loads((HERE / "data/turkey.json").read_text(encoding="utf-8"))
FONT = base64.b64encode((HERE / "fonts/figtree.woff2").read_bytes()).decode()
# A persistent component: the map stays on the page and only its colours change between questions.
screen = st.components.v2.component("havasor_screen", html=(HERE / "screen.html").read_text(encoding="utf-8"),
                                    css=(HERE / "screen.css").read_text(encoding="utf-8"),
                                    js=(HERE / "screen.js").read_text(encoding="utf-8"))

st.set_page_config(page_title="HavaSor", page_icon="🌫️", layout="wide")
st.html("""<style>
@font-face {font-family:Figtree; src:url(data:font/woff2;base64,__FONT__) format("woff2"); font-weight:300 900}
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {display:none}
.block-container {max-width:1440px; padding:10px 24px 20px}
[data-testid="stVerticalBlock"] {gap:.45rem}
[data-stale="true"] {opacity:1 !important}
html, body, button, input, p {font-family:Figtree, system-ui, sans-serif !important}
.brand {color:#14222e; font-size:30px; font-weight:800; letter-spacing:-.02em; line-height:1.1}
.brand small {display:block; font-size:12.5px; font-weight:500; letter-spacing:0; color:#4d6272}
[data-testid="stTextInput"] input {font-size:18px; padding:11px 16px}
[data-testid="stTextInput"] div[data-baseweb="input"] {border:2px solid #14324a; border-radius:12px; background:#fff}
@media (max-width:640px) {
  .block-container {padding:10px 14px}
  [data-testid="stTextInput"] input {font-size:16px}
  [data-testid="stElementContainer"]:has([data-testid="stButtonGroup"]) {width:100% !important}
  [data-testid="stButtonGroup"] [role="radiogroup"] {flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none}
  [data-testid="stButtonGroup"] button {flex:0 0 auto}
}
</style>""".replace("__FONT__", FONT))


def use_example():
    if st.session_state.example:
        st.session_state.text = st.session_state.example
        st.session_state.example = None


def use_pick():
    st.session_state.text = st.session_state.screen.pick


brand, box = st.columns([1, 5], vertical_alignment="center")
brand.html('<div class="brand">HavaSor<small>Türkiye’nin havasını sorun</small></div>')
text = box.text_input("Sorunuz", key="text", label_visibility="collapsed", placeholder="Bir soru yazın…")
st.pills("Örnek sorular", EXAMPLES, key="example", on_change=use_example, label_visibility="collapsed")

question, problem = None, ""
if text.strip():
    try:
        question = understand(text)
    except NotUnderstood as error:
        problem = str(error)

try:
    result = run_tools(question)
except Exception as error:  # show the failure on screen instead of a traceback
    st.error(f"MCP aracı çalışmadı: {error}")
    st.stop()

if problem:
    reply = {"headline": "Bunu cevaplayamıyorum", "value": None, "big": None, "label": "", "pollutant": "PM2.5",
             "detail": f"{problem} {CAN_ASK}", "notes": []}
else:
    reply = answer(question, result)

screen(key="screen", on_pick_change=use_pick, data={
    "geo": GEO, "reply": reply, "asked": text.strip(), "refused": bool(problem), "examples": EXAMPLES,
    "intent": question.intent if question else None,
    "cities": (question.cities or ([reply["focus"]] if "focus" in reply else [])) if question else [],
    "period": question.period if question else YEAR, "year": YEAR,
    "mcp": result,
})
