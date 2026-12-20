import os
import re
from pathlib import Path

Y0, Y1 = 2015, 2025

THEMES = {
    "Aquaculture": '(aquaculture OR "fish farming")',
    "Soil health": '("soil health" OR "soil carbon")',
    "Food loss and waste": '("food loss" OR "food waste")',
}

API_KEY = os.getenv("OPENALEX_API_KEY")
MAILTO = os.getenv("OPENALEX_MAILTO", "udekontee@gmail.com")

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"

SAMPLE_PER_YEAR = 100   # works sampled per theme and year
SEED = 42               # makes the sample reproducible


def slug(text):
    return re.sub(r"\W+", "_", text.lower()).strip("_")