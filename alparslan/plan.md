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

## What I could build (Idea)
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

| Teammate | I need | I give |
|---|---|---|
| Node-RED | new data sent to FastAPI, not written to the file directly | the fields I expect |
| DuckDB | one table: city, time, PM2.5, PM10, temperature, rain, wind | the queries the tools run |
| ChromaDB | a search function that returns text and source | it wrapped as a tool |
| FastAPI | one app that holds the database connection | the MCP mount code |
| LangGraph and Gemini | which questions must work | tool names and input schemas |
| Streamlit | what a chart needs | rows as structured data |
| uv | one pinned project | my package versions |
| ARTEX / security | try to break the tools | the list in [risks.md](research/risks.md) |

## Small first version, for 3 January (Idea)
3 cities, one year, two tools (`air_summary`, `compare_cities`), tested without a model first.

1. 28 to 29 December: the table is filled, both tools work from a test script.
2. 30 to 31 December: mounted in FastAPI, LangGraph calls them.
3. 1 to 2 January: check 10 example answers by hand.

## Open questions for the team
- Which cities, and which date range?
- Do we accept model estimates, or do we also need station data?
- Do we need MCP to be used from another app (Claude, an editor) in the demo? That is its main benefit.
- Who turns "İstanbul", "istanbul" and "Istanbul" into one city? I would do it in the tool.
