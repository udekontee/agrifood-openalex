import json
import time

import requests

from sti import config as C

BASE = "https://api.openalex.org/works"

SELECT = ("id,doi,title,publication_year,cited_by_count,fwci,authorships,"
          "primary_topic,abstract_inverted_index,open_access")


def get(params):
    """Call the OpenAlex works endpoint, retrying if the server is busy."""
    params = {**params, "mailto": C.MAILTO}
    if C.API_KEY:
        params["api_key"] = C.API_KEY
    for attempt in range(6):
        r = requests.get(BASE, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            wait = 2 ** attempt   # wait 1, 2, 4, 8... seconds
            print(f"  status {r.status_code}, retrying in {wait}s")
            time.sleep(wait)
            continue
        r.raise_for_status()
    raise RuntimeError(f"OpenAlex kept failing: status {r.status_code}, {r.text[:200]}")


def fetch_counts(query):
    """Exact number of articles per year for one theme query."""
    flt = f"title_and_abstract.search:{query},publication_year:{C.Y0}-{C.Y1},type:article"
    data = get({"filter": flt, "group_by": "publication_year"})
    return {int(g["key"]): g["count"] for g in data["group_by"]}


def fetch_sample(query, year):
    """A seeded random sample of articles for one theme and year."""
    flt = f"title_and_abstract.search:{query},publication_year:{year},type:article"
    data = get({"filter": flt, "sample": C.SAMPLE_PER_YEAR, "seed": C.SEED,
                "per-page": 100, "select": SELECT})
    return data["results"]


def run():
    C.RAW.mkdir(parents=True, exist_ok=True)
    print("API key set:", C.API_KEY is not None)
    counts = {}
    for theme, query in C.THEMES.items():
        counts[theme] = fetch_counts(query)
        path = C.RAW / f"{C.slug(theme)}.jsonl"
        with open(path, "w", encoding="utf-8") as f:
            for year in range(C.Y0, C.Y1 + 1):
                works = fetch_sample(query, year)
                for w in works:
                    w["theme"] = theme
                    f.write(json.dumps(w) + "\n")
                print(theme, year, len(works))
    (C.RAW / "counts.json").write_text(json.dumps(counts, indent=1), encoding="utf-8")


if __name__ == "__main__":
    run()