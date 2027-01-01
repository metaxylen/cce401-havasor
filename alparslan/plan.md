# My plan: MCP in HavaSor

Everything here is a proposal, and the team decides. The reasons behind it, including where MCP is not needed, are in [research/mcp-fit.md](research/mcp-fit.md).

## Direction
MCP stays basic: a few read-only tools that really answer, and a demo screen that shows it. The screen is my demo of MCP. The project's real screen belongs to the Streamlit teammate, who may build on this one or start fresh.

![HavaSor demo screen](demo/screenshot.png)

```
question -> matching (Gemini later) -> MCP client -> MCP server -> data file or DuckDB
```

I built a first version in [demo/](demo/README.md): a map of the 81 province centres, a question box, and a strip showing which MCP tool was called and what came back. It matches questions by keywords, not with AI, and refuses what it does not understand.

## Tasks
Status on 1 January 2027.

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1-4 | Research: what Open-Meteo gives, where MCP fits, a throwaway server test, risks | 23 Dec | `done`: [research/](research/mcp-fit.md) | none |
| 9-10 | `air_summary` and `compare_cities` answer from real data, plus `air_map` for the map | 29 Dec | `done`: [server.py](demo/server.py), from a stored file, not the team table yet | none |
| 14 | My MCP demo screen in Streamlit | 3 Jan | `done`: [demo/](demo/README.md), improved after a review | none |
| 6 | Show the screen and agree on cities, dates and example questions | 27 Dec | `todo` | the team |
| 15 | Write down how the parts pass data to each other, for the team to agree on | 28 Dec | `done` as a proposal: [data-contract.md](data-contract.md) | the team, to agree |
| 12 | Gemini picks the tool from a Turkish question, instead of my keyword matching | 31 Dec | `in progress`: [adapter.py](demo/adapter.py) turns the notebook's three fields into a tool call, and [assistant.py](demo/assistant.py) makes one function of the whole path: question in, the `/ask` fields of [Tuğba's plan](../tugba/plan.md) out. [Tested](demo/test_assistant.py) with a stand-in for Gemini; [gemini.py](demo/gemini.py) has not been run with a real key | a Gemini key; LangGraph, to use or replace it |
| 7 | Read the team's DuckDB table behind the same three tools | 2 Jan | `in progress`: [source.py](demo/source.py) reads an assumed `air` table, [tested](demo/test_duckdb.py); the team's table does not exist yet | DuckDB, Node-RED |
| 8 | Move my packages into the shared project | 2 Jan | `in progress`: [Abdullah's setup](../abdullah/setup/pyproject.toml) has the same versions. My code no longer needs `duckdb` to start, because it is a separate group there. Not run from his setup yet | none |
| 13 | Check 10 example answers by hand | 2 Jan | `in progress`: [all ten agree](research/example-answers.md) with the stored data worked out a second time; the comparison with a new download is left | none |
| 11 | Mount the tools inside FastAPI at `/mcp` | | `dropped` for the first version: starting the server over stdio is enough. It comes back if another program needs the tools | |

## What I need and what I give
The details are in [data-contract.md](data-contract.md). They are my assumptions until the team agrees.

Names: cities as written in Turkish (`Ankara`, `İstanbul`, `İzmir`; my tools also accept `Istanbul` or `izmir` and answer with the Turkish name), dates `YYYY-MM-DD` with both ends included (other forms are refused), `Europe/Istanbul` time. The stored file covers 1 December 2025 to 30 November 2026.

| Teammate | I need | I give |
|---|---|---|
| LangGraph and Gemini | `city` (one name or a list), `time`, `intent`, and the question itself | the adapter, and `air_summary`, `compare_cities`, `air_map` |
| DuckDB and Node-RED | an hourly table `air`: `city`, `time`, `pm2_5`, `pm10`, one row per city per hour | read-only queries on it |
| FastAPI | to agree that we both open the database read-only | `ask(question)` in [assistant.py](demo/assistant.py) with the fields of `/ask`, except `example` |
| Streamlit | the project's real screen is their part | my demo, to build on or ignore |
| uv | one shared project | `mcp==2.4.1`, `streamlit==1.69.0`, `duckdb==2.0.1` |

## Open questions for the team
- Do we accept model estimates, or do we also need station data?
- The five decisions at the end of [data-contract.md](data-contract.md#8-the-team-decides).
- Do we need the tools from another app (Claude, an editor) in the demo? That is where MCP helps most.

## Changes
- 2027-01-01: Phase 4 asks for a design, not a working application. The [team design](../design/design.md) uses this code as evidence and adds two form fields, `question` and `pollutant`, which are not built.
- 2027-01-01: One function for the backend, [assistant.py](demo/assistant.py). It also answers "which province is the most polluted?", which the adapter refused before. Gemini only reads the question; numbers come from the tools and sentences from fixed patterns. Without a key, or if Gemini fails, the fixed words answer.
- 2027-01-01: Means are returned with five digits. With three, a screen that rounds again showed seven monthly values 0.1 too low or too high.
- 2026-12-27: Added the data contract (task 15), an adapter from the Gemini notebook's output to my tools, and reading from a DuckDB file. Tool results now say `hours_expected`, and a period without any data is an error instead of an empty result.
- 2026-12-25: Provinces written as two words (`Kahraman Maraş`) work too. The question matcher no longer takes everyday words such as “burada” for a province, and refuses questions over 300 letters.
- 2026-12-25: The tools accept a province in any spelling, refuse dates not written `YYYY-MM-DD` (some were accepted and gave a wrong mean), and return the time zone. A typo is still refused, not guessed.
- 2026-12-24: Removed task 5, an MCP part of the team report: the course does not allow individual content in the Team Report.
- 2026-12-24: The screen in `demo/` is my demo of MCP. The project's real screen belongs to the Streamlit teammate, who may build on this one or start fresh.
- 2026-12-23: The screen comes first and MCP stays basic, because the running screen is what shows the work. Fewer tasks, all 81 province centres instead of three, a third tool `air_map`, city names with Turkish characters, a data file instead of DuckDB for now, and stdio instead of FastAPI mounting.
