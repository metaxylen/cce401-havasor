# Does FastAPI fit HavaSor?

## What it is
FastAPI is a Python framework for web APIs. An API is the door between programs: the screen sends a question, the backend checks it and returns an answer.

## Its job in HavaSor (Idea)
One backend between the Streamlit screen and everything behind it:

```
Streamlit -> FastAPI -> assistant (LangGraph + Gemini) -> MCP tools -> DuckDB
                     -> DuckDB directly, for charts and the city list
```

- It checks every request before it reaches the assistant or the data.
- It keeps the Gemini key on the backend, so the screen never needs it.
- It gives the screen one fixed answer format, even if the assistant behind it changes.

## Where it is not needed
- Streamlit is Python too, so it could call the assistant directly. Alparslan's [demo](../../alparslan/demo/README.md) already works without FastAPI.
- With one screen and one user, FastAPI adds a second program to start.

So it is worth it here for three reasons: one place for checks, a screen that can be built before the assistant is ready, and a second client later without rewriting. If the team wants the smallest possible prototype, HavaSor would also work without it, and the report should say so.

## What automatic checking does and does not do
- **Phase 2:** the text `"3"` sent to a number field was not refused; it became the number 3. A field I had not defined (`is_admin`) was dropped without a warning. Strict rules have to be written by us.
- **Checked:** with FastAPI 0.168.4 and DuckDB 2.0.1, one `GET /air/summary` endpoint over the stored demo data returned 18.7 µg/m³ for Ankara for the whole year, the same as in [Alparslan's notes](../../alparslan/research/data.md). An impossible date (month 13) and a missing date were refused with 422 without extra code. "Start after end" and an unknown city needed our own checks.

## Choices to make

| Choice | Suggestion (Idea) | Why |
|---|---|---|
| Who opens the DuckDB file | build the file once, then every program opens it read-only | DuckDB allows either one process that reads and writes, or several that only read ([docs](https://duckdb.org/docs/2.0/connect/concurrency), Read). FastAPI and the stdio MCP server are two processes |
| DuckDB inside FastAPI | one connection opened at startup, one `.cursor()` per request | threads need their own cursor ([docs](https://duckdb.org/docs/2.0/clients/python/migration), Read) |
| Opening and closing resources | FastAPI's lifespan function | the code before `yield` runs at startup, the code after it at shutdown ([docs](https://fastapi.tiangolo.com/advanced/events/), Read) |
| Asking a question | one normal request, no streaming | less code for 3 January |
| Login | none, run on localhost only | a course demo; needed before going online |

## What it needs and gives
- **Needs:** one function from the assistant that takes a question and returns the answer fields listed in [plan.md](../plan.md); the `air` table in DuckDB; packages in the shared uv project.
- **Gives:** the endpoints in the same plan, with the `/ask` fields Kudret's screen needs, and a test page at `/docs` that FastAPI makes by itself.

## Smallest version for 3 January 2027
Three endpoints on localhost: `GET /health`, `GET /air/summary` and `POST /ask`. Until the assistant is ready, `/ask` returns a fixed example marked with `example: true`, so the screen can be built.

## Risks

| Risk | What I would do (Idea) |
|---|---|
| The assistant is slow or Gemini is down | a time limit and a clear Turkish error message |
| Very long or empty questions | refuse over 300 characters, the limit Alparslan's matcher uses |
| The API key gets into the public repo | keep it in an `.env` file that git ignores |
| An estimate is read as a measurement | every answer with numbers carries `unit`, `sources` and `kind` ("model estimate") |

## Still open
- Does Node-RED only prepare the data file, or should it send data while the app runs? The second needs an extra endpoint and rules out the read-only file.

## Sources
- [FastAPI: lifespan events](https://fastapi.tiangolo.com/advanced/events/)
- [FastAPI: query parameter validation](https://fastapi.tiangolo.com/tutorial/query-params-str-validations/)
- [DuckDB: concurrency](https://duckdb.org/docs/2.0/connect/concurrency)
- [DuckDB: moving Python code to 2.0](https://duckdb.org/docs/2.0/clients/python/migration)
