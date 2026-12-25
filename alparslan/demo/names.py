"""Province names, however they are written: shared by the MCP server and the question matcher."""

import json
import unicodedata
from pathlib import Path

CITIES = list(json.loads((Path(__file__).parent / "data/turkey.json").read_text(encoding="utf-8"))["provinces"])


def fold(text: str) -> str:
    """Lower-case the Turkish way, then drop Turkish marks so 'İzmir', 'Izmir' and 'izmir' match."""
    text = unicodedata.normalize("NFC", text).replace("I", "ı").replace("İ", "i").lower()
    return text.translate(str.maketrans("çğıöşüâî", "cgiosuai"))


CITY_BY_KEY = {fold(city): city for city in CITIES} | {
    "maras": "Kahramanmaraş", "urfa": "Şanlıurfa", "antep": "Gaziantep", "afyon": "Afyonkarahisar",
    "izmit": "Kocaeli", "antakya": "Hatay", "adapazari": "Sakarya", "icel": "Mersin"}
