"""Checks one computer's HavaSor setup. Run from the main folder of the repository:
uv run --locked --project abdullah/setup python abdullah/setup/check.py

It answers two questions:
1. Do the installed packages have the versions written in uv.lock?
2. Can this setup read the stored air data and get the numbers the team already knows?
"""

import csv
import gzip
import platform
import re
import sys
import tomllib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.parents[1] / "alparslan" / "demo" / "data" / "air_daily.csv.gz"
# Year means of PM2.5 (µg/m³) in the team's Phase 3 document.
KNOWN = {"Ankara": 18.7, "İstanbul": 21.3, "İzmir": 16.7}


def name_of(requirement):
    """'streamlit==1.69.0' -> 'streamlit'"""
    return re.match(r"[A-Za-z0-9._-]+", requirement).group()


def check_packages():
    project = tomllib.loads((HERE / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((HERE / "uv.lock").read_text(encoding="utf-8"))
    locked = {package["name"]: package.get("version") for package in lock["package"]}
    core = [name_of(item) for item in project["project"]["dependencies"]]
    addons = [name_of(item) for group in project["dependency-groups"].values() for item in group]

    problems = 0
    for name in core + addons:
        try:
            installed = version(name)
        except PackageNotFoundError:
            installed = None
        if installed == locked[name]:
            print(f"  OK       {name} {installed}")
        elif installed is None and name in addons:
            print(f"  -        {name}: add-on, not installed")
        else:
            print(f"  PROBLEM  {name}: installed {installed}, uv.lock says {locked[name]}")
            problems += 1
    return problems


def check_data():
    if not DATA.exists():
        print(f"  PROBLEM  data file not found: {DATA}")
        return 1
    total, hours = dict.fromkeys(KNOWN, 0.0), dict.fromkeys(KNOWN, 0)
    with gzip.open(DATA, "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["city"] in KNOWN:
                total[row["city"]] += float(row["pm2_5_sum"])
                hours[row["city"]] += int(row["hours"])

    problems = 0
    for city, expected in KNOWN.items():
        mean = round(total[city] / hours[city], 1) if hours[city] else None
        good = mean == expected
        print(f"  {'OK     ' if good else 'PROBLEM'}  {city}: PM2.5 mean {mean}, expected {expected}")
        problems += not good
    return problems


if __name__ == "__main__":
    # Windows consoles may use an old code page that has no 'İ'.
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Python {platform.python_version()} on {platform.system()} {platform.machine()}")
    print("Packages:")
    found = check_packages()
    print("Stored data:")
    found += check_data()
    print("Everything is fine." if not found else f"{found} problem(s) found.")
    sys.exit(1 if found else 0)
