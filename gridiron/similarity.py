"""Similarity engine — a player's closest statistical comps + a PCA style map.

Each player is a vector of the position's rate metrics, z-scored across the
qualified pool. Comps are the nearest neighbors in that space; a 2-D PCA
projection places everyone on a 'style map'. Pure compute — returns plain dicts.
"""
from __future__ import annotations

import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from . import data, metrics

# Below this many qualified players, comps aren't meaningful (matches the view).
MIN_POOL = 5
N_COMPS = 8


def build_similarity(season: int, position: str, player_id: str | None = None) -> dict:
    raw = data.player_season_stats(season)
    pool = metrics.derive(data.qualified(raw, position), position).reset_index(drop=True)
    specs = metrics.METRICS[position]
    feat_cols = [m.key for m in specs]
    feature_labels = [m.label for m in specs]

    base = {
        "season": season,
        "position": position,
        "pool_size": int(len(pool)),
        "feature_labels": feature_labels,
        "target": None,
        "comps": [],
        "style_map": [],
    }
    if len(pool) < MIN_POOL:
        return base

    # Feature matrix: fill gaps with the pool median, then z-score.
    X = pool[feat_cols].astype(float)
    X = X.fillna(X.median())
    Xz = StandardScaler().fit_transform(X)

    names = pool["player_display_name"].fillna(pool["player_name"])

    # Target: the requested player, else the leader in the headline metric.
    ti = int(pool[feat_cols[0]].idxmax())
    if player_id is not None:
        matches = pool.index[pool["player_id"] == player_id]
        if len(matches):
            ti = int(matches[0])

    # Euclidean distance in standardized space -> similarity score.
    dist = np.linalg.norm(Xz - Xz[ti], axis=1)
    sim = 1 / (1 + dist)
    order = np.argsort(dist)
    comp_idx = [i for i in order if i != ti][:N_COMPS]

    # Bar scores are relative to the closest comp (its bar reads 100).
    closest = sim[comp_idx[0]] if comp_idx else 1.0
    comps = [{
        "player_id": pool.loc[i, "player_id"],
        "name": names.iloc[i],
        "similarity": float(sim[i]),
        "rel_similarity": float(sim[i] / closest * 100),
    } for i in comp_idx]

    coords = PCA(n_components=2, random_state=0).fit_transform(Xz)
    comp_set = set(comp_idx)
    style_map = []
    for i in range(len(pool)):
        group = "target" if i == ti else ("comp" if i in comp_set else "league")
        style_map.append({
            "player_id": pool.loc[i, "player_id"],
            "name": names.iloc[i],
            "pc1": float(coords[i, 0]),
            "pc2": float(coords[i, 1]),
            "group": group,
        })

    base["target"] = {"player_id": pool.loc[ti, "player_id"], "name": names.iloc[ti]}
    base["comps"] = comps
    base["style_map"] = style_map
    return base
