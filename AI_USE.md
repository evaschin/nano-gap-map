# AI use log

Hackathon rule: declare which AI tools were used and how.

## Tools

- **Claude Code** (Anthropic, model Claude Opus 5.5), running in VS Code.
- **Claude** (chat, claude.ai): narrowing the idea, finding the data sources (Empa/Zenodo, EUON,
  R-Nano, Danish EPA, Eurostat), researching and compiling `data/measurement_gap.csv` and
  `data/detection_vs_predicted.csv` with sources, planning the schedule, and step-by-step help
  with setup (GitHub login, downloads). The judgements in the gap file were made by Claude from
  published sources and reviewed by me.

## Log

### Sun 13 Dec 2026, about 12:15–12:30 Berlin time (11:15–11:30 UTC)

- Claude Code made the first commit (instructions, .gitignore, Zenodo data) and checked the
  Zenodo record page for title, authors, DOI and licence (CC BY-SA 4.0).
- Claude Code inspected all CSVs (columns, flows, end points, mass balance). It found that node
  names differ between materials, that one ZnO row is duplicated, and that in-use stock explains
  why inputs exceed end points.
- Claude Code wrote `nano_data.py` (loading, grouping into stages, destinations) and verified
  that all stages balance for every material and year.
- Claude Code wrote `app.py` (Sankey, compartment trends with Q25–Q75, Measured? page).
- Eva supplied `data/measurement_gap.csv` (compiled with Claude chat from published sources, reviewed by Eva); Claude Code adapted
  the Measured? page to its columns.
- Claude Code tested every page × material × year with Streamlit's AppTest, took screenshots
  with headless Edge, fixed a crash (no Ag sludge-soil data) and Sankey layout loops, and
  drafted README.md and this log.

### Sun 13 Dec 2026, about 12:30 Berlin time (11:30 UTC)

- A second Claude Code session (repo setup) installed the GitHub CLI, re-ran every page ×
  material × year combination headlessly (36/36 passed) and started the real server to check it
  responds. It changed the commit email to Eva's GitHub noreply address (author dates and file
  contents unchanged), then created this public repo and pushed, after Eva gave the go-ahead.

### Sun 13 Dec 2026, about 12:40–12:50 Berlin time

- Eva supplied the content of `data/detection_vs_predicted.csv` (Danish-model predictions and
  detection limits for CNT, with sources and gap factors). Claude Code created the file, checked
  the unit conversion and gap factors, added the "Can anyone even see it?" log-scale chart to the
  Measured? page with a note that the predictions come from a Denmark model, re-ran all checks
  and screenshots, and updated the README.

### Sun 13 Dec 2026, about 12:45–13:00 Berlin time

- Eva downloaded `data/env_ww_spd.sdmx.xml.gz` from Eurostat. Claude Code found that it is the
  dataset's structure file (code lists, no values) and proposed the Eurostat API link for the
  data. With Eva's OK, Claude Code downloaded it with curl (`data/env_ww_spd.csv.gz`) and wrote
  `make_sludge_csv.py`, which reads both files with Python's gzip module and writes
  `data/eurostat_sludge.csv`.
- Claude Code added the "Where sewage sludge goes on fields" chart (Austria highlighted).
  Checking the claim "sludge-treated soil is where the model predicts nanomaterials accumulate"
  against the model showed it holds for TiO₂ (largest environmental destination, 48%), partly
  for CNT (2nd, 22%) and not for ZnO (< 1%) or Ag (no such flow). So the note in the app is
  computed per material instead of stated for all. Claude Code also found that the model uses one
  EU-wide sludge split (51–58% to soil depending on year) and added it as a dashed line.
  It re-ran every page × material × year (36/36 passed), checked screenshots, and updated the README.

### Sun 13 Dec 2026, about 13:00–13:20 Berlin time

- Eva supplied `data/google_trends_nanotechnology.csv` (Google Trends export). Claude Code added
  the "After the headlines" chart (search interest vs. modelled EU production, 2004–2020) to the
  first page, recommended two panels on a shared year axis instead of a second y-axis (the four
  materials span four orders of magnitude), and updated the README.

### Sun 13 Dec 2026, about 13:20–13:25 Berlin time

- Eva supplied two R-Nano Excel files (France, declarations for 2024). Claude Code showed their
  structure, found the four materials by CAS number, and added a "Declared in France (R-Nano)"
  box per material (tonnage band + declared product/article categories, translated to standard
  English REACH names) to the first page, plus README source and limitation notes.

### Sun 13 Dec 2026, about 13:30–13:40 Berlin time

- Eva supplied the content of `data/size_detection_limits.csv` (smallest particle sizes
  single-particle ICP-MS can detect, with sources). Claude Code created the file, added the
  "The size blind spot" chart to the Measured? page (0–100 nm bars, invisible part shaded for
  best lab setup and standard instrument, empty "no data found" rows), updated the README and
  ran the checks.

### Sun 13 Dec 2026, about 14:42 Berlin time

- Eva supplied full citations for the size-chart sources (Lee et al. 2014, Environ Sci Technol;
  Hadioui et al. 2019, Analytical Chemistry). Claude Code replaced the earlier summary-page links
  in `data/size_detection_limits.csv`, the chart's sources section and the README.

### Sun 13 Dec 2026, about 14:45–14:50 Berlin time

- Eva asked for a README review pass for judges (her list of fixes). Claude Code softened
  absolute claims to "we found no …", removed sediment accumulation as a model claim, explained
  the 42% vs 48% figures (recomputed from the data), added a data licence line, used TiO₂
  consistently, and added a screenshot of the Measured? page (`docs/screenshot.png`).

