"""The only file that knows where answers come from.

Without a setting, answers come from data/examples.json. With HAVASOR_API_URL set
(for example http://localhost:8000), questions go to the FastAPI backend's POST /ask.
The pages call ask() in both cases, so they do not change when the backend is ready.
"""

import csv
import json
import os
from pathlib import Path

import requests

DATA = Path(__file__).parent / "data"
EXAMPLES = json.loads((DATA / "examples.json").read_text(encoding="utf-8"))
LONGEST = 300   # letters in a question, the same limit as in the FastAPI plan
TIMEOUT = 30    # seconds to wait for an answer


def problem(text):
    """An answer that only says what went wrong."""
    return {"status": "error", "answer": text, "chart": "none", "data": [], "sources": []}


def plain(question):
    """Compare questions without looking at capitals, spaces or punctuation."""
    small = question.replace("İ", "i").replace("I", "ı").lower()
    return "".join(letter for letter in small if letter.isalnum())


def ask(question):
    """Send one question, get one answer as a dictionary. Never raises an error."""
    url = os.environ.get("HAVASOR_API_URL")
    if url:
        return ask_api(url, question)
    for example, answer in EXAMPLES.items():
        if plain(example) == plain(question):
            return answer
    return problem("Asistan henüz bağlı değil. Şimdilik yalnızca yukarıdaki örnek soruları cevaplayabiliyorum.")


def ask_api(url, question):
    try:
        response = requests.post(f"{url.rstrip('/')}/ask", json={"question": question}, timeout=TIMEOUT)
        response.raise_for_status()
        return check(response.json())
    except requests.Timeout:
        return problem("Cevap çok uzun sürdü. Lütfen biraz sonra yeniden deneyin.")
    except requests.ConnectionError:
        return problem("HavaSor'un arka tarafına ulaşılamıyor. FastAPI çalışıyor mu?")
    except (requests.RequestException, KeyError, TypeError, ValueError, AttributeError):
        return problem("Arka taraftan beklenmeyen bir cevap geldi.")


def check(answer):
    """Read only the fields the screen uses. A missing or wrong field raises an error here, not on the page."""
    rows = [{"label": str(row["label"]), "series": str(row["series"]), "value": float(row["value"])}
            for row in answer.get("data") or []]
    chart = answer.get("chart", "none")
    return {
        "status": answer.get("status", "ok"),
        "example": bool(answer.get("example", False)),
        "answer": str(answer["answer"]),
        "chart": chart if chart in ("line", "bar") and rows else "none",
        "data": rows,
        "unit": answer.get("unit", ""),
        "kind": answer.get("kind", ""),
        "start": answer.get("start", ""),
        "end": answer.get("end", ""),
        "sources": [{"title": str(source["title"]), "url": str(source["url"])}
                    for source in answer.get("sources") or []],
    }


def monthly_means():
    """Monthly means of the 81 province centres. A stored file for now: no endpoint gives this yet."""
    with open(DATA / "monthly.csv", encoding="utf-8") as file:
        return [{"city": row["city"], "month": row["month"],
                 "pm2_5": float(row["pm2_5"]), "pm10": float(row["pm10"])} for row in csv.DictReader(file)]


def outlines():
    return json.loads((DATA / "provinces.geojson").read_text(encoding="utf-8"))["features"]
