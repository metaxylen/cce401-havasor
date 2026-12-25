"""Questions the matcher must answer in a given way or refuse.  Run: uv run python test_ask.py"""

import unicodedata

from ask import CITIES, EXAMPLES, NotUnderstood, answer, suffix, understand


def outcome(text: str) -> str:
    try:
        q = understand(text)
    except NotUnderstood:
        return "refuse"
    parts = [q.intent, q.wants if q.intent in ("month", "compare", "ranking", "country", "seasons") else "",
             "+".join(sorted(q.cities)), q.when]
    return " ".join(p for p in parts if p)


CASES = {
    EXAMPLES[0]: "month worst Ankara",
    EXAMPLES[1]: "compare worst İstanbul+İzmir",
    EXAMPLES[2]: "ranking worst",
    EXAMPLES[3]: "ranking best Kışın",
    EXAMPLES[4]: "seasons worst İstanbul",
    "Ocak ayında Erzurum'un havası nasıldı?": "city Erzurum Ocak ayında",
    # Once answered with the opposite.
    "Hava kalitesi en iyi şehir": "ranking best",
    "Ankara'nın havası en az hangi ay kirliydi?": "month best Ankara",
    "En az kirli şehir hangisi": "ranking best",
    "Hava kirliliği en az olan yer": "ranking best",
    # Once answered with an invented city.
    "Hangi şehirlerde hava kirliliği sınırı aşıyor": "refuse",
    "Hangi illerde DSÖ sınırı aşılmıyor hava": "refuse",
    "Batı illerinde hava": "refuse",
    # Two seasons.
    "İstanbul'un havası yazın mı kışın mı daha kirli?": "seasons worst İstanbul",
    "Kışın Ankara'nın havası yazdan kötü mü": "seasons worst Ankara",
    # Once answered as a different question.
    "En temiz hangi gün": "refuse",
    "En kirli hangi mevsimdi": "refuse",
    "Geçen yıla göre Ankara'nın havası": "refuse",
    "Türkiye ortalaması hava": "refuse",
    "Doğu illerinde hava temiz mi": "refuse",
    "Kaç ilde hava temiz": "refuse",
    "En kirli 10 il": "refuse",
    # Once refused without need.
    "Ankara'nın havası kötü mü iyi mi": "city Ankara",
    "İzmir": "city İzmir",
    "Muş'un havası nasıl": "city Muş",
    unicodedata.normalize("NFD", "İzmir'in havası"): "city İzmir",
    "i\u0307zmir'in havası": "city İzmir",  # what Python and JavaScript make of 'İZMİR' in lower case
    "Muşun havası nasıl": "city Muş",
    "Ankara`nın havası": "city Ankara",
    "Ankara'nın hava kirliliği düzeyi": "city Ankara",
    # Once answered about another province: Bursa, Hatay, Aydın, Karaman.
    "burada hava nasıl": "refuse",
    "buranın havası": "refuse",
    "Ankara'da havaya ne oldu": "refuse",
    "ayın havası nasıl": "refuse",
    "Kahraman Maraş'ın havası": "city Kahramanmaraş",
    "ŞANLI URFA hava": "city Şanlıurfa",
    "Afyon Maraş hangisi daha kirli": "compare worst Afyonkarahisar+Kahramanmaraş",
    "musun hava": "refuse",
    # Variations.
    "istanbul mu daha kirli izmir mi": "compare worst İstanbul+İzmir",
    "Ankra'nın havası en çok hangi ay kirliydi?": "month worst Ankara",
    "İzmir'de pm10 kaç": "city İzmir",
    "Konyada hava nasıl": "city Konya",
    "Hangi ay en kirliydi?": "country worst",
    "ankaranın en temiz ayı hangisi": "month best Ankara",
    "Londra'nın havası nasıl?": "refuse",
    "Alanya havası kirli mi": "refuse",
    "Yarın Ankara'da yağmur yağacak mı?": "refuse",
    "Ankara'da en iyi restoran hangisi?": "refuse",
    "Karadeniz'de en kirli şehir": "refuse",
    "15 Ocak'ta Ankara havası": "refuse",
    "geçen ay Ankara havası": "refuse",
    "Ankara temiz değil mi": "refuse",
    "PM10'u en yüksek il hangisi": "refuse",
    "konu hava": "refuse",
    "merhaba": "refuse",
}



def spring_and_summer() -> dict:
    """The answer for two seasons, from made-up tool results."""
    calls = [{"name": "air_summary", "result": {"pm2_5_mean": value}} for value in (20.0, 9.0)]
    question = understand("Ankara ilkbahar mı yaz mı daha temiz")
    return answer(question, {"calls": calls + [{"name": "air_map", "result": {"rows": []}}]})


def year_in_ankara() -> dict:
    data = {"pm2_5_mean": 18.7, "pm10_mean": 25.8}
    return answer(understand("Ankara'nın havası nasıl"), {"calls": [
        {"name": "air_summary", "result": data}, {"name": "air_map", "result": {"rows": [{"city": "Ankara"} | data]}}]})


def reason(text: str) -> str:
    try:
        understand(text)
    except NotUnderstood as error:
        return str(error)
    return ""


def wording() -> list[str]:
    """Turkish wording that was once wrong."""
    checks = {
        "every province is understood with 'in' and 'of'": all(
            outcome(f"{suffix(city, case)} hava") == f"city {city}" for city in CITIES for case in ("loc", "gen")),
        "and without the apostrophe": all(
            outcome(f"{suffix(city, case)} hava".replace("’", "")) == f"city {city}"
            for city in CITIES for case in ("loc", "gen")),
        "İlkbahar keeps its dot in the period": understand("İlkbaharda Ankara havası").period.startswith("İlkbahar"),
        "İlkbahar keeps its dot in the sentence": spring_and_summer()["detail"].startswith("İlkbahar"),
        # WHO publishes a guideline value, not a limit.
        "the WHO value is called a guideline": "DSÖ yıllık kılavuz değerinin 3,7 katı" in year_in_ankara()["detail"],
        # Once took hundreds of megabytes.
        "a very long question is refused for its length": "uzun" in reason("a" * 20000 + " hava"),
        "a health question gets the health reason": "sağlık" in reason("Ankara'da hava sağlığa zararlı mı"),
    }
    return [name for name, right in checks.items() if not right]


if __name__ == "__main__":
    wrong = {text: (outcome(text), expected) for text, expected in CASES.items() if outcome(text) != expected}
    for text, (got, expected) in wrong.items():
        print(f"WRONG  {text!r}: got {got!r}, expected {expected!r}")
    print(f"{len(CASES) - len(wrong)}/{len(CASES)} as expected")
    misworded = wording()
    for name in misworded:
        print(f"WRONG  {name}")
    raise SystemExit(bool(wrong or misworded))
