"""Each province's data must come from a point in that province.  Run: uv run python test_data.py"""

import json
import math
import re
from pathlib import Path

from fetch_data import pick

PROVINCES = json.loads((Path(__file__).parent / "data/turkey.json").read_text(encoding="utf-8"))["provinces"]
WEST, EAST, SOUTH, NORTH = 25.66, 44.82, 35.81, 42.11  # the ends of Turkey, used to place a point on the map
TOLERANCE = 10  # map units (the map is 1000 wide): coastal centres sit just outside the simplified outlines


def misplaced() -> list[str]:
    boxes = {name: [(float(x), float(y)) for x, y in re.findall(r"([\d.]+),([\d.]+)", p["path"])]
             for name, p in PROVINCES.items()}
    points = [point for ring in boxes.values() for point in ring]
    height = max(y for _, y in points)
    scale = 1000 / ((EAST - WEST) * math.cos(math.radians(39)))
    wrong = []
    for name, province in PROVINCES.items():
        x = (province["lon"] - WEST) * math.cos(math.radians(39)) * scale
        y = height * (NORTH - province["lat"]) / (NORTH - SOUTH)
        xs, ys = zip(*boxes[name])
        if not (min(xs) - TOLERANCE <= x <= max(xs) + TOLERANCE and min(ys) - TOLERANCE <= y <= max(ys) + TOLERANCE):
            wrong.append(name)
    return wrong


def test_pick() -> None:
    """The geocoder also returns longer names: 'Kars' matches Karşıyaka, which has more people."""
    found = [{"name": "Karşıyaka", "feature_code": "PPLA2", "population": 339624},
             {"name": "Kars", "feature_code": "PPLA", "population": 96915}]
    assert pick("Kars", found)["name"] == "Kars", pick("Kars", found)["name"]


if __name__ == "__main__":
    test_pick()
    wrong = misplaced()
    print(f"misplaced: {wrong}" if wrong else f"{len(PROVINCES)}/{len(PROVINCES)} provinces in place")
    raise SystemExit(bool(wrong))
