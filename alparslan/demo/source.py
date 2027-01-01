"""Where the three tools get their numbers: the stored demo file, or a DuckDB file.

Both give the same shape, {city: [(date, pm2_5_sum, pm10_sum, hours), ...]} with dates in order,
so server.py does not care which one it reads.

The DuckDB file is used only when HAVASOR_DB holds its path. İbrahim owns the real schema;
this is what my code ASSUMES until the team decides:

    CREATE TABLE air (city VARCHAR, time TIMESTAMP, pm2_5 DOUBLE, pm10 DOUBLE);

One row per city per hour, `time` is Türkiye local time without a zone, `city` is the Turkish
province name ('İstanbul'), values are in µg/m³ and a missing value is NULL.
"""

import csv
import gzip
import os
from functools import cache
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError

from names import CITIES

STORED = Path(__file__).parent / "data/air_daily.csv.gz"
Days = dict[str, list[tuple[str, float, float, int]]]
NUMBERS = ("DOUBLE", "FLOAT", "DECIMAL", "INTEGER", "BIGINT", "SMALLINT")

DAILY = """
    SELECT city, CAST(CAST(time AS DATE) AS VARCHAR) AS day,
           CAST(sum(pm2_5) AS DOUBLE), CAST(sum(pm10) AS DOUBLE), count(*)
    FROM air
    WHERE isfinite(CAST(pm2_5 AS DOUBLE)) AND isfinite(CAST(pm10 AS DOUBLE))  -- also drops NULL
    GROUP BY city, day
    ORDER BY city, day
"""
REPEATED = "SELECT city, time FROM air GROUP BY city, time HAVING count(*) > 1 LIMIT 1"


@cache
def read_stored() -> Days:
    days: Days = {}
    with gzip.open(STORED, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            days.setdefault(row["city"], []).append(
                (row["date"], float(row["pm2_5_sum"]), float(row["pm10_sum"]), int(row["hours"])))
    return days


def check_columns(found: dict[str, str]) -> None:
    for column, allowed in (("city", ("VARCHAR",)), ("time", ("TIMESTAMP",)), ("pm2_5", NUMBERS), ("pm10", NUMBERS)):
        kind = found.get(column, "missing")
        # "DECIMAL(9,2)" counts as DECIMAL; "TIMESTAMP WITH TIME ZONE" does not count as TIMESTAMP.
        if kind.split("(")[0] not in allowed:
            raise ToolError(f"The table 'air' needs the column {column!r} as {allowed[0]}; it is {kind}.")


def read_duckdb(path: str) -> Days:
    """Open read-only, read, close. Nothing is kept open, so the loader can write between questions."""
    # Imported here: in the team's setup duckdb is a separate group, and the stored file works without it.
    try:
        import duckdb
    except ImportError:
        raise ToolError("HAVASOR_DB is set, but the package duckdb is not installed.")
    try:
        with duckdb.connect(path, read_only=True) as db:
            check_columns(dict(db.execute(
                "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'air'").fetchall()))
            if db.execute(REPEATED).fetchone():
                raise ToolError("The table 'air' has the same city and hour more than once.")
            rows = db.execute(DAILY).fetchall()
    except duckdb.Error:
        raise ToolError("Could not read the database. It may be missing, or another program is writing to it.")
    days: Days = {}
    for city, day, pm2_5, pm10, hours in rows:
        if city not in CITIES:
            raise ToolError(f"The table 'air' has a city name I do not know: {str(city)[:40]!r}.")
        days.setdefault(city, []).append((day, pm2_5, pm10, hours))
    if not days:
        raise ToolError("The table 'air' has no usable rows.")
    return days


def load() -> Days:
    path = os.environ.get("HAVASOR_DB")
    return read_duckdb(path) if path else read_stored()
