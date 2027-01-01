# How my part works

I connect the assistant to the air data with MCP (Model Context Protocol). MCP is a standard way for a program to offer "tools" that another program can list and call.

## The path of one question
Example: "İstanbul mu daha kirli İzmir mi?" (Is Istanbul or Izmir more polluted?)

1. **Gemini** (Zehra's part) reads the sentence and returns three fields: city, time, intent.
2. **The adapter** ([demo/adapter.py](demo/adapter.py)) turns them into one tool call: `compare_cities` with two cities, a start date and an end date.
3. **The MCP server** ([demo/server.py](demo/server.py)) checks the arguments and works out the means.
4. **The data** ([demo/source.py](demo/source.py)) comes from the stored file, or from a DuckDB database.
5. Numbers go back. [demo/assistant.py](demo/assistant.py) puts them into a fixed Turkish sentence, with rows for a chart.

`assistant.ask(question)` runs all five steps and returns the fields that Tuğba's `/ask` needs. Step 1 ([demo/gemini.py](demo/gemini.py)) is written but not tried with a real key. Without a key, or if Gemini fails, fixed words read the question instead. My demo screen uses keyword matching instead ([demo/ask.py](demo/ask.py)).

## The three tools
`air_summary` (one city), `compare_cities` (two to four), `air_map` (all provinces). All three only read. The model cannot write SQL; it can only choose a tool and give city names and dates.

## Why the adapter exists
Gemini gives time as words ("kışın" means "in winter"). The tools need dates. The adapter translates the words it knows. For any other word it asks the user again, for example "last winter" or "during the holiday". It also asks if the question names a city that Gemini left out.

It is ordinary Python, with no AI. So the same input always gives the same result, and I can test it without an API key.

## How the database is read
The server opens the DuckDB file **read-only**, runs one query that adds up each city's hours per day, and closes it. Then the means are calculated by the same code as for the stored file. A mean is the sum of the values divided by the number of measured hours, so a missing hour is left out and not counted as zero.

DuckDB does not allow reading while another program is writing. In that moment the tool answers with an error instead of a number.

## Run it
From `alparslan/demo`, with [uv](https://docs.astral.sh/uv/):

```
uv run python test_server.py     # the tools
uv run python test_duckdb.py     # the tools on a DuckDB file
uv run python test_adapter.py    # Gemini-like output to tool calls
uv run python test_assistant.py  # the whole path, with a stand-in for Gemini
uv run python check_examples.py  # ten answers, every number worked out again
uv run python test_ask.py        # the demo's question matching
uv run python test_data.py       # each province's data is from that province
```

To point the server at a database, set `HAVASOR_DB` to the file's path in the server's environment. The demo screen does not pass it on, so it keeps using the stored file.

## What it cannot do
- It has not been tried with real Gemini answers or with the team's database, which do not exist yet.
- It does not remember earlier questions.
- It does not answer about a day, an hour, a district or a region such as the Black Sea coast.
- A few time words are understood: a month, a season, a year, or a date written `YYYY-MM-DD`.
