"""The same three tools reading a DuckDB file with the assumed `air` table.  Run: uv run python test_duckdb.py"""

import asyncio
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
from mcp import Client, StdioServerParameters

from source import read_stored
from test_server import SERVER

TABLE = "CREATE TABLE air (city VARCHAR, time TIMESTAMP, pm2_5 DOUBLE, pm10 DOUBLE)"
YEAR = {"start": "2025-12-01", "end": "2026-11-30"}


def make(path: Path, rows: list[tuple], table: str = TABLE) -> Path:
    path.unlink(missing_ok=True)
    with duckdb.connect(str(path)) as db:
        db.execute(table)
        if rows:
            db.executemany("INSERT INTO air VALUES (?, ?, ?, ?)", rows)
    return path


def hours(city: str, day: str, pm2_5, pm10, count: int = 24) -> list[tuple]:
    start = datetime.fromisoformat(day)
    return [(city, start + timedelta(hours=h), pm2_5, pm10) for h in range(count)]


def server(path) -> StdioServerParameters:
    return StdioServerParameters(command=SERVER.command, args=SERVER.args, env={"HAVASOR_DB": str(path)})


async def call(client, tool: str, **args):
    reply = await client.call_tool(tool, args)
    return (None, reply.content[0].text) if reply.is_error else (reply.structured_content, "")


def rounded(value):
    """For comparing answers: the last digit of a sum depends on the order of adding."""
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [rounded(item) for item in value]
    return round(value, 2) if isinstance(value, float) else value


async def same_as_stored(folder: Path) -> list[str]:
    """Fill the table from the demo's daily sums (24 equal hours a day): the answers must not change."""
    cities = ["Ankara", "İstanbul", "İzmir"]
    daily = [(c, datetime.fromisoformat(d) + timedelta(hours=h), a / 24, b / 24)
             for c in cities for d, a, b, n in read_stored()[c] for h in range(n)]
    path = folder / "copy.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(TABLE)
        # Loading 26,000 rows one by one is slow, so go through a CSV file.
        text = folder / "copy.csv"
        text.write_text("".join(f"{c},{t},{a!r},{b!r}\n" for c, t, a, b in daily), encoding="utf-8")
        db.execute(f"COPY air FROM '{text}' (HEADER false)")
    found = []
    calls = [("air_summary", {"city": "Ankara", **YEAR}),
             ("air_summary", {"city": "izmir", "start": "2026-01-01", "end": "2026-01-31", "group_by": "day"}),
             ("compare_cities", {"cities": cities, **YEAR})]
    async with Client(SERVER) as stored, Client(server(path)) as database:
        for tool, args in calls:
            (a, _), (b, error) = await call(stored, tool, **args), await call(database, tool, **args)
            if not b or rounded(a) != rounded(b):
                found.append(f"{tool} {args}: DuckDB differs from the stored file {error}")
        data, error = await call(database, "air_map", **YEAR)
        if not data or [r["city"] for r in data["rows"]] != ["İstanbul", "Ankara", "İzmir"]:
            found.append(f"air_map with three cities: {error or data['rows']}")
    return found


