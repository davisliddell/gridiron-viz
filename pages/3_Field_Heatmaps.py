"""Field-position heatmaps — where players actually produce.

Receivers get a target-depth chart (depth × direction); rushers get a run-gap
chart (which hole they run through). Built from play-by-play, so it shows
tendency and outcome, not just totals.
"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from gridiron import data, theme, ui

ui.page_setup(
    "Field Heatmaps",
    "Where on the field does each player produce? Target depth for receivers, "
    "run gaps for rushers — straight from play-by-play.",
    icon="🗺️",
)

season = ui.season_selector()
map_type = st.sidebar.radio("Map type", ["Receiving (target depth)", "Rushing (run gaps)"])
is_rec = map_type.startswith("Receiving")

CELL_METRICS = {
    "Volume (plays)": ("count", "{:.0f}"),
    "Yards": ("yards_gained", "{:.0f}"),
    "EPA per play": ("epa", "{:.2f}"),
    "Success rate %": ("success", "{:.0f}"),
}
metric_label = st.sidebar.selectbox("Cell value", list(CELL_METRICS))
value_col, cell_fmt = CELL_METRICS[metric_label]

with st.spinner(f"Loading {season} play-by-play…"):
    pbp = data.pbp(season)

DEPTH_ORDER = ["Behind LOS", "Short (0–9)", "Intermed. (10–19)", "Deep (20+)"]
GAP_ORDER = ["Left end", "Left tackle", "Left guard", "Middle",
             "Right guard", "Right tackle", "Right end"]


def depth_bin(ay: float) -> str:
    if pd.isna(ay):
        return None
    if ay < 0:
        return "Behind LOS"
    if ay < 10:
        return "Short (0–9)"
    if ay < 20:
        return "Intermed. (10–19)"
    return "Deep (20+)"


def gap_label(loc, gap) -> str:
    if loc == "middle":
        return "Middle"
    if loc in ("left", "right") and gap in ("end", "tackle", "guard"):
        return f"{loc.capitalize()} {gap}"
    return None


def agg_cell(df: pd.DataFrame) -> float:
    if df.empty:
        return np.nan
    if value_col == "count":
        return float(len(df))
    if value_col == "success":
        return float((df["epa"] > 0).mean() * 100)
    if value_col == "epa":
        return float(df["epa"].mean())
    return float(df[value_col].sum())


# --- Player pool from those who actually recorded plays this season ---
id_col = "receiver_player_id" if is_rec else "rusher_player_id"
name_col = "receiver_player_name" if is_rec else "rusher_player_name"
play_filter = pbp["play_type"] == ("pass" if is_rec else "run")
plays = pbp[play_filter & pbp[id_col].notna()].copy()

vol = plays.groupby([id_col, name_col]).size().reset_index(name="n")
vol = vol[vol["n"] >= (20 if is_rec else 15)].sort_values("n", ascending=False)
pick_labels = {f'{r[name_col]}  ({int(r.n)} {"carries" if not is_rec else "targets"})': r[id_col]
               for _, r in vol.iterrows()}

max_sel = 2 if is_rec else 4
chosen = st.multiselect("Players to compare", list(pick_labels),
                        default=list(pick_labels)[:2], max_selections=max_sel)
chosen_ids = [pick_labels[c] for c in chosen]
if not chosen_ids:
    st.info("Pick at least one player above.")
    st.stop()

if is_rec:
    plays["_depth"] = plays["air_yards"].map(depth_bin)
    plays["_dir"] = plays["pass_location"].str.capitalize()
    DIRS = ["Left", "Middle", "Right"]

    fig = make_subplots(rows=1, cols=len(chosen_ids),
                        subplot_titles=[c.split("  (")[0] for c in chosen],
                        horizontal_spacing=0.12)
    grids = []
    for pid in chosen_ids:
        pdata = plays[plays[id_col] == pid]
        grid = np.full((len(DEPTH_ORDER), len(DIRS)), np.nan)
        for i, d in enumerate(DEPTH_ORDER):
            for j, dr in enumerate(DIRS):
                grid[i, j] = agg_cell(pdata[(pdata["_depth"] == d) & (pdata["_dir"] == dr)])
        grids.append(grid)
    zmin = np.nanmin([np.nanmin(g) for g in grids])
    zmax = np.nanmax([np.nanmax(g) for g in grids])
    for k, (pid, grid) in enumerate(zip(chosen_ids, grids), start=1):
        text = [[("" if np.isnan(v) else cell_fmt.format(v)) for v in row] for row in grid]
        fig.add_trace(go.Heatmap(
            z=grid, x=DIRS, y=DEPTH_ORDER, zmin=zmin, zmax=zmax,
            colorscale=theme.SEQUENTIAL_BLUE, showscale=(k == len(chosen_ids)),
            text=text, texttemplate="%{text}", textfont=dict(color=theme.INK, size=13),
            xgap=2, ygap=2,
            hovertemplate="%{y} %{x}<br>" + metric_label + ": %{z:.2f}<extra></extra>",
            colorbar=dict(title=metric_label, outlinewidth=0, tickcolor=theme.MUTED),
        ), row=1, col=k)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(showgrid=False)
    theme.apply(fig, height=480)
    fig.for_each_annotation(lambda a: a.update(font=dict(color=theme.INK, size=14)))
    st.plotly_chart(fig, width='stretch')
    st.caption("Rows = target depth (line of scrimmage at bottom). Columns = "
               "direction from the QB's view. Shared color scale across players.")
else:
    plays["_gap"] = [gap_label(l, g) for l, g in zip(plays["run_location"], plays["run_gap"])]
    grid = np.full((len(chosen_ids), len(GAP_ORDER)), np.nan)
    ylabels = []
    for i, pid in enumerate(chosen_ids):
        pdata = plays[plays[id_col] == pid]
        ylabels.append([c for c in chosen if pick_labels[c] == pid][0].split("  (")[0])
        for j, g in enumerate(GAP_ORDER):
            grid[i, j] = agg_cell(pdata[pdata["_gap"] == g])
    text = [[("" if np.isnan(v) else cell_fmt.format(v)) for v in row] for row in grid]
    fig = go.Figure(go.Heatmap(
        z=grid, x=GAP_ORDER, y=ylabels, colorscale=theme.SEQUENTIAL_BLUE,
        text=text, texttemplate="%{text}", textfont=dict(color=theme.INK, size=13),
        xgap=2, ygap=2,
        hovertemplate="%{y}<br>%{x}: %{z:.2f}<extra></extra>",
        colorbar=dict(title=metric_label, outlinewidth=0, tickcolor=theme.MUTED),
    ))
    theme.apply(fig, height=120 + 70 * len(chosen_ids), showlegend=False)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width='stretch')
    st.caption("Columns run left-to-right across the offensive line. "
               "Gaps come from play-by-play run location & gap tags.")
