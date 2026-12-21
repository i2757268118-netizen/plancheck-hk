"""
PlanCheck HK - Module 3: Minimalist Architectural Web App ("Left Map, Right Workbench")

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

import folium
from folium.features import GeoJsonTooltip
import streamlit as st
from streamlit_folium import st_folium

from agent_core import generate_click_report, get_llm_config, is_llm_configured, run_spatial_agent
from spatial_engine import PILOT_BOUNDS, PILOT_PRESET_SITES, analyze_site

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

# ---------------------------------------------------------------------------
# Page Config & Minimalist Architectural Styling
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="PlanCheck HK · AI 空间预检副驾驶",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg-page: #F8FAFC;
    --bg-card: #FFFFFF;
    --border-subtle: #E2E8F0;
    --text-main: #1E293B;
    --text-muted: #64748B;
    --accent-primary: #2A5C55;
    --accent-primary-hover: #214943;
    --accent-soft: #ECF4F2;
    --risk-high: #D9534F;
    --risk-high-soft: #FDF2F2;
    --risk-med: #B45309;
    --risk-med-soft: #FFFBEB;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif;
    color: var(--text-main);
}

.stApp {
    background-color: var(--bg-page);
}

/* Tighten top padding for crisp SaaS feel */
.block-container {
    padding-top: 0.7rem !important;
    padding-bottom: 0.6rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
    max-width: 100% !important;
}

/* Hide default Streamlit hamburger & footer */
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

/* Top Brand Header */
.pc-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.5rem 0.95rem;
    margin-bottom: 0.5rem;
}
.pc-brand {
    display: flex;
    align-items: baseline;
    gap: 0.65rem;
}
.pc-brand-title {
    font-size: 1.15rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-main);
}
.pc-brand-dot {
    color: var(--accent-primary);
}
.pc-brand-sub {
    font-size: 0.78rem;
    color: var(--text-muted);
    font-weight: 400;
}
.pc-header-meta {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.72rem;
    color: var(--text-muted);
}
.pc-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.2rem 0.55rem;
    border-radius: 999px;
    border: 1px solid var(--border-subtle);
    background: var(--bg-page);
    font-weight: 500;
    color: var(--text-main);
}
.pc-pill-ok {
    background: var(--accent-soft);
    border-color: #C7DFDA;
    color: var(--accent-primary);
}

/* KPI Grid */
.pc-kpi-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.45rem;
    margin: 0.4rem 0 0.55rem 0;
}
.pc-kpi-card {
    background: var(--bg-page);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.48rem 0.68rem;
}
.pc-kpi-label {
    font-size: 0.7rem;
    color: var(--text-muted);
    letter-spacing: 0.02em;
    margin-bottom: 0.1rem;
}
.pc-kpi-value {
    font-size: 1.28rem;
    font-weight: 700;
    color: var(--text-main);
    line-height: 1.2;
}
.pc-kpi-value.danger {
    color: var(--risk-high);
}
.pc-kpi-value.accent {
    color: var(--accent-primary);
}
.pc-kpi-sub {
    font-size: 0.7rem;
    color: var(--text-muted);
    margin-top: 0.12rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Site Meta Banner */
.pc-site-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.55rem;
    padding: 0.48rem 0.68rem;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    background: var(--bg-card);
    margin-bottom: 0.4rem;
}
.pc-coords {
    font-size: 0.72rem;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
}
.pc-plan-no {
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--text-main);
}

/* Risk Badges */
.pc-badge {
    display: inline-block;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.01em;
    white-space: nowrap;
    flex-shrink: 0;
}
.pc-badge-LOW {
    background: var(--accent-soft);
    color: var(--accent-primary);
    border: 1px solid #C7DFDA;
}
.pc-badge-MEDIUM {
    background: var(--risk-med-soft);
    color: var(--risk-med);
    border: 1px solid #FDE68A;
}
.pc-badge-HIGH {
    background: var(--risk-high-soft);
    color: var(--risk-high);
    border: 1px solid #F5C2C0;
}

/* Risk Flag Strip Cards */
.pc-flag {
    border: 1px solid var(--border-subtle);
    border-left-width: 3px;
    border-radius: 8px;
    padding: 0.4rem 0.62rem;
    margin-bottom: 0.36rem;
    background: var(--bg-card);
}
.pc-flag-HIGH {
    border-left-color: var(--risk-high);
    background: #FFFAFA;
}
.pc-flag-MEDIUM {
    border-left-color: var(--risk-med);
    background: #FFFDF7;
}
.pc-flag-LOW {
    border-left-color: var(--accent-primary);
    background: #F9FCFB;
}
.pc-flag-title {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-main);
    margin-bottom: 0.1rem;
}
.pc-flag-detail {
    font-size: 0.73rem;
    color: var(--text-muted);
    line-height: 1.42;
}

/* Map wrapper border */
.pc-map-caption {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.72rem;
    color: var(--text-muted);
    margin-top: 0.3rem;
    padding: 0 0.15rem;
}
.pc-legend {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}
.pc-legend-item {
    display: inline-flex;
    align-items: center;
    gap: 0.28rem;
}
.pc-swatch {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    display: inline-block;
}

/* Primary Buttons */
div.stButton > button[kind="primary"] {
    background-color: var(--accent-primary) !important;
    border: 1px solid var(--accent-primary) !important;
    color: #FFFFFF !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: 0.84rem !important;
    box-shadow: none !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: var(--accent-primary-hover) !important;
    border-color: var(--accent-primary-hover) !important;
}

/* Secondary Buttons (preset pills & questions) */
div.stButton > button[kind="secondary"] {
    background-color: var(--bg-card) !important;
    border: 1px solid var(--border-subtle) !important;
    color: var(--text-main) !important;
    border-radius: 8px !important;
    font-size: 0.76rem !important;
    font-weight: 500 !important;
    padding: 0.3rem 0.55rem !important;
    box-shadow: none !important;
    text-align: left !important;
}
div.stButton > button[kind="secondary"]:hover {
    border-color: var(--accent-primary) !important;
    color: var(--accent-primary) !important;
    background-color: var(--accent-soft) !important;
}

/* Tabs styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.4rem;
    border-bottom: 1px solid var(--border-subtle);
}
.stTabs [data-baseweb="tab"] {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--text-muted);
    padding: 0.4rem 0.8rem;
}
.stTabs [aria-selected="true"] {
    color: var(--accent-primary) !important;
    border-bottom-color: var(--accent-primary) !important;
}

/* Right workbench white card */
.pc-workbench-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.7rem 0.85rem;
}

/* Out of bounds notice */
.pc-oob {
    border: 1px dashed #CBD5E1;
    border-radius: 10px;
    background: var(--bg-page);
    padding: 1.25rem 1rem;
    text-align: center;
    margin-top: 0.8rem;
}
.pc-oob-title {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--text-main);
    margin-bottom: 0.35rem;
}
.pc-oob-msg {
    font-size: 0.78rem;
    color: var(--text-muted);
    line-height: 1.5;
}

/* Expanders */
div[data-testid="stExpander"] {
    border: 1px solid var(--border-subtle) !important;
    border-radius: 8px !important;
    background: var(--bg-card) !important;
    box-shadow: none !important;
}

/* Tool trace step row */
.pc-trace-step {
    font-size: 0.73rem;
    padding: 0.38rem 0.5rem;
    border-left: 2px solid var(--accent-primary);
    background: var(--bg-page);
    border-radius: 0 6px 6px 0;
    margin-bottom: 0.35rem;
    color: var(--text-main);
}
.pc-trace-meta {
    color: var(--text-muted);
    font-size: 0.68rem;
    margin-top: 0.1rem;
}

/* Hide iframe default border */
iframe[title="streamlit_folium.st_folium"] {
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Cached Data Loaders
# ---------------------------------------------------------------------------

ZONE_COLORS: dict[str, str] = {
    "C": "#C08474",
    "R(A)": "#E0B679",
    "R(B)": "#E8C99B",
    "R(C)": "#EFE0C2",
    "R(E)": "#D6B29C",
    "G/IC": "#8FAEC4",
    "O": "#9CC0A3",
    "GB": "#6C9678",
    "CP": "#4F7D5E",
    "OU": "#A8A4B8",
    "CDA": "#C9A26B",
    "MRDJ": "#CBD5E1",
    "NPPS": "#D8DEE9",
    "MB": "#A5C8D8",
    "LDC": "#BFA89E",
}

RISK_PIN_COLORS: dict[str, str] = {
    "LOW": "#2A5C55",
    "MEDIUM": "#B45309",
    "HIGH": "#D9534F",
}


@st.cache_data(show_spinner=False)
def load_geojson_dict(filename: str) -> dict[str, Any]:
    with open(DATA_DIR / filename, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(show_spinner=False)
def cached_analyze_site(lat: float, lon: float, buffer_m: int) -> dict[str, Any]:
    return analyze_site(round(lat, 6), round(lon, 6), int(buffer_m))


def _ozp_style(feature: dict[str, Any]) -> dict[str, Any]:
    props = feature.get("properties") or {}
    base = props.get("ZONE_BASE") or props.get("ZONE_LABEL") or ""
    fill = ZONE_COLORS.get(base, "#CBD5E1")
    return {
        "fillColor": fill,
        "color": "#64748B",
        "weight": 0.55,
        "fillOpacity": 0.30,
    }


def _heritage_style(_feature: dict[str, Any]) -> dict[str, Any]:
    return {
        "fillColor": "#B45309",
        "color": "#92400E",
        "weight": 1.2,
        "fillOpacity": 0.35,
    }


def build_map(
    site_data: dict[str, Any],
    selected_lat: float,
    selected_lon: float,
    buffer_m: int,
    agent_focus: list[dict[str, Any]],
    view_center: tuple[float, float],
    view_zoom: int,
) -> folium.Map:
    m = folium.Map(
        location=list(view_center),
        zoom_start=view_zoom,
        tiles=None,
        control_scale=True,
        prefer_canvas=True,
    )

    # Base maps (free, no API key required)
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="Esri, HERE, Garmin, © OpenStreetMap contributors",
        name="极简灰白底图 (Esri)",
        max_native_zoom=16,
        max_zoom=19,
        control=True,
        show=True,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://mapapi.geodata.gov.hk/gs/api/v1.0.0/xyz/basemap/WGS84/{z}/{x}/{y}.png",
        attr="© Map from Lands Department, HKSAR",
        name="香港地政总署官方底图",
        max_native_zoom=19,
        max_zoom=20,
        control=True,
        show=False,
    ).add_to(m)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri World Imagery",
        name="Esri 卫星影像",
        max_native_zoom=19,
        max_zoom=19,
        control=True,
        show=False,
    ).add_to(m)

    # Crisp road/place label overlay for the minimalist gray basemap
    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="地名与道路标注",
        overlay=True,
        control=True,
        show=True,
        max_native_zoom=16,
        max_zoom=19,
    ).add_to(m)

    # Pilot boundary frame (subtle dashed rectangle)
    min_lon, min_lat, max_lon, max_lat = PILOT_BOUNDS
    folium.Rectangle(
        bounds=[[min_lat, min_lon], [max_lat, max_lon]],
        color="#2A5C55",
        weight=1.1,
        dash_array="5, 5",
        fill=False,
        tooltip="试点区覆盖范围（上环—中环—金钟—湾仔）",
    ).add_to(m)

    # Overlay 1: Statutory Zoning (OZP)
    ozp_data = load_geojson_dict("ozp_pilot.geojson")
    ozp_group = folium.FeatureGroup(name="法定规划分区 (OZP)", show=True)
    folium.GeoJson(
        ozp_data,
        style_function=_ozp_style,
        highlight_function=lambda _f: {"weight": 1.6, "color": "#1E293B", "fillOpacity": 0.45},
        tooltip=GeoJsonTooltip(
            fields=["ZONE_LABEL", "DESC_CHT", "PLAN_NO"],
            aliases=["分区：", "用途：", "图则："],
            sticky=True,
            style="font-size:12px; color:#1E293B; border:1px solid #E2E8F0; border-radius:6px; box-shadow:none;",
        ),
    ).add_to(ozp_group)
    ozp_group.add_to(m)

    # Overlay 2: Declared Monuments (Heritage)
    heritage_data = load_geojson_dict("heritage_pilot.geojson")
    heritage_group = folium.FeatureGroup(name="法定古迹边界 (AMO)", show=True)
    folium.GeoJson(
        heritage_data,
        style_function=_heritage_style,
        tooltip=GeoJsonTooltip(
            fields=["NAME_TC", "DEC_YEAR"],
            aliases=["法定古迹：", "评定年份："],
            sticky=True,
            style="font-size:12px; color:#1E293B; border:1px solid #E2E8F0; border-radius:6px; box-shadow:none;",
        ),
    ).add_to(heritage_group)
    heritage_group.add_to(m)

    # Active selected site buffer & nearby coral-red slope markers
    active_group = folium.FeatureGroup(name="当前核查点与缓冲制约", show=True)

    folium.Circle(
        location=[selected_lat, selected_lon],
        radius=buffer_m,
        color="#1E293B",
        weight=1.5,
        fill=True,
        fill_color="#2A5C55",
        fill_opacity=0.05,
    ).add_to(active_group)

    if site_data.get("status") == "ok":
        # Highlight slopes inside buffer as coral-red points
        for sp in site_data["slopes"]["items"]:
            slat, slon = sp.get("lat"), sp.get("lon")
            if slat is None or slon is None:
                continue
            is_cat1 = sp.get("ctl_cat") == "1"
            tip = (
                f"斜坡 {sp['slope_no']} | 距 {sp['distance_m']}m | "
                f"CTL 类别 {sp['ctl_cat']} | 高 {sp.get('overall_ht_m') or 'N/A'}m"
            )
            folium.CircleMarker(
                location=[slat, slon],
                radius=5.2 if is_cat1 else 4.0,
                color="#991B1B" if is_cat1 else "#D9534F",
                weight=1.2,
                fill=True,
                fill_color="#D9534F",
                fill_opacity=0.88 if is_cat1 else 0.65,
                tooltip=tip,
            ).add_to(active_group)

        # Highlight nearby heritage markers
        for hm in site_data["heritage"]["items"]:
            hlat, hlon = hm.get("lat"), hm.get("lon")
            if hlat is None or hlon is None:
                continue
            folium.CircleMarker(
                location=[hlat, hlon],
                radius=5.5,
                color="#78350F",
                weight=1.4,
                fill=True,
                fill_color="#F59E0B",
                fill_opacity=0.9,
                tooltip=f"法定古迹：{hm['name_zh']}（距 {hm['distance_m']}m）",
            ).add_to(active_group)

        risk_lvl = site_data["risk_summary"]["overall_level"]
        pin_color = RISK_PIN_COLORS.get(risk_lvl, "#2A5C55")
        pin_tip = (
            f"当前点位 | {site_data['zoning']['zone_label']} ({site_data['zoning']['desc_zh']}) | "
            f"{site_data['risk_summary']['overall_label_zh']}"
        )
    else:
        pin_color = "#64748B"
        pin_tip = f"当前点位（{site_data.get('message', '试点区外/水体')}）"

    folium.CircleMarker(
        location=[selected_lat, selected_lon],
        radius=6.5,
        color="#FFFFFF",
        weight=2.2,
        fill=True,
        fill_color=pin_color,
        fill_opacity=1.0,
        tooltip=pin_tip,
    ).add_to(active_group)
    active_group.add_to(m)

    # Agent multi-site focus highlights (when copilot compares 2+ sites)
    if agent_focus:
        focus_group = folium.FeatureGroup(name="AI 副驾驶联动点位", show=True)
        for idx, pt in enumerate(agent_focus, start=1):
            flat, flon = pt.get("lat"), pt.get("lon")
            if flat is None or flon is None:
                continue
            f_buf = int(pt.get("buffer_m", 100))
            f_risk = pt.get("risk_level", "LOW")
            f_color = RISK_PIN_COLORS.get(f_risk, "#2A5C55")
            label = pt.get("label", f"点位 {idx}")
            folium.Circle(
                location=[flat, flon],
                radius=f_buf,
                color=f_color,
                weight=1.8,
                dash_array="4, 4",
                fill=True,
                fill_color=f_color,
                fill_opacity=0.08,
            ).add_to(focus_group)
            folium.Marker(
                location=[flat, flon],
                tooltip=f"AI 核查 #{idx}：{label}（{pt.get('zone_label', pt.get('status'))}）",
                icon=folium.DivIcon(
                    html=(
                        f'<div style="background:{f_color}; color:#fff; font-size:11px; font-weight:700;'
                        f'width:22px; height:22px; line-height:22px; text-align:center; border-radius:50%;'
                        f'border:2px solid #fff; transform:translate(-11px,-11px);">{idx}</div>'
                    )
                ),
            ).add_to(focus_group)
        focus_group.add_to(m)

    folium.LayerControl(position="topright", collapsed=True).add_to(m)
    return m


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------

def init_state() -> None:
    default_site = PILOT_PRESET_SITES["central_core"]
    defaults: dict[str, Any] = {
        "selected_lat": default_site["lat"],
        "selected_lon": default_site["lon"],
        "selected_label": default_site["name_zh"],
        "buffer_m": 100,
        "view_center": (22.2798, 114.1650),
        "view_zoom": 14,
        "last_clicked_key": None,
        "reports": {},
        "chat_messages": [],
        "agent_focus": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def select_site(lat: float, lon: float, label: str = "自定义点位", zoom: int | None = None, clear_focus: bool = False) -> None:
    st.session_state["selected_lat"] = round(float(lat), 6)
    st.session_state["selected_lon"] = round(float(lon), 6)
    st.session_state["selected_label"] = label
    if zoom is not None:
        st.session_state["view_center"] = (round(float(lat), 6), round(float(lon), 6))
        st.session_state["view_zoom"] = zoom
    if clear_focus:
        st.session_state["agent_focus"] = []


# ---------------------------------------------------------------------------
# Top Brand Header
# ---------------------------------------------------------------------------

llm_ready = is_llm_configured()
llm_model = get_llm_config()["model"] if llm_ready else "未配置"
status_pill = (
    f'<span class="pc-pill pc-pill-ok">● AI 就绪 · {html.escape(llm_model)}</span>'
    if llm_ready
    else '<span class="pc-pill">○ 离线模板模式</span>'
)

st.markdown(
    f"""
    <div class="pc-header">
        <div class="pc-brand">
            <span class="pc-brand-title">PlanCheck<span class="pc-brand-dot"> HK</span></span>
            <span class="pc-brand-sub">香港法定规划与环境制约 AI 预检副驾驶 · 上环—中环—金钟—湾仔试点区</span>
        </div>
        <div class="pc-header-meta">
            <span class="pc-pill">EPSG:2326 HK1980 精确测距</span>
            {status_pill}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Quick preset navigation bar + buffer radius control
