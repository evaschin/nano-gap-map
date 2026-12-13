# AI use log

Hackathon rule: declare which AI tools were used and how.

## Tools

- **Claude Code** (Anthropic, model Claude Opus 5.5), running in VS Code.
- **Claude** (chat, claude.ai): _TODO (Eva): add what you used it for._

## Log

### Sun 13 Dec 2026 (UTC)

- ~11:15: Claude Code made the first commit (instructions, .gitignore, Zenodo data). It also
  checked the Zenodo record page for title, authors, DOI and licence (CC BY-SA 4.0).
- ~11:20: Claude Code inspected all CSVs (columns, flows, end points, mass balance). It found
  that the files differ by material in node names, that one ZnO row is duplicated, and that
  in-use stock explains why inputs exceed end points.
- ~11:45: Claude Code wrote `nano_data.py` (loading, grouping into stages, destinations) and
  verified that all stages balance for every material and year.
- ~12:00: Claude Code wrote `app.py` (Sankey, compartment trends with Q25–Q75, Measured? page).
- ~12:15: Eva supplied `data/measurement_gap.csv` (her own literature assessment). Claude Code
  adapted the Measured? page to its columns.
- ~12:20–12:40: Claude Code tested every page × material × year with Streamlit's AppTest, took
  screenshots with headless Edge, fixed a crash (no Ag sludge-soil data) and Sankey layout
  loops, and drafted README.md and this log.

Human decisions (Eva): project idea and scope, choice of dataset, the monitoring assessment in
`data/measurement_gap.csv`.
