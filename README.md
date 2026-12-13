# Nanomaterials in Europe's environment: modelled, not measured

**Live demo: <https://evaschin.github.io/nano-gap-map/dashboard/>**

**Demo video (1:47): <https://youtu.be/C789nzB9DBo>**

**Where engineered nanomaterials go in Europe, and whether anyone actually measures them there.**
(Working title during the hackathon: *Nano Blind Spot*.)

![The dashboard header: nearly half of the nano-TiO₂ released into Europe's environment ends up on fields, spread with sewage sludge](docs/screenshot.png)

A small dashboard built in 24 h for the Blind Spot Hackathon (theme: *After the headlines*).

> ⚠️ All flow numbers are **model estimates, not measurements**. The dashboard shows where measurements are missing.

![status: hackathon prototype](https://img.shields.io/badge/status-hackathon%20prototype-orange)

## Problem

Nanomaterials were a headline topic for years: nanosilver in sports socks, nano-TiO₂ and ZnO in
sunscreen, and the EU ban of titanium dioxide (E171) as a food additive in 2022. The headlines
moved on, but the materials did not. Every year, thousands of tonnes of engineered nano-TiO₂,
nano-ZnO, nanosilver and carbon nanotubes are produced in or imported into Europe, put into
products, and washed, worn, thrown away and burned.

Researchers can estimate where they end up. The best estimates come from Empa's
*dynamic probabilistic material flow model*. But these estimates sit in CSV files on
Zenodo, and for the material/compartment pairs we checked, **we found no routine measurement
that tests whether the predictions are right.** This app puts both facts on one screen.

## What the app shows

The main version is a single-page **HTML dashboard** (`dashboard/index.html`): open it in any
browser, no installation needed. It has six tabs and starts with text, not charts:
**The problem** (what made the headlines in the 2000s, what happened after, why it matters,
a short card on each of the four materials: why it's used and how it gets out, with sources),
**Attention faded, use grew** (items 6–7), **Where it ends up** (items 1, 2, 5), **Is it measured?**
(items 3, 4, 8, plus a box on how the monitoring table was made and what it can't show),
**What would help** (five suggestions, each with published sources) and **About the data**
(what the model is, what it can't tell us, all sources).
Buttons at the top pick the material and year; they only appear on tabs where they change something. The earlier Streamlit version (`app.py`) shows
the same data and still runs.

1. **Where it goes:** a Sankey diagram, for each material and any year 2000–2020. The default
   "main pathways" view has three columns: what enters Europe → how it gets out (released at
   factories, down the drain, released directly during use, thrown away, stays in products) →
   where it ends up. Each pathway is followed through the model's stages using the model's own
   proportions. A text below names the main pathways. "All stages" shows the detailed model view.
2. **Over time:** how much reaches each environmental compartment per year (or cumulatively),
   with the model's 25th–75th percentile range.
3. **Measured?** (main view of the fourth tab): the model's predicted amounts next to our quick (about one hour, not systematic) search on whether
   each material is monitored in each compartment, with the best available method, the main
   obstacle and a source.
4. **Can anyone even see it?** (fourth tab): for carbon nanotubes, the predicted
   concentration next to the best published detection limit, on a log scale. In sludge-treated
   soil the detection limit is about **10,000,000×** higher than the predicted concentration; in
   air about **1,000×**. These predictions come from a **Denmark** model, not the EU model above.
5. **Where sewage sludge goes on fields** (third tab): the share of sewage sludge
   each country spreads on agricultural land, plus compost and other applications (Eurostat,
   latest year per country), with **Austria** highlighted: **26%** agricultural + **20%**
   compost & other in 2024. Countries range from 0% (e.g. Netherlands, Switzerland) to 97%
   (Estonia). For TiO₂, sludge-treated soil is the model's largest environmental destination
   (48% of environmental releases, 2000–2020). But the model uses **one EU-wide split** (about
   53% of sludge to soil in 2020), shown as a dashed line.
6. **After the headlines** (main chart of the second tab): Google Trends search interest in
   "nanotechnology" (yearly average) above the modelled amount of each nanomaterial entering
   Europe, 2004–2020. Search interest fell from 78 to 10 (−87%) while each material grew about
   20–24×. Two panels on a shared year axis; the amounts are on a log scale, so all four
   materials stay visible.
7. **Declared in France (R-Nano)** (second tab): one box per material with the tonnage
   band declared to France's nano registry for 2024 and the declared product and article
   categories. TiO₂ 1,000–10,000 t, ZnO 100–1,000 t, CNT 1–10 t, silver 1–10 kg (declared only as
   a laboratory chemical).
8. **The size blind spot** (fourth tab): on the 0–100 nm nanomaterial range, the part below
   the smallest particle size single-particle ICP-MS can detect, for the best lab setup (Ag
   3.5 nm, TiO₂ 12.1 nm) and a standard instrument (21–80 nm). Rows without data are left empty
   and marked "no data found" (CNT: the method measures metals, not carbon).

Example (nano-TiO₂, 2020, model means): about **107,600 t** entered the European system,
about **44,900 t (42%)** ended up in the environment (air, surface water, soil, subsurface), and
about **36,200 t** was added to products still in use (to be released in later years). The two
percentages in this README measure different things: 42% is the share of the 2020 inflow that
reached the environment by any route; the 48% in item 5 is the share of *those environmental
releases* that ended up in sludge-treated soil (2000–2020, tab 3). In our assessment, **0 of 20**
material × compartment pairs are routinely monitored, and 7 have no working method at all.

## Why it matters

- **Scale:** the model puts tens of thousands of tonnes per year of nano-TiO₂ into European
  surface water, soil and subsurface. Its largest single final destination (about 22,000 t in 2020)
  is soil treated with sewage sludge.
- **Accumulation:** soil does not flush. The cumulative view in the app shows what has built up in
  soil since 2000. (Accumulation in sediment is expected from the literature but is not modelled
  here: the model stops at surface water.) In 2020, roughly 27–34% of each year's production of Ag, TiO₂ and ZnO
  (70% for CNT) was added to products still in use, to be released later.
- **No feedback loop:** environmental regulation works by *measuring* and comparing against
  limits. Where no routine method exists, there is no measurement; we found no nano-specific
  environmental limits, and no routine field validation of these models. The topic stays
  invisible once the headlines stop.
- **The sludge rules don't cover it:** the EU rules for sewage sludge on farmland (Directive
  86/278/EEC) date from 1986 and set limits for heavy metals, not for nanomaterials. The
  Commission's 2023 evaluation (SWD(2023) 158) found they don't cover newer pollutants in sludge,
  naming pharmaceuticals and microplastics as examples.
- **Risk needs exposure:** Without measurements, nobody can assess the risk, because risk needs
  both how toxic something is and how much is actually there. We're missing the second half.

Used widely, this tool would show regulators, monitoring agencies and labs where measurement is
missing, so they know where to look first.

## Who else works on this

- **Empa (Swiss Federal Laboratories, Bernd Nowack's group):** builds the probabilistic material
  flow models our app visualises. They predict where nanomaterials go; they don't measure it in
  the field.
- **EU Observatory for Nanomaterials (EUON, run by ECHA):** lists nanomaterials on the EU market
  and commissions studies, including one on how hard it is to detect carbon-based nanomaterials
  in the environment. Its REACH nano data has been frozen since May 2023.
- **ANSES (France):** runs R-Nano, the national nano registry; it found most characterisation data
  in declarations unusable.
- **NanoTrust (Austrian Academy of Sciences, ITA):** risk-governance research on nanomaterials
  since 2007.
- **German Environment Agency (UBA):** 2019 report on methods for detecting nanomaterials in
  environmental compartments.
- **Analytical research groups** (e.g. single-particle ICP-TOFMS work on telling engineered from
  natural TiO₂; NIST work on carbon nanotube quantification): develop measurement methods.

**What's missing:** we found no public tool that puts the predicted flows and the measurement status side by side per
material and compartment. That's what Nano Blind Spot does.

**What we searched (13 Dec 2026):** web searches for EU nanomaterial monitoring programmes, the
EU Observatory for Nanomaterials (EUON), France's R-Nano registry, national nano registries (via
the NanoTrust dossier), and detection methods per material: "single particle ICP-MS TiO2 surface
water natural background", "silver nanoparticles sewage sludge field study Ag2S", "carbon
nanotubes quantification environmental samples", "ZnO nanoparticles environmental detection",
plus predicted concentrations for CNT (Danish EPA report) and Eurostat sewage sludge data.
Databases/sites: EUON (euon.echa.europa.eu), Zenodo, PubMed Central, RSC journals,
Umweltbundesamt, Danish EPA, Eurostat. Limitation: this was a quick search (~1 hour), not a
systematic review. "No field measurement found" means we didn't find one, not that none exists.

## Why 24 h is enough

The models and data already exist. My work was combining them and showing the gap, not closing it.
The model results have been open since 2019.
What was missing is small and concrete: reading ~5,000 rows of raw model output, grouping ~150
model nodes into something a person can read, and putting it next to a monitoring check. That
fits in a day. Solving the monitoring gap itself (new methods, monitoring programmes) does not,
and I don't claim to.

## Data sources

- **Material flows:** Rajkovic S., Bornhöft N.A., van der Weijden R., Nowack B., Adam V. (2020).
  *Dynamic probabilistic material flow analysis of engineered nanomaterials in European waste
  treatment systems.* Waste Management 113:118–131.
  Raw results: *DPMFA_EU_ENM_2000-2020*, Zenodo,
  [doi:10.5281/zenodo.3458969](https://doi.org/10.5281/zenodo.3458969),
  licence **CC BY-SA 4.0**. Files are included unchanged in `Downloaded Data/Zenodo/`.
  Any data derived from them in this app is shared under the same licence.
- **Monitoring status:** `data/measurement_gap.csv`, compiled with Claude (chat) from published
  sources and reviewed by Eva.
  Each row lists method, obstacle, evidence and a source link.
- **Detection limits vs. predicted concentrations:** `data/detection_vs_predicted.csv`.
  Predicted concentrations: Gottschalk et al., report for the Danish EPA (2015),
  [annex 2](https://www2.mst.dk/Udgiv/publications/2015/01/978-87-93283-60-2_annex2.pdf)
  (median values; Tables 28–29). Detection limits: the papers linked in the file.
- **Sewage sludge disposal by country:** Eurostat, *Sewage sludge production and disposal*
  (`env_ww_spd`), [doi:10.2908/ENV_WW_SPD](https://doi.org/10.2908/ENV_WW_SPD), data updated
  3 Jul 2026, downloaded 13 Dec 2026 from the Eurostat API
  ([SDMX-CSV link](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/ENV_WW_SPD/?format=SDMX-CSV&compressed=true)).
  Files: `data/env_ww_spd.csv.gz` is the raw data download; `data/env_ww_spd.sdmx.xml.gz` is the
  Eurostat structure (code list) file for this dataset, which `make_sludge_csv.py` needs to turn
  country and indicator codes into names. The script converts both into `data/eurostat_sludge.csv` (12,929 values, 36
  countries, 1970–2024). The chart uses urban wastewater treatment plants, thousand tonnes.
- **Search interest:** Google Trends, search term "nanotechnology", monthly, January 2004 to
  December 2026, scaled 0–100 (100 = the month with the most interest), file
  `data/google_trends_nanotechnology.csv`, added 13 Dec 2026. The region is not recorded in the
  file. The app uses yearly averages of complete years, 2004–2020 (the overlap with the model).
- **Declared amounts in France:** ANSES, R-Nano registry, *Tableau de synthèse n°1*, Rapport 2025
  (declarations for 2024), from [data.gouv.fr](https://www.data.gouv.fr), Licence Ouverte 2.0.
  Files `data/tableau-de-synthese-ndeg1.xlsx` (one row per substance × declared use: generic name,
  CAS, tonnage band, use code and label, chemical family) and
  `data/annexe-au-tableau-de-synthese-ndeg1.xlsx` (declared names → ANSES generic names), included
  unchanged. The app looks up the four materials by CAS number (TiO₂ 13463-67-7, Ag 7440-22-4,
  ZnO 1314-13-2, CNT 308068-56-6) and shows the standard REACH product (PC) and article (AC)
  categories, translated to their standard English names.
- **Smallest detectable particle sizes:** `data/size_detection_limits.csv`. Best lab setup
  (high-sensitivity sector-field ICP-MS, dry aerosol; Ag 3.5 nm, TiO₂ 12.1 nm): Hadioui M,
  Knapp G, Azimzada A, Jreije I, Frechette-Viens L, Wilkinson KJ (2019). *Lowering the Size
  Detection Limits of Ag and TiO2 Nanoparticles by Single Particle ICP-MS.* Analytical Chemistry.
  [PubMed](https://pubmed.ncbi.nlm.nih.gov/?term=Lowering+the+Size+Detection+Limits+of+Ag+and+TiO2+Nanoparticles+by+Single+Particle+ICP-MS).
  Standard instrument (21–80 nm, TiO₂ and ZnO): Lee S, Bi X, Reed RB, Ranville JF, Herckes P,
  Westerhoff P (2014). *Nanoparticle size detection limits by single particle ICP-MS for 40
  elements.* Environ Sci Technol 48(17):10291–10300. <https://doi.org/10.1021/es502422v>

- **Background sources** (tab 1 references and material cards, plus tab 5): Royal Society & Royal
  Academy of Engineering (2004), *Nanoscience and nanotechnologies: opportunities and
  uncertainties*; Benn & Westerhoff (2008), Environ Sci Technol, doi:10.1021/es7032718; Kaegi et
  al. (2008), Environ Pollut 156:233–239, doi:10.1016/j.envpol.2008.08.004; Kim et al. (2010),
  Environ Sci Technol 44:7509–7514, doi:10.1021/es101565j; Kiser et al. (2009),
  doi:10.1021/es901102n; Westerhoff et al. (2011), doi:10.1039/C1EM10017C; Dahm et al. (2012),
  doi:10.1093/annhyg/mer110; Nowack et al. (2015), Environ Sci: Nano
  2:421–428, doi:10.1039/C5EN00100E; Gondikas et al. (2014), doi:10.1021/es405596y; EFSA (2021) on
  E171; Commission Regulation (EU) 2022/63; Commission Regulation (EU) 2018/1881; Sewage Sludge
  Directive 86/278/EEC; Commission evaluation SWD(2023) 158. Links are in the dashboard.

**Licence of the data files:** `data/measurement_gap.csv`, `data/detection_vs_predicted.csv` and
`data/size_detection_limits.csv` are shared under **CC BY 4.0**. Data derived from the Empa model
(Zenodo) stays under **CC BY-SA 4.0**, as required by its licence.

## How it works

- `nano_data.py` reads the `AllFlows_<stat>` files (mean, Q25, Q75) and:
  - groups the model's ~150 nodes into 11 stages (`stage_of()`)
  - sorts every end point into 10 destinations (`fate_of()`)
  - computes in-use stock as "what enters the products stage minus what leaves it that year"
  - checks that every stage balances (inflow = outflow) for all materials and years
- `make_dashboard_data.py` exports every number the HTML dashboard needs into
  `dashboard/data.js` (run `python make_dashboard_data.py` after changing any data file).
- `dashboard/index.html` is the dashboard: layout, text and chart code (Plotly.js).
  `dashboard/plotly.min.js` is an unchanged copy of Plotly.js 4.1.1 (MIT licence), so the
  page works offline.
- `app.py` is the earlier Streamlit version (Plotly charts).
- `make_sludge_csv.py` unpacks the Eurostat download with Python's `gzip` module and writes
  `data/eurostat_sludge.csv` (run `python make_sludge_csv.py` to rebuild it).
- The "Means and Std for flow charts" files are included but not used. They are an aggregated
  version of the same results.

## Run it locally (Windows)

**HTML dashboard:** double-click `dashboard/index.html`, or open it in any browser.

**Streamlit version / rebuilding the data:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

## Limitations (what it can't do)

- **Model, not measurement.** All flows are model estimates for Europe as a whole: no countries,
  no rivers, no concentrations. The model ends in 2020.
- **Units** are not stated in the Zenodo files. We show them as tonnes per year, as in the paper.
- **Uncertainty:** the bands are the 25th–75th percentiles of the model's simulations. The
  distributions are skewed, so the mean sometimes lies above the 75th percentile. For grouped
  categories (e.g. "Landfill" = several model flows), we add up the per-flow percentiles. This is
  an approximation, not the true percentile of the total.
- **Our grouping** of model nodes into stages and destinations is our own choice (see
  `nano_data.py`). "Eliminated" means the model counts the material as no longer present as a
  nanomaterial (dissolved, transformed or burned).
- **Sediment** is not in this model; it ends at surface water. **Wastewater** in tab 4
  ("Is it measured?") is a pathway (all material entering wastewater), not a final destination.
- **Data quirks we found:** the silver (Ag) files contain no flow to sludge-treated soil, which we
  show as-is. The ZnO files contain one row twice (sewer overflow → surface water); we count it
  once, which matches the dataset's own flow-chart file.
- **Monitoring table:** 20 rows from a time-boxed search. It is not a systematic review, and
  absence of evidence in our search is not proof that nobody measures it. Covers only these four
  materials.
- **"Can anyone even see it?" chart:** only two rows, both carbon nanotubes. The predicted
  concentrations come from a **Danish** model (Denmark, not the EU), so they are not directly
  comparable with the EU tonnages elsewhere in the app. Gap factors are rounded to an order of
  magnitude. On a log scale, bar length depends on where the axis starts; compare where bars end.
- **Sewage sludge chart:** each country's latest reported year, which for Portugal, the UK
  (both 2012) and Italy (2010) is old; most others are 2022–2024. "Compost & other applications"
  mixes uses that put sludge on soil with ones that may not. The model's sludge-to-soil line is
  for model years (≤ 2020), the Eurostat bars mostly for 2024. We only show that practice varies;
  we have not re-run the model per country, so the chart does not say how much nanomaterial
  reaches soil in Austria.
- **"After the headlines" chart:** Google Trends is **relative search interest**, not news volume
  or the number of articles. It covers one English search term, and a fall can also mean people
  search other words (e.g. "nanomaterials"). The production line is the Empa model's estimate,
  not reported statistics. The chart shows the two trends side by side; it does not show that
  one causes the other.
- **R-Nano boxes:** tonnage **bands** for **France only**, not exact amounts and not EU totals, so
  they can't be compared directly with the model's EU tonnages. The registry gives no amount per
  use, so uses are listed in no particular order (not "main" uses). Free-text use entries
  (code 0, e.g. "Cosmetique", "Non connu") are left out; cosmetics still appear for TiO₂ and ZnO
  through the standard code PC39.
- **Size blind spot chart:** Best-case sizes come from specialist lab setups, not routine
  monitoring; values are from individual studies.

## Pre-existing code

None. All code was written during the hackathon. The data files are third-party (see above).
`dashboard/plotly.min.js` is the unchanged Plotly.js library (MIT licence, © Plotly, Inc.),
copied from the plotly Python package so the dashboard works offline.

## AI tools used

- **Claude Code (Claude Opus 5.5)** in VS Code: inspected the CSV structure, wrote `nano_data.py`,
  `app.py`, `make_dashboard_data.py`, `make_sludge_csv.py`, the HTML dashboard and the demo-video recording scripts, ran automated
  checks (every tab × material × year) and screenshots, fixed bugs, set up the GitHub repo, and
  drafted this README. All numbers quoted here were produced by running the code on the data.
- **Claude (chat, claude.ai):** narrowing the idea, finding the data sources (Empa/Zenodo, EUON,
  R-Nano, Danish EPA, Eurostat), researching and compiling `data/measurement_gap.csv` and
  `data/detection_vs_predicted.csv` with sources, planning the schedule, and step-by-step help
  with setup (GitHub login, downloads). The judgements in the gap file were made by Claude from
  published sources and reviewed by me.

Details and a running log: [AI_USE.md](AI_USE.md).
