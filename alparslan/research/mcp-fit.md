# Does MCP fit HavaSor?

## What it adds over a plain FastAPI endpoint
- A client can ask the server which tools exist and get their input schemas. In the Python SDK these come from the function's docstring and type hints (Tested).
- The same tools work from any MCP client: our assistant, the MCP Inspector, an AI app on a laptop.

## Where it is not needed (my view)
- Node-RED sending data: a normal FastAPI endpoint.
- Streamlit drawing a chart: a normal endpoint or a function call.
- If only our own assistant ever uses the tools, plain function calling is simpler and has less to attack. I reached the same conclusion in my Phase 2 report.

So MCP is worth it here because it is my technology to learn and because other clients can reuse the tools. HavaSor would also work without it, and I want the report to say that honestly.

## Fixed tools or model-written SQL?

| | Fixed tools | Model writes SQL |
|---|---|---|
| Questions it can answer | only the ones we designed | almost any |
| Wrong numbers | our query is tested once | a valid query can still be wrong |
| Safety | only city and dates come in | the whole query comes from the model |
| Work for us | one function per question type | less code, much more checking |

**Idea:** fixed tools. We only promise about 10 example questions, so they are enough. See [tests.md](tests.md) for why "read-only" alone is not enough with SQL.

## Transport and SDK
- The [specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports) defines stdio (local process) and Streamable HTTP (Read).
- **Idea:** Streamable HTTP, mounted in FastAPI at `/mcp`, as in the [SDK ASGI guide](https://py.sdk.modelcontextprotocol.io/run/asgi/). stdio would start a second process, and that process cannot open the DuckDB file while another one is writing (Tested).
- **Idea:** pin `mcp==2.4.1`, released 23 December 2026 ([PyPI](https://pypi.org/project/mcp/)).

**First demo (23 December):** [demo/](../demo/README.md) uses stdio and a stored data file, which is the least code that really goes through MCP. It has three fixed tools, `air_summary`, `compare_cities` and `air_map`. The DuckDB limit above applies again once the tools read a database that another process writes. Since 27 December the server can also read a DuckDB file: it opens it read-only for one query and closes it, so it is blocked only while a writer has the file open (Tested, [test_duckdb.py](../demo/test_duckdb.py)).

## Connecting LangGraph and Gemini
- `langchain-mcp-adapters` says it is [no longer maintained](https://github.com/langchain-ai/langchain-mcp-adapters). Its 0.3.2 release requires `mcp<2`, and 0.3.1 with `mcp` 2.4.1 failed on import (Tested).
- The replacement is [`langchain[mcp]`](https://docs.langchain.com/oss/python/langchain/mcp), still marked beta. It listed and called my tool (Tested, without a model).
- Gemini can also call [remote MCP servers](https://aistudio.google.com/docs/function-calling) itself, only over Streamable HTTP (Read). I think that needs an address Google can reach, not my laptop, so I would let LangGraph call the tools. I did not test this.

## Existing servers (Read, not run)
- [cmer81/open-meteo-mcp](https://github.com/cmer81/open-meteo-mcp): 17 tools including air quality, stdio or Streamable HTTP, MIT. It cuts answers longer than 25,000 characters and says that it did.
- Lessons for us: keep answers small, say when something is cut, state the time zone, treat empty as unknown and not zero.
- We should not just plug it in: our questions are about summaries from our own database.
