"""From a Turkish question to MCP tool calls and a Turkish answer.

This is plain keyword matching, not language understanding: in HavaSor that job belongs to the
language model. It handles the example questions and simple variations, and says so otherwise.
"""

import asyncio
import difflib
import json
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from mcp import Client, StdioServerParameters

HERE = Path(__file__).parent
CITIES = list(json.loads((HERE / "data/turkey.json").read_text(encoding="utf-8"))["provinces"])
FIRST, LAST = "2025-12-01", "2026-11-30"
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
EXAMPLES = [
    "Ankara'nın havası en çok hangi ay kirliydi?",
    "İstanbul mu daha kirli İzmir mi?",
    "Türkiye'nin en kirli şehri hangisi?",
    "Kışın en temiz hava hangi şehirdeydi?",
    "Ocak ayında Erzurum'un havası nasıldı?",
]


def fold(text: str) -> str:
    """Lower-case the Turkish way, then drop Turkish marks so 'İzmir' and 'izmir' match."""
    text = text.replace("I", "ı").replace("İ", "i").lower()
    return text.translate(str.maketrans("çğıöşüâî", "cgiosuai"))


CITY_BY_KEY = {fold(city): city for city in CITIES} | {
    "maras": "Kahramanmaraş", "urfa": "Şanlıurfa", "antep": "Gaziantep", "afyon": "Afyonkarahisar",
    "izmit": "Kocaeli", "antakya": "Hatay", "adapazari": "Sakarya", "icel": "Mersin"}
SUFFIXES = {"", "a", "e", "i", "u", "da", "de", "ta", "te", "ya", "ye", "yi", "yu", "in", "un", "nin", "nun",
            "daki", "deki", "taki", "teki", "dan", "den", "tan", "ten", "la", "le", "yla", "yle", "li", "lu"}
ELSEWHERE = {"londra", "paris", "berlin", "roma", "atina", "moskova", "tokyo", "pekin", "delhi", "newyork",
             "dubai", "baku", "lefkosa", "kibris", "alanya", "bodrum", "gebze", "tarsus", "iskenderun",
             "inegol", "fethiye", "marmaris", "kadikoy", "besiktas", "cankaya", "avrupa", "dunya"}
# Words that are never treated as a misspelled city.
COMMON = {"hava", "havasi", "havasini", "kirli", "kirliydi", "temiz", "temizdi", "daha", "hangi", "hangisi",
          "sehir", "sehri", "sehrin", "sehirde", "nasil", "nasildi", "karsi", "karsilastir", "ortalama",
          "kirlilik", "olan", "oldu", "yili", "yilin", "gore", "vardi", "miydi", "muydu", "mudur", "midir",
          "iller", "ilde", "ilin", "ayinda", "arasinda", "turkiye", "turkiyede", "turkiyenin"}


class NotUnderstood(Exception):
    pass


@dataclass
class Question:
    intent: str  # "city", "compare", "ranking" or "country"
    cities: list[str]
    start: str = FIRST
    end: str = LAST
    period: str = "1 Aralık 2025 – 30 Kasım 2026"
    wants: str = ""  # "worst", "best" or ""
    single_month: bool = False
    asks_month: bool = False
    pm10: bool = False
    notes: list[str] = field(default_factory=list)


def match_city(token: str) -> tuple[str | None, bool]:
    """Return (city, was_a_guess)."""
    for key, city in CITY_BY_KEY.items():
        if token.startswith(key) and token[len(key):] in SUFFIXES:
            return city, False
    if len(token) < 4 or token in COMMON or find_month(token) is not None:
        return None, False
    for length in range(len(token), 3, -1):
        if token[length:] not in SUFFIXES:
            continue
        close = difflib.get_close_matches(token[:length], CITY_BY_KEY, n=1, cutoff=0.8)
        if close:
            return CITY_BY_KEY[close[0]], True
    return None, False


def find_month(token: str) -> int | None:
    for number, name in enumerate(MONTHS, 1):
        key = fold(name)
        if token.startswith(key) and token[len(key):] in {"", "ta", "da", "te", "de", "in", "un", "taki", "daki"}:
            return number
    return None


def month_range(months: list[int]) -> tuple[str, str]:
    """Each month occurs once in the data: December is 2025, the others are 2026."""
    def first_day(month: int) -> str:
        return f"{2025 if month == 12 else 2026}-{month:02d}-01"

    days = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
    return first_day(months[0]), first_day(months[-1])[:8] + str(days[months[-1]])


