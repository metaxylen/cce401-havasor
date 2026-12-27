# My plan: Streamlit in HavaSor

Everything here is a proposal, and the team decides. The reasons are in [research/streamlit-fit.md](research/streamlit-fit.md).

## Direction
I build HavaSor's real screen in plain Streamlit, starting fresh and not from Alparslan's demo screen. It has two pages: a chat with charts, and a map of the 81 provinces. The screen only shows results. Calculating, choosing data and calling the model stay behind FastAPI.

```
question -> Streamlit screen -> POST /ask (FastAPI) -> assistant -> answer, rows, sources -> text and chart
```

The first version is in [demo/](demo/README.md). It already draws the charts and the map, but the chat answers only five example questions until the backend is ready.

## Tasks
Status on 27 December 2026.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Fit file and this plan | 27 Dec | `done`: [fit file](research/streamlit-fit.md) | none |
| 2 | Agree with Tuğba on the fields of `/ask` (the table below) | 27 Dec | `todo` | FastAPI |
| 3 | Explain Streamlit to the team in 5–7 minutes | 27 Dec | `todo` | none |
| 4 | Chat page with charts, working on example answers | 28 Dec | `done`: [demo/](demo/README.md), with [tests](demo/test_app.py) | none |
| 5 | Map page: 81 provinces, by month and pollutant | 28 Dec | `done`: [map_page.py](demo/map_page.py), from a stored file | none |
| 6 | Run the demo myself and be able to explain every file | 28 Dec | `todo` | none |
| 7 | Connect the chat to Tuğba's `/ask` with its fixed example | 30 Dec | `todo`: written, tested only with a stand-in server | FastAPI task 4 |
| 8 | Try it with the real assistant | 2 Jan | `todo` | FastAPI task 5, LangGraph, Gemini |
| 9 | Check about 10 example questions by hand on the screen | 2 Jan | `todo` | task 8 |
| 10 | Move my packages into the shared project | 2 Jan | `todo` | uv |
| 11 | Notes and screenshots of the screen for the technical documentation | 2 Jan | `todo` | task 8 |

If the assistant is not ready by 3 January, the screen can still be shown with the example answers, marked as examples.

## What I need and what I give
Tuğba and Alparslan have plans; the lines about the others are my assumptions. City names, dates (`YYYY-MM-DD`, both ends included) and the time zone follow [Alparslan's plan](../alparslan/plan.md).

| Teammate | I need | I give |
|---|---|---|
| FastAPI (Tuğba) | `POST /ask` with the fields below | the list of fields, and a screen that shows her answers |
| LangGraph (Azra) and Gemini (Zehra) | through FastAPI: a short Turkish answer and the rows behind it | questions of at most 300 letters |
| MCP (Alparslan) | nothing directly; my numbers were checked against his tools | nothing to change in his tools |
| ChromaDB (Vural) | through FastAPI: title and link of each document used | the source shown under the answer |
| DuckDB (İbrahim) and Node-RED (Abdurrahim) | nothing directly | nothing |
| uv (Abdullah) | one shared project | `streamlit==1.69.0`, `requests` |

### Fields of one answer
`answer`, `data` and `sources` are already in [Tuğba's plan](../tugba/plan.md). The rest is what the screen needs on top. Not agreed yet.

| Field | Example | Why the screen needs it |
|---|---|---|
| `answer` | `"İstanbul daha kirli. ..."` | the text |
| `data` | `[{"label": "2025-12", "series": "İstanbul", "value": 42.7}]` | one row per point; `label` is a month, a day or a place |
| `chart` | `"line"`, `"bar"` or `"none"` | which chart to draw |
| `unit` | `"µg/m³"` | the axis |
| `kind` | `"model estimate"` | so nobody reads an estimate as a measurement |
| `start`, `end` | `"2025-12-01"`, `"2026-11-30"` | the period under the answer |
| `sources` | `[{"title": "...", "url": "..."}]` | links under the answer |
| `status` | `"ok"` or `"refused"` | a refused question is a normal answer, not an error |
| `example` | `true` or `false` | a fixed example must be marked on the screen |

Only `answer` is required. [examples.json](demo/data/examples.json) has five complete answers in this form.

Later, the map should also read from the backend: PM2.5 and PM10 of all 81 provinces by month. Alparslan's `air_map` tool gives something close (PM2.5 by month, PM10 only for the whole period). No endpoint for it is planned, so the first version uses a stored file.

## Open questions for the team
- How many cities? The README says 3 to 5, Alparslan's data and my map have all 81 province centres.
- On which computer do we show the prototype on 3 January?

## Changes
- 2026-12-27: New look for both pages: a light sky, white cards, and a strip that shows the air of the twelve months before the first question. One short style rule was needed, because the theme cannot colour the cards.
- 2026-12-27: Added a map page of our own. The first idea was to leave the map out of the first version.
- 2026-12-27: First version.
