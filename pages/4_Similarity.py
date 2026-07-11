"""Similarity engine — find a player's closest statistical comps.

Each player is a vector of the position's rate metrics, z-scored across the pool.
Comps are nearest neighbors in that space; a PCA projection places everyone on a
2-D 'style map' so you can see the clusters.
"""
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from gridiron import data, metrics, theme, ui

ui.page_setup(
    "Similarity Engine",
    "Who plays like whom? Nearest statistical neighbors across the league, plus "
    "a 2-D 'style map' from PCA.",
    icon="🧭",
)

season = ui.season_selector()
position = ui.position_selector(default="WR")

raw = data.player_season_stats(season)
pool = metrics.derive(data.qualified(raw, position), position).reset_index(drop=True)
if len(pool) < 5:
    st.warning("Not enough qualified players to compute comps.")
    st.stop()

specs = metrics.METRICS[position]
feat_cols = [m.key for m in specs]

# Build feature matrix; fill gaps with the pool median, then z-score.
X = pool[feat_cols].astype(float)
X = X.fillna(X.median())
Xz = StandardScaler().fit_transform(X)

labels = data.label_series(pool)
target_label = st.selectbox("Find comps for", list(labels),
                            index=int(pool[feat_cols[0]].idxmax()))
ti = list(labels).index(target_label)

# Euclidean distance in standardized space -> similarity score.
dist = np.linalg.norm(Xz - Xz[ti], axis=1)
sim = 1 / (1 + dist)
order = np.argsort(dist)
comps = [i for i in order if i != ti][:8]

left, right = st.columns([5, 6])

with left:
    st.subheader("Closest comps")
    names = pool.loc[comps, "player_display_name"].tolist()
    scores = (sim[comps] / sim[comps][0] * 100)  # relative to the closest comp
    fig_bar = go.Figure(go.Bar(
        x=scores[::-1], y=names[::-1], orientation="h",
        marker=dict(color=theme.CATEGORICAL[0],
                    line=dict(width=0)),
        text=[f"{s:.0f}" for s in scores[::-1]], textposition="outside",
        textfont=dict(color=theme.INK_2, size=12),
        hovertemplate="<b>%{y}</b><br>similarity %{x:.0f}<extra></extra>",
    ))
    theme.apply(fig_bar, height=380, showlegend=False,
                xaxis_title="Similarity (relative to closest)", xaxis_range=[0, 108])
    st.plotly_chart(fig_bar, width='stretch')

with right:
    st.subheader("Style map (PCA)")
    coords = PCA(n_components=2, random_state=0).fit_transform(Xz)
    is_target = np.zeros(len(pool), bool); is_target[ti] = True
    is_comp = np.zeros(len(pool), bool); is_comp[comps] = True
    is_other = ~(is_target | is_comp)
    nm = pool["player_display_name"]

    fig_map = go.Figure()
    fig_map.add_trace(go.Scatter(
        x=coords[is_other, 0], y=coords[is_other, 1], mode="markers", name="League",
        marker=dict(size=8, color=theme.MUTED, opacity=0.4,
                    line=dict(width=1, color=theme.SURFACE)),
        text=nm[is_other], hovertemplate="%{text}<extra></extra>"))
    fig_map.add_trace(go.Scatter(
        x=coords[is_comp, 0], y=coords[is_comp, 1], mode="markers", name="Comps",
        marker=dict(size=11, color=theme.CATEGORICAL[0],
                    line=dict(width=1, color=theme.SURFACE)),
        text=nm[is_comp], hovertemplate="%{text}<extra></extra>"))
    fig_map.add_trace(go.Scatter(
        x=coords[is_target, 0], y=coords[is_target, 1], mode="markers+text",
        name="Selected",
        marker=dict(size=16, color=theme.CATEGORICAL[2],
                    line=dict(width=1.5, color=theme.INK)),
        text=nm[is_target], textposition="top center",
        textfont=dict(color=theme.INK, size=13),
        hovertemplate="%{text}<extra></extra>"))
    theme.apply(fig_map, height=380, xaxis_title="PC1", yaxis_title="PC2")
    fig_map.update_xaxes(showticklabels=False)
    fig_map.update_yaxes(showticklabels=False)
    st.plotly_chart(fig_map, width='stretch')

st.caption(f"Feature space: {', '.join(m.label for m in specs)} — z-scored across "
           f"{len(pool)} qualified {position}s in {season}.")
