"""The adapter with made-up (mocked) Gemini output, then its calls sent to the real server.

Run: uv run python test_adapter.py      No API key, no network.
"""

import asyncio

from mcp import Client

from adapter import plan_call
from test_server import SERVER

YEAR = ("2025-12-01", "2026-11-30")


def gemini(city=None, time=None, intent="air_quality") -> dict:
    """The three fields Zehra's notebook asks Gemini for."""
    return {"city": city, "time": time, "intent": intent}


def summary(city, start, end, group_by="month"):
    return "air_summary", {"city": city, "start": start, "end": end, "group_by": group_by}


def compare(cities, start=YEAR[0], end=YEAR[1]):
    return "compare_cities", {"cities": cities, "start": start, "end": end}


# (question, mocked output, expected): a tool call, or "ask" / "refuse" with words the message must hold.
CASES = [
    # The Phase 3 examples.
    ("İstanbul mu daha kirli İzmir mi?", gemini(["İstanbul", "İzmir"]), compare(["İstanbul", "İzmir"])),
    ("İstanbul mu daha kirli İzmir mi?", gemini("İstanbul, İzmir"), compare(["İstanbul", "İzmir"])),
    ("Ankara'nın havası en çok hangi ay kirliydi?", gemini("Ankara", "hangi ay"), summary("Ankara", *YEAR)),
    ("Ankara'nın havası en çok hangi ay kirliydi?", gemini("Ankara"), summary("Ankara", *YEAR)),
    ("Astımım var, bugün koşuya çıkabilir miyim?", gemini(None, "bugün", "both"), ("refuse", "Sağlık")),
    ("Londra'nın havası nasıl?", gemini("Londra"), ("refuse", "Londra")),
    ("Yarın Ankara'nın havası nasıl?", gemini("Ankara", "yarın"), ("refuse", "gelecek")),
    ("Rüzgârlı günlerde hava daha mı temiz oluyor?", gemini(intent="weather"), ("refuse", "Hava durumu")),
    ("PM2.5 nedir ve sağlığı nasıl etkiler?", gemini(intent="unknown"), ("refuse", "Sağlık")),
    # The notebook's saved example.
    ("Türkiye'nin başkenti neresi?", gemini(intent="unknown"), ("refuse", "cevaplayamıyorum")),
    # The model forgot the time word: the question still stops it.
    ("Yarın Ankara'nın havası nasıl?", gemini("Ankara"), ("refuse", "gelecek")),
    ("Geçen ay Ankara'nın havası", gemini("Ankara"), ("ask", "Hangi dönemi")),
    ("Ocak ayında Ankara'nın havası", gemini("Ankara"), ("ask", "Hangi dönemi")),
    # The model lost the second city.
    ("İstanbul mu daha kirli İzmir mi?", gemini("İstanbul"), ("ask", "İzmir")),
    # Times.
    ("", gemini("Ankara", "Ocak ayında"), summary("Ankara", "2026-01-01", "2026-01-31", "day")),
    ("", gemini("Ankara", "Aralık'ta"), summary("Ankara", "2025-12-01", "2025-12-31", "day")),
    ("", gemini("Ankara", "Ocak 2026"), summary("Ankara", "2026-01-01", "2026-01-31", "day")),
    ("", gemini("Ankara", "kışın"), summary("Ankara", "2025-12-01", "2026-02-28")),
    ("", gemini("Ankara", "yaz aylarında"), summary("Ankara", "2026-06-01", "2026-08-31")),
    ("", gemini("Ankara", "2026"), summary("Ankara", "2026-01-01", "2026-11-30")),
    ("", gemini("Ankara", "2025"), summary("Ankara", "2025-12-01", "2025-12-31")),
    ("", gemini("Ankara", "2026-03-05"), summary("Ankara", "2026-03-05", "2026-03-05", "day")),
    ("", gemini("Ankara", "2026-03-01 - 2026-04-30"), summary("Ankara", "2026-03-01", "2026-04-30")),
    ("", gemini("izmir", None), summary("İzmir", *YEAR)),
    ("", gemini("Ankara'da", None), summary("Ankara", *YEAR)),
    # Words that cannot be resolved: ask, never guess.
    ("", gemini("Ankara", "geçen kış"), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", "son zamanlarda"), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", "bayramda"), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", "Ocak ve Şubat"), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", "15 Ocak"), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", "kış 2026"), ("ask", "iki yıla")),
    ("", gemini("Ankara", "2026-02-30"), ("ask", "takvimde yok")),
    ("", gemini("Ankara", "2026-05-01 - 2026-04-01"), ("ask", "sonra")),
    ("", gemini("Ankara", "yıl boyunca"), ("ask", "Hangi dönemi")),
    # Outside the data, including the future.
    ("", gemini("Ankara", "Aralık 2026"), ("refuse", "veri yok")),
    ("", gemini("Ankara", "2027"), ("refuse", "veri yok")),
    ("", gemini("Ankara", "2027-01-01"), ("refuse", "veri yok")),
    ("", gemini("Ankara", "Ocak 2025"), ("refuse", "veri yok")),
    # Cities.
    ("", gemini(), ("ask", "Hangi il")),
    ("", gemini([]), ("ask", "Hangi il")),
    ("", gemini("Ankra"), ("refuse", "Ankra")),
    ("", gemini(["Ankara", "Bursa", "Kars", "Van", "Muş"]), ("ask", "dört")),
    # Output that is not what was asked for.
    ("", gemini(5), ("ask", "anlayamadım")),
    ("", gemini(["Ankara", None]), ("ask", "anlayamadım")),
    ("", gemini("Ankara", 2026), ("ask", "Hangi dönemi")),
    ("", gemini("Ankara", intent="pollution"), ("ask", "anlayamadım")),
    ("", {}, ("ask", "anlayamadım")),
    ("", None, ("ask", "anlayamadım")),
    ("", [gemini("Ankara")], ("ask", "anlayamadım")),
    ("", "Sure! Here is the JSON", ("ask", "anlayamadım")),
]


