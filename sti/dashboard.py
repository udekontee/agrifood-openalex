import json

import pandas as pd

from sti import config as C

ALL = "All themes"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agrifood science: an OpenAlex analysis</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@500;600&family=IBM+Plex+Sans:wght@400;500&display=swap">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
:root{--bg:#f1f4f2;--panel:#fbfcfb;--ink:#14231f;--mute:#5b6b66;--line:#d3dcd8;--acc:#1f6f5f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 "IBM Plex Sans",system-ui,sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 18px 60px}
h1,h2{font-family:"Source Serif 4",Georgia,serif;font-weight:600;margin:0}
h1{font-size:clamp(26px,4.4vw,40px);line-height:1.12;max-width:20em}
h2{font-size:20px;margin-bottom:4px}
.lede{color:var(--mute);max-width:64ch;margin:10px 0 0}
.bar{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:20px 0 14px}
.bar label{font-size:13.5px;color:var(--mute)}
select,button{font:inherit;padding:7px 10px;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:4px}
button{cursor:pointer}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));border:1px solid var(--line);background:var(--panel)}
.kpi{padding:14px 16px;border-right:1px solid var(--line)}
.kpi:last-child{border-right:0}
.kpi b{display:block;font:600 28px "Source Serif 4",Georgia,serif}
.kpi span{color:var(--mute);font-size:13px}
section.p{background:var(--panel);border:1px solid var(--line);padding:16px;margin-top:16px}
section.p p{margin:0 0 10px;color:var(--mute);font-size:13.5px;max-width:70ch}
ul{margin:6px 0 0;padding-left:20px;color:var(--mute);font-size:14px;max-width:75ch}
li{margin-bottom:4px}
</style>
</head>
<body>
<div class="wrap">
<h1>Where is agrifood science growing, and who leads it?</h1>
<p class="lede">Eight agrifood research themes, __Y0__ to __Y1__, built from OpenAlex. Data retrieved __DATE__. Article counts are exact. Country results come from a seeded random sample of works. <a href="analysis.html">See topics and collaboration</a>.</p>

<div class="bar">
<label for="theme">Research theme</label>
<select id="theme"></select>
<button id="reset" type="button">Show all themes</button>
</div>

<div class="kpis" id="kpis"></div>

<section class="p">
<h2>Output over time</h2>
<p id="c1note"></p>
<div id="c1"></div>
</section>

<section class="p">
<h2>Country output and citation impact</h2>
<p id="c2note"></p>
<div id="c2"></div>
</section>

<section class="p">
<h2>Method and limits</h2>
<ul>
<li>Articles come from the OpenAlex works API. Each theme is a keyword query on titles and abstracts, listed in the project's config file.</li>
<li>Yearly counts are exact. Country and impact results use up to 100 randomly sampled works per theme and year, so they are estimates.</li>
<li>FWCI (field-weighted citation impact) is supplied by OpenAlex. 1.0 is the world average for the field and year. The median is shown because a few highly cited papers pull the mean up.</li>
<li>A paper counts for every country among its authors. Only works with author affiliation data are included, about 85 percent of the sample.</li>
<li>Keyword queries miss papers that use other vocabulary, and the broader queries, such as digital agriculture, include some off-topic papers.</li>
<li>Several themes rise sharply in 2024 and 2025. Possible causes include indexing changes in OpenAlex as well as real growth. This was not tested here.</li>
<li>Policy citations and altmetrics are not part of OpenAlex and are not shown.</li>
</ul>
</section>
</div>

<script>
const D = __DATA__;
const ALL = "__ALL__";
const COLORS = ["#1f6f5f","#b7791f","#3b6fb0","#2a9bb5","#8a5a2b","#a63d2f","#7a5aa6","#c2557f"];
const GREY = "#b3bfba";
const INK = "#14231f";
const FONT = {family: "IBM Plex Sans, system-ui, sans-serif", size: 13, color: INK};
const names = new Intl.DisplayNames(["en"], {type: "region"});
function nm(c){ try { return names.of(c) || c; } catch (e) { return c; } }
function fmt(n){ return Number(n).toLocaleString("en-US"); }
function $(id){ return document.getElementById(id); }
let sel = ALL;

function drawKpis(){
  const k = D.kpis[sel];
  const items = [
    [fmt(k.total), "articles matched, " + D.years[0] + " to " + D.years[D.years.length - 1]],
    [fmt(k.sampled), "works analysed in the sample"],
    [k.median === null ? "n/a" : k.median.toFixed(2), "median FWCI of the sample"],
    [(k.growth * 100).toFixed(1) + "%", "yearly growth in output"]
  ];
  $("kpis").innerHTML = items.map(function(i){
    return '<div class="kpi"><b>' + i[0] + '</b><span>' + i[1] + '</span></div>';
  }).join("");
}

