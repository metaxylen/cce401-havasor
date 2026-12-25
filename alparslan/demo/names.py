"""Province names, however they are written: shared by the MCP server and the question matcher."""

import json
import re
import unicodedata
from pathlib import Path

CITIES = list(json.loads((Path(__file__).parent / "data/turkey.json").read_text(encoding="utf-8"))["provinces"])


def tidy(text: str) -> str:
    """One code point per letter, and provinces written as two words ('Kahraman Maraş') joined."""
    # Python and JavaScript lower-case 'İ' to 'i' plus a separate dot, which NFC does not join.
    text = unicodedata.normalize("NFC", text).replace("i\u0307", "i")
    return re.sub(r"(?i)\b(kahraman(?=\s+mara[sş])|[sş]anl[ıi](?=\s+urfa)|gazi(?=\s+antep)|afyon(?=\s+karahisar))\s+",
                  r"\1", text)


def fold(text: str) -> str:
    """Lower-case the Turkish way, then drop Turkish marks so 'İzmir', 'Izmir' and 'izmir' match."""
    text = tidy(text).replace("I", "ı").replace("İ", "i").lower()
    return text.translate(str.maketrans("çğıöşüâî", "cgiosuai"))


CITY_BY_KEY = {fold(city): city for city in CITIES} | {
    "maras": "Kahramanmaraş", "urfa": "Şanlıurfa", "antep": "Gaziantep", "afyon": "Afyonkarahisar",
    "izmit": "Kocaeli", "antakya": "Hatay", "adapazari": "Sakarya", "icel": "Mersin"}