def matches(plan: dict, expected: tuple) -> bool:
    kind, detail = expected
    if kind in ("ask", "refuse"):
        return plan["action"] == kind and detail in plan["message"]
    return plan["action"] == "call" and (plan["tool"], plan["arguments"]) == expected


async def problems() -> list[str]:
    found = []
    async with Client(SERVER) as client:
        for question, output, expected in CASES:
            plan = plan_call(output, question)
            if not matches(plan, expected):
                found.append(f"{question!r} {output}: got {plan}")
            elif plan["action"] == "call":  # every planned call must be one the server accepts
                reply = await client.call_tool(plan["tool"], plan["arguments"])
                if reply.is_error:
                    found.append(f"{question!r}: the server refused {plan}: {reply.content[0].text}")
    notes = plan_call(gemini("Ankara", intent="both"))["notes"]
    if not any("Hava durumu" in n for n in notes) or not any("Dönem yazmadığınız" in n for n in notes):
        found.append(f"notes missing: {notes}")
    if plan_call('{"city": "Ankara", "time": null, "intent": "air_quality"}')["action"] != "call":
        found.append("the JSON text form was not read")
    # A database with other dates, as the team's may have.
    two_years = plan_call(gemini("Ankara", "Ocak"), first="2025-01-01", last="2026-11-30")
    if (two_years["action"], two_years["message"]) != ("ask", "Hangi yılı soruyorsunuz?"):
        found.append(f"two Januaries: {two_years}")
    return found


if __name__ == "__main__":
    wrong = asyncio.run(problems())
    print("\n".join(f"WRONG  {line}" for line in wrong) or f"all {len(CASES)} adapter cases passed")
    raise SystemExit(bool(wrong))
