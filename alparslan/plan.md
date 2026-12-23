# My plan: MCP in HavaSor

Everything here is a proposal. The first project draft is only a draft, and the team decides.

The findings and reasons behind this plan, including where MCP is not needed, are in [research/mcp-fit.md](research/mcp-fit.md).

## How MCP connects to HavaSor
MCP (Model Context Protocol) is a common way for an AI assistant to use tools: a tool is a function we write once, and any app that speaks MCP can find it and call it.

The user asks a question in Turkish. The assistant should not invent numbers, so it calls a tool that reads them from our database. I would build those tools as one MCP server, mounted inside our FastAPI app:

```
Streamlit -> LangGraph + Gemini -> MCP tools (inside FastAPI) -> DuckDB / ChromaDB
                                   Node-RED -> FastAPI -> DuckDB
```

## Tasks
Status on 23 December 2026. There is no HavaSor code yet. The server in task 3 was a throwaway test and is not in this repo.

The first version for 3 January is small: 3 cities, one year, two tools (`air_summary`, `compare_cities`), tested without a model first. Dates and tasks that are not done are my proposal (Idea).

| # | Task and result | By | Status | Waits on |
|---|---|---|---|---|
| 1 | Check what Open-Meteo gives for three cities | 23 Dec | `done`: [data.md](research/data.md) | none |
| 2 | Work out where MCP fits and what tools and transport to suggest | 23 Dec | `done`: [mcp-fit.md](research/mcp-fit.md) | none |
| 3 | Test a throwaway MCP server inside FastAPI, and the risk of free SQL | 23 Dec | `done`: [tests.md](research/tests.md) | none |
| 4 | List what can go wrong and how to protect against it | 23 Dec | `done`: [risks.md](research/risks.md) | none |
| 5 | Write the MCP part of the team report | 27 Dec | `todo` | none |
| 6 | Agree with the team on cities, dates and the example questions | 27 Dec | `todo` | the team, mainly LangGraph and Gemini |
| 7 | Agree on the table columns and the one database connection | 28 Dec | `todo` | DuckDB, FastAPI |
| 8 | Add my pinned packages to the shared project | 28 Dec | `todo` | uv |
| 9 | `air_summary` answers from a test script, with unit, source and hour count | 29 Dec | `todo` | DuckDB and Node-RED (filled table), tasks 6 to 8 |
| 10 | `compare_cities` answers from the same test script | 29 Dec | `todo` | DuckDB and Node-RED (filled table), task 9 |
| 11 | Both tools are mounted at `/mcp` and a test client can call them | 30 Dec | `todo` | FastAPI |
| 12 | The assistant calls both tools from a Turkish question | 31 Dec | `todo` | LangGraph and Gemini |
| 13 | Check 10 example answers by hand and write down the results | 2 Jan | `todo` | LangGraph and Gemini |

## Tools I could build (Idea)
A few fixed, read-only tools. The model picks a tool and fills in the city and dates. It does not write SQL.

| Tool | Answers |
|---|---|
| `list_coverage()` | which cities and dates we have |
| `air_summary(city, start, end, group_by)` | "In which month was Ankara most polluted?" |
| `compare_cities(cities, start, end)` | "İstanbul or İzmir?" |
| `air_vs_wind(city, start, end)` | "Is the air cleaner on windy days?" |
| `search_guides(question)` | "What is PM2.5?" (with the ChromaDB owner) |

Every answer carries the unit, the source, the number of hours used and the words "model estimate".

## What I need and what I give
On 23 December nobody else has a plan in the repo, so all of this is my assumption (Idea). If your plan says something different, leave me a suggestion.

Shared names I assume:
- Cities: `Ankara`, `Istanbul`, `Izmir`, stored without Turkish characters.
- Dates: 2025-12-01 to 2026-11-30, hourly, `Europe/Istanbul` time.
- One DuckDB table `air`: `city`, `time`, `pm2_5` and `pm10` (µg/m³), `temperature_2m` (°C), `precipitation` (mm), `wind_speed_10m` (km/h). The value names are Open-Meteo's.

| Teammate | I need | I give | By |
|---|---|---|---|
| Node-RED | hourly rows with the names above, sent to a FastAPI endpoint (name to be agreed), not written to the database file directly | the field list above | 28 Dec |
| DuckDB | the `air` table, filled for the three cities | the queries the tools run | 28 Dec |
| FastAPI | one app that holds the only database connection and lets me mount at `/mcp` | the MCP mount code (Streamable HTTP) | 28 to 30 Dec |
| uv | one project on Python 3.12 | my packages: `mcp==2.4.1`, `langchain[mcp]` (beta); tested with DuckDB 2.0.1 and FastAPI 0.168.4 | 28 Dec |
| LangGraph and Gemini | the example questions that must work; they call my tools through `langchain[mcp]` | `air_summary(city, start, end, group_by)` and `compare_cities(cities, start, end)`; dates as `YYYY-MM-DD`, both included; `group_by` is `day` or `month` | questions 27 Dec, calls 31 Dec |
| Streamlit | which fields a chart needs | rows as structured data: `period` or `city`, `pm2_5_mean`, `pm10_mean`, `hours`, plus unit, source and "model estimate" | 31 Dec |
| ChromaDB | a `search(question)` function that returns text and source | it wrapped as the tool `search_guides` | after the first version |
| ARTEX / security | try to break the tools | the list in [risks.md](research/risks.md) | 2 Jan |

## Open questions for the team
- Which cities, and which date range?
- Do we accept model estimates, or do we also need station data?
- Do we need MCP to be used from another app (Claude, an editor) in the demo? That is its main benefit.
- Who turns "İstanbul", "istanbul" and "Istanbul" into one city? I would do it in the tool.

## Changes
No change of direction yet.
