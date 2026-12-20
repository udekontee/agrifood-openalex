import json

import pandas as pd

from sti import config as C


def reconstruct_abstract(inv):
    """OpenAlex stores abstracts as {word: [positions]}. Rebuild the text."""
    if not inv:
        return ""
    by_position = {pos: word for word, positions in inv.items() for pos in positions}
    return " ".join(by_position[i] for i in sorted(by_position))


def flatten(work):
    """Keep only the fields we need, in a flat dictionary."""
    topic = work.get("primary_topic") or {}
    countries = sorted({c for a in (work.get("authorships") or [])
                        for c in (a.get("countries") or [])})
    return {
        "id": work["id"],
        "title": work.get("title") or "",
        "year": work.get("publication_year"),
        "cited_by": work.get("cited_by_count") or 0,
        "fwci": work.get("fwci"),
        "countries": countries,
        "topic": topic.get("display_name"),
        "abstract": reconstruct_abstract(work.get("abstract_inverted_index")),
        "theme": work["theme"],
    }


def build(raw_dir=C.RAW):
    rows = []
    for path in sorted(raw_dir.glob("*.jsonl")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                rows.append(flatten(json.loads(line)))
    df = pd.DataFrame(rows)
    df = df[df["title"].str.strip() != ""].dropna(subset=["year"])
    # A paper can match several themes: keep one row, list all its themes.
    agg = {c: "first" for c in df.columns if c not in ("id", "theme")}
    agg["theme"] = lambda s: sorted(set(s))
    out = df.groupby("id", as_index=False).agg(agg).rename(columns={"theme": "themes"})
    out["year"] = out["year"].astype(int)
    return out


def run():
    C.PROC.mkdir(parents=True, exist_ok=True)
    df = build()
    df.to_parquet(C.PROC / "works.parquet")
    print(f"{len(df)} unique works")
    print(f"with abstract:  {(df['abstract'] != '').mean():.0%}")
    print(f"with FWCI:      {df['fwci'].notna().mean():.0%}")
    print(f"with countries: {df['countries'].map(len).gt(0).mean():.0%}")
    print(f"in 2+ themes:   {df['themes'].map(len).gt(1).mean():.0%}")


if __name__ == "__main__":
    run()