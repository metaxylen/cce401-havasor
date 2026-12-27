# My plan: FastAPI in HavaSor

Everything here is a proposal, and the team decides. The reasons are in [research/fastapi-fit.md](research/fastapi-fit.md).

## Direction
I plan the first version with FastAPI between the screen and the assistant. If a teammate sees a problem with this, we change it. It is a small backend on localhost. The Streamlit screen talks only to it. It checks the request, asks the assistant or the data, and returns one fixed format.

| Endpoint | Input | Output |
|---|---|---|
| `GET /health` | none | `{"status": "ok"}` |
| `GET /air/summary` | `city`, `start`, `end` | PM2.5 and PM10 means, hours used, unit, source |
| `POST /ask` | `{"question": "..."}`, at most 300 characters | `answer`, `data`, `sources` and the fields below |

### Fields of one `/ask` answer
`answer`, `data` and `sources` were in my first version. Kudret asked for the row format and the other fields, because his screen needs them ([his plan](../kudret/plan.md)). LangGraph has not confirmed them yet.

| Field | Value | Meaning |
|---|---|---|
| `answer` | Turkish text | the only field that is always required |
| `data` | list of `{"label": "2025-12", "series": "İstanbul", "value": 42.7}` | one row per point; `label` is a month, a day or a place |
| `chart` | `"line"`, `"bar"` or `"none"` | which chart the screen draws |
| `unit` | `"µg/m³"` | unit of the values |
| `kind` | `"model estimate"` | the values are not sensor measurements |
| `start`, `end` | `YYYY-MM-DD` | the period, both ends included |
| `sources` | list of `{"title": "...", "url": "..."}` | links under the answer |
| `status` | `"ok"` or `"refused"` | a question the assistant cannot answer is a normal answer with `"refused"`, not an error |
| `example` | `true` or `false` | `true` for a fixed example |

An answer without numbers has `chart` set to `"none"` and an empty `data` list, and leaves out `unit`, `kind`, `start` and `end`. Kudret's [five example answers](../kudret/demo/data/examples.json) have this form. An empty question or one over 300 characters is a bad request and gets an error (422).

## Tasks
Status on 27 December 2026.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Fit file and this plan | 25 Dec | `done`: [fit file](research/fastapi-fit.md) | none |
| 2 | Agree on the answer format of `/ask` with the team | 27 Dec | `in progress`: Kudret's fields are in the table above, LangGraph has not confirmed yet | LangGraph |
| 3 | `GET /health` and `GET /air/summary` from the stored data | 29 Dec | `done`: [demo/](demo/README.md), with [tests](demo/test_main.py) | none |
| 4 | `POST /ask` with a fixed example in the format above, marked `example: true`, so Kudret can connect his screen | 29 Dec | `done`: [demo/](demo/README.md), tried with his chat page. The fields can still change with task 2 | none |
| 5 | Connect `/ask` to the assistant | 1 Jan | `todo` | LangGraph and Gemini |
| 6 | Read the team's DuckDB file instead of the stored demo data | 2 Jan | `todo` | DuckDB |
| 7 | Tests for good and bad requests; packages in the shared project | 2 Jan | `in progress`: the first version has [tests](demo/test_main.py), the packages are not shared yet | uv |

## What I need and what I give
The Streamlit line follows [Kudret's plan](../kudret/plan.md). The lines about LangGraph, Gemini, DuckDB and uv are my assumptions. City names, dates (`YYYY-MM-DD`, both ends included) and the time zone follow [Alparslan's plan](../alparslan/plan.md).

| Teammate | I need | I give |
|---|---|---|
| Streamlit (Kudret) | nothing more for now: his list of fields is in the table above | `POST /ask` with these fields, first with a fixed example |
| LangGraph (Azra) and Gemini (Zehra) | one function: question in, the fields above out, except `example`, which the backend sets | a checked question |
| DuckDB (İbrahim) | one file with the table `air`: `city`, `time`, `pm2_5`, `pm10` | nothing is written to it |
| MCP (Alparslan) | agreement that both of us open the DuckDB file read-only | nothing to change in his tools |
| uv (Abdullah) | one shared project | `fastapi` and its version |

## Open questions for the team
- Does Node-RED prepare the data file before the demo, or send data while the app runs?

## Changes
- 2026-12-27: The first version runs: [demo/](demo/README.md). `/ask` gives Kudret's five example answers and refuses every other question until the assistant is connected.
- 2026-12-27: `/ask` returns the fields Kudret's screen needs: rows as `label`, `series`, `value`, plus `chart`, `unit`, `kind`, `start`, `end`, `status` and `example`. The assistant has to fill more fields than in the first version.
- 2026-12-25: First version.
