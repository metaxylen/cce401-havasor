"""From a Turkish question to MCP tool calls and a Turkish answer.

This is plain keyword matching, not language understanding: in HavaSor that job belongs to the
language model. To avoid answering a different question from the one asked, it works strictly:
every word must be a known word or a province, and the words together must form one of a few
question types. Anything else is refused.
"""

import asyncio
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from mcp import Client, StdioServerParameters

from names import CITIES, CITY_BY_KEY, fold, tidy

HERE = Path(__file__).parent
FIRST, LAST = "2025-12-01", "2026-11-30"
LONGEST = 300  # letters in a question
YEAR = "1 Aralık 2025 – 30 Kasım 2026"
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
EXAMPLES = [
    "Ankara'nın havası en çok hangi ay kirliydi?",
    "İstanbul mu daha kirli İzmir mi?",
    "Türkiye'nin en kirli şehri hangisi?",
    "Kışın en temiz hava hangi şehirdeydi?",
    "İstanbul'un havası yazın mı kışın mı daha kirli?",
]
CAN_ASK = "Bir ilin havasını, en kirli ya da en temiz ayını, yazla kışını, iki ili ya da en kirli ili sorabilirsiniz."

SUFFIXES = {"", "a", "e", "i", "u", "da", "de", "ta", "te", "ya", "ye", "yi", "yu", "in", "un", "nin", "nun",
            "daki", "deki", "taki", "teki", "dan", "den", "tan", "ten", "la", "le", "yla", "yle", "li", "lu",
            "nda", "nde", "ndaki", "ndeki", "ndan", "nden"}
ELSEWHERE = {"londra", "paris", "berlin", "roma", "atina", "moskova", "tokyo", "pekin", "delhi", "newyork",
             "dubai", "baku", "lefkosa", "kibris", "alanya", "bodrum", "gebze", "tarsus", "iskenderun",
             "inegol", "fethiye", "marmaris", "kadikoy", "besiktas", "cankaya", "avrupa", "dunya"}
# Ordinary words that look like a province with a suffix or a typo.
NOT_A_CITY = {"musun", "musunuz", "karsi", "konu", "konuda", "yorum", "borsa", "bursu", "siir", "mersi",
              "kalis", "aydan", "sirop", "kilit", "kilidi", "bura", "burada", "burda", "burasi", "havaya", "ayin",
              "denizi", "hata", "kahraman"}

# Every word the matcher understands, by the role it plays.
VOCABULARY = {
    "dirty": "kirli kirliydi kirlidir kirliymis kotu kotuydu kotudur",
    "clean": "temiz temizdi temizdir temizmis iyi iyiydi iyidir",
    "pollution": "kirlilik kirliligi kirliligin kirlilikte",
    "quality": "kalite kalitesi kalitesinin",
    "air": "hava havasi havasini havanin havayi havada partikul",
    "pm": "pm25 pm10",
    "superlative": "en",
    "less": "az",
    "low": "dusuk",
    "high": "yuksek",
    "more": "daha",
    "place": "sehir sehri sehrin sehirde sehirdeydi sehirler sehirleri il ili ilin ilde iller yer yeri yerde "
             "neresi neresinde neresiydi neresidir nerede nereler",
    "which": "hangi",
    "which_one": "hangisi hangisinde hangisiydi hangisidir hangileri",
    "time": "ay ayi ayda ayinda aylarda zaman",
    "versus": "karsilastir karsilastirin kiyasla yoksa arasinda gore karsi ile",
    "how_much": "kac",
    "filler": "cok mi mu miydi muydu midir mudur misin ne nasil nasildi acaba peki lutfen bana goster soyle bir bu "
              "yil yili yilin yilinda yilda boyunca ortalama ortalamasi degeri seviyesi miktari da de ise "
              "duzeyi olan oldu olmus vardi var ve merkezi",
}
ROLE = {word: role for role, words in VOCABULARY.items() for word in words.split()}
SEASONS = {  # first month, last month, how it reads before a sentence
    "kış": (12, 2, "Kışın"), "ilkbahar": (3, 5, "İlkbaharda"), "yaz": (6, 8, "Yazın"),
    "sonbahar": (9, 11, "Sonbaharda")}
