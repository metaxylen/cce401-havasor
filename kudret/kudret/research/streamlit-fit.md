# Does Streamlit fit HavaSor?

Labels: **Tested** (run on my computer on 27 December 2026 with my AI assistant), **Read** (from a linked page), **Idea** (my proposal).

## What it is
Streamlit is a Python library that turns a script into a web page. Text boxes, chat messages and charts are Python commands, so no HTML or JavaScript is needed.

## Its job in HavaSor (Idea)
It is the part people see. It takes a question in Turkish and shows the answer, a chart, the unit, the period and the source. A second page shows a map.

```
person -> Streamlit -> FastAPI -> assistant and data
```

## What would be harder without it
- Without a screen, HavaSor would answer with raw data on FastAPI's test page. The project exists for people who cannot work with that.
- With a hand-written web page we would need HTML, CSS and JavaScript. [Alparslan's demo screen](../../alparslan/demo/README.md) shows the difference: it uses Streamlit too, but its look comes from its own HTML, CSS and JavaScript. It looks more special, and it is harder for me to explain and change.

## Where it is not needed
- Collecting data, calculating means and calling Gemini. These belong behind FastAPI.
- FastAPI is not strictly needed for Streamlit: both are Python, so the screen could call the assistant directly. Tuğba [says the same](../../tugba/research/fastapi-fit.md). I follow her plan because it keeps the Gemini key away from the screen.
- Streamlit's Agent API, which lets AI programs use an app through MCP. Alparslan's part already covers MCP.
- File upload and login. Our questions need neither while it runs on one computer.

HavaSor could also use Gradio or Dash. For a chat page and a map page in one week, I see no reason to change.

## Choices to make

| Choice | Suggestion (Idea) | Why |
|---|---|---|
| Alparslan's screen or a new one | a new one in plain Streamlit | short enough to explain line by line |
| Version | `streamlit==1.69.0`, installed with uv | released 21 December 2026 ([release notes](https://docs.streamlit.io/develop/quick-reference/release-notes/2026), Read), and the version Alparslan uses |
| Keeping the conversation | Session State | the script reruns from top to bottom at every interaction ([docs](https://docs.streamlit.io/develop/concepts/architecture/session-state), Read), so a normal variable is lost |
| The look | Streamlit's theme file, plus one short style rule for white cards | colours and font are settings, so there is little to maintain. The theme has no setting for the background of a card (Tested) |
| Drawing the map | province outlines in a file, drawn with Altair | `st.map` gets its background map from an outside service, Carto ([docs](https://docs.streamlit.io/develop/api-reference/charts/st.map), Read). Ours made no request outside the computer (Tested) |
| Usage statistics | off | they are on by default ([docs](https://docs.streamlit.io/develop/api-reference/configuration/config.toml), Read) |
| Who can open it | this computer only | a course demo without login |

## What was tested
- The chat and the map work in a browser, and the seven checks in [test_app.py](../demo/test_app.py) pass: example answers, conversation history, an unknown question, the map, a backend that sends wrong data, one that is off, and one that is too slow.
- Our 2,106 monthly and yearly means match what Alparslan's `air_summary` tool returns. Both start from the same stored file, so this checks our calculation, not the data itself.
- **Not tested:** the real FastAPI backend and the real assistant, because they do not exist yet.

## What it needs and gives
- **Needs:** one answer format from FastAPI. The fields are in [plan.md](../plan.md#fields-of-one-answer). Tuğba's plan has `answer`, `data` and `sources`, but does not say yet what a row in `data` looks like.
- **Gives:** the screen for the final presentation, and five example answers that show the format.

## Smallest version for 3 January 2027
The chat page connected to `/ask`, with a line or bar chart, the source and the "model estimate" note. The map reads a stored file. If the backend is late, the example answers still work and are marked as examples.

## Risks

| Risk | What the screen does |
|---|---|
| An estimate is read as a measurement | "Model tahmini, istasyon ölçümü değil" stands under every chart |
| A wrong AI answer looks trustworthy | the numbers and the source are shown next to the text. This helps people check, it does not prevent the mistake |
| The backend is slow or off | it waits at most 30 seconds, then shows a short Turkish message |
| The backend changes a field | the answer is checked in one place, `backend.py`, and a wrong one gives a message instead of a broken page |
| Every click reruns the script | an answer is asked for once and kept; the map files are read once |
| Example answers are taken for real AI | each one carries a visible label |

## Still open
- Tuğba's answer about the fields.
- 3 to 5 cities or all 81.
- The map's data from the backend instead of a file.

## Sources
- [Streamlit: 2026 release notes](https://docs.streamlit.io/develop/quick-reference/release-notes/2026)
- [Streamlit: Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state)
- [Streamlit: caching](https://docs.streamlit.io/develop/concepts/architecture/caching)
- [Streamlit: a basic chat app](https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps)
- [Streamlit: st.map](https://docs.streamlit.io/develop/api-reference/charts/st.map)
- [Streamlit: configuration](https://docs.streamlit.io/develop/api-reference/configuration/config.toml)
- [Streamlit: app testing](https://docs.streamlit.io/develop/concepts/app-testing)
- [Natural Earth: terms of use](https://www.naturalearthdata.com/about/terms-of-use/)
- [WHO: air quality guidelines, questions and answers](https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines)
