"""HavaSor MCP server: three read-only tools over data/air_daily.csv.gz (stdio)."""

import csv
import gzip
from datetime import date
from pathlib import Path
from typing import Any, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from names import CITIES, CITY_BY_KEY, fold

DATA = Path(__file__).parent / "data"
with gzip.open(DATA / "air_daily.csv.gz", "rt", encoding="utf-8") as handle:
    DAYS: dict[str, list[tuple[str, float, float, int]]] = {}
    for row in csv.DictReader(handle):
        DAYS.setdefault(row["city"], []).append(
            (row["date"], float(row["pm2_5_sum"]), float(row["pm10_sum"]), int(row["hours"])))
FIRST, LAST = DAYS[CITIES[0]][0][0], DAYS[CITIES[0]][-1][0]
ABOUT = {"unit": "µg/m³", "source": "Open-Meteo, CAMS European model", "kind": "model estimate",
         "time_zone": "Europe/Istanbul"}
READ_ONLY = ToolAnnotations(read_only_hint=True)

mcp = MCPServer("havasor-air")


def province(name: str) -> str:
    """The province's name as the data has it, so 'Istanbul' and 'izmir' also work. Typos are not guessed."""
    city = CITY_BY_KEY.get(fold(name.strip()))
    if city is None:
        raise ToolError(f"No data for {name[:40]!r}. Use one of the 81 province names, e.g. 'Ankara', 'İzmir'.")
    return city


def select(city: str, start: str, end: str) -> list[tuple[str, float, float, int]]:
    for day in (start, end):
        try:
            # fromisoformat also takes 20251215 and 2025-W50-1, which would not sort against the data's dates.
            valid = date.fromisoformat(day).isoformat() == day
        except ValueError:
            valid = False
        if not valid:
            raise ToolError(f"Dates must be real days written YYYY-MM-DD, not {day[:40]!r}.")
    if start > end:
        raise ToolError(f"The start {start} is after the end {end}.")
    if not FIRST <= start <= end <= LAST:
        raise ToolError(f"Data covers {FIRST} to {LAST}.")
    return [day for day in DAYS[city] if start <= day[0] <= end]


def means(days: list[tuple[str, float, float, int]]) -> dict[str, Any]:
    hours = sum(day[3] for day in days)
    return {"pm2_5_mean": round(sum(d[1] for d in days) / hours, 3) if hours else None,
            "pm10_mean": round(sum(d[2] for d in days) / hours, 3) if hours else None,
            "hours": hours}


def grouped(days: list[tuple[str, float, float, int]], length: int) -> list[dict[str, Any]]:
    """Group by the first `length` characters of the date: 7 is a month, 10 is a day."""
    groups: dict[str, list] = {}
    for day in days:
        groups.setdefault(day[0][:length], []).append(day)
    return [{"period": period, **means(group)} for period, group in groups.items()]


@mcp.tool(annotations=READ_ONLY)
def air_summary(city: str, start: str, end: str, group_by: Literal["day", "month"] = "month") -> dict[str, Any]:
    """Mean PM2.5 and PM10 of one Turkish province centre between two dates (both included), by day or month."""
    city = province(city)
    days = select(city, start, end)
    return {"city": city, "start": start, "end": end, **means(days),
            "rows": grouped(days, 7 if group_by == "month" else 10), **ABOUT}


@mcp.tool(annotations=READ_ONLY)
def compare_cities(cities: list[str], start: str, end: str) -> dict[str, Any]:
    """Compare mean PM2.5 and PM10 of two to four province centres, with their monthly values."""
    cities = list(dict.fromkeys(province(city) for city in cities))
    if not 2 <= len(cities) <= 4:
        raise ToolError("Give two to four different cities.")
    rows = []
    for city in cities:
        days = select(city, start, end)
        rows.append({"city": city, **means(days), "months": grouped(days, 7)})
    return {"start": start, "end": end, "rows": rows, **ABOUT}


@mcp.tool(annotations=READ_ONLY)
def air_map(start: str, end: str) -> dict[str, Any]:
    """PM2.5 and PM10 means of all 81 province centres, dirtiest first, with monthly PM2.5 for a map."""
    rows = []
    for city in CITIES:
        days = select(city, start, end)
        rows.append({"city": city, **means(days),
                     "monthly_pm2_5": [month["pm2_5_mean"] for month in grouped(days, 7)]})
    rows.sort(key=lambda row: row["pm2_5_mean"], reverse=True)
    months = [month["period"] for month in grouped(select(CITIES[0], start, end), 7)]
    return {"start": start, "end": end, "months": months, "rows": rows, **ABOUT}


if __name__ == "__main__":
    mcp.run()
