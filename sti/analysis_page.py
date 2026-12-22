"""Write docs/analysis.html: topic bars and country collaboration network.

Run:  python -m sti.analysis_page   (after sti.topics and sti.network)
"""
import json
from datetime import date

from .config import DOCS, PROC

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Topics and collaboration in agrifood research</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500&family=Source+Serif+4:wght@600&display=swap" rel="stylesheet">
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
body{margin:0;background:#f3f5f4;color:#1c2b27;font:16px/1.55 'IBM Plex Sans',system-ui,sans-serif}
main{max-width:1000px;margin:0 auto;padding:40px 24px 64px}
h1,h2{font-family:'Source Serif 4',Georgia,serif;font-weight:600;line-height:1.2}
h1{font-size:2.1rem;margin:0 0 12px}
h2{font-size:1.35rem;margin:0 0 6px}
p.lead{color:#52625d;max-width:46em;margin:0 0 28px}
section{background:#fcfdfc;border:1px solid #dfe6e3;border-radius:6px;padding:22px 24px;margin:0 0 24px}
section p{color:#52625d;margin:0 0 12px;max-width:46em}
ul{color:#52625d;padding-left:1.2em}
a{color:#1f6f5f}
</style></head><body><main>
<h1>What is the research about, and who works with whom?</h1>
<p class="lead">A topic model and a country collaboration network built from the same sample of __N__ agrifood works as the <a href="index.html">main dashboard</a>. Built from OpenAlex. Page generated __DATE__.</p>
<section>
<h2>Topics found in titles and abstracts</h2>
<p>An unsupervised topic model (TF-IDF features with non-negative matrix factorisation) groups papers by the words they use, without using the eight search themes. Each bar is a topic, labelled by its most characteristic terms. Hover for the search themes that contribute most papers.</p>
<div id="topics"></div>
</section>
<section>
<h2>Country collaboration network</h2>
<p>Each dot is one of the __TOP__ countries with the most sampled papers. A line joins two countries when at least __MINW__ sampled papers have authors from both. Line width shows the number of shared papers, dot size shows the country's papers, and colour marks a group of countries that collaborate most with each other.</p>
<div id="net"></div>
</section>
<section>
<h2>Method and limits</h2>
<ul>
<li>Both analyses use the seeded random sample of up to 100 works per theme and year, so counts are estimates, not exact totals. Topic sizes reflect this sampling, not the true size of each field.</li>
<li>Topics come from an algorithm. Their labels are only the top terms, and a different number of topics would give a different split.</li>
<li>Papers without abstracts are modelled from their titles only.</li>
<li>A paper counts for every country among its authors. Collaboration reflects author affiliations in OpenAlex, which are incomplete.</li>
<li>Network positions come from a layout algorithm. Distance on the page is only indicative.</li>
</ul>
</section>
</main>
<script>
const TOPICS=__TOPICS__, NET=__NET__;
const font={family:"IBM Plex Sans, sans-serif",size:13,color:"#1c2b27"};
const cfg={displayModeBar:false,responsive:true};
const name=c=>{try{return new Intl.DisplayNames(["en"],{type:"region"}).of(c)}catch(e){return c}};

const T=TOPICS.slice().sort((a,b)=>a.papers-b.papers);
Plotly.newPlot("topics",[{
  type:"bar",orientation:"h",
  x:T.map(t=>t.papers),
  y:T.map(t=>t.terms.slice(0,4).join(", ")),
  marker:{color:"#1f6f5f"},
  customdata:T.map(t=>Object.entries(t.main_themes).map(([k,v])=>k+" ("+v+")").join("<br>")),
  hovertemplate:"%{x} papers<br>%{customdata}<extra></extra>"
}],{font,margin:{l:260,r:20,t:10,b:50},height:420,
    xaxis:{title:"Sampled papers whose strongest topic this is",gridcolor:"#e3e9e6"},
    yaxis:{automargin:true},paper_bgcolor:"rgba(0,0,0,0)",plot_bgcolor:"rgba(0,0,0,0)"},cfg);

const pal=["#1f6f5f","#c08a2b","#4a6fa5","#b0507a","#7a5aa6","#8a6a3c"];
const byId={};NET.nodes.forEach(n=>byId[n.id]=n);
const maxW=Math.max(...NET.links.map(l=>l.w),1);
const edges=NET.links.map(l=>({
  type:"scatter",mode:"lines",x:[byId[l.a].x,byId[l.b].x],y:[byId[l.a].y,byId[l.b].y],
  line:{width:0.6+7*l.w/maxW,color:"rgba(80,100,95,0.35)"},hoverinfo:"skip",showlegend:false}));
const nodes={type:"scatter",mode:"markers+text",showlegend:false,
  x:NET.nodes.map(n=>n.x),y:NET.nodes.map(n=>n.y),
  text:NET.nodes.map(n=>n.id),textposition:"middle center",textfont:{size:10,color:"#fff"},
  marker:{size:NET.nodes.map(n=>14+Math.sqrt(n.papers)*1.6),
          color:NET.nodes.map(n=>pal[n.group%pal.length]),line:{width:1,color:"#fff"}},
  customdata:NET.nodes.map(n=>[name(n.id),n.papers,n.strength]),
  hovertemplate:"%{customdata[0]}<br>%{customdata[1]} papers<br>%{customdata[2]} shared-paper links<extra></extra>"};
Plotly.newPlot("net",edges.concat([nodes]),{font,height:560,margin:{l:10,r:10,t:10,b:10},
  xaxis:{visible:false},yaxis:{visible:false,scaleanchor:"x"},
  paper_bgcolor:"rgba(0,0,0,0)",plot_bgcolor:"rgba(0,0,0,0)"},cfg);
</script></body></html>
"""


def build():
    topics = json.loads((PROC / "topics.json").read_text(encoding="utf-8"))
    net = json.loads((PROC / "network.json").read_text(encoding="utf-8"))
    n = sum(t["papers"] for t in topics)
    html = (PAGE.replace("__TOPICS__", json.dumps(topics))
                .replace("__NET__", json.dumps(net))
                .replace("__N__", f"{n:,}")
                .replace("__TOP__", str(net["top"]))
                .replace("__MINW__", str(net["min_weight"]))
                .replace("__DATE__", date.today().strftime("%d %B %Y").lstrip("0")))
    DOCS.mkdir(exist_ok=True)
    out = DOCS / "analysis.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build()
    