"""Shared Streamlit UI helpers so every page has consistent chrome & pickers."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from . import data, theme

_CSS = f"""
<style>
    .stApp {{ background: {theme.PLANE}; }}
    section[data-testid="stSidebar"] {{ background: {theme.SURFACE}; }}
    /* Keep content clear of Streamlit's fixed top toolbar, but tighter than default */
    .block-container {{ padding-top: 4.5rem; padding-bottom: 3rem; max-width: 1200px; }}
    /* Accent the little kicker line above page titles */
    .kicker {{ color: {theme.CATEGORICAL[0]}; font-weight: 600; letter-spacing: .12em;
              text-transform: uppercase; font-size: .72rem; margin-bottom: .1rem; }}
    .page-sub {{ color: {theme.MUTED}; font-size: .95rem; margin-top: -.3rem; }}
    h1, h2, h3 {{ letter-spacing: -.01em; }}
</style>
"""


def page_setup(title: str, subtitle: str, icon: str = "🏈") -> None:
    # Page config is set once in app.py (the st.navigation entry point); pages
    # only inject styling and render their header. `icon` is kept for call-site
    # compatibility but the tab icon is now global.
    st.markdown(_CSS, unsafe_allow_html=True)
    st.markdown('<div class="kicker">Gridiron Viz</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="page-sub">{subtitle}</p>', unsafe_allow_html=True)


def season_selector(key: str = "season") -> int:
    return st.sidebar.selectbox("Season", data.seasons(), index=0, key=key)


def position_selector(key: str = "position", default: str = "WR") -> str:
    opts = data.SKILL_POSITIONS
    return st.sidebar.selectbox("Position", opts, index=opts.index(default), key=key)


def player_picker(pool: pd.DataFrame, label: str, default_names: list[str] | None,
                  max_selections: int | None = None, key: str = "players") -> list[str]:
    """Multiselect over a qualified pool, returning selected player_ids."""
    labels = data.label_series(pool)
    label_to_id = dict(zip(labels, pool["player_id"]))
    ordered = list(labels)
    defaults = []
    if default_names:
        defaults = [l for l in ordered if any(n in l for n in default_names)][: (max_selections or len(default_names))]
    chosen = st.multiselect(label, ordered, default=defaults,
                            max_selections=max_selections, key=key)
    return [label_to_id[c] for c in chosen]


def markdown_table(columns: dict[str, list]) -> None:
    """Render a small comparison table as Markdown.

    Streamlit's st.dataframe/st.table serialize through Arrow (pyarrow), which
    segfaults on repeated runs on some macOS builds. A Markdown table sidesteps
    Arrow entirely and is plenty for these compact, pre-formatted tables.
    """
    headers = list(columns)
    n_rows = len(columns[headers[0]])
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join(["---"] * len(headers)) + " |"]
    for i in range(n_rows):
        cells = [str(columns[h][i]) for h in headers]
        lines.append("| " + " | ".join(cells) + " |")
    st.markdown("\n".join(lines))