SEASON_WORDS = {word: season for season, words in {
    "kış": "kis kisin kista kisi kislari kisa kistan",
    "yaz": "yaz yazin yazda yazi yazlari yaza yazdan",
    "ilkbahar": "ilkbahar ilkbaharda ilkbaharin ilkbahara ilkbahardan bahar baharda baharin bahara bahardan",
    "sonbahar": "sonbahar sonbaharda sonbaharin sonbahara sonbahardan"}.items() for word in words.split()}
REASONS = {  # a friendlier reason when an unknown word starts like one of these
    "Tahmin ya da anlık durum yok; elimde geçmiş bir yılın verisi var.":
        "yarin bugun simdi dun haftaya gelecek olacak tahmin",
    "Hava durumunu değil, yalnız hava kirliliğini (PM2.5 ve PM10) biliyorum.":
        "yagmur yagis yagacak sicak soguk derece ruzgar nem",
    "Neden ve sağlık sorularını cevaplayamıyorum.": "neden niye nicin saglik saglig astim maske kosu zarar",
}


class NotUnderstood(Exception):
    pass


@dataclass
class Question:
    intent: str  # "city", "month", "seasons", "compare", "ranking" or "country"
    cities: list[str]
    start: str = FIRST
    end: str = LAST
    period: str = YEAR
    when: str = ""  # "Kışın", "Ocak ayında": put before a headline that covers only part of the year
    wants: str = "worst"  # or "best"
    single_month: bool = False
    pm10: bool = False
    seasons: list[tuple[str, str, str]] = field(default_factory=list)  # (season, start, end)
    notes: list[str] = field(default_factory=list)


def one_typo(word: str, key: str) -> bool:
    """One letter missing, added, changed or swapped with its neighbour."""
    if abs(len(word) - len(key)) > 1 or word == key:
        return False
    i = 0
    while i < min(len(word), len(key)) and word[i] == key[i]:
        i += 1
    a, b = word[i:], key[i:]
    return a[1:] == b or a == b[1:] or a[1:] == b[1:] or (a[:2] == b[1::-1] and a[2:] == b[2:])


def match_city(stem: str, suffix: str | None) -> tuple[str | None, bool]:
    """Return (city, was_a_guess). `suffix` is what followed an apostrophe, or None."""
    if suffix is None and stem in NOT_A_CITY:  # "Muş'un" is a province, "musun" is not
        return None, False
    if suffix is None:
        splits = [(stem[:n], stem[n:]) for n in range(len(stem), max(2, len(stem) - 6), -1)]
    else:
        splits = [(stem, suffix)]
    splits = [(root, end) for root, end in splits if end in SUFFIXES]
    for root, _ in splits:
        if root in CITY_BY_KEY:
            return CITY_BY_KEY[root], False
    if suffix is None and any(root in NOT_A_CITY for root, _ in splits):  # "burada" is not a misspelt Bursa
        return None, False
    for root, _ in splits:  # careful guess: one typo, same first letter, longer names only
        close = {city for key, city in CITY_BY_KEY.items()
                 if len(key) >= 5 and len(root) >= 4 and key[0] == root[0] and one_typo(root, key)}
        if len(close) == 1:
            return close.pop(), True
    return None, False


def find_month(stem: str) -> int | None:
    for number, name in enumerate(MONTHS, 1):
        key = fold(name)
        if stem.startswith(key) and stem[len(key):] in {"", "ta", "da", "te", "de", "in", "un", "taki", "daki"}:
            return number
    return None


def capital(word: str) -> str:
    """First letter upper-case, the Turkish way: 'ilkbahar' becomes 'İlkbahar'."""
    return ("İ" if word[0] == "i" else word[0].upper()) + word[1:]


def month_range(first: int, last: int) -> tuple[str, str]:
    """Each month occurs once in the data: December is 2025, the others are 2026."""
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    year = lambda month: 2025 if month == 12 else 2026
    return f"{year(first)}-{first:02d}-01", f"{year(last)}-{last:02d}-{days[last - 1]}"


