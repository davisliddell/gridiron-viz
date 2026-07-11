"""Efficiency vs. volume scatter — separates real production from empty stats."""
import plotly.graph_objects as go
import streamlit as st

from gridiron import data, metrics, theme, ui

ui.page_setup(
    "Efficiency vs. Volume",
    "Per-play value against usage. Upper-right = high volume AND efficient — "
    "the real difference-makers. Upper-left = efficient but underused.",
    icon="📈",
)

season = ui.season_selector()
position = ui.position_selector(default="RB")

raw = data.player_season_stats(season)
pool = metrics.derive(data.qualified(raw, position), position)
if pool.empty:
    st.warning("No qualified players for that position/season.")
    st.stop()

VOLUME = {"QB": ("attempts", "Pass attempts"), "RB": ("carries", "Carries"),
          "WR": ("targets", "Targets"), "TE": ("targets", "Targets")}
vol_col, vol_label = VOLUME[position]
pool["volume"] = pool[vol_col]

specs = metrics.METRICS[position]
options = {vol_label: "volume", **{m.label: m.key for m in specs}}

col1, col2 = st.columns(2)
x_label = col1.selectbox("X axis (usage)", list(options), index=0)
y_label = col2.selectbox("Y axis (efficiency)", list(options),
                         index=list(options).index(specs[0].label))
xk, yk = options[x_label], options[y_label]

highlight_ids = ui.player_picker(pool, "Highlight players (optional)",
                                 default_names=None, key="scatter_players")

x, y = pool[xk], pool[yk]
x_med, y_med = x.median(), y.median()
names = pool["player_display_name"]
is_hi = pool["player_id"].isin(highlight_ids)

fig = go.Figure()
# Quadrant reference lines at the medians.
fig.add_vline(x=x_med, line=dict(color=theme.AXIS, width=1, dash="dot"))
fig.add_hline(y=y_med, line=dict(color=theme.AXIS, width=1, dash="dot"))

# Background: all qualified players, muted.
bg = ~is_hi
fig.add_trace(go.Scatter(
    x=x[bg], y=y[bg], mode="markers", name="Qualified players",
    marker=dict(size=9, color=theme.CATEGORICAL[0], opacity=0.45,
                line=dict(width=1, color=theme.SURFACE)),
    text=names[bg],
    hovertemplate="<b>%{text}</b><br>" + x_label + ": %{x:.2f}<br>" + y_label + ": %{y:.2f}<extra></extra>",
))

# Highlighted players: bright + labeled.
if is_hi.any():
    fig.add_trace(go.Scatter(
        x=x[is_hi], y=y[is_hi], mode="markers+text", name="Highlighted",
        marker=dict(size=13, color=theme.CATEGORICAL[2],
                    line=dict(width=1.5, color=theme.INK)),
        text=names[is_hi], textposition="top center",
        textfont=dict(color=theme.INK, size=12),
        hovertemplate="<b>%{text}</b><br>" + x_label + ": %{x:.2f}<br>" + y_label + ": %{y:.2f}<extra></extra>",
    ))
else:
    # Otherwise auto-label the standouts (top by X and by Y).
    tops = set(x.nlargest(3).index) | set(y.nlargest(3).index)
    idx = list(tops)
    fig.add_trace(go.Scatter(
        x=x.loc[idx], y=y.loc[idx], mode="text",
        text=names.loc[idx], textposition="top center",
        textfont=dict(color=theme.INK_2, size=11), showlegend=False,
        hoverinfo="skip",
    ))

theme.apply(fig, height=600,
            xaxis_title=x_label, yaxis_title=y_label, showlegend=False)
st.plotly_chart(fig, width='stretch')
st.caption(f"Dotted lines mark the median {x_label.lower()} and {y_label.lower()} "
           f"among {len(pool)} qualified {position}s in {season}.")
