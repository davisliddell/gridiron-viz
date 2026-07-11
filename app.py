"""Gridiron Viz — app entry point & navigation.

Uses st.navigation so each page's sidebar label is set explicitly (the entry
reads "Home", not the script filename). Page config is set once here; the
individual view scripts only render their own content.
"""
import streamlit as st

st.set_page_config(
    page_title="Gridiron Viz", page_icon="🏈",
    layout="wide", initial_sidebar_state="expanded",
)

pages = [
    st.Page("views/home.py", title="Home", icon="🏈", default=True),
    st.Page("views/player_cards.py", title="Player Cards", icon="🧬"),
    st.Page("views/efficiency_scatter.py", title="Efficiency vs. Volume", icon="📈"),
    st.Page("views/field_heatmaps.py", title="Field Heatmaps", icon="🗺️"),
    st.Page("views/similarity.py", title="Similarity", icon="🧭"),
]

st.navigation(pages).run()
