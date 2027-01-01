# HavaSor demo screen

This is my demo of MCP. The project's real screen belongs to the Streamlit teammate, who may build on this one or start fresh.

Ask about Turkey's air in Turkish. The answer comes from three MCP tools, and the screen shows which one was called, with what, and what came back.

![The screen after a question about Ankara](screenshot.png)

## Run
From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```
uv run --directory alparslan/demo streamlit run app.py
```

The first run downloads the Python packages, and the first page can take up to a minute to appear, so open it once before showing it. After that it starts quickly and needs no internet and no API key.

## What is here
| File | What it does |
|---|---|
| `server.py` | MCP server (stdio): `air_summary`, `compare_cities`, `air_map`, all read-only |
| `ask.py` | matches the question by keywords, calls the tools through an MCP client, writes the Turkish sentence |
| `source.py` | the numbers: the stored file, or a DuckDB file if `HAVASOR_DB` is set for the server |
| `adapter.py` | turns the Gemini notebook's `city`, `time`, `intent` into one tool call, a question back or a refusal ([contract](../data-contract.md)) |
| `assistant.py` | one function for the backend: a question in, the fields of one `/ask` answer out. Try it: `uv run python assistant.py "En kirli 5 il hangisi?"` |
| `gemini.py` | asks Gemini for the three fields; used when `GEMINI_API_KEY` is set. Needs `google-genai` from the team's [shared setup](../../abdullah/setup/README.md). Not tried with a real key yet |
| `test_assistant.py`, `check_examples.py` | the whole path with a stand-in for Gemini, and [ten answers worked out again](../research/example-answers.md) |
| `test_duckdb.py`, `test_adapter.py` | `source.py` and `adapter.py`: `uv run python test_duckdb.py`, `uv run python test_adapter.py` |
| `names.py` | province names in any spelling (`Istanbul`, `izmir`, `Kahraman Maraş`), used by the server and everything that reads a question |
| `test_server.py` | the tools called as an MCP client calls them: names, dates, units: `uv run python test_server.py` |
| `test_ask.py` | questions that must be answered in a given way or refused: `uv run python test_ask.py` |
| `app.py`, `screen.html`, `screen.css`, `screen.js` | the Streamlit page and the screen: map, charts, MCP path |
| `test_data.py` | every province's data comes from a point in that province: `uv run python test_data.py` |
| `data/` | daily sums for 81 province centres, 1 December 2025 to 30 November 2026, and the province outlines |
| `fonts/` | Figtree, cut down to Latin and Turkish letters, with its licence |
| `fetch_data.py` | rebuilds `data/` |

The question matching is **not** AI. It works strictly: every word must be known or a province (one typing mistake is allowed, and the screen says how it was read), and the words together must be one of these questions: a province's average (year, month or season), its cleanest or dirtiest month, summer against winter for one province, two to four provinces, or the cleanest or dirtiest province or month. Anything else is refused with examples. A language model is meant to take this place.

Values are model estimates for the grid cell (about 11 km) at each province centre, not station readings.

## Credits
- Air quality: [Open-Meteo.com](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ([terms](https://open-meteo.com/en/licence)). CAMS ENSEMBLE data: METEO FRANCE, Ineris, Aarhus University, MET Norway, FZ Jülich, IEP-NRI, KNMI, TNO, SMHI, FMI, ENEA and BSC (2022): CAMS European air quality forecasts, ENSEMBLE data. Copernicus Atmosphere Monitoring Service (CAMS) Atmosphere Data Store ([citation text](https://open-meteo.com/en/docs/air-quality-api)). Changes made: the hourly values are stored as daily sums, and the means are calculated from them.
- Contains modified Copernicus Atmosphere Monitoring Service information 2025–2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of it ([licence](https://ads.atmosphere.copernicus.eu/licences/licence-to-use-copernicus-products)).
- Province outlines: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain, simplified.
- City coordinates: Open-Meteo geocoding, based on [GeoNames](https://www.geonames.org/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), rounded.
- Font: [Figtree](https://github.com/erikdkennedy/figtree), SIL Open Font License 1.1 ([fonts/OFL.txt](fonts/OFL.txt)), subset.
