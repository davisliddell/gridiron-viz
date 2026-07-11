"""Data access layer.

Wraps nflreadpy (which returns polars) and hands the rest of the app tidy
pandas DataFrames. Everything is cached with Streamlit's data cache so a season
is downloaded and cleaned once per session.
"""
from __future__ import annotations

import nflreadpy as nfl
import pandas as pd
import streamlit as st

# nflverse play-by-play / player stats begin in 1999.
FIRST_SEASON = 1999
# Latest season with data available (regular season complete). Adjust as needed.
LATEST_SEASON = 2025

SKILL_POSITIONS = ["QB", "RB", "WR", "TE"]


def seasons() -> list[int]:
    return list(range(LATEST_SEASON, FIRST_SEASON - 1, -1))


@st.cache_data(show_spinner=False, max_entries=8)
def player_season_stats(season: int, summary_level: str = "reg") -> pd.DataFrame:
    """Season-aggregated per-player stats (EPA, CPOE, target share, …)."""
    df = nfl.load_player_stats(season, summary_level=summary_level).to_pandas()
    return df


@st.cache_data(show_spinner=False)
def players_meta() -> pd.DataFrame:
    """Static player metadata (name, position, headshot, team, draft…)."""
    return nfl.load_players().to_pandas()


# Only the play-by-play columns the heatmaps actually use. Keeping just these
# cuts a cached season from ~370 columns to a dozen — important on a memory-
# constrained shared host.
_PBP_COLS = [
    "play_type", "air_yards", "pass_location", "run_location", "run_gap",
    "epa", "yards_gained",
    "receiver_player_id", "receiver_player_name",
    "rusher_player_id", "rusher_player_name",
]


@st.cache_data(show_spinner=False, max_entries=2)
def pbp(season: int) -> pd.DataFrame:
    """Play-by-play for a season, trimmed to the columns the app uses.

    ``max_entries=2`` bounds memory so switching seasons doesn't accumulate
    full-season frames indefinitely.
    """
    df = nfl.load_pbp(season).to_pandas()
    keep = [c for c in _PBP_COLS if c in df.columns]
    return df[keep]


def qualified(
    df: pd.DataFrame, position: str, min_games: int = 6
) -> pd.DataFrame:
    """Players at a position with enough playing time to compare fairly."""
    out = df[(df["position"] == position) & (df["games"] >= min_games)].copy()

    # Volume floor per position so percentiles aren't polluted by tiny samples.
    volume_floor = {
        "QB": ("attempts", 100),
        "RB": ("carries", 40),
        "WR": ("targets", 30),
        "TE": ("targets", 20),
    }
    if position in volume_floor:
        col, floor = volume_floor[position]
        if col in out.columns:
            out = out[out[col].fillna(0) >= floor]
    return out.reset_index(drop=True)


def label_series(df: pd.DataFrame) -> pd.Series:
    """A display label like 'Player Name (TEAM)' for pickers."""
    team = df["recent_team"].fillna("FA")
    return df["player_display_name"].fillna(df["player_name"]) + " (" + team + ")"
