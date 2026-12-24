# What I ran (23 December 2026)

Throwaway server with one tool, `monthly_pm25(city)`, reading the Open-Meteo data for three cities from DuckDB. Python 3.12, `mcp` 2.4.1, DuckDB 2.0.1, FastAPI 0.168.4. No language model was involved.

## Server
- Over stdio and over HTTP inside FastAPI, client and server agreed on protocol `2026-07-28`. My Phase 2 test reported that SDK 2.3.0 refused that format. That was wrong: the test sent `server/discover` without the `_meta` envelope first, which fixed the connection to the old protocol. Tested on 25 December 2026: a 2.3.0 server answers in `2026-07-28` when the first request carries the envelope.
- The Ankara answer (12 months) was 627 characters. The raw hourly rows of one city as JSON were about 320,000. Tools must return summaries.
- `İstanbul` was rejected because the table says `Istanbul`.
- `raise ValueError("Unknown city ... Use one of ...")` reached the client as only `Error executing tool monthly_pm25`. With `ToolError` from `mcp.server.mcpserver.exceptions` the explanation arrived, so the model could correct itself.
- A request with a foreign `Host` header got HTTP 421.

Mounting needs the session manager in FastAPI's lifespan:

```python
@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

app = FastAPI(lifespan=lifespan)
app.mount("/", mcp.streamable_http_app())  # endpoint: /mcp, mount it last
```

## "Read-only" is not enough for free SQL

| SQL | `read_only=True` | plus `enable_external_access=False` and `lock_configuration=True` |
|---|---|---|
| `delete from air` | blocked | blocked |
| read a local text file with `read_text(...)` | **worked** | blocked |
| `copy (...) to 'file.csv'` | **wrote the file** | blocked |

See [DuckDB: securing](https://duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview.html).

## DuckDB and one process
- While a normal connection was open, a second one with `read_only=True` in the same process failed (different configuration).
- Another process could not open the file, even read-only.

So (Idea) FastAPI holds one connection, and the tools use it.
