"""Visual system for Gridiron Viz.

Dark-mode-first palette lifted from a validated data-viz reference palette
(the categorical hues were CVD-checked as a set). Everything visual — Plotly
template, colorways, sequential/diverging ramps — is defined here so every page
reads as one system.
"""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

# --- Surfaces & ink (dark mode) ---
SURFACE = "#1a1a19"   # chart surface
PLANE = "#0d0d0d"     # page plane
INK = "#ffffff"       # primary text
INK_2 = "#c3c2b7"     # secondary text
MUTED = "#898781"     # axis labels / muted
GRID = "#2c2c2a"      # hairline gridline
AXIS = "#383835"      # baseline / axis line

# --- Categorical palette (dark steps, fixed order — assign by slot, never cycle) ---
CATEGORICAL = [
    "#3987e5",  # blue
    "#199e70",  # aqua
    "#c98500",  # yellow
    "#008300",  # green
    "#9085e9",  # violet
    "#e66767",  # red
    "#d55181",  # magenta
    "#d95926",  # orange
]

# --- Sequential ramp (blue, low→high; low recedes toward the dark surface) ---
SEQUENTIAL_BLUE = [
    [0.00, "#15223a"],
    [0.20, "#104281"],
    [0.40, "#184f95"],
    [0.60, "#256abf"],
    [0.80, "#3987e5"],
    [1.00, "#86b6ef"],
]

# --- Diverging ramp (red ↔ blue, gray midpoint) — e.g. EPA below/above average ---
DIVERGING = [
    [0.0, "#e66767"],
    [0.5, "#383835"],
    [1.0, "#3987e5"],
]

# --- Status (reserved; never used as a series color) ---
STATUS = {
    "good": "#0ca30c",
    "warning": "#fab219",
    "serious": "#ec835a",
    "critical": "#d03b3b",
}

FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def _register_template() -> None:
    axis = dict(
        showgrid=True,
        gridcolor=GRID,
        gridwidth=1,
        zeroline=False,
        linecolor=AXIS,
        tickcolor=AXIS,
        tickfont=dict(color=MUTED, size=12),
        title=dict(font=dict(color=INK_2, size=13)),
    )
    template = go.layout.Template(
        layout=dict(
            font=dict(family=FONT_FAMILY, color=INK_2, size=13),
            paper_bgcolor=SURFACE,
            plot_bgcolor=SURFACE,
            colorway=CATEGORICAL,
            title=dict(font=dict(color=INK, size=18), x=0.0, xanchor="left"),
            xaxis=axis,
            yaxis=axis,
            legend=dict(
                font=dict(color=INK_2, size=12),
                bgcolor="rgba(0,0,0,0)",
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0.0,
            ),
            margin=dict(l=60, r=24, t=56, b=48),
            hoverlabel=dict(
                bgcolor=PLANE,
                bordercolor=AXIS,
                font=dict(family=FONT_FAMILY, color=INK, size=12),
            ),
            colorscale=dict(sequential=SEQUENTIAL_BLUE, diverging=DIVERGING),
        )
    )
    pio.templates["gridiron_dark"] = template
    pio.templates.default = "plotly_dark+gridiron_dark"


_register_template()


def apply(fig: go.Figure, **layout) -> go.Figure:
    """Apply the gridiron template and any layout overrides to a figure."""
    fig.update_layout(template="gridiron_dark", **layout)
    return fig


# --- NFL team colors (primary), for optional team-based accents ---
TEAM_COLORS = {
    "ARI": "#97233F", "ATL": "#A71930", "BAL": "#241773", "BUF": "#00338D",
    "CAR": "#0085CA", "CHI": "#0B162A", "CIN": "#FB4F14", "CLE": "#311D00",
    "DAL": "#003594", "DEN": "#FB4F14", "DET": "#0076B6", "GB": "#203731",
    "HOU": "#03202F", "IND": "#002C5F", "JAX": "#101820", "KC": "#E31837",
    "LV": "#000000", "LAC": "#0080C6", "LA": "#003594", "MIA": "#008E97",
    "MIN": "#4F2683", "NE": "#002244", "NO": "#D3BC8D", "NYG": "#0B2265",
    "NYJ": "#125740", "PHI": "#004C54", "PIT": "#FFB612", "SF": "#AA0000",
    "SEA": "#002244", "TB": "#D50A0A", "TEN": "#0C2340", "WAS": "#5A1414",
}
