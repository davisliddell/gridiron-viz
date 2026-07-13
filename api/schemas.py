"""Pydantic response models for the Gridiron Viz API.

Mirrors the dicts produced by the ``gridiron`` core modules. Dynamic per-metric
maps (metrics/ranks keyed by metric key) are typed as open dicts.
"""
from __future__ import annotations

from pydantic import BaseModel


class Meta(BaseModel):
    first_season: int
    latest_season: int
    seasons: list[int]
    positions: list[str]


class Spec(BaseModel):
    key: str
    label: str
    better: str
    fmt: str


class Volume(BaseModel):
    col: str
    label: str
    value: float | None


class PoolPlayer(BaseModel):
    player_id: str
    display_name: str
    team: str
    label: str
    metrics: dict[str, float | None]
    metrics_fmt: dict[str, str]
    ranks: dict[str, float | None]
    volume: Volume


class Pool(BaseModel):
    season: int
    position: str
    pool_size: int
    specs: list[Spec]
    players: list[PoolPlayer]


class Comp(BaseModel):
    player_id: str
    name: str
    similarity: float
    rel_similarity: float


class StyleMapPoint(BaseModel):
    player_id: str
    name: str
    pc1: float
    pc2: float
    group: str  # "target" | "comp" | "league"


class Target(BaseModel):
    player_id: str
    name: str


class Similarity(BaseModel):
    season: int
    position: str
    pool_size: int
    feature_labels: list[str]
    target: Target | None
    comps: list[Comp]
    style_map: list[StyleMapPoint]


class HeatmapPick(BaseModel):
    player_id: str
    name: str
    n: int
    label: str


class HeatmapPlayer(BaseModel):
    player_id: str
    name: str
    grid: list[list[float | None]] | None = None  # rec only
    text: list[list[str]] | None = None            # rec only


class Heatmap(BaseModel):
    mode: str
    metric_label: str
    # Receiving
    depth_order: list[str] | None = None
    dirs: list[str] | None = None
    zmin: float | None = None
    zmax: float | None = None
    players: list[HeatmapPlayer]
    # Rushing
    gap_order: list[str] | None = None
    grid: list[list[float | None]] | None = None
    text: list[list[str]] | None = None
