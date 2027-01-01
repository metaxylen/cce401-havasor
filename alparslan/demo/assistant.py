"""One function for the backend: a question in, the fields of one /ask answer out (../../tugba/plan.md).

    from assistant import ask
    ask("İstanbul mu daha kirli, İzmir mi?")                     # fixed words, no key
    ask("İstanbul mu daha kirli, İzmir mi?", read=gemini.read)   # any function: question -> city, time, intent

    question -> read() -> adapter.py -> MCP tools -> sentence, rows, chart, sources

The model only reads the question. Every number comes from an MCP tool and every sentence from a fixed
pattern, so the model cannot change a number. If read() fails, or its fields are not enough for a tool call,
the strict word matching of ask.py is tried before giving up.
Call it from a normal function, not from an `async def`: it starts the MCP server and waits for it.

Try it:  uv run python assistant.py "Ankara'nın havası en çok hangi ay kirliydi?"
"""

import json
import logging
import os
import re
import sys

from adapter import plan_call, words_of
from ask import (FIRST, LAST, LONGEST, MONTHS, ROLE, SEASONS, YEAR, NotUnderstood, Question, answer, capital,
                 month_range, run_tools, understand, which_end)
from names import fold, tidy

SOURCES = [{"title": "Open-Meteo, CAMS Avrupa modeli", "url": "https://open-meteo.com/en/docs/air-quality-api"}]
ONLY_PM25 = "Sıralama ve karşılaştırma PM2.5 ile yapılıyor; PM10'u tek bir il için sorabilirsiniz."
NO_DATA = "Veriye şu an ulaşamadım. Lütfen biraz sonra yeniden deneyin."
HOW_MANY = re.compile(r"(?i)\b(en\s+(?:az\s+)?\w+)\s+(\d{1,2})\s+(?=il|şehir|sehir|yer)")  # "en kirli 10 il"


def name_period(start: str, end: str) -> tuple[str, str]:
    """How a period reads: (on its own, before a sentence)."""
    if (start, end) == (FIRST, LAST):
        return YEAR, ""
    for month, name in enumerate(MONTHS, 1):
        if (start, end) == month_range(month, month):
            return f"{name} {start[:4]}", f"{name} ayında"
    for season, (first, last, when) in SEASONS.items():
        if (start, end) == month_range(first, last):
            return f"{capital(season)} ({MONTHS[first - 1]} – {MONTHS[last - 1]})", when
    day = lambda text: f"{int(text[8:])} {MONTHS[int(text[5:7]) - 1]} {text[:4]}"
    text = day(start) if start == end else f"{day(start)} – {day(end)} arası"
    return text, text


def from_plan(plan: dict, text: str) -> Question:
    """The adapter's tool call, with what the sentence should be about: read from the question's own words."""
    args, roles = plan["arguments"], {ROLE.get(word) for word in words_of(text)}
    cities = args.get("cities") or [args["city"]] if plan["tool"] != "air_map" else []
    period, when = name_period(args["start"], args["end"])
    one_month = args["start"][:7] == args["end"][:7]
    asks_month = "time" in roles and bool(roles & {"which", "which_one"}) and not one_month
    if plan["tool"] == "air_map":
        intent = "country" if asks_month and "place" not in roles else "ranking"
    elif plan["tool"] == "compare_cities":
        intent = "compare"
    else:
        intent = "month" if asks_month else "city"
    pm10 = bool(re.search(r"pm\s*10", fold(text)))
    if pm10 and intent != "city":
        raise NotUnderstood(ONLY_PM25)
    return Question(intent, cities, args["start"], args["end"], period, when, which_end(roles) or "worst",
                    one_month, pm10, notes=list(plan["notes"]))


