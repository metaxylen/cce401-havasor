"""Rebuild data/ from the public sources. The demo does not need this: data/ is in the repo.

    uv run fetch_data.py path/to/ne_10m_admin_1_states_provinces.geojson

Outlines: Natural Earth (public domain). City coordinates: Open-Meteo geocoding (GeoNames, CC BY 4.0).
Air quality: Open-Meteo / CAMS European model (CC BY 4.0). Takes about five minutes because
Open-Meteo counts one year for one city as about 26 calls and allows 600 a minute.
"""

import csv
import gzip
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

START, END = "2025-12-01", "2026-11-30"
DATA = Path(__file__).parent / "data"
# Coordinates already used in research/data.md, kept so the numbers can be compared.
FIXED = {"Ankara": (39.93, 32.86), "İstanbul": (41.01, 28.98), "İzmir": (38.42, 27.14)}
# Provinces whose centre has another name.
CENTRES = {"Kocaeli": "İzmit", "Sakarya": "Adapazarı", "Hatay": "Antakya"}


def get(url, **params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=60) as response:
        return json.load(response)


def locate(name):
    if name in FIXED:
        return FIXED[name]
    wanted = CENTRES.get(name, name)
    found = get("https://geocoding-api.open-meteo.com/v1/search",
                name=wanted, count=20, countryCode="TR", language="tr").get("results", [])
    best = pick(wanted, found)
    return round(best["latitude"], 4), round(best["longitude"], 4)


def pick(wanted, found):
    """The most populous administrative centre, preferring a result with exactly this name."""
    named = [r for r in found if r["name"] == wanted] or found
    centres = [r for r in named if r.get("feature_code") in ("PPLA", "PPLC", "PPLA2")]
    return max(centres or named, key=lambda r: r.get("population", 0))


def simplify(points, tolerance):
    """Douglas-Peucker line simplification."""
    if len(points) < 3:
        return points
    (x1, y1), (x2, y2) = points[0], points[-1]
    length = math.hypot(x2 - x1, y2 - y1)
    best, index = 0, 0
    for i, (x, y) in enumerate(points[1:-1], 1):
        if length:
            distance = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / length
        else:
            distance = math.hypot(x - x1, y - y1)
        if distance > best:
            best, index = distance, i
    if best <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[: index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def outlines(source):
    features = [f for f in json.loads(Path(source).read_text())["features"]
                if f["properties"].get("adm0_a3") == "TUR"]
    squeeze = math.cos(math.radians(39))
    shapes = {}
    for feature in features:
        name = feature["properties"]["name_tr"].replace("â", "a")
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        shapes[name] = [[(lon * squeeze, -lat) for lon, lat in polygon[0]] for polygon in polygons]
    xs = [x for rings in shapes.values() for ring in rings for x, _ in ring]
    ys = [y for rings in shapes.values() for ring in rings for _, y in ring]
    scale = 1000 / (max(xs) - min(xs))
    result = {}
    for name, rings in shapes.items():
        parts, centre, biggest = [], None, 0
        for ring in rings:
            pts = [((x - min(xs)) * scale, (y - min(ys)) * scale) for x, y in ring]
            area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:]))) / 2
            if area < 3:
                continue
            half = len(pts) // 2
            slim = simplify(pts[: half + 1], 0.6)[:-1] + simplify(pts[half:], 0.6)
            parts.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in slim) + "Z")
            if area > biggest:
                biggest = area
                centre = (round(sum(p[0] for p in pts) / len(pts)), round(sum(p[1] for p in pts) / len(pts)))
        result[name] = {"path": "".join(parts), "x": centre[0], "y": centre[1]}
    return result, round((max(ys) - min(ys)) * scale)


def main():
    DATA.mkdir(exist_ok=True)
    provinces, height = outlines(sys.argv[1])
    assert len(provinces) == 81, len(provinces)
    rows = []
    for number, name in enumerate(sorted(provinces), 1):
        lat, lon = locate(name)
        provinces[name].update(lat=lat, lon=lon)
        for attempt in range(4):
            try:
                hourly = get("https://air-quality-api.open-meteo.com/v1/air-quality",
                             latitude=lat, longitude=lon, start_date=START, end_date=END,
                             hourly="pm2_5,pm10", timezone="Europe/Istanbul",
                             domains="cams_europe")["hourly"]
                break
            except OSError as error:
                print("retry", name, error, flush=True)
                time.sleep(70)
        else:
            raise SystemExit(f"could not fetch {name}")
        days = {}
        for stamp, fine, coarse in zip(hourly["time"], hourly["pm2_5"], hourly["pm10"]):
            day = days.setdefault(stamp[:10], [0.0, 0.0, 0])
            if fine is not None and coarse is not None:
                day[0] += fine
                day[1] += coarse
                day[2] += 1
        rows += [(name, date, round(a, 1), round(b, 1), hours) for date, (a, b, hours) in days.items()]
        print(number, name, lat, lon, len(days), flush=True)
        time.sleep(3)
    (DATA / "turkey.json").write_text(json.dumps(
        {"width": 1000, "height": height, "provinces": provinces}, ensure_ascii=False, separators=(",", ":")))
    with open(DATA / "air_daily.csv.gz", "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as zipped:
        lines = ["city,date,pm2_5_sum,pm10_sum,hours"] + [",".join(map(str, row)) for row in rows]
        zipped.write(("\n".join(lines) + "\n").encode())


if __name__ == "__main__":
    main()
