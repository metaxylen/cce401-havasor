"""HavaSor main screen. Run: uv run streamlit run app.py"""

import json
from pathlib import Path

import streamlit as st

from ask import EXAMPLES, NotUnderstood, answer, run_tools, understand

HERE = Path(__file__).parent
GEO = json.loads((HERE / "data/turkey.json").read_text(encoding="utf-8"))
TEMPLATE = (HERE / "screen.html").read_text(encoding="utf-8")

st.set_page_config(page_title="HavaSor", page_icon="🌫️", layout="wide")
st.html("""<style>
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"] {display:none}
.block-container {max-width:1280px; padding:18px 24px 24px}
[data-testid="stVerticalBlock"] {gap:.6rem}
.brand {font-family:"Avenir Next",system-ui,sans-serif; color:#14222e; display:flex; align-items:baseline;
        gap:14px; flex-wrap:wrap}
.brand b {font-size:30px; font-weight:800; letter-spacing:-.02em}
.brand span {font-size:15px; color:#4d6272}
[data-testid="stTextInput"] input {font-size:18px; padding:13px 16px}
[data-testid="stTextInput"] div[data-baseweb="input"] {border:2px solid #14324a; border-radius:12px; background:#fff}
@media (max-width:640px) {.block-container {padding:12px 14px} [data-testid="stTextInput"] input {font-size:16px}}
</style>""")
st.html('<div class="brand"><b>HavaSor</b><span>Türkiye’nin havasını Türkçe sorun, cevap gerçek veriden gelsin.</span></div>')


def use_example():
    if st.session_state.example:
        st.session_state.text = st.session_state.example
        st.session_state.example = None


text = st.text_input("Sorunuz", key="text", label_visibility="collapsed",
                     placeholder="Örnek: İstanbul mu daha kirli İzmir mi?  (yazıp Enter’a basın)")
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

if question:
    reply = answer(question, result)
    reply["notes"] = question.notes
elif problem:
    reply = {"headline": "Bu soruyu cevaplayamıyorum.", "value": None,
             "detail": f"{problem} Yukarıdaki örneklerden birini deneyebilirsiniz.", "notes": []}
else:
    ranked = result["calls"][-1]["result"]["rows"]
    reply = {"headline": f"Bir yılda en kirli hava {ranked[0]['city']}, en temiz hava {ranked[-1]['city']}.",
             "detail": "Harita 81 il merkezinin PM2.5 ortalamasını gösteriyor. Bir soru sorun ya da bir örnek seçin.",
             "value": ranked[0]["pm2_5_mean"], "notes": []}

payload = {
    "geo": GEO, "reply": reply, "asked": text.strip(),
    "intent": question.intent if question else None,
    "cities": (question.cities or ([reply["focus"]] if "focus" in reply else [])) if question else [],
    "period": question.period if question else "1 Aralık 2025 – 30 Kasım 2026",
    "mcp": result,
}
# "<" is escaped so that nothing typed in the question box can close the script tag.
st.iframe(TEMPLATE.replace("__DATA__", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")),
          height="content")
