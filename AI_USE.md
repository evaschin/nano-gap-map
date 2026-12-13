# AI use log

Hackathon rule: declare which AI tools were used and how.

## Tools

- **Claude Code** (Anthropic, model Claude Opus 5.5), running in VS Code.
- **Claude** (chat, claude.ai): _TODO (Eva): add what you used it for._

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
- Eva supplied `data/measurement_gap.csv` (her own literature assessment); Claude Code adapted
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

Human decisions (Eva): project idea and scope, choice of dataset, the monitoring assessment in
`data/measurement_gap.csv`, the detection-limit comparison in `data/detection_vs_predicted.csv`.