### Sun 13 Dec 2026, about 14:50–15:00 Berlin time

- Eva asked to make the app's wording match the README. Claude Code changed visible labels to
  TiO₂ (data keys unchanged), softened firm wording ("Unmonitored release" → "No routine
  monitoring found", "whether anyone routinely monitors" → "whether our literature search found
  routine monitoring"), corrected "goes directly into the environment" to "ends up in the
  environment (by any route)", re-ran the checks and retook the README screenshot.

### Sun 13 Dec 2026, about 15:00–15:15 Berlin time

- Eva asked to redesign the app as a guided story (her spec: title + one sentence, three tabs
  "How does it get in?" / "Where does it end up?" / "Can anyone measure it?", one main chart and a
  takeaway per tab, notes and sources in expanders, sidebar only for material and year).
  Claude Code reorganised `app.py` accordingly (no data or features removed), made colours
  consistent (orange = environment, blue = still in products, grey = pathways), enlarged headline
  numbers, shortened the R-Nano use lists (full lists under "Details & sources"), updated the
  README's tab references and screenshot, and re-ran the checks (every material × year).

### Sun 13 Dec 2026, about 15:20–15:50 Berlin time

- Eva asked to make the wording sound less like AI, add more context about the data and the
  model, rework the visuals, and convert the app into an HTML file for further work. Claude Code
  listed the AI-sounding phrases (slogans like "which is exactly the point", dash-contrast
  punchlines, rhetorical chart titles, repeated "blind spot" catchphrase, symbols in prose,
  overstatements) and rewrote them in plain language. It wrote `make_dashboard_data.py` (exports
  all numbers to `dashboard/data.js`) and `dashboard/index.html` (new layout, four tabs including
  "About the data and the model", same charts in Plotly.js), and tested every tab × material ×
  year in a headless browser (336 runs, no errors).

### Sun 13 Dec 2026, about 15:50–16:15 Berlin time

- Storyline worked out in the chat: Claude Code proposed following nano-TiO₂ from headlines to
  field to lab and offered four candidate key sentences; Eva chose the TiO₂ focus, the "What would
  help" section with all four suggestions, and key sentence B ("Nearly half of the nano-TiO₂
  released into Europe's environment ends up on fields…"). Claude Code built it into the
  dashboard (new tab names, takeaways, section 4), added Eva's sentences to the README ("Why it
  matters", "Why 24 h is enough"), and published `dashboard/` with GitHub Pages.

### Sun 13 Dec 2026, about 16:15–16:30 Berlin time

- Eva asked to fix the sunscreen example, change the look of the Sankey diagram, and do a second,
  systematic pass on AI-sounding wording. Claude Code found that the old example was wrong for
  ZnO (in the model almost no ZnO reaches sludge-treated soil) and replaced it with one example
  per material, computed from the model. The Sankey now hides flows under 0.5% (with a toggle),
  shows tonnes at each destination, uses shorter labels and column headings. Claude Code
  extracted all visible text and rewrote the phrases listed in the chat (slogans, rhetorical
  set-ups, colon punchlines, signposting, abstract wording); section 3 is now "Is it measured?".
- Section 4 ("What would help") now follows the selected material: where to measure first, the
  model's main prediction to test, and the R-Nano declaration, all computed from the data
  (e.g. ZnO: bathing waters; CNT: air near factories; silver: streams below sewer overflows).

### Sun 13 Dec 2026, about 17:00–17:20 Berlin time

- Eva reviewed the dashboard and asked for: less explicit "blind spot" naming, context on the
  headlines and the problem, background on each material, a text-first structure, working
  controls, a simpler Sankey with interpretation, honest wording on the monitoring search, and
  sources for "What would help". Claude Code ran web searches to find and check the sources
  (Royal Society 2004, Benn & Westerhoff 2008, Kaegi 2008, Kim 2010, Kiser 2009, Westerhoff 2011,
  Gondikas 2014, Dahm 2012, Nowack 2015, EFSA 2021, EU sludge directive and its 2023
  evaluation); it read abstracts and summaries, not all full texts. It wrote the new "The
  problem" tab, the material cards, the "main pathways" Sankey (each pathway followed through the
  model's stages using the model's own proportions) and the box explaining how the monitoring
  table was made. It tested all tabs, materials, years and every button, slider and card with a
  headless browser. A parallel Claude Code session added the "Who else / What's missing / What it
  can't do" cards to tab 1.

### Sun 13 Dec 2026, about 17:30-18:00 Berlin time: demo video

- Claude Code wrote the narration script (`video/script.md`) and the recording code
  (`video/make_voiceover.ps1`, `video/make_video.py`). The voice is Windows' built-in
  text-to-speech (Microsoft Zira). The video is an automated screen recording of the real
  dashboard in Microsoft Edge (Playwright), with a drawn cursor and captions added to the page
  during recording; ffmpeg joined picture and voice.

### Sun 13 Dec 2026, about 18:20 Berlin time: README update

- Claude Code (repo session) brought the README in line with the redesigned dashboard: new
  title, tab references, the sewage sludge rules in "Why it matters", a list of the background
  sources cited in tabs 1 and 5, and an updated "AI tools used" line.

Human decisions (Eva): project idea and scope, choice of dataset, and review of the monitoring
assessment in `data/measurement_gap.csv` and the detection-limit comparison in
`data/detection_vs_predicted.csv` (both compiled with Claude chat).