async def gaps(folder: Path) -> list[str]:
    """Missing values and missing days are left out, never counted as zero."""
    rows = (hours("Ankara", "2026-01-01", 10.0, 20.0, 12) + hours("Ankara", "2026-01-01T12:00", None, 20.0, 12)
            + hours("Ankara", "2026-03-01", float("nan"), 1.0) + hours("İzmir", "2026-03-01", 4.0, 8.0))
    path = make(folder / "gaps.duckdb", rows)
    found = []
    async with Client(server(path)) as client:
        data, error = await call(client, "air_summary", city="Ankara", start="2026-01-01", end="2026-01-01")
        if not data or (data["pm2_5_mean"], data["hours"], data["hours_expected"]) != (10.0, 12, 24):
            found.append(f"half a day of NULL: {error or data}")
        for tool, args, words in (
            ("air_summary", {"city": "Ankara", "start": "2026-02-01", "end": "2026-02-28"}, "No data for Ankara"),
            ("air_summary", {"city": "Ankara", "start": "2026-03-01", "end": "2026-03-01"}, "No data for Ankara"),
            ("air_summary", {"city": "Bursa", "start": "2026-01-01", "end": "2026-01-01"}, "in the database yet"),
            ("compare_cities", {"cities": ["Ankara", "İzmir"], "start": "2026-03-01", "end": "2026-03-01"},
             "No data for Ankara"),
            ("air_map", {"start": "2026-02-01", "end": "2026-02-28"}, "No data between"),
            ("air_summary", {"city": "Ankara", "start": "2027-01-01", "end": "2027-01-31"}, "Data covers"),
            ("air_summary", {"city": "Atlantis", "start": "2026-01-01", "end": "2026-01-01"}, "81 province names"),
        ):
            data, error = await call(client, tool, **args)
            if words not in error:
                found.append(f"{tool} {args}: {error or data}")
        data, error = await call(client, "air_map", start="2026-01-01", end="2026-03-01")
        if not data or (data["months"], {r["city"]: r["monthly_pm2_5"] for r in data["rows"]}) != (
                ["2026-01", "2026-03"], {"Ankara": [10.0, None], "İzmir": [None, 4.0]}):
            found.append(f"air_map with gaps: {error or data}")
        # Wrong types never reach the data.
        for tool, args in (("air_summary", {"city": 5, **YEAR}), ("air_summary", {"city": "Ankara", "start": 2026}),
                           ("air_summary", {"city": "Ankara", **YEAR, "group_by": "week"}),
                           ("compare_cities", {"cities": "Ankara", **YEAR}), ("air_map", {})):
            data, error = await call(client, tool, **args)
            if not error:
                found.append(f"{tool} {args} was accepted")
    return found


async def broken(folder: Path) -> list[str]:
    """A database that is not as assumed gives a clear reason, and is never changed."""
    one = hours("Ankara", "2026-01-01", 1.0, 2.0, 1)
    cases = {
        "Could not read": folder / "nothing.duckdb",
        "'time' as TIMESTAMP": make(folder / "text.duckdb", [], TABLE.replace("time TIMESTAMP", "time VARCHAR")),
        "WITH TIME ZONE": make(folder / "zone.duckdb", [], TABLE.replace("TIMESTAMP", "TIMESTAMPTZ")),
        "'city' as VARCHAR": make(folder / "table.duckdb", [], "CREATE TABLE other (x INTEGER)"),
        "more than once": make(folder / "twice.duckdb", one + one),
        "do not know: 'Istanbul'": make(folder / "name.duckdb", hours("Istanbul", "2026-01-01", 1.0, 2.0, 1)),
        "no usable rows": make(folder / "empty.duckdb", []),
    }
    found = []
    for words, path in cases.items():
        async with Client(server(path)) as client:
            data, error = await call(client, "air_map", **YEAR)
            if words not in error:
                found.append(f"{path.name}: {error or data}")
    if (folder / "nothing.duckdb").exists():
        found.append("a missing database file was created")
    return found


async def writer(folder: Path) -> list[str]:
    """DuckDB does not let a reader in while another program writes; after it closes, the next question works."""
    path = make(folder / "busy.duckdb", hours("Ankara", "2026-01-01", 1.0, 2.0))
    loader = subprocess.Popen(
        [sys.executable, "-c", "import duckdb,sys; db=duckdb.connect(sys.argv[1]); print(1,flush=True); input()",
         str(path)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    found = []
    async with Client(server(path)) as client:
        day = {"city": "Ankara", "start": "2026-01-01", "end": "2026-01-01"}
        try:
            loader.stdout.readline()
            data, error = await call(client, "air_summary", **day)
            if "another program is writing" not in error:
                found.append(f"while writing: {error or data}")
        finally:
            loader.communicate("\n")
        data, error = await call(client, "air_summary", **day)
        if not data:
            found.append(f"after writing: {error}")
        # The server must not keep the file open between questions.
        with duckdb.connect(str(path)) as db:
            db.executemany("INSERT INTO air VALUES (?, ?, ?, ?)", hours("Ankara", "2026-01-02", 3.0, 4.0))
        data, error = await call(client, "air_summary", **day | {"end": "2026-01-02"})
        if not data or data["pm2_5_mean"] != 2.0:
            found.append(f"new rows: {error or data}")
    return found


async def problems() -> list[str]:
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        return [line for part in (same_as_stored, gaps, broken, writer) for line in await part(folder)]


if __name__ == "__main__":
    wrong = asyncio.run(problems())
    print("\n".join(f"WRONG  {line}" for line in wrong) or "all DuckDB checks passed")
    raise SystemExit(bool(wrong))
