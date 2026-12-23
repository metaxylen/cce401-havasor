# HavaSor

An AI-assisted air quality and weather assistant for cities in Turkey. A CCE 401 team project.

**Status:** planning stage. There is no code yet.

## The problem

Air pollution data is public, but it mostly comes as tables and numbers. Someone who does not know SQL or programming cannot easily get an answer from it.

## Planned features

- Ask questions in everyday Turkish.
- The assistant turns the question into a database query, finds the actual numbers and answers with a chart.
- Explain topics such as what PM2.5 is and how it affects health, using health guideline documents.

Example questions:

- "Ankara'da hava en çok hangi ay kirliydi?" (In which month was Ankara's air most polluted?)
- "İstanbul mu daha kirli, İzmir mi?" (Which is more polluted, Istanbul or Izmir?)
- "Rüzgârlı günlerde hava daha mı temiz oluyor?" (Is the air cleaner on windy days?)

The first version is meant to stay small: 3 to 5 cities, one year of data and about 10 example questions.

## Planned technologies

Node-RED (data collection), DuckDB (storage and analysis), Gemini (language understanding), LangGraph (assistant steps), MCP (tool access), ChromaDB (document search), FastAPI (backend), Streamlit (chat and charts), uv (Python packages).

## Planned data sources

- [Open-Meteo](https://open-meteo.com/): air quality (PM2.5 and PM10, which are CAMS model estimates rather than sensor readings) and historical weather.
- [havaizleme.gov.tr](https://www.havaizleme.gov.tr/): official station measurements for comparison. Bulk download is not yet verified.
