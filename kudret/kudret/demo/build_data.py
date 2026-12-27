"""Rebuild data/ (the screen does not need this: data/ is already in the folder).

    uv run python build_data.py AIR_DAILY_CSV_GZ NATURAL_EARTH_GEOJSON

1. data/monthly.csv        monthly and yearly PM2.5 and PM10 means of the 81 province centres
2. data/provinces.geojson  province outlines for the map
3. data/examples.json      the example answers, written from the numbers in 1

Input 1 is alparslan/demo/data/air_daily.csv.gz (Open-Meteo, CAMS European model).
Input 2 is ne_10m_admin_1_states_provinces.geojson from Natural Earth (public domain).
"""

import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).parent / "data"
START, END = "2025-12-01", "2026-11-30"
OPEN_METEO = {"title": "Open-Meteo, CAMS Avrupa modeli",
              "url": "https://open-meteo.com/en/docs/air-quality-api"}
WHO = {"title": "Dünya Sağlık Örgütü (DSÖ): hava kalitesi kılavuzu, soru ve cevaplar",
       "url": "https://www.who.int/news-room/questions-and-answers/item/who-global-air-quality-guidelines"}


def read_means(path):
    """Return {(city, month): (pm2_5, pm10)}. The month "year" is the mean of all hours of the year."""
    totals = defaultdict(lambda: [0, 0, 0])
    with gzip.open(path, "rt", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            fine, coarse, hours = float(row["pm2_5_sum"]), float(row["pm10_sum"]), int(row["hours"])
            for month in (row["date"][:7], "year"):
                total = totals[row["city"], month]
                total[0] += fine
                total[1] += coarse
                total[2] += hours
    return {key: (fine / hours, coarse / hours) for key, (fine, coarse, hours) in totals.items()}


def read_outlines(path):
    """Keep Turkey's provinces. Two decimals (about 1 km) is enough here and keeps shared borders shared."""
    features = []
    for feature in json.loads(Path(path).read_text(encoding="utf-8"))["features"]:
        if feature["properties"].get("adm0_a3") != "TUR":
            continue
        shape = feature["geometry"]
        polygons = shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]
        small = []
        for polygon in polygons:
            ring = []
            for lon, lat in polygon[0]:
                point = [round(lon, 2), round(lat, 2)]
                if not ring or ring[-1] != point:
                    ring.append(point)
            if len(ring) > 3:  # smaller ones are islands that shrank to a dot
                small.append([ring])
        features.append({"type": "Feature",
                         "properties": {"city": feature["properties"]["name_tr"].replace("â", "a")},
                         "geometry": {"type": "MultiPolygon", "coordinates": small}})
    return {"type": "FeatureCollection", "features": features}


def tr(value):
    return f"{value:.1f}".replace(".", ",")


def reply(answer, data=(), chart="none", sources=(OPEN_METEO,), status="ok"):
    numbers = {"unit": "µg/m³", "kind": "model estimate", "start": START, "end": END} if data else {}
    return {"status": status, "example": True, "answer": answer, "chart": chart, "data": list(data),
            **numbers, "sources": list(sources)}


def examples(means):
    names = sorted({month for _, month in means if month != "year"})
    years = {city: fine for (city, month), (fine, _) in means.items() if month == "year"}

    def series(city):
        return [{"label": month, "series": city, "value": round(means[city, month][0], 1)} for month in names]

    dirty, clean = sorted(("İstanbul", "İzmir"), key=years.get, reverse=True)
    ankara = sorted(series("Ankara"), key=lambda row: row["value"])
    ranking = sorted(years, key=years.get, reverse=True)
    month_names = {"2025-12": "Aralık 2025", "2026-01": "Ocak 2026", "2026-02": "Şubat 2026", "2026-03": "Mart 2026",
                   "2026-04": "Nisan 2026", "2026-05": "Mayıs 2026", "2026-06": "Haziran 2026",
                   "2026-07": "Temmuz 2026", "2026-08": "Ağustos 2026", "2026-09": "Eylül 2026",
                   "2026-10": "Ekim 2026", "2026-11": "Kasım 2026"}
    return {
        "İstanbul mu daha kirli, İzmir mi?": reply(
            f"**{dirty}** daha kirli. Bir yıllık PM2.5 ortalaması {dirty} için {tr(years[dirty])}, "
            f"{clean} için {tr(years[clean])} µg/m³.", series("İstanbul") + series("İzmir"), "line"),
        "Ankara'nın havası en çok hangi ay kirliydi?": reply(
            f"En kirli ay **{month_names[ankara[-1]['label']]}**: PM2.5 ortalaması {tr(ankara[-1]['value'])} µg/m³. "
            f"En temiz ay {month_names[ankara[0]['label']]}: {tr(ankara[0]['value'])} µg/m³.",
            series("Ankara"), "line"),
        "Türkiye'nin en kirli 10 ili hangisi?": reply(
            f"Bir yıllık PM2.5 ortalaması en yüksek il merkezi **{ranking[0]}** ({tr(years[ranking[0]])} µg/m³). "
            f"Ardından {ranking[1]} ve {ranking[2]} geliyor.",
            [{"label": city, "series": "PM2.5", "value": round(years[city], 1)} for city in ranking[:10]], "bar"),
        "PM2.5 nedir?": reply(
            "PM2.5, çapı 2,5 mikrometre ya da daha küçük olan havadaki parçacıklardır. Akciğerin derinlerine, "
            "hatta kana geçebilir. DSÖ'nün uzun süreli maruz kalma için kılavuz değeri 5 µg/m³'tür.",
            sources=[WHO]),
        "Yarın İstanbul'da hava nasıl olacak?": reply(
            "Bunu cevaplayamıyorum: elimde tahmin yok, yalnız Aralık 2025 – Kasım 2026 verisi var.",
            sources=[], status="refused"),
    }


def main():
    air, outlines = sys.argv[1:3]
    DATA.mkdir(exist_ok=True)
    means = read_means(air)
    with open(DATA / "monthly.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["city", "month", "pm2_5", "pm10"])
        writer.writerows([*key, round(fine, 1), round(coarse, 1)] for key, (fine, coarse) in sorted(means.items()))
    shapes = read_outlines(outlines)
    assert {f["properties"]["city"] for f in shapes["features"]} == {city for city, _ in means}, "names differ"
    (DATA / "provinces.geojson").write_text(
        json.dumps(shapes, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DATA / "examples.json").write_text(
        json.dumps(examples(means), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
