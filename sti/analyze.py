import pandas as pd

from sti import config as C


def load():
    return pd.read_parquet(C.PROC / "works.parquet")


def country_table(df, min_papers=20):
    """Output and citation impact per country (whole counting)."""
    ex = df.explode("countries").dropna(subset=["countries"])
    table = ex.groupby("countries").agg(
        papers=("id", "nunique"),
        mean_fwci=("fwci", "mean"),
        median_fwci=("fwci", "median"),
    ).reset_index()
    return table[table["papers"] >= min_papers].sort_values("papers", ascending=False)


if __name__ == "__main__":
    df = load()
    print(country_table(df).head(15).to_string(index=False))