function drawLine(){
  const order = D.themes.map(function(_, i){ return i; });
  order.sort(function(a, b){ return (D.themes[a] === sel) - (D.themes[b] === sel); });
  const traces = order.map(function(i){
    const t = D.themes[i];
    const on = sel === ALL || sel === t;
    return {
      x: D.years, y: D.volume[t], name: t, mode: "lines+markers", type: "scatter",
      line: {color: on ? COLORS[i % COLORS.length] : GREY, width: sel === t ? 3.5 : (on ? 2 : 1)},
      marker: {size: sel === t ? 7 : 4},
      opacity: on ? 1 : 0.6,
      hovertemplate: "%{y:,} articles in %{x}<extra>" + t + "</extra>"
    };
  });
  const layout = {
    font: FONT, height: 400, margin: {l: 60, r: 10, t: 10, b: 40},
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    yaxis: {title: "Articles per year", gridcolor: "#d3dcd8", rangemode: "tozero"},
    xaxis: {dtick: 2, gridcolor: "#eef2f0"},
    legend: {orientation: "h", y: -0.2}, hovermode: "closest"
  };
  Plotly.react("c1", traces, layout, {displayModeBar: false, responsive: true});
  const first = D.years[0], last = D.years[D.years.length - 1];
  if (sel === ALL) {
    $("c1note").textContent = "Exact yearly article counts per theme. Click a legend entry to hide a theme, or pick one above to highlight it.";
  } else {
    const v = D.volume[sel];
    $("c1note").textContent = sel + ": " + fmt(v[0]) + " articles in " + first + ", rising to " + fmt(v[v.length - 1]) + " in " + last + ".";
  }
}

function drawCountries(){
  const rows = D.countries[sel].slice(0, 15);
  if (!rows.length) {
    Plotly.purge("c2");
    $("c2").innerHTML = "<p>Too few sampled papers with country data for this theme.</p>";
    $("c2note").textContent = "";
    return;
  }
  const maxn = Math.max.apply(null, rows.map(function(r){ return r.n; }));
  const trace = {
    type: "scatter", mode: "markers",
    x: rows.map(function(r){ return r.med; }),
    y: rows.map(function(r){ return nm(r.c); }),
    marker: {size: rows.map(function(r){ return 8 + 24 * Math.sqrt(r.n / maxn); }), color: "#1f6f5f", opacity: 0.75},
    customdata: rows.map(function(r){ return [r.n, r.mean]; }),
    hovertemplate: "%{y}<br>median FWCI %{x:.2f}<br>mean FWCI %{customdata[1]:.2f}<br>%{customdata[0]} sampled papers<extra></extra>"
  };
  const layout = {
    font: FONT, height: 520, margin: {l: 130, r: 20, t: 10, b: 50},
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    yaxis: {autorange: "reversed", gridcolor: "#eef2f0"},
    xaxis: {title: "Median FWCI (1.0 is the world average)", gridcolor: "#d3dcd8", zeroline: false, rangemode: "tozero"},
    shapes: [{type: "line", x0: 1, x1: 1, y0: 0, y1: 1, yref: "paper", line: {dash: "dash", color: "#5b6b66"}}]
  };
  $("c2").innerHTML = "";
  Plotly.react("c2", [trace], layout, {displayModeBar: false, responsive: true});
  $("c2note").textContent = "The 15 countries with the most sampled papers" + (sel === ALL ? "" : " in " + sel) + ". Dot size shows the number of papers and position shows median FWCI.";
}

function draw(){ drawKpis(); drawLine(); drawCountries(); }

const select = $("theme");
select.innerHTML = [ALL].concat(D.themes).map(function(t){ return '<option value="' + t + '">' + t + '</option>'; }).join("");
select.addEventListener("change", function(){ sel = select.value; draw(); });
$("reset").addEventListener("click", function(){ sel = ALL; select.value = ALL; draw(); });
draw();
</script>
</body>
</html>
"""


def country_stats(df, min_n):
    ex = df.explode("countries").dropna(subset=["countries"])
    if ex.empty:
        return []
    g = ex.groupby("countries").agg(
        n=("id", "nunique"), med=("fwci", "median"), mean=("fwci", "mean")).reset_index()
    g = g[g["n"] >= min_n].sort_values("n", ascending=False).head(15)
    return [{"c": r.countries, "n": int(r.n), "med": round(float(r.med), 3),
             "mean": round(float(r.mean), 3)} for r in g.itertuples()]


def growth(first, last, years):
    if first <= 0 or years <= 0:
        return 0.0
    return (last / first) ** (1 / years) - 1


def build_data():
    works = pd.read_parquet(C.PROC / "works.parquet")
    counts = json.loads((C.RAW / "counts.json").read_text(encoding="utf-8"))
    years = list(range(C.Y0, C.Y1 + 1))
    themes = [t for t in C.THEMES if t in counts]
    volume = {t: [int(counts[t].get(str(y), 0)) for y in years] for t in themes}

    by_theme = works.explode("themes")
    kpis, countries = {}, {}

    def kpi(df, vol):
        med = df["fwci"].median()
        return {"total": int(sum(vol)), "sampled": int(len(df)),
                "median": None if pd.isna(med) else float(med),
                "growth": growth(vol[0], vol[-1], len(vol) - 1)}

    total_vol = [sum(volume[t][i] for t in themes) for i in range(len(years))]
    kpis[ALL] = kpi(works, total_vol)
    countries[ALL] = country_stats(works, 20)
    for t in themes:
        sub = by_theme[by_theme["themes"] == t]
        kpis[t] = kpi(sub, volume[t])
        countries[t] = country_stats(sub, 8)
    return {"years": years, "themes": themes, "volume": volume, "kpis": kpis, "countries": countries}


def build():
    data = build_data()
    blob = json.dumps(data).replace("</", "<\\/")
    html = (PAGE.replace("__DATA__", blob).replace("__ALL__", ALL)
            .replace("__Y0__", str(C.Y0)).replace("__Y1__", str(C.Y1))
            .replace("__DATE__", pd.Timestamp.today().strftime("%d %B %Y")))
    C.DOCS.mkdir(parents=True, exist_ok=True)
    (C.DOCS / "index.html").write_text(html, encoding="utf-8")
    print("wrote", C.DOCS / "index.html")


if __name__ == "__main__":
    build()

