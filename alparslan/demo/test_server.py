"""The MCP tools called as a client calls them, over stdio.  Run: uv run python test_server.py"""

import asyncio
import sys
import unicodedata
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).parent / "server.py")])
JANUARY = {"start": "2026-01-01", "end": "2026-01-31"}

# What a model may write for a province, and the name the answer must carry.
SPELLINGS = {
    "Ankara": "Ankara", "ankara": "Ankara", " Ankara ": "Ankara",
    "Istanbul": "İstanbul", "istanbul": "İstanbul", "ISTANBUL": "İstanbul", "İSTANBUL": "İstanbul",
    "Izmir": "İzmir", unicodedata.normalize("NFD", "İzmir"): "İzmir",
    "i\u0307zmir": "İzmir",  # 'İzmir'.lower() in Python and JavaScript
    "Kahraman Maraş": "Kahramanmaraş", "SANLI URFA": "Şanlıurfa", "gazi antep": "Gaziantep",
    "Isparta": "Isparta", "ISPARTA": "Isparta", "ısparta": "Isparta", "Igdir": "Iğdır", "IĞDIR": "Iğdır",
    "Hakkâri": "Hakkari", "Kırsehir": "Kırşehir", "Afyon": "Afyonkarahisar",
}
NOT_PROVINCES = ["", "Karşıyaka", "Ankra", "Londra", "Kahraman"]

# Arguments that must be refused, and words the reason must contain.
BAD_DATES = [
    # Once accepted, and December was silently left out of the mean.
    ("20251215", "2026-01-31", "YYYY-MM-DD"),
    ("2025-W50-1", "2026-01-31", "YYYY-MM-DD"),
    # Once refused for the wrong reason.
    ("2026-01-01", "20260131", "YYYY-MM-DD"),
    ("2026-02-01", "2026-01-31", "after"),
    ("2026-02-30", "2026-03-31", "YYYY-MM-DD"),
    ("2025-11-01", "2026-01-31", "2025-12-01 to 2026-11-30"),
    ("2026-11-01", "2026-12-24", "2025-12-01 to 2026-11-30"),
]


async def problems() -> list[str]:
    found = []

    def check(right: bool, what: str) -> None:
        if not right:
            found.append(what)

    async with Client(SERVER) as client:
        async def call(tool: str, **args):
            reply = await client.call_tool(tool, args)
            return (None, reply.content[0].text) if reply.is_error else (reply.structured_content, "")

        for tool in (await client.list_tools()).tools:
            check(tool.annotations is not None and tool.annotations.read_only_hint is True,
                  f"{tool.name} is not declared read-only")
        for written, city in SPELLINGS.items():
            data, error = await call("air_summary", city=written, **JANUARY)
            check(bool(data) and data["city"] == city, f"{written!r}: {error or data['city']}")
        for written in NOT_PROVINCES:
            data, error = await call("air_summary", city=written, **JANUARY)
            check("81 province names" in error, f"{written!r} was accepted")
        data, error = await call("air_summary", city="x" * 10000, **JANUARY)
        check(0 < len(error) < 300, "a long wrong name is repeated in full")
        for start, end, reason in BAD_DATES:
            data, error = await call("air_summary", city="Ankara", start=start, end=end)
            check(reason in error, f"{start} to {end}: {error or 'accepted'}")
        for cities in (["Izmir", "İzmir"], ["Ankara"], ["Ankara", "Bursa", "Kars", "Van", "Muş"]):
            data, error = await call("compare_cities", cities=cities, **JANUARY)
            check("two to four" in error, f"compare {cities}: {error or 'accepted'}")
        data, _ = await call("compare_cities", cities=["Istanbul", "Izmir"], **JANUARY)
        check(bool(data) and [r["city"] for r in data["rows"]] == ["İstanbul", "İzmir"], "compare Istanbul and Izmir")
        for tool, args in (("air_summary", {"city": "Ankara"}), ("air_map", {})):
            data, _ = await call(tool, **args, **JANUARY)
            check({"unit": "µg/m³", "kind": "model estimate", "time_zone": "Europe/Istanbul"}.items() <= data.items(),
                  f"{tool} does not state unit, kind and time zone")
        data, _ = await call("air_summary", city="Ankara", start="2025-12-01", end="2026-11-30")
        check((data["hours"], len(data["rows"]), round(data["pm2_5_mean"], 1)) == (8760, 12, 18.7), "Ankara, whole year")
    return found


if __name__ == "__main__":
    wrong = asyncio.run(problems())
    print("\n".join(f"WRONG  {line}" for line in wrong) or "all tool checks passed")
    raise SystemExit(bool(wrong))
