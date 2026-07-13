"""Backend parity check: extracted core modules vs. original Streamlit view logic.

Re-implements the exact computations the views/*.py files did inline, then
asserts the gridiron.{pool,similarity,heatmaps} modules produce identical
results. Run: python scripts/parity_check.py
"""
from __future__ import annotations

import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from gridiron import data, heatmaps, metrics, pool, similarity

SEASONS = [2024, 2022]
POSITIONS = ["QB", "RB", "WR", "TE"]
failures: list[str] = []


def check(name: str, cond: bool) -> None:
    print(f"  {'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        failures.append(name)


def check_pool(season: int, position: str) -> None:
    # --- Original player_cards.py / efficiency_scatter.py logic ---
    raw = data.player_season_stats(season)
    p = metrics.derive(data.qualified(raw, position), position).reset_index(drop=True)
    ranks = metrics.percentile_ranks(p, position)
    specs = metrics.METRICS[position]
    VOLUME = {"QB": "attempts", "RB": "carries", "WR": "targets", "TE": "targets"}

    got = pool.build_pool(season, position)
    check(f"pool[{season} {position}] size", got["pool_size"] == len(p))
    if p.empty:
        return
    # Spot-check the top player by headline metric (the cards default).
    headline = specs[0].key
    ti = int(p.sort_values(headline, ascending=False).index[0])
    gp = next(x for x in got["players"] if x["player_id"] == p.loc[ti, "player_id"])
    m_ok = all(
        (np.isnan(p.loc[ti, m.key]) and gp["metrics"][m.key] is None)
        or np.isclose(gp["metrics"][m.key], p.loc[ti, m.key])
        for m in specs
    )
    r_ok = all(
        (np.isnan(ranks.loc[ti, m.key]) and gp["ranks"][m.key] is None)
        or np.isclose(gp["ranks"][m.key], ranks.loc[ti, m.key])
        for m in specs
    )
    check(f"pool[{season} {position}] metrics match", m_ok)
    check(f"pool[{season} {position}] ranks match", r_ok)
    check(f"pool[{season} {position}] volume col", gp["volume"]["col"] == VOLUME[position])


def check_similarity(season: int, position: str) -> None:
    raw = data.player_season_stats(season)
    p = metrics.derive(data.qualified(raw, position), position).reset_index(drop=True)
    if len(p) < 5:
        return
    specs = metrics.METRICS[position]
    feat = [m.key for m in specs]
    X = p[feat].astype(float)
    X = X.fillna(X.median())
    Xz = StandardScaler().fit_transform(X)
    ti = int(p[feat[0]].idxmax())
    dist = np.linalg.norm(Xz - Xz[ti], axis=1)
    order = np.argsort(dist)
    comps = [i for i in order if i != ti][:8]
    expected_ids = [p.loc[i, "player_id"] for i in comps]
    coords = PCA(n_components=2, random_state=0).fit_transform(Xz)

    got = similarity.build_similarity(season, position)
    check(f"sim[{season} {position}] target", got["target"]["player_id"] == p.loc[ti, "player_id"])
    check(f"sim[{season} {position}] comp order", [c["player_id"] for c in got["comps"]] == expected_ids)
    # PCA coords for the target (sign can flip run-to-run, so compare magnitude).
    gt = next(s for s in got["style_map"] if s["group"] == "target")
    check(f"sim[{season} {position}] pca magnitude",
          np.isclose(abs(gt["pc1"]), abs(coords[ti, 0])) and np.isclose(abs(gt["pc2"]), abs(coords[ti, 1])))


def check_heatmap(season: int) -> None:
    for mode in ("rec", "rush"):
        is_rec = mode == "rec"
        pbp = data.pbp(season)
        id_col = "receiver_player_id" if is_rec else "rusher_player_id"
        name_col = "receiver_player_name" if is_rec else "rusher_player_name"
        plays = pbp[(pbp["play_type"] == ("pass" if is_rec else "run")) & pbp[id_col].notna()].copy()
        vol = plays.groupby([id_col, name_col]).size().reset_index(name="n")
        vol = vol[vol["n"] >= (20 if is_rec else 15)].sort_values("n", ascending=False)
        expected_ids = list(vol[id_col])

        got_players = heatmaps.player_list(season, mode)
        check(f"heatmap[{season} {mode}] pick list", [g["player_id"] for g in got_players] == expected_ids)

        ids = expected_ids[:2]
        got = heatmaps.build_heatmap(season, mode, "EPA per play", ids)
        # Recompute first cell of first player.
        pdata = plays[plays[id_col] == ids[0]]
        if is_rec:
            pdata = pdata.assign(_depth=pdata["air_yards"].map(heatmaps.depth_bin),
                                 _dir=pdata["pass_location"].str.capitalize())
            sub = pdata[(pdata["_depth"] == "Short (0–9)") & (pdata["_dir"] == "Left")]
            exp = heatmaps.agg_cell(sub, "epa")
            gotv = got["players"][0]["grid"][1][0]
        else:
            pdata = pdata.assign(_gap=[heatmaps.gap_label(l, g) for l, g in zip(pdata["run_location"], pdata["run_gap"])])
            sub = pdata[pdata["_gap"] == "Middle"]
            exp = heatmaps.agg_cell(sub, "epa")
            gotv = got["grid"][0][3]
        ok = (np.isnan(exp) and gotv is None) or np.isclose(gotv, exp)
        check(f"heatmap[{season} {mode}] cell value", ok)


if __name__ == "__main__":
    for s in SEASONS:
        print(f"season {s}")
        for pos in POSITIONS:
            check_pool(s, pos)
            check_similarity(s, pos)
        check_heatmap(s)
    print()
    if failures:
        print(f"{len(failures)} FAILURES:", *failures, sep="\n  ")
        raise SystemExit(1)
    print("ALL PARITY CHECKS PASSED")
