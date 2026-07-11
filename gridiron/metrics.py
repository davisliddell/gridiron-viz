"""Position-aware metrics.

Raw nflverse columns are mostly season totals. To compare players of different
usage fairly we derive *rate* metrics (per dropback, per target, per carry) and
then rank each player against the qualified pool at their position.

`METRICS[position]` is the single source of truth for which stats matter at a
position, their display label, whether higher is better, and how to format them.
The player cards, the scatter axes, and the similarity feature set all read from
here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Metric:
    key: str                       # derived column name
    label: str                     # display label
    better: str                    # "high" or "low"
    fmt: str                       # python format spec, e.g. "{:.2f}"
    compute: Callable[[pd.DataFrame], pd.Series]  # how to derive it


def _div(num: pd.Series, den: pd.Series) -> pd.Series:
    """Safe division: 0/nan denominators become NaN rather than inf."""
    den = den.replace(0, np.nan)
    return num / den


# Each metric knows how to compute itself from the raw season-stats frame.
METRICS: dict[str, list[Metric]] = {
    "QB": [
        Metric("epa_per_db", "EPA / dropback", "high", "{:.3f}",
               lambda d: _div(d["passing_epa"], d["attempts"] + d["sacks_suffered"].fillna(0))),
        Metric("cpoe", "CPOE", "high", "{:+.1f}", lambda d: d["passing_cpoe"]),
        Metric("comp_pct", "Completion %", "high", "{:.1f}",
               lambda d: _div(d["completions"], d["attempts"]) * 100),
        Metric("ypa", "Yards / attempt", "high", "{:.1f}",
               lambda d: _div(d["passing_yards"], d["attempts"])),
        Metric("td_pct", "TD %", "high", "{:.1f}",
               lambda d: _div(d["passing_tds"], d["attempts"]) * 100),
        Metric("int_pct", "INT %", "low", "{:.1f}",
               lambda d: _div(d["passing_interceptions"], d["attempts"]) * 100),
        Metric("sack_pct", "Sack %", "low", "{:.1f}",
               lambda d: _div(d["sacks_suffered"], d["attempts"] + d["sacks_suffered"].fillna(0)) * 100),
        Metric("adot", "Avg depth of target", "high", "{:.1f}",
               lambda d: _div(d["passing_air_yards"], d["attempts"])),
    ],
    "RB": [
        Metric("rush_epa_att", "Rush EPA / carry", "high", "{:.3f}",
               lambda d: _div(d["rushing_epa"], d["carries"])),
        Metric("ypc", "Yards / carry", "high", "{:.1f}",
               lambda d: _div(d["rushing_yards"], d["carries"])),
        Metric("rush_fd_pct", "Rush 1st-down %", "high", "{:.1f}",
               lambda d: _div(d["rushing_first_downs"], d["carries"]) * 100),
        Metric("explosive_pct", "Explosive rush % (20+)", "high", "{:.1f}",
               lambda d: _div(d["rushing_20"], d["carries"]) * 100),
        Metric("rush_td_pct", "Rush TD %", "high", "{:.1f}",
               lambda d: _div(d["rushing_tds"], d["carries"]) * 100),
        Metric("rec_yards", "Receiving yards", "high", "{:.0f}",
               lambda d: d["receiving_yards"].fillna(0)),
        Metric("rec_epa_tgt", "Rec EPA / target", "high", "{:.3f}",
               lambda d: _div(d["receiving_epa"], d["targets"])),
        Metric("fumble_rate", "Fumble rate / touch", "low", "{:.2f}",
               lambda d: _div(d["rushing_fumbles"].fillna(0), d["carries"] + d["receptions"].fillna(0)) * 100),
    ],
    "WR": [
        Metric("rec_epa_tgt", "Rec EPA / target", "high", "{:.3f}",
               lambda d: _div(d["receiving_epa"], d["targets"])),
        Metric("ypr", "Yards / reception", "high", "{:.1f}",
               lambda d: _div(d["receiving_yards"], d["receptions"])),
        Metric("catch_pct", "Catch %", "high", "{:.1f}",
               lambda d: _div(d["receptions"], d["targets"]) * 100),
        Metric("yac_rec", "YAC / reception", "high", "{:.1f}",
               lambda d: _div(d["receiving_yards_after_catch"], d["receptions"])),
        Metric("target_share", "Target share %", "high", "{:.1f}",
               lambda d: d["target_share"].fillna(0) * 100),
        Metric("air_yards_share", "Air-yards share %", "high", "{:.1f}",
               lambda d: d["air_yards_share"].fillna(0) * 100),
        Metric("wopr", "WOPR", "high", "{:.2f}", lambda d: d["wopr"].fillna(0)),
        Metric("rec_fd_pct", "1st-down / target %", "high", "{:.1f}",
               lambda d: _div(d["receiving_first_downs"], d["targets"]) * 100),
    ],
}
# Tight ends use the same receiving metric set as wideouts.
METRICS["TE"] = METRICS["WR"]


def derive(df: pd.DataFrame, position: str) -> pd.DataFrame:
    """Return df with all derived metric columns for a position added."""
    out = df.copy()
    for m in METRICS[position]:
        out[m.key] = m.compute(df)
    return out


def percentile_ranks(df: pd.DataFrame, position: str) -> pd.DataFrame:
    """Percentile (0–100) of each player vs the pool for each metric.

    For 'low is better' metrics the rank is inverted so higher percentile always
    means 'better'.
    """
    ranks = pd.DataFrame(index=df.index)
    for m in METRICS[position]:
        pct = df[m.key].rank(pct=True) * 100
        if m.better == "low":
            pct = 100 - pct
        ranks[m.key] = pct
    return ranks


def format_value(metric: Metric, value: float) -> str:
    if pd.isna(value):
        return "—"
    return metric.fmt.format(value)