preset_cols = st.columns([1.05, 1.05, 1.05, 1.05, 1.0, 1.4, 1.2])
quick_buttons = [
    ("central_core", "中环 CBD"),
    ("wanchai_core", "湾仔核心"),
    ("midlevels_slope", "半山坡地"),
    ("sheungwan_heritage", "上环文保"),
    ("victoria_harbour", "维港测试"),
]
for col, (key, short_label) in zip(preset_cols[:5], quick_buttons):
    info = PILOT_PRESET_SITES[key]
    if col.button(short_label, key=f"preset_{key}", use_container_width=True):
        select_site(info["lat"], info["lon"], info["name_zh"], zoom=16, clear_focus=True)

with preset_cols[5]:
    if st.session_state["agent_focus"]:
        if st.button("清除 AI 联动标记", use_container_width=True):
            st.session_state["agent_focus"] = []
            st.rerun()

with preset_cols[6]:
    st.session_state["buffer_m"] = st.selectbox(
        "缓冲半径",
        options=[50, 100, 150, 200, 300],
        index=[50, 100, 150, 200, 300].index(st.session_state["buffer_m"]),
        format_func=lambda x: f"缓冲半径：{x}m",
        label_visibility="collapsed",
    )

# Run deterministic spatial engine for active site
active_site = cached_analyze_site(
    st.session_state["selected_lat"],
    st.session_state["selected_lon"],
    st.session_state["buffer_m"],
)

