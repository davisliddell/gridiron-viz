"""Gridiron Viz — home / landing page."""
import streamlit as st

from gridiron import data, ui

ui.page_setup(
    "Gridiron Viz",
    "Interactive visualizations comparing how NFL players actually play. "
    "Built on free nflverse play-by-play data (1999–present).",
)

st.markdown(
    """
Pick a page from the sidebar. Each one answers a different comparison question:

| Page | Question it answers |
|------|---------------------|
| **Player Cards** | *Where does each player rank?* Percentile profiles vs. everyone else at the position. |
| **Efficiency vs. Volume** | *Is that production real or empty?* Per-play value against usage. |
| **Field Heatmaps** | *Where on the field do they produce?* Target-depth & run-gap maps. |
| **Similarity Engine** | *Who plays like whom?* Nearest statistical comps across the league. |

---
"""
)

c1, c2, c3 = st.columns(3)
c1.metric("Seasons of data", f"{data.FIRST_SEASON}–{data.LATEST_SEASON}")
c2.metric("Data source", "nflverse")
c3.metric("Positions", "QB · RB · WR · TE")

st.caption(
    "Data via nflreadpy. EPA = Expected Points Added · CPOE = Completion % Over "
    "Expected · WOPR = Weighted Opportunity Rating · YAC = Yards After Catch."
)
