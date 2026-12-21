import os
import re
from pathlib import Path

# Years to analyse
Y0, Y1 = 2015, 2025

# Research themes: each value is an OpenAlex keyword query on titles and abstracts
THEMES = {
    "Climate-smart agriculture": '("climate-smart agriculture" OR "climate smart agriculture" OR "climate-resilient agriculture")',
    "Crop genomics": '(crop AND (genomic OR "genome editing" OR CRISPR OR "marker-assisted selection"))',
    "Digital agriculture and AI": '("precision agriculture" OR "digital agriculture" OR (agriculture AND ("machine learning" OR "deep learning" OR "remote sensing")))',
    "Aquaculture": '(aquaculture OR "fish farming")',
    "Soil health": '("soil health" OR "soil carbon")',
    "Livestock and One Health": '(livestock AND ("One Health" OR zoonosis OR "antimicrobial resistance"))',
    "Food loss and waste": '("food loss" OR "food waste")',
    "Nutrition and diets": '("healthy diets" OR "nutrition security" OR "dietary diversity")',
}

# Credentials come from environment variables, never from the code
API_KEY = os.getenv("OPENALEX_API_KEY")
MAILTO = os.getenv("OPENALEX_MAILTO", "udekontee@gmail.com")

# Project folders
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
DOCS = ROOT / "docs"

# Sampling
SAMPLE_PER_YEAR = 100   # works sampled per theme and year
SEED = 42               # makes the sample reproducible


def slug(text):
    """Turn a theme name into a safe file name, e.g. 'Soil health' -> 'soil_health'."""
    return re.sub(r"\W+", "_", text.lower()).strip("_")