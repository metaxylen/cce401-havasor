"""Each province's data must come from a point in that province.  Run: uv run python test_data.py"""

import json
import math
import re
from pathlib import Path

from fetch_data import pick

PROVINCES = json.loads((Path(__file__).parent / "data/turkey.json").read_text(encoding="utf-8"))["provinces"]
WEST, EAST, SOUTH, NORTH = 25.66, 44.82, 35.81, 42.11  # the ends of Turkey, used to place a point on the map
TOLERANCE = 2  # map units (the map is 1000 wide): coastal centres sit just outside the simplified outlines
RINGS = {name: [[(float(x), float(y)) for x, y in re.findall(r"([\d.]+),([\d.]+)", part)]
                for part in province["path"].split("M") if part]
         for name, province in PROVINCES.items()}
HEIGHT = max(y for rings in RINGS.values() for ring in rings for _, y in ring)
SCALE = 1000 / ((EAST - WEST) * math.cos(math.radians(39)))


def in_province(name: str, lat: float, lon: float) -> bool:
    """Inside the province's outline, or within TOLERANCE of it."""
    x = (lon - WEST) * math.cos(math.radians(39)) * SCALE
    y = HEIGHT * (NORTH - lat) / (NORTH - SOUTH)
    inside, distance = False, math.inf
    for ring in RINGS[name]:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                inside = not inside
            dx, dy = x2 - x1, y2 - y1
            along = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy or 1)))
            distance = min(distance, math.hypot(x - x1 - along * dx, y - y1 - along * dy))
    return inside or distance <= TOLERANCE


def misplaced() -> list[str]:
    return [name for name, p in PROVINCES.items() if not in_province(name, p["lat"], p["lon"])]


def test_neighbours_rejected() -> None:
    """No other province's centre may pass, or a mix-up between neighbours would go unnoticed."""
    passed = [f"{other} as {name}" for name in PROVINCES for other, p in PROVINCES.items()
              if other != name and in_province(name, p["lat"], p["lon"])]
    assert not passed, f"{len(passed)} wrong placements accepted, e.g. {passed[:3]}"


def test_pick() -> None:
    """The geocoder also returns longer names: 'Kars' matches Karşıyaka, which has more people."""
    found = [{"name": "Karşıyaka", "feature_code": "PPLA2", "population": 339624},
             {"name": "Kars", "feature_code": "PPLA", "population": 96915}]
    assert pick("Kars", found)["name"] == "Kars", pick("Kars", found)["name"]


if __name__ == "__main__":
    test_pick()
    test_neighbours_rejected()
    wrong = misplaced()
    print(f"misplaced: {wrong}" if wrong else f"{len(PROVINCES)}/{len(PROVINCES)} provinces in place")
    raise SystemExit(bool(wrong))
