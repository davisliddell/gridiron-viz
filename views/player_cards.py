"""Percentile 'player DNA' cards — radar + raw-value table."""
import plotly.graph_objects as go
import streamlit as st

from gridiron import data, metrics, theme, ui

ui.page_setup(
    "Player Cards",
    "Percentile profiles vs. every qualified player at the position. "
    "Further from the center is better on every axis.",
    icon="🧬",
)

season = ui.season_selector()
position = ui.position_selector(default="QB")

raw = data.player_season_stats(season)
pool = metrics.derive(data.qualified(raw, position), position)

if pool.empty:
    st.warning("No qualified players for that position/season.")
    st.stop()

ranks = metrics.percentile_ranks(pool, position)
specs = metrics.METRICS[position]

picked = ui.player_picker(
    pool, "Compare players", default_names=None, max_selections=4, key="cards_players"
)
if not picked:
    # Sensible default: the top few by the position's headline metric.
    headline = specs[0].key
    picked = pool.sort_values(headline, ascending=False)["player_id"].head(3).tolist()

axis_labels = [m.label for m in specs]

fig = go.Figure()
for slot, pid in enumerate(picked):
    row_pos = pool.index[pool["player_id"] == pid][0]
    name = pool.loc[row_pos, "player_display_name"]
    r = [ranks.loc[row_pos, m.key] for m in specs]
    color = theme.CATEGORICAL[slot % len(theme.CATEGORICAL)]
    fig.add_trace(
        go.Scatterpolar(
            r=r + [r[0]],
            theta=axis_labels + [axis_labels[0]],
            name=name,
            line=dict(color=color, width=2),
            fill="toself",
            fillcolor=color,
            opacity=0.55,
            hovertemplate="<b>%{theta}</b><br>" + name + ": %{r:.0f}th pct<extra></extra>",
        )
    )

fig.update_layout(
    polar=dict(
        bgcolor=theme.SURFACE,
        radialaxis=dict(range=[0, 100], showline=False, gridcolor=theme.GRID,
                        tickfont=dict(color=theme.MUTED, size=10), angle=90, tickangle=90),
        angularaxis=dict(gridcolor=theme.GRID, linecolor=theme.AXIS,
                         tickfont=dict(color=theme.INK_2, size=12)),
    ),
    height=560,
    showlegend=True,
)
theme.apply(fig)
st.plotly_chart(fig, width='stretch')

# --- Raw values behind the percentiles (the honest table) ---
st.subheader("The numbers behind the shape")
table = {"Metric": axis_labels}
for pid in picked:
    row_pos = pool.index[pool["player_id"] == pid][0]
    name = pool.loc[row_pos, "player_display_name"]
    table[name] = [metrics.format_value(m, pool.loc[row_pos, m.key]) for m in specs]
ui.markdown_table(table)
st.caption(f"Pool: {len(pool)} qualified {position}s in {season}. "
           "Percentiles computed within this pool.")
