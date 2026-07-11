# 🏈 Gridiron Viz

[![Live demo](https://img.shields.io/badge/Live_demo-gridiron--viz.streamlit.app-FF4B4B?logo=streamlit&logoColor=white)](https://gridiron-viz.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2a78d6.svg)](LICENSE)

Interactive visualizations comparing how NFL players actually play — built on
free [nflverse](https://github.com/nflverse) play-by-play data (1999–present)
via [`nflreadpy`](https://pypi.org/project/nflreadpy/).

**▶ Try it live: [gridiron-viz.streamlit.app](https://gridiron-viz.streamlit.app/)**

![Player Cards — percentile radar comparing quarterbacks](docs/player_cards.png)

A Streamlit + Plotly app with four comparison lenses:

| Page | Question it answers |
|------|---------------------|
| **Player Cards** | Percentile "DNA" radar vs. every qualified player at the position. |
| **Efficiency vs. Volume** | Per-play value against usage — separates real production from empty stats. |
| **Field Heatmaps** | Target-depth charts (receivers) and run-gap charts (rushers) from play-by-play. |
| **Similarity Engine** | Nearest statistical comps + a 2-D PCA "style map". |

### More views

Field Heatmaps — where each receiver is targeted, by depth and direction:

![Field Heatmaps comparing two receivers' target-depth charts](docs/field_heatmaps.png)

Similarity Engine — closest statistical comps and a PCA style map:

![Similarity Engine showing nearest comps and a PCA scatter](docs/similarity.png)

## Quick start

```bash
# One-time setup (Python 3.10+)
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run
streamlit run app.py
```

Then open http://localhost:8501. The first load of a season downloads and caches
its data (a few seconds); afterwards it's instant.

## Project layout

```
app.py                     # Entry point + st.navigation (sets page config once)
views/                     # One Streamlit page per feature
  home.py
  player_cards.py
  efficiency_scatter.py
  field_heatmaps.py
  similarity.py
gridiron/
  data.py                  # Cached nflverse loaders (polars -> pandas)
  metrics.py               # Per-position metric definitions + percentiles
  theme.py                 # Palette + Plotly template (dark-mode, CVD-checked)
  ui.py                    # Shared Streamlit widgets & chrome
.streamlit/config.toml     # Theme
```

## Design notes

- **Metrics are rates, not totals.** Players are compared per-dropback, per-target,
  and per-carry so usage doesn't distort the picture. Definitions live in one place
  (`gridiron/metrics.py`) and drive every page.
- **Qualified pools.** Each position has a games + volume floor so percentiles
  aren't polluted by tiny samples.
- **One visual system.** All charts share a validated dark palette and Plotly
  template (`gridiron/theme.py`).

## Glossary

**EPA** Expected Points Added · **CPOE** Completion % Over Expected ·
**WOPR** Weighted Opportunity Rating · **YAC** Yards After Catch ·
**aDOT** average Depth Of Target · **RACR/PACR** receiver/passer air-conversion ratios.

## License

[MIT](LICENSE) © Davis Liddell. Player data courtesy of the
[nflverse](https://github.com/nflverse) project.
