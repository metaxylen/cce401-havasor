"""HavaSor MCP server: three read-only tools (stdio).

The numbers come from data/air_daily.csv.gz, or from a DuckDB file if HAVASOR_DB is set (source.py).
"""

from datetime import date
from typing import Any, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from names import CITIES, CITY_BY_KEY, fold
from source import Days, load

ABOUT = {"unit": "µg/m³", "source": "Open-Meteo, CAMS European model", "kind": "model estimate",
         "time_zone": "Europe/Istanbul"}
READ_ONLY = ToolAnnotations(read_only_hint=True)

mcp = MCPServer("havasor-air")


def province(name: str, data: Days) -> str:
    """The province's name as the data has it, so 'Istanbul' and 'izmir' also work. Typos are not guessed."""
    city = CITY_BY_KEY.get(fold(name.strip()))
    if city is None:
        raise ToolError(f"No data for {name[:40]!r}. Use one of the 81 province names, e.g. 'Ankara', 'İzmir'.")
    if city not in data:
        raise ToolError(f"No data for {city!r} in the database yet.")
    return city


def check_dates(start: str, end: str, data: Days) -> None:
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
    first = min(days[0][0] for days in data.values())
    last = max(days[-1][0] for days in data.values())
    if not first <= start <= end <= last:
        raise ToolError(f"Data covers {first} to {last}.")


def within(data: Days, city: str, start: str, end: str) -> list[tuple[str, float, float, int]]:
    """The city's days in the period. Empty if there is not a single measured hour."""
    days = [day for day in data[city] if start <= day[0] <= end]
    return days if sum(day[3] for day in days) else []


def select(data: Days, city: str, start: str, end: str) -> list[tuple[str, float, float, int]]:
    check_dates(start, end, data)
    days = within(data, city, start, end)
    if not days:
        raise ToolError(f"No data for {city} between {start} and {end}.")
    return days


def hours_expected(start: str, end: str) -> int:
    """How many hours a complete answer would use (Türkiye has no daylight saving time)."""
    return 24 * ((date.fromisoformat(end) - date.fromisoformat(start)).days + 1)


def means(days: list[tuple[str, float, float, int]]) -> dict[str, Any]:
    hours = sum(day[3] for day in days)
    # Five digits, because a screen rounds again: 18.4503 once became 18.450 and then 18.4 instead of 18.5.
    return {"pm2_5_mean": round(sum(d[1] for d in days) / hours, 5) if hours else None,
            "pm10_mean": round(sum(d[2] for d in days) / hours, 5) if hours else None,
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
    data = load()
    city = province(city, data)
    days = select(data, city, start, end)
    return {"city": city, "start": start, "end": end, **means(days), "hours_expected": hours_expected(start, end),
            "rows": grouped(days, 7 if group_by == "month" else 10), **ABOUT}


@mcp.tool(annotations=READ_ONLY)
def compare_cities(cities: list[str], start: str, end: str) -> dict[str, Any]:
    """Compare mean PM2.5 and PM10 of two to four province centres, with their monthly values."""
    data = load()
    cities = list(dict.fromkeys(province(city, data) for city in cities))
    if not 2 <= len(cities) <= 4:
        raise ToolError("Give two to four different cities.")
    rows = []
    for city in cities:
        days = select(data, city, start, end)
        rows.append({"city": city, **means(days), "months": grouped(days, 7)})
    return {"start": start, "end": end, "hours_expected": hours_expected(start, end), "rows": rows, **ABOUT}


@mcp.tool(annotations=READ_ONLY)
def air_map(start: str, end: str) -> dict[str, Any]:
    """PM2.5 and PM10 means of the province centres with data, dirtiest first, with monthly PM2.5 for a map."""
    data = load()
    check_dates(start, end, data)
    found = {city: days for city in CITIES if city in data and (days := within(data, city, start, end))}
    if not found:
        raise ToolError(f"No data between {start} and {end}.")
    months = sorted({day[0][:7] for days in found.values() for day in days})
    rows = []
    for city, days in found.items():
        monthly = {month["period"]: month["pm2_5_mean"] for month in grouped(days, 7)}
        rows.append({"city": city, **means(days), "monthly_pm2_5": [monthly.get(month) for month in months]})
    rows.sort(key=lambda row: row["pm2_5_mean"], reverse=True)
    return {"start": start, "end": end, "hours_expected": hours_expected(start, end), "months": months,
            "rows": rows, **ABOUT}


if __name__ == "__main__":
    mcp.run()
