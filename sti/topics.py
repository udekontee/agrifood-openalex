"""Topic model on titles and abstracts: TF-IDF features + NMF, using numpy only.

Run:  python -m sti.topics
Writes data/processed/topics.json and prints the topics so you can name them.
"""
import json
import re
from collections import Counter

import numpy as np
import pandas as pd

from .config import PROC, SEED

N_TOPICS = 10
TOP_TERMS = 8
MIN_DF = 5            # a term must appear in at least this many papers
MAX_DF = 0.5          # ...and in at most this share of papers
MAX_FEATURES = 4000   # keeps the matrix small enough for any laptop
ITERATIONS = 300

STOP = set("""
a about above after again against all also am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have having
he her here hers him his how i if in into is it its itself just me more most my no nor not now of off on once
only or other our out over own same she should so some such than that the their theirs them then there these
they this those through to too under until up very was we were what when where which while who whom why will
with would you your may might must shall however thus therefore whereas among within without across per via
study studies results result paper research based using used use analysis effect effects new review data
model models different high increase agriculture agricultural food production systems system et al
""".split())


def pick(df, *names):
    """Return the first column name that exists, or stop and show the real columns."""
    for n in names:
        if n in df.columns:
            return n
    raise SystemExit(f"None of {names} found. Columns are: {list(df.columns)}")


def terms_of(text):
    words = [w for w in re.findall(r"[a-z][a-z]+", text) if w not in STOP and len(w) > 2]
    return words + [a + " " + b for a, b in zip(words, words[1:])]


def run():
    df = pd.read_parquet(PROC / "works.parquet")
    title = pick(df, "title", "display_name")
    abstract = pick(df, "abstract")
    themes = pick(df, "themes")

    text = (df[title].fillna("") + ". " + df[abstract].fillna("")).str.lower()
    keep = (text.str.len() > 40).to_numpy()
    df, text = df[keep].reset_index(drop=True), text[keep].reset_index(drop=True)
    docs = [terms_of(t) for t in text]
    n = len(docs)

    df_count = Counter(t for d in docs for t in set(d))
    vocab = [t for t, c in df_count.most_common() if c >= MIN_DF and c / n <= MAX_DF][:MAX_FEATURES]
    index = {t: i for i, t in enumerate(vocab)}

    X = np.zeros((n, len(vocab)), dtype=np.float32)
    for r, d in enumerate(docs):
        for t, c in Counter(d).items():
            j = index.get(t)
            if j is not None:
                X[r, j] = c
    idf = np.log((1 + n) / (1 + np.array([df_count[t] for t in vocab]))) + 1
    X *= idf.astype(np.float32)
    X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9

    rng = np.random.default_rng(SEED)
    W = rng.random((n, N_TOPICS), dtype=np.float32) + 0.01
    H = rng.random((N_TOPICS, len(vocab)), dtype=np.float32) + 0.01
    eps = 1e-9
    for _ in range(ITERATIONS):
        H *= (W.T @ X) / (W.T @ W @ H + eps)
        W *= (X @ H.T) / (W @ H @ H.T + eps)
    df["topic"] = W.argmax(axis=1)

    out = []
    for k in range(N_TOPICS):
        top = [vocab[i] for i in H[k].argsort()[::-1][:TOP_TERMS]]
        sub = df[df["topic"] == k]
        th = sub.explode(themes)[themes].value_counts()
        out.append({
            "topic": k,
            "terms": top,
            "label": ", ".join(top[:3]),
            "papers": int(len(sub)),
            "share": round(len(sub) / len(df), 3),
            "main_themes": {str(t): int(c) for t, c in th.head(3).items()},
        })
    out = [t for t in out if t["papers"] > 0]
    out.sort(key=lambda t: -t["papers"])
    (PROC / "topics.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    print(f"{len(df)} works modelled, {len(out)} topics\n")
    for t in out:
        print(f"{t['papers']:>5} papers ({t['share']:.0%})  {', '.join(t['terms'][:6])}")
        print(f"       themes: {t['main_themes']}")


if __name__ == "__main__":
    run()