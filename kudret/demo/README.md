# HavaSor screen, first version

Two pages, written in Python with Streamlit's own parts. There is no JavaScript, and only one short style rule, which makes the cards white:

- **Sohbet:** a question in Turkish, then an answer with a chart, the numbers as a table, the period and the source.
- **Harita:** the 81 provinces coloured by PM2.5 or PM10, for the year or one month, and one province over the year.

**The assistant is not connected yet.** The chat only answers its five example questions, and each answer is marked as an example. The numbers in them are real.

![The opening view](start.png)
![The chat page](chat.png)
![The map page](map.png)

## Run
From the repository root, with [uv](https://docs.astral.sh/uv/) installed:

```
uv run --directory kudret/demo streamlit run app.py
```

The first run downloads the Python packages. After that the screen needs no internet and no API key.

To send the questions to a backend instead of using the examples:

```
HAVASOR_API_URL=http://localhost:8000 uv run --directory kudret/demo streamlit run app.py
```

This was tested only with a stand-in server inside `test_app.py`, because the real backend does not exist yet.

## What is here
| File | What it does |
|---|---|
| `app.py` | starts the app and lists the two pages |
| `chat_page.py` | the conversation, and how one answer is drawn |
| `map_page.py` | the map and the yearly line of one province |
| `backend.py` | the only file that knows where answers come from: the examples or `POST /ask` |
| `charts.py` | the line chart, the bar chart, the map and the strip of twelve months |
| `.streamlit/config.toml` | the look: colours, font, rounded corners |
| `static/` | the logo, the tab icon and the heading font |
| `test_app.py` | checks both pages without a browser: `uv run python test_app.py` |
| `build_data.py` | rebuilds `data/` |
| `data/` | monthly means, province outlines and the example answers |

Values are model estimates for the province centre, not station readings.

## Credits
- Air quality: [Open-Meteo.com](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CAMS ENSEMBLE data: METEO FRANCE, Ineris, Aarhus University, MET Norway, FZ Jülich, IEP-NRI, KNMI, TNO, SMHI, FMI, ENEA and BSC (2022): CAMS European air quality forecasts, ENSEMBLE data. Copernicus Atmosphere Monitoring Service (CAMS) Atmosphere Data Store ([citation text](https://open-meteo.com/en/docs/air-quality-api)). Alparslan downloaded the values and stored them as [daily sums](../../alparslan/demo/README.md); I calculated the monthly and yearly means from his file.
- Contains modified Copernicus Atmosphere Monitoring Service information 2025–2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of it.
- Province outlines: [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain, simplified.
- Heading font: [Gabarito](https://github.com/naipefoundry/gabarito), SIL Open Font License 1.1 ([static/OFL.txt](static/OFL.txt)), cut down to Latin and Turkish letters. The logo is drawn for this screen and uses the same letters.
- PM2.5 explanation: [WHO questions and answers](https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines).
