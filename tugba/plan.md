# My plan: FastAPI in HavaSor

Everything here is a proposal, and the team decides. The reasons are in [research/fastapi-fit.md](research/fastapi-fit.md).

## Direction
I plan the first version with FastAPI between the screen and the assistant. If a teammate sees a problem with this, we change it. It is a small backend on localhost. The Streamlit screen talks only to it. It checks the request, asks the assistant or the data, and returns one fixed format.

| Endpoint | Input | Output |
|---|---|---|
| `GET /health` | none | `{"status": "ok"}` |
| `GET /air/summary` | `city`, `start`, `end` | PM2.5 and PM10 means, hours used, unit, source |
| `POST /ask` | `{"question": "..."}`, at most 300 characters | `answer` (Turkish text), `data` (rows for a chart), `sources` |

## Tasks
Status on 25 December 2026.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Fit file and this plan | 25 Dec | `done`: [fit file](research/fastapi-fit.md) | none |
| 2 | Agree on the answer format of `/ask` with the team | 27 Dec | `todo` | Streamlit, LangGraph |
| 3 | `GET /health` and `GET /air/summary` from the stored data | 29 Dec | `todo` | none |
| 4 | `POST /ask` with a fixed example, so the screen can be built | 29 Dec | `todo` | task 2 |
| 5 | Connect `/ask` to the assistant | 1 Jan | `todo` | LangGraph and Gemini |
| 6 | Read the team's DuckDB file instead of the stored demo data | 2 Jan | `todo` | DuckDB |
| 7 | Tests for good and bad requests; packages in the shared project | 2 Jan | `todo` | uv |

## What I need and what I give
No other teammate except Alparslan has a plan in the repo yet, so these are assumptions. City names, dates (`YYYY-MM-DD`, both ends included) and the time zone follow [his plan](../alparslan/plan.md).

| Teammate | I need | I give |
|---|---|---|
| Streamlit (Kudret) | which fields the screen shows | the three endpoints above |
| LangGraph (Azra) and Gemini (Zehra) | one function: question in, answer, data and sources out | a checked question |
| DuckDB (İbrahim) | one file with the table `air`: `city`, `time`, `pm2_5`, `pm10` | nothing is written to it |
| MCP (Alparslan) | agreement that both of us open the DuckDB file read-only | nothing to change in his tools |
| uv (Abdullah) | one shared project | `fastapi` and its version |

## Open questions for the team
- Does Node-RED prepare the data file before the demo, or send data while the app runs?

## Changes
- 2026-12-25: First version.