def understand(text: str) -> Question:
    folded = fold(text.strip())
    tokens = re.findall(r"[a-z0-9]+", folded)
    words = set(tokens)
    if not tokens:
        raise NotUnderstood("Bir soru yazın.")

    unsupported = {
        "Tahmin ya da anlık durum yok; elimde geçmiş bir yılın verisi var.":
            r"\b(yarin\w*|bugun\w*|simdi\w*|su an\w*|dun|haftaya|gelecek\w*|olacak\w*|tahmin\w*)\b",
        "Bu ekran yalnız hava kirliliğini (PM2.5 ve PM10) cevaplıyor; hava durumunu değil.":
            r"\b(yagmur\w*|yagis\w*|kar yag\w*|sicak\w*|soguk\w*|derece\w*|ruzgar\w*|nem\w*)\b",
        "Neden ve sağlık sorularını cevaplayamıyorum; yalnız ölçüm değerlerini gösterebiliyorum.":
            r"\b(neden\w*|niye|nicin|saglik\w*|astim\w*|maske\w*|kosu\w*|zararli\w*)\b",
        "Bölge sorularını cevaplayamıyorum; bir il adı ya da bütün Türkiye'yi sorun.":
            r"\b(karadeniz\w*|akdeniz\w*|ege|egede\w*|marmara\w*|anadolu\w*|bolge\w*)\b",
        "Tek bir gün ya da “geçen ay” soramıyorsunuz; bir ayın ya da mevsimin adını yazın.":
            r"\b((gecen|son) (ay|hafta|gun)\w*|\d{1,2} (ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik))",
        "Olumsuz soruları anlayamıyorum; “en temiz” ya da “daha kirli” diye sorun.": r"\bdegil\w*",
    }
    for reason, pattern in unsupported.items():
        if re.search(pattern, folded):
            raise NotUnderstood(reason)

    cities, notes, months = [], [], []
    for token in tokens:
        month = find_month(token)
        if month:
            months.append(month)
            continue
        if token in ELSEWHERE or (token[:-2] in ELSEWHERE) or (token[:-3] in ELSEWHERE):
            name = next(w for w in re.findall(r"\w+", text) if fold(w) == token)
            raise NotUnderstood(f"“{name}” için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")
        city, guessed = match_city(token)
        if city and city not in cities:
            cities.append(city)
            if guessed:
                typed = next((w for w in re.findall(r"\w+", text) if fold(w) == token), token)
                notes.append(f"“{typed}” yazdığınızı {city} olarak anladım.")

    for stem in re.findall(r"(\w+)['’]\w+", text):
        key = fold(stem)
        if not match_city(key)[0] and find_month(key) is None and not re.match(r"pm|turkiye|dso|20\d\d|\d", key):
            raise NotUnderstood(f"“{stem}” için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")

    if not re.search(r"\b(hava\w*|kirli\w*|temiz\w*|pm ?2|pm ?10|partikul\w*|duman\w*)", folded):
        raise NotUnderstood("Soruda hava kirliliğiyle ilgili bir ifade bulamadım.")
    if len(cities) > 4:
        raise NotUnderstood("En fazla dört şehri karşılaştırabiliyorum.")
    if len(cities) < 2 and (len(words & {"mi", "mu"}) > 1 or "yoksa" in words or "karsilastir" in folded):
        raise NotUnderstood("Karşılaştırmadaki iki şehri de tanıyamadım.")

    question = Question("city", cities, notes=notes, pm10=bool(re.search(r"pm ?10", folded)))
    clean, dirty = re.search(r"\btemiz", folded), re.search(r"\bkirli", folded)
    if re.search(r"\baz (kirli|temiz)", folded):  # "en az kirli" means cleanest
        clean, dirty = dirty, clean
    question.wants = "best" if clean else "worst" if dirty else ""
    question.asks_month = bool(re.search(r"\b(ay|ayi|ayda|ayinda|aylar\w*|ne zaman)\b", folded))

    years = {int(y) for y in re.findall(r"\b(20\d\d)", folded)}
    if years - {2025, 2026}:
        raise NotUnderstood("Verim Aralık 2025 – Kasım 2026 arasını kapsıyor.")
    season = next((s for s, pattern in [
        ("kis", r"\bkis(in|\b)"), ("yaz", r"\byaz(in\b|\b| ayla)"),
        ("sonbahar", r"\bsonbahar"), ("ilkbahar", r"\b(ilk)?bahar")] if re.search(pattern, folded)), None)
    if len(set(months)) > 1:
        raise NotUnderstood("Şimdilik tek bir ay ya da mevsim sorabilirsiniz.")
    if months:
        month = months[0]
        year = 2025 if month == 12 else 2026
        if years and years != {year}:
            raise NotUnderstood("Verim Aralık 2025 – Kasım 2026 arasını kapsıyor.")
        question.start, question.end = month_range([month])
        question.period = f"{MONTHS[month - 1]} {year}"
        question.single_month = True
    elif season:
        first, last, question.period = {
            "kis": (12, 2, "Kış (Aralık 2025 – Şubat 2026)"),
            "ilkbahar": (3, 5, "İlkbahar (Mart – Mayıs 2026)"),
            "yaz": (6, 8, "Yaz (Haziran – Ağustos 2026)"),
            "sonbahar": (9, 11, "Sonbahar (Eylül – Kasım 2026)")}[season]
        question.start, question.end = month_range([first, last])
    elif years == {2025}:
        question.start, question.end = month_range([12])
        question.period, question.single_month = "Aralık 2025", True
        question.notes.append("2025 yılından yalnız Aralık ayı var.")

    if len(cities) >= 2:
        question.intent = "compare"
    elif not cities:
        if re.search(r"\b(hangi ay|ay hangi|hangi ayda)", folded):
            question.intent = "country"
        elif re.search(r"\b(sehir\w*|sehri\w*|il|ili|iller\w*|ilin|ilde|nere\w*|turkiye\w*)\b", folded):
            question.intent = "ranking"
        else:
            raise NotUnderstood("Hangi şehri sorduğunuzu anlayamadım.")
    if question.pm10:
        question.notes.append("Harita ve sıralama PM2.5'e göre; PM10 değeri cevapta ayrıca yazıyor.")
    return question


