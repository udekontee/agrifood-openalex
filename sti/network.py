"""Country collaboration network from author countries on each paper.

Run:  python -m sti.network
Writes data/processed/network.json and prints the strongest links.
Edges count papers in the sample that have authors from both countries.
"""
import json
from collections import Counter
from itertools import combinations

import networkx as nx
import pandas as pd

from .config import PROC, SEED

TOP_COUNTRIES = 25   # countries with the most sampled papers
MIN_WEIGHT = 5       # drop links supported by fewer papers


def pick(df, *names):
    for n in names:
        if n in df.columns:
            return n
    raise SystemExit(f"None of {names} found. Columns are: {list(df.columns)}")


def run():
    df = pd.read_parquet(PROC / "works.parquet")
    col = pick(df, "countries")
    lists = [sorted(set(c)) if c is not None and not isinstance(c, float) else [] for c in df[col]]

    papers = Counter(c for cs in lists for c in cs)
    top = {c for c, _ in papers.most_common(TOP_COUNTRIES)}
    edges = Counter()
    for cs in lists:
        for a, b in combinations([c for c in cs if c in top], 2):
            edges[(a, b)] += 1

    G = nx.Graph()
    for c in top:
        G.add_node(c, papers=papers[c])
    for (a, b), w in edges.items():
        if w >= MIN_WEIGHT:
            G.add_edge(a, b, weight=w, dist=1 / w)

    strength = dict(G.degree(weight="weight"))
    between = nx.betweenness_centrality(G, weight="dist")
    groups = nx.community.greedy_modularity_communities(G, weight="weight")
    community = {c: i for i, g in enumerate(groups) for c in g}
    pos = nx.spring_layout(G, weight="weight", seed=SEED, k=1.2)

    nodes = [{
        "id": c, "papers": papers[c], "strength": int(strength[c]),
        "between": round(between[c], 3), "group": community[c],
        "x": float(pos[c][0]), "y": float(pos[c][1]),
    } for c in G.nodes]
    links = [{"a": a, "b": b, "w": int(d["weight"])} for a, b, d in G.edges(data=True)]
    out = {"nodes": nodes, "links": links, "top": TOP_COUNTRIES, "min_weight": MIN_WEIGHT}
    (PROC / "network.json").write_text(json.dumps(out), encoding="utf-8")

    print(f"{G.number_of_nodes()} countries, {G.number_of_edges()} links, {len(groups)} groups\n")
    print("Strongest links (papers with authors from both countries):")
    for a, b, d in sorted(G.edges(data=True), key=lambda e: -e[2]["weight"])[:10]:
        print(f"  {a}-{b}: {d['weight']}")
    print("\nMost connected countries (sum of link weights):")
    for c, s in sorted(strength.items(), key=lambda kv: -kv[1])[:8]:
        print(f"  {c}: {s}")


if __name__ == "__main__":
    run()