def read_words(text: str) -> tuple[set, list, list, list, set, list]:
    """Give every word a role, or refuse. Returns roles, cities, months, seasons, years, notes."""
    if len(text) > LONGEST:
        raise NotUnderstood(f"Soru çok uzun; en çok {LONGEST} harf yazabilirsiniz.")
    text = tidy(text)
    text = re.sub(r"(?i)pm\s*2[.,]5", "PM25", text)
    text = re.sub(r"(?i)pm\s*10", "PM10", text)
    folded = fold(text)
    roles, cities, months, seasons, years, notes = set(), [], [], [], set(), []
    previous = ""
    for match in re.finditer(r"([a-z0-9]+)(?:['’‘`´ʼ]([a-z]+))?", folded):
        stem, suffix = match.group(1), match.group(2)
        typed = text[match.start():match.end()]
        if stem == "musun" and "ş" in typed.lower():  # "Muşun" is the province, "musun" is not
            stem, suffix = "mus", "un"
        word = stem + (suffix or "")
        if previous == "bu" and not stem.startswith("yil"):
            raise NotUnderstood("“Bu ay” ya da “bu kış” diyemiyorsunuz; ayın ya da mevsimin adını yazın.")
        previous = word
        if word in ROLE:
            roles.add(ROLE[word])
        elif stem in {"turkiye"} or (suffix is None and re.fullmatch(r"turkiye(de|deki|nin|den|ye)?", word)):
            roles.add("turkey")
        elif re.fullmatch(r"20\d\d", stem):
            years.add(int(stem))
        elif word in SEASON_WORDS:
            if SEASON_WORDS[word] not in seasons:
                seasons.append(SEASON_WORDS[word])
        elif find_month(stem):
            months.append(find_month(stem))
        elif stem in ELSEWHERE or word in ELSEWHERE or (suffix is None and (word[:-2] in ELSEWHERE or word[:-3] in ELSEWHERE)):
            raise NotUnderstood(f"“{typed}” için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")
        else:
            city, guessed = match_city(stem, suffix)
            if city:
                if city not in cities:
                    cities.append(city)
                    if guessed:
                        notes.append(f"“{typed}” yazdığınızı {city} olarak anladım.")
                continue
            for reason, starts in REASONS.items():
                if word.startswith(tuple(starts.split())):
                    raise NotUnderstood(reason)
            if suffix:
                raise NotUnderstood(f"“{typed}” için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")
            raise NotUnderstood(f"“{typed}” kelimesini anlamadım, bu yüzden tahmin yürütmüyorum.")
    return roles, cities, months, seasons, years, notes


def which_end(roles: set) -> str | None:
    """Which end of the scale is asked for: "best" (clean), "worst" (dirty) or None."""
    has = roles.__contains__
    if has("clean") or has("dirty"):
        wants = "best" if has("clean") else "worst"
    elif has("quality") and (has("high") or has("low")):
        wants = "best" if has("high") else "worst"
    else:
        wants = "worst" if has("pollution") or has("pm") else None
    if (has("less") or has("low")) and not (has("quality") and has("low") and not has("clean") and not has("dirty")):
        wants = {"worst": "best", "best": "worst", None: None}[wants]
    return wants


