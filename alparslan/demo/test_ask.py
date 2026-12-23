"""Questions the matcher must answer in a given way or refuse.  Run: uv run python test_ask.py"""

from ask import EXAMPLES, NotUnderstood, understand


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

if __name__ == "__main__":
    wrong = {text: (outcome(text), expected) for text, expected in CASES.items() if outcome(text) != expected}
    for text, (got, expected) in wrong.items():
        print(f"WRONG  {text!r}: got {got!r}, expected {expected!r}")
    print(f"{len(CASES) - len(wrong)}/{len(CASES)} as expected")
    raise SystemExit(bool(wrong))