# ---------------------------------------------------------------------------
# Main 2-Column Layout: Left 68% Map | Right 32% Workbench
# ---------------------------------------------------------------------------

col_map, col_panel = st.columns([6.8, 3.2], gap="medium")

with col_map:
    fmap = build_map(
        site_data=active_site,
        selected_lat=st.session_state["selected_lat"],
        selected_lon=st.session_state["selected_lon"],
        buffer_m=st.session_state["buffer_m"],
        agent_focus=st.session_state["agent_focus"],
        view_center=st.session_state["view_center"],
        view_zoom=st.session_state["view_zoom"],
    )
    map_output = st_folium(
        fmap,
        height=540,
        use_container_width=True,
        returned_objects=["last_clicked"],
        key="plancheck_main_map",
    )

    # Process new map click without triggering rerun loops
    clicked = (map_output or {}).get("last_clicked")
    if clicked and clicked.get("lat") is not None and clicked.get("lng") is not None:
        click_key = (round(float(clicked["lat"]), 6), round(float(clicked["lng"]), 6))
        if click_key != st.session_state["last_clicked_key"]:
            st.session_state["last_clicked_key"] = click_key
            select_site(click_key[0], click_key[1], "地图点击点位", zoom=None, clear_focus=False)
            st.rerun()

    st.markdown(
        """
        <div class="pc-map-caption">
            <span>提示：点击地图虚线框内任意地块即时核查；右上角可切换卫星影像与图层。</span>
            <div class="pc-legend">
                <span class="pc-legend-item"><span class="pc-swatch" style="background:#D9534F;"></span>缓冲内斜坡</span>
                <span class="pc-legend-item"><span class="pc-swatch" style="background:#F59E0B;"></span>法定古迹</span>
                <span class="pc-legend-item"><span class="pc-swatch" style="border:1.5px solid #1E293B; background:transparent;"></span>缓冲圆环</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Right Workbench Panel (32%)
# ---------------------------------------------------------------------------

with col_panel:
    tab_check, tab_agent = st.tabs(["场地体检单", "AI 副驾驶"])

    # ======================== TAB 1: SITE CHECKUP ========================
    with tab_check:
        if active_site.get("status") != "ok":
            st.markdown(
                f"""
                <div class="pc-oob">
                    <div class="pc-oob-title">当前点位不在法定陆地分区内</div>
                    <div class="pc-oob-msg">
                        {html.escape(active_site.get("message", "当前点位位于水体或试点区外。"))}<br/><br/>
                        坐标：{st.session_state["selected_lat"]:.6f}, {st.session_state["selected_lon"]:.6f}<br/>
                        请点击左侧地图虚线框内的陆地地块，或使用上方快捷点位。
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            q = active_site["query"]
            z = active_site["zoning"]
            s = active_site["slopes"]
            h = active_site["heritage"]
            r = active_site["risk_summary"]
            lvl = r["overall_level"]

            st.markdown(
                f"""
                <div class="pc-site-banner">
                    <div>
                        <div class="pc-plan-no">{html.escape(st.session_state["selected_label"])}</div>
                        <div class="pc-coords">
                            图则 {html.escape(z["plan_no"])} · {q["lat"]:.5f}, {q["lon"]:.5f} · HK1980 ({q["hk1980_easting"]:.0f}, {q["hk1980_northing"]:.0f})
                        </div>
                    </div>
                    <span class="pc-badge pc-badge-{lvl}">{html.escape(r["overall_label_zh"])}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            slope_sub = f"最近 {s['nearest_distance_m']} m · 最高 {s['max_height_m'] or '-'} m" if s["count"] > 0 else "缓冲区内无记录"
            her_sub = f"最近 {h['nearest_distance_m']} m" if h["count"] > 0 else "缓冲区内无记录"
            cat1_cls = "danger" if s["cat1_count"] > 0 else ""
            zone_cls = "danger" if z["zone_base"] in {"GB", "CP", "O", "MB"} else "accent"

            st.markdown(
                f"""
                <div class="pc-kpi-grid">
                    <div class="pc-kpi-card">
                        <div class="pc-kpi-label">法定规划分区</div>
                        <div class="pc-kpi-value {zone_cls}">{html.escape(z["zone_label"])}</div>
                        <div class="pc-kpi-sub" title="{html.escape(z['desc_en'])}">{html.escape(z["desc_zh"])} · {html.escape(z["desc_en"])}</div>
                    </div>
                    <div class="pc-kpi-card">
                        <div class="pc-kpi-label">{q["buffer_m"]}m 内注册斜坡</div>
                        <div class="pc-kpi-value">{s["count"]} <span style="font-size:0.8rem;font-weight:500;">处</span></div>
                        <div class="pc-kpi-sub">{html.escape(slope_sub)}</div>
                    </div>
                    <div class="pc-kpi-card">
                        <div class="pc-kpi-label">1 类高后果斜坡</div>
                        <div class="pc-kpi-value {cat1_cls}">{s["cat1_count"]} <span style="font-size:0.8rem;font-weight:500;">处</span></div>
                        <div class="pc-kpi-sub">CTL Category 1 (CEDD)</div>
                    </div>
                    <div class="pc-kpi-card">
                        <div class="pc-kpi-label">{q["buffer_m"]}m 内法定古迹</div>
                        <div class="pc-kpi-value">{h["count"]} <span style="font-size:0.8rem;font-weight:500;">处</span></div>
                        <div class="pc-kpi-sub">{html.escape(her_sub)}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Risk flags list
            for flag in r["flags"]:
                sev = flag["severity"]
                st.markdown(
                    f"""
                    <div class="pc-flag pc-flag-{sev}">
                        <div class="pc-flag-title">{html.escape(flag["title"])}</div>
                        <div class="pc-flag-detail">{html.escape(flag["detail"])}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Statutory Notes expander
            rules = z.get("statutory_rules") or {}
            if rules:
                with st.expander(f"法定注释速览（{z['zone_base']} · 精确匹配）", expanded=False):
                    if z.get("special_use_zh"):
                        st.caption(f"**图则注明用途**：{z['special_use_zh']}（{z.get('special_use_en', '')}）")
                    st.markdown(f"**规划意向**：{rules.get('planning_intention', '')}")
                    st.markdown(
                        "**第一栏（经常准许）**：" + "、".join(rules.get("column_1_always_permitted", []))
                    )
                    st.markdown(
                        "**第二栏（须城规会许可）**：" + "、".join(rules.get("column_2_requires_tpb_permission", []))
                    )
                    st.info(rules.get("key_compliance_notes", ""), icon="ℹ️")
                    st.caption(f"来源：{rules.get('source_reference', '')}")

            # Nearby slopes & heritage detail expander
            if s["count"] > 0 or h["count"] > 0:
                with st.expander(f"周边制约明细（斜坡 {s['count']} / 古迹 {h['count']}）", expanded=False):
                    if s["items"]:
                        st.markdown("**最近注册人造斜坡（按距离排序）**")
                        rows = [
                            {
                                "斜坡编号": sp["slope_no"],
                                "距离(m)": sp["distance_m"],
                                "类别": sp["ctl_cat"],
                                "坡高(m)": sp["overall_ht_m"],
                            }
                            for sp in s["items"]
                        ]
                        st.dataframe(rows, use_container_width=True, hide_index=True, height=160)
                        if s.get("truncated"):
                            st.caption("注：仅展示距离最近的 15 处斜坡。")
                    if h["items"]:
                        st.markdown("**周边法定古迹**")
                        for hm in h["items"]:
                            link = f" · [AMO 档案]({hm['detail_url']})" if hm.get("detail_url") else ""
                            st.markdown(
                                f"- **{hm['name_zh']}**（距 `{hm['distance_m']}m`，{hm.get('dec_year') or '-'} 年评定）{link}"
                            )

            st.markdown("<div style='height:0.3rem;'></div>", unsafe_allow_html=True)

            # Mode A: AI Screening Memo generation + download
            report_key = (q["lat"], q["lon"], q["buffer_m"])
            btn_col, dl_col = st.columns([1.35, 1.0])
            with btn_col:
                gen_clicked = st.button(
                    "生成 AI 初筛备忘录",
                    type="primary",
                    use_container_width=True,
                )

            if gen_clicked:
                with st.spinner("正在基于确定性空间数据撰写备忘录..."):
                    st.session_state["reports"][report_key] = generate_click_report(active_site)

            cached_report = st.session_state["reports"].get(report_key)
            if cached_report:
                with dl_col:
                    fname = f"PlanCheckHK_{z['plan_no'].replace('/', '-')}_{z['zone_label']}.md"
                    st.download_button(
                        label="下载 (.md)",
                        data=cached_report["markdown"].encode("utf-8"),
                        file_name=fname,
                        mime="text/markdown",
                        use_container_width=True,
                    )
                if cached_report.get("error"):
                    st.warning(cached_report["error"])
                with st.expander("查看《场地合规与风险初筛备忘录》", expanded=True):
                    st.markdown(cached_report["markdown"])

    # ======================== TAB 2: AI COPILOT ========================
    with tab_agent:
        st.caption("一键预设问题（真实 Function Calling 自主调用空间引擎）：")
        preset_prompts = [
            "对比中环核心商业区和半山坚尼地道试点地块的斜坡风险，给一个简明表格。",
            "核查上环荷李活道周边100米内的法定古迹、斜坡数量和分区限制。",
            "中环核心商业区这里写字楼月租多少钱一平方尺？",
        ]
        pending_query: str | None = None
        for idx, p_text in enumerate(preset_prompts):
            short_lbl = [
                "① 对比中环 vs 半山斜坡风险",
                "② 核查上环古迹与分区限制",
                "③ 测试防幻觉：中环月租多少钱？",
            ][idx]
            if st.button(short_lbl, key=f"ai_preset_{idx}", use_container_width=True):
                pending_query = p_text

        chat_box = st.container(height=365, border=True)
        with chat_box:
            if not st.session_state["chat_messages"]:
                st.markdown(
                    "<div style='color:#64748B; font-size:0.8rem; padding:0.5rem 0.2rem;'>"
                    "你好！我是 PlanCheck HK 的 AI 空间预检副驾驶。<br/><br/>"
                    "你可以直接问我任意试点区地块的分区与制约，或让我<strong>横向对比多个地块</strong>。"
                    "我会自主调用底层 HK1980 空间引擎，并把每一步核查轨迹透明展示给你。"
                    "</div>",
                    unsafe_allow_html=True,
                )
            for msg in st.session_state["chat_messages"]:
                with st.chat_message(msg["role"]):
                    if msg["role"] == "assistant" and msg.get("tool_trace"):
                        trace = msg["tool_trace"]
                        with st.expander(f"核查轨迹 · 调用 {len(trace)} 次空间工具", expanded=False):
                            for tr in trace:
                                args_str = ", ".join(f"{k}={v}" for k, v in tr["args"].items())
                                st.markdown(
                                    f"""
                                    <div class="pc-trace-step">
                                        <strong>Step {tr['step']} · {html.escape(tr['tool'])}</strong> ({tr['duration_ms']}ms)<br/>
                                        <span>{html.escape(tr['summary'])}</span>
                                        <div class="pc-trace-meta">{html.escape(args_str)}</div>
                                    </div>
                                    """,
                                    unsafe_allow_html=True,
                                )
                    st.markdown(msg["content"])

        user_input = st.chat_input("输入问题，例如：对比湾仔和上环200m内斜坡风险...")
        if user_input:
            pending_query = user_input

        if st.session_state["chat_messages"]:
            if st.button("清空对话记录", key="clear_chat", use_container_width=True):
                st.session_state["chat_messages"] = []
                st.session_state["agent_focus"] = []
                st.rerun()

        if pending_query:
            st.session_state["chat_messages"].append({"role": "user", "content": pending_query})
            with st.spinner("AI 副驾驶正在调用空间工具核查..."):
                history_for_llm = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state["chat_messages"][:-1]
                ]
                res = run_spatial_agent(
                    user_query=pending_query,
                    chat_history=history_for_llm,
                    active_site=active_site if active_site.get("status") == "ok" else None,
                )
            st.session_state["chat_messages"].append(
                {
                    "role": "assistant",
                    "content": res["reply"],
                    "tool_trace": res.get("tool_trace", []),
                }
            )
            # Auto-link queried sites to the map
            focus_pts = res.get("map_focus") or []
            if focus_pts:
                st.session_state["agent_focus"] = focus_pts
                valid_pts = [p for p in focus_pts if p.get("lat") is not None and p.get("lon") is not None]
                if len(valid_pts) == 1:
                    p0 = valid_pts[0]
                    st.session_state["view_center"] = (p0["lat"], p0["lon"])
                    st.session_state["view_zoom"] = 16
                    st.session_state["selected_lat"] = p0["lat"]
                    st.session_state["selected_lon"] = p0["lon"]
                    st.session_state["selected_label"] = p0.get("label", "AI 核查点位")
                elif len(valid_pts) > 1:
                    avg_lat = sum(p["lat"] for p in valid_pts) / len(valid_pts)
                    avg_lon = sum(p["lon"] for p in valid_pts) / len(valid_pts)
                    st.session_state["view_center"] = (round(avg_lat, 6), round(avg_lon, 6))
                    st.session_state["view_zoom"] = 14
            st.rerun()
