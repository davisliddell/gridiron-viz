"""Qualified-pool payload builder.

Wraps ``data.qualified`` → ``metrics.derive`` → ``metrics.percentile_ranks``
plus display labels and per-position volume into one JSON-ready structure. This
single payload powers both the Player Cards and Efficiency vs. Volume views.
"""
from __future__ import annotations

import pandas as pd

from . import data, metrics

# Usage/volume column per position (the scatter's default X axis).
VOLUME: dict[str, tuple[str, str]] = {
    "QB": ("attempts", "Pass attempts"),
    "RB": ("carries", "Carries"),
    "WR": ("targets", "Targets"),
    "TE": ("targets", "Targets"),
}


def _num(value) -> float | None:
    """A JSON-safe float (NaN/None -> None)."""
    if value is None or pd.isna(value):
        return None
    return float(value)


def specs_payload(position: str) -> list[dict]:
    """The position's metric catalog: key, label, direction, format spec."""
    return [
        {"key": m.key, "label": m.label, "better": m.better, "fmt": m.fmt}
        for m in metrics.METRICS[position]
    ]


def build_pool(season: int, position: str) -> dict:
    """Full qualified pool with derived metrics, percentile ranks & volume."""
    raw = data.player_season_stats(season)
    pool = metrics.derive(data.qualified(raw, position), position).reset_index(drop=True)
    specs = metrics.METRICS[position]
    vol_col, vol_label = VOLUME[position]

    base = {
        "season": season,
        "position": position,
        "pool_size": int(len(pool)),
        "specs": specs_payload(position),
        "players": [],
    }
    if pool.empty:
        return base

    ranks = metrics.percentile_ranks(pool, position)
    labels = data.label_series(pool)
    names = pool["player_display_name"].fillna(pool["player_name"])
    teams = pool["recent_team"].fillna("FA")

    players = []
    for i in range(len(pool)):
        row = pool.iloc[i]
        players.append({
            "player_id": row["player_id"],
            "display_name": names.iloc[i],
            "team": teams.iloc[i],
            "label": labels.iloc[i],
            "metrics": {m.key: _num(row[m.key]) for m in specs},
            "metrics_fmt": {m.key: metrics.format_value(m, row[m.key]) for m in specs},
            "ranks": {m.key: _num(ranks.iloc[i][m.key]) for m in specs},
            "volume": {"col": vol_col, "label": vol_label, "value": _num(row[vol_col])},
        })
    base["players"] = players
    return base