async def _call(calls: list[tuple[str, dict]]) -> dict:
    server = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")])
    async with Client(server) as client:
        tools = [tool.name for tool in (await client.list_tools()).tools]
        done = []
        for name, args in calls:
            started = time.perf_counter()
            reply = await client.call_tool(name, args)
            if reply.is_error:
                raise RuntimeError(reply.content[0].text)
            done.append({"name": name, "args": args, "ms": round((time.perf_counter() - started) * 1000),
                         "result": reply.structured_content})
        return {"protocol": client.protocol_version, "tools": tools, "calls": done}


def run_tools(question: Question | None) -> dict:
    """Start the MCP server, list its tools and call the ones this question needs."""
    start, end = (question.start, question.end) if question else (FIRST, LAST)
    calls = []
    if question and question.intent == "city":
        group = "day" if question.single_month else "month"
        calls.append(("air_summary", {"city": question.cities[0], "start": start, "end": end, "group_by": group}))
    elif question and question.intent == "compare":
        calls.append(("compare_cities", {"cities": question.cities, "start": start, "end": end}))
    calls.append(("air_map", {"start": start, "end": end}))
    return asyncio.run(_call(calls))


# Turkish wording -------------------------------------------------------------

def number(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def suffix(word: str, case: str) -> str:
    """Case suffix for a proper noun: 'loc' Ankara'da, 'abl' Sinop'tan, 'gen' İzmir'in."""
    plain = word.replace("I", "ı").replace("İ", "i").lower().replace("â", "a")
    vowel = next(c for c in reversed(plain) if c in "aeıioöuü")
    a = "a" if vowel in "aıou" else "e"
    if case == "gen":
        high = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}[vowel]
        return f"{word}’{'n' if plain[-1] in 'aeıioöuü' else ''}{high}n"
    d = "t" if plain[-1] in "fstkçşhp" else "d"
    return f"{word}’{d}{a}" + ("n" if case == "abl" else "")


def month_name(period: str) -> str:
    return f"{MONTHS[int(period[5:7]) - 1]} {period[:4]}"


