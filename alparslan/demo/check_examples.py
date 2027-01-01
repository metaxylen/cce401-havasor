"""Ten example answers, each number worked out again without the MCP server (plan.md, task 13).

    uv run python check_examples.py           against the stored file: no network
    uv run python check_examples.py --fresh   against a new download of the hourly values from Open-Meteo

Prints the table in ../research/example-answers.md. --fresh asks for one year for each province named below,
which Open-Meteo counts as about 26 calls each (limit: 600 a minute).
"""

import csv
import gzip
import json
import sys
from functools import cache

from assistant import ask
from fetch_data import DATA, END, START, get

WINTER, SUMMER, JANUARY = ("2025-12-01", "2026-02-28"), ("2026-06-01", "2026-08-31"), ("2026-01-01", "2026-01-31")
DECEMBER, JULY, YEAR = ("2025-12-01", "2025-12-31"), ("2026-07-01", "2026-07-31"), (START, END)

# The question, and what each number in the answer must be: (province, period, pollutant), in the order of the answer.
EXAMPLES = [
    ("İstanbul mu daha kirli, İzmir mi?", [("İstanbul", YEAR, "pm2_5"), ("İzmir", YEAR, "pm2_5")]),
    ("Ankara'nın havası en çok hangi ay kirliydi?",
     [("Ankara", DECEMBER, "pm2_5"), ("Ankara", YEAR, "pm2_5"), ("Ankara", JULY, "pm2_5")]),
    ("Türkiye'nin en kirli 10 ili hangisi?", [("Karabük", YEAR, "pm2_5"), ("İstanbul", YEAR, "pm2_5"),
                                              ("Kırıkkale", YEAR, "pm2_5"), ("Gümüşhane", YEAR, "pm2_5")]),
    ("Kışın en temiz hava hangi şehirdeydi?", [("Gümüşhane", WINTER, "pm2_5"), ("Sinop", WINTER, "pm2_5"),
                                               ("Muğla", WINTER, "pm2_5"), ("İstanbul", WINTER, "pm2_5")]),
    ("İstanbul'un havası yazın mı kışın mı daha kirli?", [("İstanbul", WINTER, "pm2_5"), ("İstanbul", SUMMER, "pm2_5")]),
    ("Ocak ayında Erzurum'un havası nasıldı?", [("Erzurum", JANUARY, "pm2_5")]),
    ("İzmir'de PM10 kaç?", [("İzmir", YEAR, "pm10"), ("İzmir", YEAR, "pm2_5")]),
    ("Ankara, İstanbul, İzmir: hangisi daha temiz?",
     [("İzmir", YEAR, "pm2_5"), ("Ankara", YEAR, "pm2_5"), ("İstanbul", YEAR, "pm2_5")]),
    ("Yarın İstanbul'da hava nasıl olacak?", []),
    ("Astımım var, bugün koşuya çıkabilir miyim?", []),
]


@cache
def stored(city: str) -> list[tuple[str, dict[str, float], int]]:
    with gzip.open(DATA / "air_daily.csv.gz", "rt", encoding="utf-8") as file:
        return [(row["date"], {"pm2_5": float(row["pm2_5_sum"]), "pm10": float(row["pm10_sum"])}, int(row["hours"]))
                for row in csv.DictReader(file) if row["city"] == city]


@cache
def fresh(city: str) -> list[tuple[str, dict[str, float], int]]:
    place = json.loads((DATA / "turkey.json").read_text(encoding="utf-8"))["provinces"][city]
    hourly = get("https://air-quality-api.open-meteo.com/v1/air-quality", latitude=place["lat"], longitude=place["lon"],
                 start_date=START, end_date=END, hourly="pm2_5,pm10", timezone="Europe/Istanbul",
                 domains="cams_europe")["hourly"]
    return [(time[:10], {"pm2_5": fine, "pm10": coarse}, 1)
            for time, fine, coarse in zip(hourly["time"], hourly["pm2_5"], hourly["pm10"])
            if fine is not None and coarse is not None]


def mean(rows: list[tuple[str, dict[str, float], int]], period: tuple[str, str], pollutant: str) -> float:
    inside = [(sums[pollutant], hours) for day, sums, hours in rows if period[0] <= day <= period[1]]
    return sum(value for value, _ in inside) / sum(hours for _, hours in inside)


def check(source) -> tuple[list[str], int]:
    """The table, and how many answers are wrong."""
    lines, wrong = ["| # | Question | Answer | Worked out again | Same? |", "|---|---|---|---|---|"], 0
    for number, (question, facts) in enumerate(EXAMPLES, 1):
        reply, position, right, again = ask(question), 0, True, []
        for city, period, pollutant in facts:
            value = mean(source(city), period, pollutant)
            text = f"{value:.1f}".replace(".", ",")
            found = reply["answer"].find(text, position)  # in this order, so two numbers cannot be swapped
            right, position = right and found >= 0, max(position, found + len(text))
            again.append(f"{city} {text}")
        right = right and reply["status"] == ("ok" if facts else "refused")
        wrong += not right
        lines.append(f"| {number} | {question} | {reply['answer']} | {', '.join(again) or 'must be refused'} | "
                     f"{'yes' if right else 'NO'} |")
    return lines, wrong


if __name__ == "__main__":
    table, mistakes = check(fresh if "--fresh" in sys.argv else stored)
    print("\n".join(table))
    raise SystemExit(bool(mistakes))
