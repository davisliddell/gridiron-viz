"""Field-position heatmaps — where players actually produce.

Receivers get a target-depth grid (depth × direction); rushers get a run-gap
grid (which hole they run through). Built from play-by-play. Pure compute —
returns JSON-ready dicts of grids and formatted cell text.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data

DEPTH_ORDER = ["Behind LOS", "Short (0–9)", "Intermed. (10–19)", "Deep (20+)"]
GAP_ORDER = ["Left end", "Left tackle", "Left guard", "Middle",
             "Right guard", "Right tackle", "Right end"]
DIRS = ["Left", "Middle", "Right"]

# Cell aggregation: label -> (value key, python format spec).
CELL_METRICS: dict[str, tuple[str, str]] = {
    "Volume (plays)": ("count", "{:.0f}"),
    "Yards": ("yards_gained", "{:.0f}"),
    "EPA per play": ("epa", "{:.2f}"),
    "Success rate %": ("success", "{:.0f}"),
}

# Minimum plays to appear in the picker, and max players comparable, per mode.
_MIN_PLAYS = {"rec": 20, "rush": 15}
_MAX_SEL = {"rec": 2, "rush": 4}
_UNIT = {"rec": "targets", "rush": "carries"}


def depth_bin(ay: float) -> str | None:
    if pd.isna(ay):
        return None
    if ay < 0:
        return "Behind LOS"
    if ay < 10:
        return "Short (0–9)"
    if ay < 20:
        return "Intermed. (10–19)"
    return "Deep (20+)"


def gap_label(loc, gap) -> str | None:
    if loc == "middle":
        return "Middle"
    if loc in ("left", "right") and gap in ("end", "tackle", "guard"):
        return f"{loc.capitalize()} {gap}"
    return None


def agg_cell(df: pd.DataFrame, value_col: str) -> float:
    """Aggregate one grid cell for the chosen metric."""
    if df.empty:
        return np.nan
    if value_col == "count":
        return float(len(df))
    if value_col == "success":
        return float((df["epa"] > 0).mean() * 100)
    if value_col == "epa":
        return float(df["epa"].mean())
    return float(df[value_col].sum())


def _plays(season: int, mode: str):
    """Play-by-play rows for the mode, plus its id/name columns."""
    is_rec = mode == "rec"
    id_col = "receiver_player_id" if is_rec else "rusher_player_id"
    name_col = "receiver_player_name" if is_rec else "rusher_player_name"
    pbp = data.pbp(season)
    play_filter = pbp["play_type"] == ("pass" if is_rec else "run")
    plays = pbp[play_filter & pbp[id_col].notna()].copy()
    return plays, id_col, name_col


def player_list(season: int, mode: str) -> list[dict]:
    """Players with enough plays this season, sorted by volume."""
    plays, id_col, name_col = _plays(season, mode)
    vol = plays.groupby([id_col, name_col]).size().reset_index(name="n")
    vol = vol[vol["n"] >= _MIN_PLAYS[mode]].sort_values("n", ascending=False)
    unit = _UNIT[mode]
    return [{
        "player_id": r[id_col],
        "name": r[name_col],
        "n": int(r["n"]),
        "label": f'{r[name_col]}  ({int(r["n"])} {unit})',
    } for _, r in vol.iterrows()]


def _cell(v: float) -> float | None:
    return None if v is None or np.isnan(v) else float(v)


def build_heatmap(season: int, mode: str, metric_label: str,
                  player_ids: list[str]) -> dict:
    if metric_label not in CELL_METRICS:
        metric_label = next(iter(CELL_METRICS))
    value_col, cell_fmt = CELL_METRICS[metric_label]
    plays, id_col, name_col = _plays(season, mode)

    # Name lookup restricted to the requested players.
    names = (plays.groupby(id_col)[name_col].first().to_dict())

    def fmt(v):
        return "" if (v is None or np.isnan(v)) else cell_fmt.format(v)

    if mode == "rec":
        plays["_depth"] = plays["air_yards"].map(depth_bin)
        plays["_dir"] = plays["pass_location"].str.capitalize()
        players, grids = [], []
        for pid in player_ids:
            pdata = plays[plays[id_col] == pid]
            grid = np.full((len(DEPTH_ORDER), len(DIRS)), np.nan)
            for i, d in enumerate(DEPTH_ORDER):
                for j, dr in enumerate(DIRS):
                    grid[i, j] = agg_cell(pdata[(pdata["_depth"] == d) & (pdata["_dir"] == dr)], value_col)
            grids.append(grid)
            players.append({"player_id": pid, "name": names.get(pid, pid), "grid": grid})
        # Shared color scale across players (None when every cell is empty).
        stacked = np.concatenate([g.ravel() for g in grids]) if grids else np.array([])
        has_values = stacked.size and not np.all(np.isnan(stacked))
        zmin = float(np.nanmin(stacked)) if has_values else None
        zmax = float(np.nanmax(stacked)) if has_values else None
        for p in players:
            g = p.pop("grid")
            p["text"] = [[fmt(v) for v in row] for row in g]
            p["grid"] = [[_cell(v) for v in row] for row in g]
        return {
            "mode": "rec", "metric_label": metric_label,
            "depth_order": DEPTH_ORDER, "dirs": DIRS,
            "zmin": zmin, "zmax": zmax, "players": players,
        }

    # Rushing: one row per player across the run gaps.
    plays["_gap"] = [gap_label(l, g) for l, g in zip(plays["run_location"], plays["run_gap"])]
    grid = np.full((len(player_ids), len(GAP_ORDER)), np.nan)
    row_players = []
    for i, pid in enumerate(player_ids):
        pdata = plays[plays[id_col] == pid]
        row_players.append({"player_id": pid, "name": names.get(pid, pid)})
        for j, g in enumerate(GAP_ORDER):
            grid[i, j] = agg_cell(pdata[pdata["_gap"] == g], value_col)
    return {
        "mode": "rush", "metric_label": metric_label,
        "gap_order": GAP_ORDER, "players": row_players,
        "grid": [[_cell(v) for v in row] for row in grid],
        "text": [[fmt(v) for v in row] for row in grid],
    }
