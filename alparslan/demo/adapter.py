"""From the language module's output to one MCP tool call.

Input: what Zehra's notebook returns, {"city": ..., "time": ..., "intent": ...}, and the question itself.
Output: exactly one of

    {"action": "call",   "tool": name, "arguments": {...}, "notes": [...]}
    {"action": "ask",    "message": a question back to the user, in Turkish}
    {"action": "refuse", "message": why we cannot answer, in Turkish}

The rule: never guess. A word we do not understand becomes a question back.
No AI and no network here, so it is tested without an API key.
"""

import calendar
import json
import re
from datetime import date

from ask import FIRST, LAST, ROLE, SEASON_WORDS, SEASONS, find_month, match_city
from names import CITY_BY_KEY, fold, tidy

INTENTS = ("weather", "air_quality", "both", "unknown")
FILLER = {"ay", "ayi", "ayda", "ayinda", "aylari", "aylarinda", "boyunca", "yil", "yili", "yilinda",
          "mevsimi", "mevsiminde"}
AGAIN = "Sorunuzu tam anlayamadım. İli ve dönemi yazarak tekrar sorar mısınız?"
WHICH_TIME = "Hangi dönemi soruyorsunuz? Bir ay (Ocak 2026), bir mevsim (kış) ya da bir yıl yazabilirsiniz."


class Stop(Exception):
    def __init__(self, action: str, message: str):
        super().__init__(message)
        self.action, self.message = action, message


def words_of(text: str) -> list[str]:
    """Folded words without what follows an apostrophe: "Ocak'ta" gives "ocak"."""
    return re.findall(r"([a-z0-9]+)(?:['’][a-z]+)?", fold(text))


def check_words(words: list[str]) -> None:
    """Words that rule an answer out, wherever they stand. A safety net in case the model drops them."""
    for number, word in enumerate(words):
        if word.startswith(("astim", "saglik", "saglig", "maske", "kosuy", "kosab")) or word in ("kosu", "kosmak"):
            raise Stop("refuse", "Sağlık sorularını cevaplayamıyorum; ben doktor değilim.")
        if word.startswith(("yarin", "bugun", "gelecek")) or word == "simdi":
            raise Stop("refuse", "Bugün, şimdi ya da gelecek için veri yok; elimde yalnız geçmiş veriler var.")
        if word in ("neden", "niye", "nicin", "gun", "gunu", "gunler") or word.startswith(("ilce", "mahalle", "saat", "sinir")):
            raise Stop("refuse", "Bu soru türünü henüz cevaplayamıyorum; illerin aylık ve yıllık ortalamalarını biliyorum.")
        if word.startswith("degil"):  # "Hangisi kirli değil?" would be answered the wrong way round
            raise Stop("ask", AGAIN)
        after = words[number + 1] if number + 1 < len(words) else ""
        if word in ("dun", "gecen", "son") or (word == "bu" and after.startswith(("ay", "yil", "hafta", "kis", "yaz"))):
            raise Stop("ask", WHICH_TIME)


def about_all(words: list[str]) -> bool:
    """"En kirli il hangisi?" or "Hangi ay en kirliydi?": a question about every province at once.

    Every word must be known: "Karadeniz'de en kirli il" or "Avrupa'nın en kirli şehri" is another question.
    """
    roles = {ROLE.get(word) for word in words}
    known = all(word in ROLE or word in FILLER or word.startswith("turkiye") or word.isdigit() or names_a_period([word])
                for word in words)
    return (known and "superlative" in roles and bool(roles & {"dirty", "clean", "pollution"})
            and bool(roles & {"place", "which_one", "time"}))


def read_cities(value, question: str) -> list[str]:
    """The model may give one name, a list, or 'İstanbul ve İzmir' in one string. Empty means every province."""
    if value is None:
        value = []
    if isinstance(value, str):
        value = re.split(r",|/|&|\bve\b|\bile\b", tidy(value))
    if not isinstance(value, list) or not all(isinstance(name, str) for name in value):
        raise Stop("ask", AGAIN)
    cities = []
    for name in value:
        name = re.split(r"['’]", name)[0].strip()
        if not name or fold(name) == "turkiye":
            continue
        city = CITY_BY_KEY.get(fold(name))
        if city is None:
            raise Stop("refuse", f"“{name[:40]}” için veri yok. Yalnız Türkiye'nin 81 il merkezi var.")
        if city not in cities:
            cities.append(city)

    # A province in the question that the model left out would give an answer to another question.
    named = []
    for stem, suffix in re.findall(r"([a-z0-9]+)(?:['’]([a-z]+))?", fold(question)):
        city, guessed = match_city(stem, suffix or None)
        if city and not guessed:
            named.append(city)
    missed = [city for city in dict.fromkeys(named) if city not in cities]
    if missed:
        raise Stop("ask", f"Hangi illeri soruyorsunuz? Soruda {', '.join(dict.fromkeys(named))} gördüm.")
    if not cities and not about_all(words_of(question)):
        raise Stop("ask", "Hangi il için soruyorsunuz?")
    if len(cities) > 4:
        raise Stop("ask", "En çok dört ili karşılaştırabiliyorum. Hangileri olsun?")
    return cities


def windows(first_month: int, last_month: int, first: str, last: str) -> list[tuple[str, str]]:
    """Every (start, end) of these months that the data touches. A winter runs over New Year."""
    found = []
    for year in range(int(first[:4]) - 1, int(last[:4]) + 1):
        end_year = year + (last_month < first_month)
        start = date(year, first_month, 1).isoformat()
        end = date(end_year, last_month, calendar.monthrange(end_year, last_month)[1]).isoformat()
        if start <= last and end >= first:
            found.append((start, end))
    return found