def understand(text: str) -> Question:
    roles, cities, months, seasons, years, notes = read_words(text.strip())
    refuse = NotUnderstood("Bu soru türünü henüz cevaplayamıyorum.")
    if not roles and not cities:
        raise refuse

    has = roles.__contains__
    air = roles & {"dirty", "clean", "pollution", "quality", "air", "pm"}
    if not air and not (cities and not roles - {"filler"} and not months and not seasons):
        raise NotUnderstood("Soruda hava kirliliğiyle ilgili bir ifade bulamadım.")

    wants = which_end(roles)
    both = has("clean") and has("dirty")

    question = Question("city", cities, notes=notes, wants=wants or "worst", pm10="PM10" in text.upper().replace(" ", ""))

    # The part of the year.
    if len(months) > 1 or (months and seasons) or len(years) > 1 or years - {2025, 2026}:
        raise NotUnderstood("Aralık 2025 – Kasım 2026 içinden tek bir ay ya da mevsim sorabilirsiniz.")
    if years and (seasons or (months and (2025 if months[0] == 12 else 2026) not in years)):
        raise NotUnderstood("Aralık 2025 – Kasım 2026 içinden tek bir ay ya da mevsim sorabilirsiniz.")
    if months:
        question.start, question.end = month_range(months[0], months[0])
        question.period = f"{MONTHS[months[0] - 1]} {2025 if months[0] == 12 else 2026}"
        question.when, question.single_month = f"{MONTHS[months[0] - 1]} ayında", True
    elif len(seasons) == 1:
        first, last, question.when = SEASONS[seasons[0]]
        question.start, question.end = month_range(first, last)
        question.period = f"{capital(seasons[0])} ({MONTHS[first - 1]} – {MONTHS[last - 1]})"
    elif years == {2025}:
        question.start, question.end = month_range(12, 12)
        question.period, question.when, question.single_month = "Aralık 2025", "Aralık ayında", True
        question.notes.append("2025 yılından yalnız Aralık ayı var.")
    elif years == {2026}:
        question.start, question.end = "2026-01-01", LAST
        question.period, question.when = "Ocak – Kasım 2026", "2026 yılında"

    asks_month = has("time") and not months and not years
    if has("pm") and question.pm10 and (len(cities) != 1 or asks_month or len(seasons) > 1):
        raise NotUnderstood("Sıralama ve karşılaştırma PM2.5 ile yapılıyor; PM10'u tek bir il için sorabilirsiniz.")
    if has("how_much") and (len(cities) != 1 or roles & {"superlative", "more", "place", "which", "time"}):
        raise refuse

    if len(seasons) > 1:
        if len(seasons) != 2 or len(cities) != 1 or years or roles & {"time", "place", "superlative", "turkey"}:
            raise refuse
        question.intent = "seasons"
        question.seasons = [(name, *month_range(SEASONS[name][0], SEASONS[name][1])) for name in seasons]
    elif len(cities) > 1:
        if len(cities) > 4 or has("time") and not months or has("turkey"):
            raise refuse
        question.intent = "compare"
    elif cities:
        if roles & {"place", "more", "versus", "turkey"} or has("which_one") and not asks_month:
            raise refuse
        if asks_month:
            if not wants or both or months or question.pm10:
                raise refuse
            question.intent = "month"
        elif roles & {"superlative", "which"} or has("time") and not months:
            raise refuse
    else:
        if not has("superlative") or not wants or both or roles & {"more", "versus"}:
            raise NotUnderstood("Hangi ili sorduğunuzu ya da neyi aradığınızı anlayamadım.")
        if asks_month:
            if has("place"):
                raise refuse
            question.intent = "country"
        elif (has("place") or has("which_one")) and not (has("time") and not months):
            question.intent = "ranking"
        else:
            raise refuse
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
    """Start the MCP server, list its tools and call the ones this question needs.

    The last call is always the map of the whole year (for "play the year"). When the question covers
    part of the year, the call before it is the map of that part.
    """
    calls = []
    if question and question.intent in ("city", "month"):
        group = "day" if question.single_month else "month"
        calls.append(("air_summary", {"city": question.cities[0], "start": question.start,
                                      "end": question.end, "group_by": group}))
    elif question and question.intent == "seasons":
        calls += [("air_summary", {"city": question.cities[0], "start": start, "end": end, "group_by": "month"})
                  for _, start, end in question.seasons]
    elif question and question.intent == "compare":
        calls.append(("compare_cities", {"cities": question.cities, "start": question.start, "end": question.end}))
    if question and (question.start, question.end) != (FIRST, LAST):
        calls.append(("air_map", {"start": question.start, "end": question.end}))
    calls.append(("air_map", {"start": FIRST, "end": LAST}))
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


