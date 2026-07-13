"""API endpoints. Thin HTTP layer over the ``gridiron`` compute core."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from gridiron import data, heatmaps, pool, similarity

from . import schemas

router = APIRouter(prefix="/api")


def _check_position(position: str) -> str:
    if position not in data.SKILL_POSITIONS:
        raise HTTPException(422, f"Unknown position {position!r}")
    return position


def _check_season(season: int) -> int:
    if season not in data.seasons():
        raise HTTPException(422, f"Season {season} out of range "
                                 f"({data.FIRST_SEASON}–{data.LATEST_SEASON})")
    return season


@router.get("/meta", response_model=schemas.Meta)
def meta() -> schemas.Meta:
    return schemas.Meta(
        first_season=data.FIRST_SEASON,
        latest_season=data.LATEST_SEASON,
        seasons=data.seasons(),
        positions=data.SKILL_POSITIONS,
    )


@router.get("/pool", response_model=schemas.Pool)
def get_pool(season: int = Query(...), position: str = Query(...)) -> dict:
    _check_season(season)
    _check_position(position)
    return pool.build_pool(season, position)


@router.get("/similarity", response_model=schemas.Similarity)
def get_similarity(
    season: int = Query(...),
    position: str = Query(...),
    player_id: str | None = Query(None),
) -> dict:
    _check_season(season)
    _check_position(position)
    return similarity.build_similarity(season, position, player_id)


@router.get("/heatmap/players", response_model=list[schemas.HeatmapPick])
def get_heatmap_players(
    season: int = Query(...),
    mode: str = Query(..., pattern="^(rec|rush)$"),
) -> list[dict]:
    _check_season(season)
    return heatmaps.player_list(season, mode)


@router.get("/heatmap", response_model=schemas.Heatmap)
def get_heatmap(
    season: int = Query(...),
    mode: str = Query(..., pattern="^(rec|rush)$"),
    metric: str = Query("Volume (plays)"),
    player_ids: str = Query(..., description="comma-separated player ids"),
) -> dict:
    _check_season(season)
    ids = [p for p in player_ids.split(",") if p]
    if not ids:
        raise HTTPException(422, "player_ids is required")
    ids = ids[: heatmaps._MAX_SEL[mode]]  # cap to the mode's comparison limit
    return heatmaps.build_heatmap(season, mode, metric, ids)
