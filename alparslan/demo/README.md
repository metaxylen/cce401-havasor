# HavaSor demo screen

Ask about Turkey's air in Turkish. The answer comes from three MCP tools, and the screen shows which one was called, with what, and what came back.

![The screen after a question about Ankara](screenshot.png)

## Run
From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```
uv run --directory alparslan/demo streamlit run app.py
```

The first run downloads the Python packages. After that it needs no internet and no API key.

## What is here
| File | What it does |
|---|---|
| `server.py` | MCP server (stdio): `air_summary`, `compare_cities`, `air_map`, all read-only |
| `ask.py` | matches the question by keywords, calls the tools through an MCP client, writes the Turkish sentence |
| `app.py`, `screen.html` | the Streamlit page, the map and the charts |
| `data/` | daily sums for 81 province centres, 1 December 2025 to 30 November 2026, and the province outlines |
| `fetch_data.py` | rebuilds `data/` |

The question matching is **not** AI. It handles the example questions and simple variations (a city, two to four cities, a month or season, cleanest or dirtiest) and says when it does not understand. A language model is meant to take this place.

Values are model estimates for the grid cell (about 11 km) at each province centre, not station readings.

## Credits
- Air quality: [Open-Meteo.com](https://open-meteo.com/), CC BY 4.0. CAMS ENSEMBLE data: METEO FRANCE, Ineris, Aarhus University, MET Norway, FZ Jülich, IEP-NRI, KNMI, TNO, SMHI, FMI, ENEA and BSC (2022): CAMS European air quality forecasts, ENSEMBLE data. Copernicus Atmosphere Monitoring Service (CAMS) Atmosphere Data Store ([citation text](https://open-meteo.com/en/docs/air-quality-api)). The stored values are daily sums of the hourly data.
- Province outlines: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain, simplified.
- City coordinates: Open-Meteo geocoding, based on [GeoNames](https://www.geonames.org/), CC BY 4.0.
- Fonts: the ones already on the computer.