def answer(question: Question | None, result: dict) -> dict:
    """A headline, one big number and a short sentence, built only from what the tools returned."""
    calls = result["calls"]
    ranked = next(c for c in calls if c["name"] == "air_map")["result"]["rows"]  # the asked period
    reply = {"notes": question.notes if question else [], "pollutant": "PM2.5"}

    def say(headline: str, value: float, label: str, detail: str, **more) -> dict:
        return reply | {"headline": headline, "value": value, "big": number(value), "label": label,
                        "detail": detail} | more

    if question is None:
        top, bottom = ranked[0], ranked[-1]
        return say(f"En kirli hava {suffix(top['city'], 'loc')}", top["pm2_5_mean"], f"{top['city']}, bir yıl",
                   f"En temiz hava {suffix(bottom['city'], 'loc')}: {number(bottom['pm2_5_mean'])}.")

    when = question.when + " " if question.when else ""
    best = question.wants == "best"
    word = "temiz" if best else "kirli"

    if question.intent in ("city", "month"):
        data, city = calls[0]["result"], question.cities[0]
        position = 1 + [row["city"] for row in ranked].index(city)
        if question.intent == "month":
            key = lambda row: row["pm2_5_mean"]
            row = (min if best else max)(data["rows"], key=key)
            opposite = (max if best else min)(data["rows"], key=key)
            average = "Yıl ortalaması" if question.period == YEAR else f"{question.period} ortalaması"
            return say(f"{when}{suffix(city, 'loc')} en {word} ay {month_name(row['period'])}", row["pm2_5_mean"],
                       month_name(row["period"]),
                       f"{average} {number(data['pm2_5_mean'])}. En {'kirli' if best else 'temiz'} ay "
                       f"{month_name(opposite['period'])}: {number(opposite['pm2_5_mean'])}.", month=row["period"])
        span = question.when.replace("Kışın", "kış").replace("İlkbaharda", "ilkbahar").replace("Yazın", "yaz")
        span = span.replace("Sonbaharda", "sonbahar").replace("ayında", "ayı").replace("yılında", "").strip()
        head = f"{suffix(city, 'loc')} {span or 'bir yılın'} ortalaması"
        if question.pm10:
            return say(head, data["pm10_mean"], f"{city}, {question.period}",
                       f"PM2.5 ortalaması {number(data['pm2_5_mean'])}.", pollutant="PM10")
        who = (f"DSÖ yıllık kılavuz değerinin {number(data['pm2_5_mean'] / 5)} katı. " if question.period == YEAR else "")
        return say(head, data["pm2_5_mean"], f"{city}, {question.period}",
                   f"{who}Kirlilikte 81 il içinde {position}. sırada.")

    if question.intent == "seasons":
        city = question.cities[0]
        pairs = [(name, call["result"]["pm2_5_mean"]) for (name, _, _), call in zip(question.seasons, calls)]
        ordered = sorted(pairs, key=lambda p: p[1], reverse=not best)
        (first, value), (second, other) = ordered
        adverb = {"kış": "kışın", "yaz": "yazın", "ilkbahar": "ilkbaharda", "sonbahar": "sonbaharda"}[first]
        headline = f"{suffix(city, 'loc')} hava {adverb} daha {word}"
        if abs(value - other) < 0.3:
            headline = f"{suffix(city, 'loc')} iki mevsim neredeyse aynı"
        return say(headline, value, f"{city}, {first}", f"{capital(second)} ortalaması {number(other)}.")

    if question.intent == "compare":
        rows = sorted(calls[0]["result"]["rows"], key=lambda r: r["pm2_5_mean"], reverse=not best)
        first, second = rows[0], rows[1]
        gap = abs(first["pm2_5_mean"] - second["pm2_5_mean"])
        if gap < 0.3:
            headline = f"{when}{first['city']} ile {second['city']} neredeyse aynı"
        elif len(rows) == 2:
            headline = f"{when}{first['city']}, {suffix(second['city'], 'abl')} daha {word}"
        else:
            headline = f"{when}bu {'üç' if len(rows) == 3 else 'dört'} il içinde en {word} hava {suffix(first['city'], 'loc')}"
        detail = ", ".join(f"{suffix(r['city'], 'gen')} ortalaması {number(r['pm2_5_mean'])}" for r in rows[1:]) + "."
        return say(headline[0].upper() + headline[1:], first["pm2_5_mean"], first["city"], detail)

    if question.intent == "country":
        data = calls[-1]["result"]
        rows, months = data["rows"], data["months"]
        if question.period != YEAR:
            months = calls[0]["result"]["months"]
            rows = calls[0]["result"]["rows"]
        averages = [sum(r["monthly_pm2_5"][i] for r in rows) / len(rows) for i in range(len(months))]
        index = averages.index((min if best else max)(averages))
        return say(f"{when}Türkiye’de en {word} ay {month_name(months[index])}", averages[index], month_name(months[index]),
                   "81 il merkezinin ortalaması.", month=months[index], series=averages, months=months)

    order = ranked[::-1] if best else ranked
    top, last = order[0], order[-1]
    headline = f"{when}en {word} hava {suffix(top['city'], 'loc')}"
    return say(headline[0].upper() + headline[1:], top["pm2_5_mean"], f"{top['city']}, {question.period}",
               f"Ardından {order[1]['city']} {number(order[1]['pm2_5_mean'])} ve {order[2]['city']} "
               f"{number(order[2]['pm2_5_mean'])}. Listenin öbür ucu: {last['city']} {number(last['pm2_5_mean'])}.",
               focus=top["city"])
