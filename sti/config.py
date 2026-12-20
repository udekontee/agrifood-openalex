import os

Y0, Y1 = 2015, 2025

THEMES = {
    "Aquaculture": '(aquaculture OR "fish farming")',
    "Soil health": '("soil health" OR "soil carbon")',
    "Food loss and waste": '("food loss" OR "food waste")',
}

API_KEY = os.getenv("OPENALEX_API_KEY")
MAILTO = os.getenv("OPENALEX_MAILTO", "udekontee@gmail.com")