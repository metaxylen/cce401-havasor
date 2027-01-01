"""The chat page: a question goes to backend.ask(), the answer comes back with its chart and sources."""

import streamlit as st

import backend
import charts

AVATARS = {"user": ":material/person:", "assistant": ":material/air:"}
KINDS = {"model estimate": "Model tahmini, istasyon ölçümü değil"}


def show(reply):
    """Draw one answer."""
    if reply.get("example"):
        st.badge("Örnek cevap: asistan henüz bağlı değil", color="yellow")
    if reply["status"] == "error":
        st.error(reply["answer"])
        return
    st.markdown(reply["answer"])

    if reply["chart"] != "none":
        draw = charts.line_chart if reply["chart"] == "line" else charts.bar_chart
        st.altair_chart(draw(reply["data"], reply["unit"]), alt=reply["answer"])
        with st.expander("Sayıları tablo olarak göster"):
            table = charts.table(reply["data"])[["label", "series", "text"]]
            table.columns = ["Dönem veya yer", "Seri", reply["unit"] or "Değer"]
            st.dataframe(table, hide_index=True)

    notes = [KINDS.get(reply.get("kind"), reply.get("kind"))]
    if reply.get("start") and reply.get("end"):
        notes.append(f"{charts.day(reply['start'])} – {charts.day(reply['end'])}")
    notes += [f"Kaynak: [{source['title']}]({source['url']})" for source in reply["sources"]]
    st.caption(" · ".join(note for note in notes if note))


def draw_message(number, role, content):
    with st.chat_message(role, avatar=AVATARS[role]):
        if role == "user":
            st.text(content)
        else:
            with st.container(border=True, key=f"card-{number}"):
                show(content)


@st.cache_data  # calculated once, not after every click
def country_by_month():
    """The mean PM2.5 of the 81 province centres for each month."""
    values = {}
    for row in backend.monthly_means():
        if row["month"] != "year":
            values.setdefault(row["month"], []).append(row["pm2_5"])
    return [{"label": month, "series": "Türkiye", "value": round(sum(v) / len(v), 1)}
            for month, v in sorted(values.items())]


# A normal variable would be empty after every click. Session State keeps the conversation.
if "messages" not in st.session_state:
    st.session_state.messages = []

# The conversation is drawn above the example buttons, so a new answer appears next to where the user clicked.
conversation = st.container()
question = None
with st.container(horizontal=True, gap="small"):
    for example in backend.EXAMPLES:
        if st.button(example):
            question = example
question = st.chat_input("Örneğin: İstanbul mu daha kirli, İzmir mi?", max_chars=backend.LONGEST) or question

with conversation:
    if not st.session_state.messages and not question:  # the opening view
        st.title("Hangi ilin havasını merak ediyorsun?")
        st.write("Sorunu yaz; cevabı sayısı, grafiği ve kaynağıyla gelsin.")
        strip = country_by_month()
        with st.container(border=True, key="card-year"):
            st.subheader("Türkiye'nin on iki ayı")
            st.altair_chart(charts.year_strip(strip, "µg/m³"), alt="Türkiye'nin aylara göre PM2.5 ortalaması")
            st.caption("81 il merkezinin PM2.5 ortalaması (µg/m³), Aralık 2025 – Kasım 2026. Koyu renk daha kirli. "
                       "Model tahmini. Kaynak: [Open-Meteo, CAMS](https://open-meteo.com/en/docs/air-quality-api)")

    for number, message in enumerate(st.session_state.messages):
        draw_message(number, message["role"], message["content"])
    if question:
        number = len(st.session_state.messages)
        draw_message(number, "user", question)
        with st.spinner("Cevap hazırlanıyor…"):
            reply = backend.ask(question)
        draw_message(number + 1, "assistant", reply)
        st.session_state.messages += [{"role": "user", "content": question},
                                      {"role": "assistant", "content": reply}]
