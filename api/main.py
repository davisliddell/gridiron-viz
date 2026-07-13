"""Gridiron Viz API — FastAPI app.

Serves clean JSON (metrics, percentiles, comps, heatmap grids) consumed by the
Next.js frontend. Data is pulled live via nflreadpy and cached in-process
(see ``gridiron/data.py``).
"""
from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import router

app = FastAPI(title="Gridiron Viz API", version="1.0.0")

# CORS: in prod, set GRIDIRON_WEB_ORIGIN to the exact web origin(s) (comma-sep).
# In dev (unset), allow any localhost / 127.0.0.1 port so the port choice is free.
_env_origin = os.getenv("GRIDIRON_WEB_ORIGIN")
if _env_origin:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in _env_origin.split(",") if o.strip()],
        allow_methods=["GET"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
        allow_methods=["GET"],
        allow_headers=["*"],
    )

app.include_router(router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
