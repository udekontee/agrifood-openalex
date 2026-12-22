# Agrifood science: an OpenAlex analysis

Where is agrifood research growing, and which countries lead it? This project builds a reproducible pipeline on the OpenAlex API and publishes an interactive dashboard of eight agrifood research themes, 2015 to 2025.

**Live dashboard:** https://udekontee.github.io/agrifood-openalex/

## Themes

Climate-smart agriculture, crop genomics, digital agriculture and AI, aquaculture, soil health, livestock and One Health, food loss and waste, and nutrition and diets. Each theme is a keyword query on titles and abstracts, defined in `sti/config.py`.

## What the dashboard shows

- A summary strip for all themes or one theme: articles matched, works analysed, median field-weighted citation impact (FWCI) and yearly growth.
- Exact yearly article counts for each theme.
- Country output and median citation impact for the countries with the most sampled papers.

## Main findings
- The eight queries returned 220,340 article matches between 2015 and 2025 (a small share of papers match more than one theme). Combined output grew about 18.9% a year.
- Aquaculture is the largest theme over the whole period, rising from 3,609 articles in 2015 to 13,265 in 2025. In 2025 digital agriculture and AI overtook it, at about 14,000 articles. Soil health grew from 1,233 to 8,149, and food loss and waste from 798 to 3,961.
- China, the United States and India have the most papers in the sample. Median citation impact differs widely. The Netherlands is highest at about 3.4 times the world average, followed by France, the United Kingdom and Germany at about 2.2 to 2.4. Indonesia (about 0.4), India (about 0.6) and Korea (about 0.85) sit below the world average of 1.0.
- The median FWCI of the whole sample is 0.88, below the world average of 1.0. Citation counts are skewed, so a few highly cited papers pull the mean above the median.
- Several themes rise sharply in 2024 and 2025, including digital agriculture and soil health. Possible causes include indexing changes in OpenAlex as well as real growth. I did not test this.

## Data and method

1. `sti/fetch_openalex.py` downloads exact yearly counts per theme and a seeded random sample of up to 100 works per theme and year. It retries on rate limits and server errors.
2. `sti/clean.py` flattens the records, rebuilds abstracts from OpenAlex's inverted index, and merges works that match several themes. This gives 8,685 unique works: 81% have an abstract, 100% have FWCI, and 86% have author country data.
3. `sti/dashboard.py` computes the indicators and writes a single-file dashboard to `docs/index.html`, using Plotly.js.

## Choices worth knowing about:
- Yearly counts are exact. Country and impact results come from the sample, so they are estimates.
- FWCI is supplied by OpenAlex. 1.0 is the world average for the field and year. The dashboard shows the median, because a few highly cited papers pull the mean up.
- Countries are counted wholly: a paper counts for every country among its authors.

## Limitations

- OpenAlex coverage varies by region and language, and author affiliations are incomplete.
- Keyword queries miss papers with different vocabulary. The broader ones, such as digital agriculture, include some off-topic papers, so that theme's 2025 lead may be overstated.
- Country results come from a sample of roughly 60 to 150 papers per country, so small differences in median FWCI are within noise.
- Policy citations and altmetrics are not part of OpenAlex and are not included.

## Run it yourself
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:OPENALEX_API_KEY = "your-key"    # free key from openalex.org
python -m sti.fetch_openalex
python -m sti.clean
python -m sti.dashboard
```

## Next steps

Country collaboration network, topic model on abstracts, and policy-citation data from Overton if available.

Data: OpenAlex (CC0).
