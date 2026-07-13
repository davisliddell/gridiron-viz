# 🏈 Gridiron Viz — API

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2a78d6.svg)](LICENSE)

FastAPI backend for **Gridiron Viz** — interactive visualizations comparing how
NFL players actually play, built on free [nflverse](https://github.com/nflverse)
play-by-play data (1999–present) via
[`nflreadpy`](https://pypi.org/project/nflreadpy/).

This repo serves clean JSON; the front-end lives in
**[gridiron-web](https://github.com/davisliddell/gridiron-web)** (Next.js +
react-plotly.js).

![Player Cards — percentile radar comparing quarterbacks](docs/player_cards.png)

Four comparison lenses, all backed by this API:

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

# Run the API
uvicorn api.main:app --port 8000 --reload
```

Interactive docs at http://localhost:8000/docs. The first request for a season
downloads and caches its nflverse data (a few seconds); afterwards it's instant.

Then start the front-end — see
[gridiron-web](https://github.com/davisliddell/gridiron-web).

## Endpoints

| Endpoint | Returns |
|----------|---------|
| `GET /api/meta` | Season range + positions |
| `GET /api/pool?season=&position=` | Qualified pool: derived metrics, percentile ranks, volume (powers Player Cards + Efficiency) |
| `GET /api/similarity?season=&position=&player_id=` | Nearest comps + PCA style-map coordinates |
| `GET /api/heatmap/players?season=&mode=rec\|rush` | Player pick-list with play volume |
| `GET /api/heatmap?season=&mode=&metric=&player_ids=` | Aggregated depth/gap grids |

## Project layout

```
api/
  main.py                  # FastAPI app + CORS
  routers.py               # Endpoints (thin HTTP over the core)
  schemas.py               # Pydantic response models
gridiron/
  data.py                  # Cached nflverse loaders (polars -> pandas, cachetools)
  metrics.py               # Per-position metric definitions + percentiles
  pool.py                  # Qualified-pool payload builder
  similarity.py            # z-score → nearest-neighbor comps + PCA
  heatmaps.py              # Play-by-play depth/gap aggregation
scripts/
  parity_check.py          # Asserts the compute matches the original app
```

## Design notes

- **Metrics are rates, not totals.** Players are compared per-dropback,
  per-target, and per-carry so usage doesn't distort the picture. Definitions
  live in one place (`gridiron/metrics.py`) and drive every endpoint.
- **Qualified pools.** Each position has a games + volume floor so percentiles
  aren't polluted by tiny samples.
- **Live data, bounded memory.** Seasons are downloaded on demand and cached
  in-process with `cachetools` (LRU-bounded so switching seasons doesn't grow
  memory without limit).

## Glossary

**EPA** Expected Points Added · **CPOE** Completion % Over Expected ·
**WOPR** Weighted Opportunity Rating · **YAC** Yards After Catch ·
**aDOT** average Depth Of Target · **RACR/PACR** receiver/passer air-conversion ratios.

## License

[MIT](LICENSE) © Davis Liddell. Player data courtesy of the
[nflverse](https://github.com/nflverse) project.
