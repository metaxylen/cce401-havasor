# HavaSor backend, first version

A small FastAPI program between the screen and the data.

**The assistant is not connected yet.** `/ask` knows only the five example questions from [Kudret's screen](../../kudret/demo/README.md), and every answer is marked with `"example": true`. The numbers in them are real. Any other question gets a normal answer with `"status": "refused"`.

| Endpoint | What it gives |
|---|---|
| `GET /health` | `{"status": "ok"}` when the program runs |
| `GET /air/summary?city=Ankara&start=2025-12-01&end=2026-11-30` | PM2.5 and PM10 means of one province centre, hours used, unit, source |
| `POST /ask` with `{"question": "PM2.5 nedir?"}` | the answer fields in [plan.md](../plan.md) |

A bad request gets an error (422): an empty question, one over 300 characters, an unknown city, a date not written `YYYY-MM-DD`, a start after the end, or a day outside 1 December 2025 to 30 November 2026.

## Run
From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```
uv run --directory tugba/demo uvicorn main:app
```

Then open http://localhost:8000/docs: FastAPI makes this test page by itself. No API key is needed. `Ctrl+C` stops the program.

### With Kudret's screen
Leave the backend running and start the screen in a second terminal.

Mac or Linux:

```
HAVASOR_API_URL=http://localhost:8000 uv run --directory kudret/demo streamlit run app.py
```

Windows (PowerShell):

```
$env:HAVASOR_API_URL="http://localhost:8000"; uv run --directory kudret/demo streamlit run app.py
```

Checked on 27 December 2026: the chat page showed all five example answers and one refused question from this backend, without an error. This was a check without a browser, on Linux.

## What is here
| File | What it does |
|---|---|
| `main.py` | the whole backend |
| `test_main.py` | the checks: `uv run --directory tugba/demo pytest` |
| `data/examples.json` | the five example answers, copied from `kudret/demo/data/` |
| `data/air_daily.csv.gz` | daily sums for the 81 province centres, copied from `alparslan/demo/data/` |
| `pyproject.toml`, `uv.lock` | the Python packages and their versions |

## Credits
Values are model estimates, not station readings. Air quality: [Open-Meteo.com](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), from CAMS European air quality forecasts. Alparslan downloaded them and stored them as daily sums; the full CAMS credit is in [his README](../../alparslan/demo/README.md).