def one_window(found: list[tuple[str, str]], first: str, last: str, notes: list[str]) -> tuple[str, str]:
    if not found:
        raise Stop("refuse", f"Bu dönem için veri yok. Elimde {first} ile {last} arası var.")
    if len(found) > 1:
        raise Stop("ask", "Hangi yılı soruyorsunuz?")
    start, end = found[0]
    if start < first or end > last:
        start, end = max(start, first), min(end, last)
        notes.append(f"Bu dönemin yalnız {start} – {end} arası veride var.")
    return start, end


def names_a_period(words: list[str]) -> bool:
    return any(word in SEASON_WORDS or find_month(word) or re.fullmatch(r"20\d\d", word) for word in words)


def read_time(value, first: str, last: str, notes: list[str]) -> tuple[str, str, bool]:
    """(start, end, is_one_month) for a time written in words or as ISO dates."""
    if value is None or (isinstance(value, str) and not value.strip()):
        notes.append(f"Dönem yazmadığınız için bütün veriyi kullandım: {first} – {last}.")
        return first, last, False
    if not isinstance(value, str) or len(value) > 60:
        raise Stop("ask", WHICH_TIME)

    iso = re.fullmatch(r"\s*(\d{4}-\d\d-\d\d)(?:\s*(?:-|–|/|to|ile|,)\s*(\d{4}-\d\d-\d\d))?\s*", value)
    if iso:
        start, end = iso[1], iso[2] or iso[1]
        try:
            date.fromisoformat(start), date.fromisoformat(end)
        except ValueError:
            raise Stop("ask", "Bu tarih takvimde yok. Hangi tarihi soruyorsunuz?")
        if start > end:
            raise Stop("ask", "Başlangıç tarihi bitişten sonra. Hangi aralığı soruyorsunuz?")
        if start < first or end > last:
            raise Stop("refuse", f"Bu dönem için veri yok. Elimde {first} ile {last} arası var.")
        return start, end, start[:7] == end[:7]

    words = words_of(value)
    check_words(words)
    if {"hangi", "ay"} <= set(words) <= {"hangi", "ay", "en", "cok"}:  # "which month": look at all of them
        notes.append(f"Bütün ayları karşılaştırdım: {first} – {last}.")
        return first, last, False
    months, seasons, years = [], [], []
    for word in words:
        if re.fullmatch(r"20\d\d", word):
            years.append(int(word))
        elif word in SEASON_WORDS:
            seasons.append(SEASON_WORDS[word])
        elif find_month(word):
            months.append(find_month(word))
        elif word not in FILLER:
            raise Stop("ask", WHICH_TIME)
    if len(months) + len(seasons) > 1 or len(years) > 1 or not (months or seasons or years):
        raise Stop("ask", WHICH_TIME)

    if months:
        found = windows(months[0], months[0], first, last)
        if years:
            found = [window for window in found if int(window[0][:4]) == years[0]]
    elif seasons:
        first_month, last_month, _ = SEASONS[seasons[0]]
        found = windows(first_month, last_month, first, last)
        if years and first_month > last_month:
            raise Stop("ask", "Kış iki yıla yayılıyor. Yalnız “kışın” diye ya da bir ay yazarak sorar mısınız?")
        if years:
            found = [window for window in found if int(window[0][:4]) == years[0]]
    else:
        found = windows(1, 12, first, last)
        found = [window for window in found if int(window[0][:4]) == years[0]]
    start, end = one_window(found, first, last, notes)
    return start, end, bool(months)


def plan_call(understood, question: str = "", first: str = FIRST, last: str = LAST) -> dict:
    """`first` and `last` are the first and last day the data has."""
    try:
        if isinstance(understood, str):
            try:
                understood = json.loads(understood)
            except json.JSONDecodeError:
                raise Stop("ask", AGAIN)
        if not isinstance(understood, dict):
            raise Stop("ask", AGAIN)
        check_words(words_of(question))
        intent = understood.get("intent")
        if intent not in INTENTS:
            raise Stop("ask", AGAIN)
        if intent == "unknown":
            raise Stop("refuse", "Bunu cevaplayamıyorum. İllerin geçmiş hava kirliliğini (PM2.5, PM10) sorabilirsiniz.")
        if intent == "weather":
            raise Stop("refuse", "Hava durumu henüz yok; yalnız hava kirliliğini biliyorum.")

        notes = ["Hava durumu henüz yok; yalnız hava kirliliğini cevaplıyorum."] if intent == "both" else []
        cities = read_cities(understood.get("city"), question)
        time = understood.get("time")
        if time in (None, "") and names_a_period(words_of(question)):
            raise Stop("ask", WHICH_TIME)  # the question has a time word that the model left out
        start, end, one_month = read_time(time, first, last, notes)
        if not cities:
            tool, arguments = "air_map", {"start": start, "end": end}
        elif len(cities) == 1:
            tool = "air_summary"
            arguments = {"city": cities[0], "start": start, "end": end, "group_by": "day" if one_month else "month"}
        else:
            tool, arguments = "compare_cities", {"cities": cities, "start": start, "end": end}
        return {"action": "call", "tool": tool, "arguments": arguments, "notes": notes}
    except Stop as stop:
        return {"action": stop.action, "message": stop.message}