def understood(text: str, read) -> Question:
    """What is asked, from the model's fields or from fixed words. Raises NotUnderstood with a reason in Turkish."""
    reason = None
    if read:
        try:
            plan = plan_call(read(text), text)
        except Exception as error:  # no network, no quota, text instead of JSON: the answer must still come
            logging.warning("The language model did not work (%s); using fixed words.", type(error).__name__)
        else:
            if plan["action"] == "call":
                return from_plan(plan, text)
            reason = plan["message"]
    try:
        return understand(text)
    except NotUnderstood as error:
        raise NotUnderstood(reason or str(error))


def rows_for(question: Question, calls: list[dict], reply: dict, count: int) -> tuple[str, list[dict]]:
    """The chart and its rows: label is a month, a day or a place."""
    def row(label: str, series: str, value: float) -> dict:
        return {"label": label, "series": series, "value": round(value, 1)}

    first = calls[0]["result"]
    if question.intent == "ranking":
        order = first["rows"][::-1] if question.wants == "best" else first["rows"]
        return "bar", [row(r["city"], "PM2.5", r["pm2_5_mean"]) for r in order[:count]]
    if question.intent == "country":
        return "line", [row(month, "Türkiye", value) for month, value in zip(reply["months"], reply["series"])]
    if question.intent == "seasons":
        return "bar", [row(capital(name), question.cities[0], call["result"]["pm2_5_mean"])
                       for (name, _, _), call in zip(question.seasons, calls)]
    if question.intent == "compare":
        if all(len(city["months"]) == 1 for city in first["rows"]):
            return "bar", [row(city["city"], "PM2.5", city["pm2_5_mean"]) for city in first["rows"]]
        return "line", [row(month["period"], city["city"], month["pm2_5_mean"])
                        for city in first["rows"] for month in city["months"] if month["pm2_5_mean"] is not None]
    key = "pm10_mean" if question.pm10 else "pm2_5_mean"
    rows = [row(r["period"], first["city"], r[key]) for r in first["rows"] if r[key] is not None]
    return "line" if len(rows) > 1 else "bar", rows


def refused(reason: str) -> dict:
    # The screen draws Markdown, so a name typed by the user must not become a link or an image.
    return {"status": "refused", "answer": re.sub(r"[\[\]<>*`]", "", reason), "chart": "none", "data": [], "sources": []}


def ask(question: str, read=None) -> dict:
    """Answer one question. Never raises an error: what cannot be answered has status "refused" and a reason."""
    text = tidy(question).strip()
    if not text or len(text) > LONGEST:
        return refused(f"Soru boş olamaz ve en çok {LONGEST} harf olabilir.")
    wanted = HOW_MANY.search(text)
    try:
        asked = understood(HOW_MANY.sub(r"\1 ", text), read)
        if wanted and (asked.intent != "ranking" or int(wanted[2]) == 0):
            raise NotUnderstood("Bu soru türünü henüz cevaplayamıyorum.")
    except NotUnderstood as error:
        return refused(str(error))
    try:
        result = run_tools(asked)
    except Exception as error:
        logging.warning("The MCP tools did not answer: %s", error)
        return refused(NO_DATA)
    reply = answer(asked, result)
    chart, rows = rows_for(asked, result["calls"], reply, int(wanted[2]) if wanted else 10)
    value = f"{reply['pollutant']} {reply['big']} µg/m³"
    # "Ankara’da bir yılın ortalaması: PM2.5 18,7 µg/m³." or "En kirli hava Karabük’te (PM2.5 22,1 µg/m³)."
    first = f"{reply['headline']}: {value}." if asked.intent == "city" else f"{reply['headline']} ({value})."
    about = result["calls"][0]["result"]
    return {"status": "ok", "answer": " ".join([first, reply["detail"], *asked.notes]), "chart": chart, "data": rows,
            "unit": about["unit"], "kind": about["kind"], "start": asked.start, "end": asked.end, "sources": SOURCES}


if __name__ == "__main__":
    model = None
    if os.environ.get("GEMINI_API_KEY"):
        from gemini import read as model
    print(json.dumps(ask(" ".join(sys.argv[1:]), model), ensure_ascii=False, indent=1))