def answer(question: Question, result: dict) -> dict:
    """A headline and a sentence built only from what the tools returned."""
    calls = {call["name"]: call["result"] for call in result["calls"]}
    ranked = calls["air_map"]["rows"]
    period = question.period

    def pm10(row):
        return f" PM10 ortalaması {number(row['pm10_mean'])} µg/m³." if question.pm10 else ""

    if question.intent == "city":
        data, city = calls["air_summary"], question.cities[0]
        position = 1 + [row["city"] for row in ranked].index(city)
        rank = f"81 il merkezi içinde kirlilikte {position}. sırada."
        if question.asks_month and not question.single_month:
            pick = min if question.wants == "best" else max
            other = max if question.wants == "best" else min
            row = pick(data["rows"], key=lambda r: r["pm2_5_mean"])
            opposite = other(data["rows"], key=lambda r: r["pm2_5_mean"])
            adjective, contrast = ("temiz", "En kirli ay") if question.wants == "best" else ("kirli", "En temiz ay")
            return {"headline": f"{suffix(city, 'loc')} havanın en {adjective} olduğu ay {month_name(row['period'])}.",
                    "detail": f"O ay PM2.5 ortalaması {number(row['pm2_5_mean'])} µg/m³; {period} ortalaması "
                              f"{number(data['pm2_5_mean'])}. {contrast} {month_name(opposite['period'])} "
                              f"({number(opposite['pm2_5_mean'])})." + pm10(row),
                    "value": row["pm2_5_mean"], "month": row["period"]}
        times = data["pm2_5_mean"] / 5
        who = "" if question.period != Question.period else (
            f" Dünya Sağlık Örgütü’nün yıllık sınırının (5) {number(times)} katı.")
        if question.pm10:
            headline = f"{suffix(city, 'loc')} PM10 ortalaması {number(data['pm10_mean'])} µg/m³."
            detail = f"{period}. PM2.5 ortalaması {number(data['pm2_5_mean'])}. {rank}"
        else:
            headline = f"{suffix(city, 'loc')} PM2.5 ortalaması {number(data['pm2_5_mean'])} µg/m³."
            detail = f"{period}.{who} {rank}"
        return {"headline": headline, "detail": detail, "value": data["pm2_5_mean"]}

    if question.intent == "compare":
        rows = sorted(calls["compare_cities"]["rows"], key=lambda r: r["pm2_5_mean"],
                      reverse=question.wants != "best")
        first, second = rows[0], rows[1]
        listed = ", ".join(f"{r['city']} {number(r['pm2_5_mean'])}" for r in rows)
        word = "temiz" if question.wants == "best" else "kirli"
        gap = abs(first["pm2_5_mean"] - second["pm2_5_mean"])
        if gap < 0.3:
            headline = f"{first['city']} ile {second['city']} neredeyse aynı."
        elif len(rows) == 2:
            headline = f"{first['city']}, {suffix(second['city'], 'abl')} daha {word}."
        else:
            headline = f"Bu şehirler içinde en {word} olanı {first['city']}."
        percent = round(gap / min(first["pm2_5_mean"], second["pm2_5_mean"]) * 100)
        difference = f" İlk ikisi arasındaki fark %{percent}." if gap >= 0.3 else ""
        extra = "".join(f" {r['city']} PM10: {number(r['pm10_mean'])}." for r in rows) if question.pm10 else ""
        return {"headline": headline, "detail": f"{period} PM2.5 ortalaması (µg/m³): {listed}.{difference}{extra}",
                "value": first["pm2_5_mean"]}

    if question.intent == "country":
        months = calls["air_map"]["months"]
        averages = [sum(r["monthly_pm2_5"][i] for r in ranked) / len(ranked) for i in range(len(months))]
        pick = min if question.wants == "best" else max
        index = averages.index(pick(averages))
        word = "temiz" if question.wants == "best" else "kirli"
        return {"headline": f"Türkiye genelinde en {word} ay {month_name(months[index])}.",
                "detail": f"81 il merkezinin PM2.5 ortalaması o ay {number(averages[index])} µg/m³.",
                "value": averages[index], "month": months[index], "series": averages}

    best = question.wants == "best"
    order = ranked[::-1] if best else ranked
    word = "temiz" if best else "kirli"
    others = ", ".join(f"{r['city']} {number(r['pm2_5_mean'])}" for r in order[1:4])
    last = order[-1]
    return {"headline": f"Havası en {word} il merkezi {order[0]['city']}.", "focus": order[0]["city"],
            "detail": f"{period} PM2.5 ortalaması {number(order[0]['pm2_5_mean'])} µg/m³. Ardından {others}. "
                      f"Listenin öbür ucunda {last['city']} ({number(last['pm2_5_mean'])})." + pm10(order[0]),
            "value": order[0]["pm2_5_mean"]}
