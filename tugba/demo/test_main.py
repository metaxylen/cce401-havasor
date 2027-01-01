"""Checks of the backend without starting a server. Run: uv run pytest"""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
EXAMPLES = json.loads((Path(__file__).parent / "data" / "examples.json").read_text(encoding="utf-8"))


def ask(question):
    return client.post("/ask", json={"question": question})


def summary(city="Ankara", start="2025-12-01", end="2026-11-30"):
    return client.get("/air/summary", params={"city": city, "start": start, "end": end})


def test_health():
    reply = client.get("/health")
    assert reply.status_code == 200 and reply.json() == {"status": "ok"}


# POST /ask

@pytest.mark.parametrize("question", EXAMPLES)
def test_example_question_gets_its_example_answer(question):
    reply = ask(question)
    assert reply.status_code == 200 and reply.json() == EXAMPLES[question]


def test_capitals_spaces_and_punctuation_do_not_matter():
    assert ask("  istanbul mu daha KİRLİ izmir mi ").json() == EXAMPLES["İstanbul mu daha kirli, İzmir mi?"]


def test_other_question_is_refused_but_is_not_an_error():
    reply = ask("Bana bir şiir yaz")
    answer = reply.json()
    assert reply.status_code == 200
    assert answer.pop("answer").startswith("Asistan henüz bağlı değil")
    assert answer == {"status": "refused", "example": True, "chart": "none", "data": [], "sources": []}


def test_300_letters_are_accepted():
    assert ask("a" * 300).status_code == 200


@pytest.mark.parametrize("body", [
    {"question": ""}, {"question": "   "}, {"question": "a" * 301}, {"question": 5}, {},
    {"question": "PM2.5 nedir?", "is_admin": True},
])
def test_bad_question_gets_422(body):
    assert client.post("/ask", json=body).status_code == 422


# GET /air/summary

def test_year_of_ankara_is_the_mean_of_all_hours():
    reply = summary()
    assert reply.status_code == 200
    answer = reply.json()
    assert answer.pop("source")["url"].startswith("https://open-meteo.com/")
    assert answer == {"city": "Ankara", "start": "2025-12-01", "end": "2026-11-30", "pm2_5": 18.7, "pm10": 25.8,
                      "hours": 8760, "unit": "µg/m³", "kind": "model estimate"}


def test_both_ends_are_included():
    # Adana, 1 and 2 December: (562.9 + 585.9) / 48 and (747.4 + 753.0) / 48
    answer = summary("Adana", "2025-12-01", "2025-12-02").json()
    assert (answer["pm2_5"], answer["pm10"], answer["hours"]) == (23.9, 31.3, 48)


@pytest.mark.parametrize("typed", ["İstanbul", "Istanbul", "istanbul", "ISTANBUL", " istanbul "])
def test_city_can_be_typed_without_turkish_letters(typed):
    assert summary(typed).json()["city"] == "İstanbul"


@pytest.mark.parametrize("wrong", [
    {"city": "Paris"},
    {"start": "2026-13-01"},
    {"start": "01.12.2025"},
    {"start": "1764547200"},                         # seconds since 1970
    {"start": "2026-02-01", "end": "2026-01-01"},    # start after end
    {"start": "2025-11-30"},                         # one day before the data
    {"end": "2026-12-01"},                           # one day after the data
])
def test_wrong_summary_request_gets_422(wrong):
    assert summary(**wrong).status_code == 422


def test_missing_date_gets_422():
    assert client.get("/air/summary", params={"city": "Ankara", "start": "2026-01-01"}).status_code == 422
