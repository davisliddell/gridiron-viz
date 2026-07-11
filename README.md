# 🏈 Gridiron Viz

Interactive visualizations comparing how NFL players actually play — built on
free [nflverse](https://github.com/nflverse) play-by-play data (1999–present)
via [`nflreadpy`](https://pypi.org/project/nflreadpy/).

A Streamlit + Plotly app with four comparison lenses:

| Page | Question it answers |
|------|---------------------|
| **Player Cards** | Percentile "DNA" radar vs. every qualified player at the position. |
| **Efficiency vs. Volume** | Per-play value against usage — separates real production from empty stats. |
| **Field Heatmaps** | Target-depth charts (receivers) and run-gap charts (rushers) from play-by-play. |
| **Similarity Engine** | Nearest statistical comps + a 2-D PCA "style map". |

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
