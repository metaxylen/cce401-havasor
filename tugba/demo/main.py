"""HavaSor's backend, first version. Run: uv run uvicorn main:app

Three endpoints: GET /health, GET /air/summary and POST /ask.
The assistant is not connected yet, so /ask gives stored example answers, marked with "example": true.
Open http://localhost:8000/docs in a browser to try all three.
"""

import csv
import gzip
import json
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, BeforeValidator, ConfigDict, StringConstraints

DATA = Path(__file__).parent / "data"
UNIT = "µg/m³"
KIND = "model estimate"  # the values are not sensor measurements
OPEN_METEO = {"title": "Open-Meteo, CAMS Avrupa modeli",
              "url": "https://open-meteo.com/en/docs/air-quality-api"}


def plain(text):
    """Make texts comparable: no capitals, Turkish letters, spaces or punctuation. "İzmir mi?" becomes "izmirmi"."""
    small = text.replace("İ", "i").replace("I", "ı").lower().translate(str.maketrans("çğıöşüâ", "cgiosua"))
    return "".join(letter for letter in small if letter.isalnum())


# The stored data, read once when the program starts -------------------------

def read_examples():
    """Return {question: answer} with the five example answers from Kudret's screen."""
    stored = json.loads((DATA / "examples.json").read_text(encoding="utf-8"))
    return {plain(question): answer for question, answer in stored.items()}


def read_air():
    """Return {city: {day: (sum of PM2.5, sum of PM10, hours)}}."""
    air = {}
    with gzip.open(DATA / "air_daily.csv.gz", "rt", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            air.setdefault(row["city"], {})[date.fromisoformat(row["date"])] = (
                float(row["pm2_5_sum"]), float(row["pm10_sum"]), int(row["hours"]))
    return air


EXAMPLES = read_examples()
AIR = read_air()
CITIES = {plain(city): city for city in AIR}
FIRST, LAST = min(AIR["Ankara"]), max(AIR["Ankara"])


# What goes in and what comes out. FastAPI refuses everything else with 422 ---

class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")  # a field we do not know is refused, not dropped
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]


class Row(BaseModel):
    label: str  # a month, a day or a place
    series: str
    value: float


class Source(BaseModel):
    title: str
    url: str


class Answer(BaseModel):
    """The fields of one answer, as Kudret's screen needs them. Only `answer` is always needed."""
    status: Literal["ok", "refused"] = "ok"
    example: bool = False
    answer: str
    chart: Literal["line", "bar", "none"] = "none"
    data: list[Row] = []
    unit: str | None = None  # this and the next three are left out when there are no numbers
    kind: str | None = None
    start: date | None = None
    end: date | None = None
    sources: list[Source] = []


class Summary(BaseModel):
    city: str
    start: date
    end: date
    pm2_5: float
    pm10: float
    hours: int
    unit: str = UNIT
    kind: str = KIND
    source: Source = Source(**OPEN_METEO)


def only_iso(text):
    """Python's date type also accepts seconds since 1970. We only want YYYY-MM-DD."""
    if len(text) != 10 or text[4] != "-":
        raise ValueError("write the date as YYYY-MM-DD")
    return text


Day = Annotated[date, BeforeValidator(only_iso), Query(description="YYYY-MM-DD, this day included")]


# The endpoints ---------------------------------------------------------------

app = FastAPI(title="HavaSor API")


@app.get("/health")
def health():
    """Is the backend running?"""
    return {"status": "ok"}


@app.get("/air/summary")
def air_summary(city: str, start: Day, end: Day) -> Summary:
    """Mean PM2.5 and PM10 of one province centre, over all hours from `start` to `end`."""
    name = CITIES.get(plain(city))
    if name is None:
        raise HTTPException(422, "Bu şehir için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")
    if start > end:
        raise HTTPException(422, "Başlangıç tarihi bitiş tarihinden sonra olamaz.")
    if start < FIRST or end > LAST:
        raise HTTPException(422, f"Yalnız {FIRST} ile {LAST} arasının verisi var.")
    days = [sums for day, sums in AIR[name].items() if start <= day <= end]
    fine, coarse, hours = (sum(column) for column in zip(*days))
    return Summary(city=name, start=start, end=end,
                   pm2_5=round(fine / hours, 1), pm10=round(coarse / hours, 1), hours=hours)


@app.post("/ask", response_model_exclude_none=True)
def ask(body: Question) -> Answer:
    """Answer one question. For now only the five example questions have a real answer."""
    # The assistant (LangGraph and Gemini) will be called here. Then `example` becomes false.
    stored = EXAMPLES.get(plain(body.question))
    if stored:
        return Answer(**stored)
    return Answer(status="refused", example=True,
                  answer="Asistan henüz bağlı değil. Şimdilik yalnızca örnek soruları cevaplayabiliyorum.")
