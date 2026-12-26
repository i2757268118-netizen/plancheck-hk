"""
PlanCheck HK - Plan B FastAPI Backend Server

Serves the full-screen immersive WebGL frontend (web/) and exposes
REST API endpoints wrapping spatial_engine.py and agent_core.py.

Run locally:
    uvicorn server:app --host localhost --port 8000 --reload
"""

from __future__ import annotations

from collections import defaultdict, deque
from functools import lru_cache
import gc
import json
import os
from pathlib import Path
import time
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent_core import generate_click_report, get_llm_config, is_llm_configured, run_spatial_agent
from spatial_engine import PILOT_BOUNDS, PILOT_PRESET_SITES, analyze_site, load_spatial_layers

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
WEB_DIR = PROJECT_DIR / "web"

app = FastAPI(
    title="PlanCheck HK API",
    description="Deterministic HK1980 Spatial Compliance & Dual-Mode AI Advisor",
    version="2.1.0",
)

# Lightweight per-IP sliding-window rate limiter to protect public free-tier LLM quota
AI_RATE_LIMIT_PER_HOUR = int(os.getenv("AI_RATE_LIMIT_PER_HOUR", "40") or "40")
_ai_request_log: dict[str, deque[float]] = defaultdict(deque)


def _get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _allow_ai_call(request: Request) -> bool:
    if AI_RATE_LIMIT_PER_HOUR <= 0:
        return True
    ip = _get_client_ip(request)
    # Exempt local developer loopback from public rate limit
    if ip in ("127.0.0.1", "::1", "localhost"):
        return True
    now = time.time()
    window = _ai_request_log[ip]
    cutoff = now - 3600.0
    while window and window[0] < cutoff:
        window.popleft()
    if len(window) >= AI_RATE_LIMIT_PER_HOUR:
        return False
    window.append(now)
    return True

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    lat: float
    lon: float
    buffer_m: int = Field(default=100, ge=10, le=500)
    lang: str = Field(default="zh")


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    history: list[dict[str, Any]] = Field(default_factory=list)
    active_site: dict[str, Any] | None = None
    lang: str = Field(default="zh")


@lru_cache(maxsize=1)
def _build_slopes_point_geojson() -> dict[str, Any]:
    """Convert 2,311 slope polygons into a lightweight Point FeatureCollection for WebGL glow rendering."""
    layers = load_spatial_layers()
    gdf = layers["slopes_2326"]
    features: list[dict[str, Any]] = []
    for _, row in gdf.iterrows():
        lat = row.get("LAT")
        lon = row.get("LON")
        if lat is None or lon is None:
            continue
        cat = str(row.get("CTL_CAT") or "").strip()
        ht = row.get("OVERALL_HT")
        ht_val = None
        if ht is not None and ht == ht:  # not NaN
            try:
                ht_val = round(float(ht), 1)
            except (TypeError, ValueError):
                ht_val = None
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [float(lon), float(lat)]},
                "properties": {
                    "n": str(row.get("SLOPE_NO") or "").strip(),
                    "c": cat,
                    "h": ht_val,
                },
            }
        )
    return {"type": "FeatureCollection", "features": features}


@lru_cache(maxsize=1)
def _load_ozp_with_ids() -> dict[str, Any]:
    """Load ozp_pilot.geojson and ensure sequential numeric feature IDs for MapLibre feature-state hover."""
    with open(DATA_DIR / "ozp_pilot.geojson", "r", encoding="utf-8") as f:
        data = json.load(f)
    for idx, feat in enumerate(data.get("features", [])):
        feat["id"] = idx
    return data


@lru_cache(maxsize=1)
def _load_heritage() -> dict[str, Any]:
    with open(DATA_DIR / "heritage_pilot.geojson", "r", encoding="utf-8") as f:
        return json.load(f)


@app.on_event("startup")
def warmup() -> None:
    load_spatial_layers()
    _load_ozp_with_ids()
    _build_slopes_point_geojson()
    _load_heritage()
    gc.collect()


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(
        WEB_DIR / "index.html",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/favicon.ico", include_in_schema=False)
def serve_favicon() -> FileResponse:
    return FileResponse(
        WEB_DIR / "favicon.svg",
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/health")
def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "PlanCheck HK",
        "llm_ready": is_llm_configured(),
    }


@app.get("/api/config")
def get_config() -> dict[str, Any]:
    ready = is_llm_configured()
    cfg = get_llm_config()
    return {
        "llm_ready": ready,
        "llm_model": cfg["model"] if ready else None,
        "pilot_bounds": list(PILOT_BOUNDS),
        "presets": [
            {"key": k, **v} for k, v in PILOT_PRESET_SITES.items()
        ],
    }


@app.get("/api/layers/ozp")
def get_ozp_layer() -> JSONResponse:
    return JSONResponse(
        content=_load_ozp_with_ids(),
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/api/layers/heritage")
def get_heritage_layer() -> JSONResponse:
    return JSONResponse(
        content=_load_heritage(),
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.get("/api/layers/slopes-points")
def get_slopes_points() -> JSONResponse:
    return JSONResponse(
        content=_build_slopes_point_geojson(),
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.post("/api/analyze")
def api_analyze(req: AnalyzeRequest) -> dict[str, Any]:
    return analyze_site(lat=req.lat, lon=req.lon, buffer_m=req.buffer_m)


@app.post("/api/report")
def api_report(req: AnalyzeRequest, request: Request) -> dict[str, Any]:
    site_data = analyze_site(lat=req.lat, lon=req.lon, buffer_m=req.buffer_m)
    allow_llm = _allow_ai_call(request)
    return generate_click_report(site_data, lang=req.lang, allow_llm=allow_llm)


@app.post("/api/chat")
def api_chat(req: ChatRequest, request: Request) -> dict[str, Any]:
    if not _allow_ai_call(request):
        is_en = (req.lang or "zh").lower().startswith("en")
        return {
            "reply": (
                f"**Hourly Fair-Use Limit Reached ({AI_RATE_LIMIT_PER_HOUR}/hr)** — To keep this public demo available for everyone, AI chat is rate-limited per IP. Please retry in a few minutes; all map screening tools remain unrestricted."
                if is_en
                else f"**已触发每小时防刷保护上限（{AI_RATE_LIMIT_PER_HOUR} 次/小时）** — 为保障公网免费演示稳定，单 IP 每小时限制 AI 问答次数；请稍后再试，所有地图空间核查与离线备忘录功能不受任何限制。"
            ),
            "tool_trace": [],
            "map_focus": [],
            "mode": "rate_limited",
            "model": "",
        }
    return run_spatial_agent(
        user_query=req.query,
        chat_history=req.history,
        active_site=req.active_site,
        lang=req.lang,
    )


if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")
