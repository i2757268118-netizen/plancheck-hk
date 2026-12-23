"""
PlanCheck HK - Module 1: Deterministic Spatial Engine (EPSG:2326 HK1980 Grid)

Provides 100% deterministic, zero-hallucination geospatial lookups for:
1. Statutory Outline Zoning Plan (OZP) zoning & exact-key statutory Notes lookup
2. CEDD Registered Man-made Slopes within a configurable meter buffer (default 100m)
3. Antiquities and Monuments Office (AMO) Declared Monuments within the buffer
4. Transparent rule-based compliance & risk flags
"""

from __future__ import annotations

from functools import lru_cache
import gc
import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd
from pyproj import Transformer
from shapely.geometry import Point

_WGS84_TO_HK1980 = Transformer.from_crs("EPSG:4326", "EPSG:2326", always_xy=True)

PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

# Pilot bounding box in WGS84 (min_lon, min_lat, max_lon, max_lat)
PILOT_BOUNDS = (114.148, 22.270, 114.188, 22.290)

# Verified pilot-area reference sites for quick testing, UI presets, and agent comparisons
PILOT_PRESET_SITES: dict[str, dict[str, Any]] = {
    "central_core": {
        "name_zh": "中环核心商业区（德辅道中）",
        "name_en": "Central CBD (Des Voeux Road Central)",
        "lat": 22.2811,
        "lon": 114.1578,
    },
    "wanchai_core": {
        "name_zh": "湾仔核心混合区（皇后大道东）",
        "name_en": "Wan Chai (Queen's Road East)",
        "lat": 22.2755,
        "lon": 114.1725,
    },
    "midlevels_slope": {
        "name_zh": "半山坡地敏感区（坚尼地道）",
        "name_en": "Mid-Levels Slope Zone (Kennedy Road)",
        "lat": 22.2740,
        "lon": 114.1650,
    },
    "sheungwan_heritage": {
        "name_zh": "上环历史文保带（荷李活道）",
        "name_en": "Sheung Wan Heritage Belt (Hollywood Road)",
        "lat": 22.2842,
        "lon": 114.1502,
    },
    "victoria_harbour": {
        "name_zh": "维多利亚港海面（兜底测试点）",
        "name_en": "Victoria Harbour Water (Fallback Test)",
        "lat": 22.2875,
        "lon": 114.1680,
    },
}

# Zones with strict statutory development restrictions
HIGH_RESTRICTION_ZONES = {"GB", "CP", "O", "MB"}
MEDIUM_RESTRICTION_ZONES = {"G/IC", "CDA", "OU", "R(C)", "R(E)", "MRDJ", "NPPS", "LDC"}


@lru_cache(maxsize=1)
def load_spatial_layers() -> dict[str, Any]:
    """Load and cache HK1980 EPSG:2326 layers (dropping duplicate WGS84 frames to minimize RAM)."""
    ozp_4326 = gpd.read_file(DATA_DIR / "ozp_pilot.geojson")
    slopes_4326 = gpd.read_file(DATA_DIR / "slopes_pilot.geojson")
    heritage_4326 = gpd.read_file(DATA_DIR / "heritage_pilot.geojson")
    bhc_path = DATA_DIR / "bhc_pilot.geojson"
    bhc_4326 = gpd.read_file(bhc_path) if bhc_path.exists() else gpd.GeoDataFrame(columns=["PLAN_NO", "BHC_TYPE", "BHC_VALUE", "geometry"], crs="EPSG:4326")

    with open(DATA_DIR / "ozp_rules.json", "r", encoding="utf-8") as f:
        ozp_rules = json.load(f)

    # Project to Hong Kong 1980 Grid (EPSG:2326) for exact meter-based spatial calculations
    ozp_2326 = ozp_4326.to_crs(epsg=2326)
    slopes_2326 = slopes_4326.to_crs(epsg=2326)
    heritage_2326 = heritage_4326.to_crs(epsg=2326)
    bhc_2326 = bhc_4326.to_crs(epsg=2326)

    # Free redundant WGS84 geometries immediately (keeps cloud memory well under 512MB)
    del ozp_4326, slopes_4326, heritage_4326, bhc_4326

    # Warm up spatial indices
    _ = ozp_2326.sindex
    _ = slopes_2326.sindex
    _ = heritage_2326.sindex
    if not bhc_2326.empty:
        _ = bhc_2326.sindex

    gc.collect()

    return {
        "ozp_2326": ozp_2326,
        "slopes_2326": slopes_2326,
        "heritage_2326": heritage_2326,
        "bhc_2326": bhc_2326,
        "ozp_rules": ozp_rules,
    }


def _safe_float(val: Any, digits: int = 1) -> float | None:
    if val is None or pd.isna(val):
        return None
    try:
        return round(float(val), digits)
    except (TypeError, ValueError):
        return None


def _safe_str(val: Any) -> str:
    if val is None or pd.isna(val):
        return ""
    return str(val).strip()


def _in_pilot_bbox(lat: float, lon: float) -> bool:
    min_lon, min_lat, max_lon, max_lat = PILOT_BOUNDS
    return (min_lon <= lon <= max_lon) and (min_lat <= lat <= max_lat)


def _parse_bhc_hits(hit_bhc: gpd.GeoDataFrame) -> dict[str, Any]:
    """Summarize intersecting statutory Building Height Control (mPD / Storeys / NBA) polygons."""
    if hit_bhc.empty:
        return {
            "has_control": False,
            "bhc_type": None,
            "bhc_value": None,
            "is_nba": False,
            "display_zh": "图则未标示高限",
            "display_en": "Not Stipulated",
            "detail_zh": "该地块在当前 OZP 数码高限图层中未划定单一 mPD/层数上限，请核对对应图则《注释》及地契条文。",
            "detail_en": "No single BHC limit polygon stipulated in CSDI layer; verify OZP Notes and Land Lease.",
            "controls": [],
        }

    records: list[dict[str, str]] = []
    for _, row in hit_bhc.iterrows():
        btype = _safe_str(row.get("BHC_TYPE")).upper()
        bval = _safe_str(row.get("BHC_VALUE"))
        if btype == "NBA":
            d_zh, d_en = "非建筑用地 (NBA)", "Non-Building Area (NBA)"
        elif btype == "BHCB":
            d_zh, d_en = f"{bval} mPD", f"{bval} mPD"
        elif btype == "BHCS":
            d_zh, d_en = f"{bval} 层", f"{bval} Storeys"
        else:
            d_zh, d_en = f"{btype} {bval}".strip(), f"{btype} {bval}".strip()
        records.append(
            {
                "plan_no": _safe_str(row.get("PLAN_NO")),
                "bhc_type": btype,
                "bhc_value": bval,
                "display_zh": d_zh,
                "display_en": d_en,
            }
        )

    # Prioritize NBA if present, otherwise BHCB (mPD), then BHCS (Storeys)
    priority = {"NBA": 0, "BHCB": 1, "BHCS": 2}
    records.sort(key=lambda r: priority.get(r["bhc_type"], 9))
    primary = records[0]
    is_nba = any(r["bhc_type"] == "NBA" for r in records)

    if primary["bhc_type"] == "NBA":
        det_zh = "该位置落入法定非建筑用地（NBA），旨在维持通风廊或视线通廊，严禁兴建上盖建筑物。"
        det_en = "Falls within a statutory Non-Building Area (NBA) for air ventilation / visual corridor; above-ground structures prohibited."
    elif primary["bhc_type"] == "BHCB":
        det_zh = f"法定最高建筑物高度限制为香港主水平基准以上 {primary['bhc_value']} 米（{primary['bhc_value']} mPD）；如需放宽须依第 16 条向城规会申请略为放宽。"
        det_en = f"Statutory maximum building height is {primary['bhc_value']} mPD (metres above Principal Datum); minor relaxation requires s.16 TPB approval."
    elif primary["bhc_type"] == "BHCS":
        det_zh = f"法定最高建筑物层数限制为 {primary['bhc_value']} 层（不含地库等注释例外项）。"
        det_en = f"Statutory maximum building height is {primary['bhc_value']} storeys (subject to OZP Notes exemptions)."
    else:
        det_zh = f"法定高限标示：{primary['display_zh']}。"
        det_en = f"Statutory height control: {primary['display_en']}."

    return {
        "has_control": True,
        "bhc_type": primary["bhc_type"],
        "bhc_value": primary["bhc_value"],
        "is_nba": is_nba,
        "display_zh": primary["display_zh"],
        "display_en": primary["display_en"],
        "detail_zh": det_zh,
        "detail_en": det_en,
        "controls": records,
    }


def _evaluate_risk_flags(
    zone_base: str,
    zone_label: str,
    special_use_zh: str,
    special_use_en: str,
    bhc_info: dict[str, Any],
    slopes_count: int,
    cat1_slope_count: int,
    nearest_slope_m: float | None,
    heritage_count: int,
    nearest_heritage_m: float | None,
    buffer_m: int,
) -> dict[str, Any]:
    """Produce transparent, deterministic bilingual compliance & environmental risk flags."""
    flags: list[dict[str, str]] = []
    severity_rank = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    max_level = "LOW"

    def add_flag(
        category: str,
        severity: str,
        title: str,
        detail: str,
        title_en: str,
        detail_en: str,
    ) -> None:
        nonlocal max_level
        flags.append(
            {
                "category": category,
                "severity": severity,
                "title": title,
                "detail": detail,
                "title_en": title_en,
                "detail_en": detail_en,
            }
        )
        if severity_rank[severity] > severity_rank[max_level]:
            max_level = severity

    # 1. Statutory zoning risk
    if zone_base in HIGH_RESTRICTION_ZONES:
        add_flag(
            "statutory_zoning",
            "HIGH",
            f"高制约法定分区（{zone_label}）",
            f"地块位于 {zone_label}（主分区 {zone_base}），受严格法定开发/保育限制，常规商业或住宅建设通常不获准许。",
            f"High-Restriction Statutory Zone ({zone_label})",
            f"Site falls within {zone_label} (base zone {zone_base}), subject to strong statutory presumption against conventional development.",
        )
    elif zone_base in MEDIUM_RESTRICTION_ZONES:
        extra_zh = f"（注明用途：{special_use_zh}）" if special_use_zh else ""
        extra_en = f" (Specified Use: {special_use_en})" if special_use_en else ""
        add_flag(
            "statutory_zoning",
            "MEDIUM",
            f"专项或附条件规划分区（{zone_label}）",
            f"地块位于 {zone_label}{extra_zh}，须按对应大纲图注释核查用途准许或提交城规会第 16 条规划申请。",
            f"Conditional / Special Statutory Zone ({zone_label})",
            f"Site falls within {zone_label}{extra_en}; verify OZP Notes or submit a s.16 planning application to TPB.",
        )

    if zone_label != zone_base:
        add_flag(
            "subzone_control",
            "MEDIUM",
            f"涉及细分管制子区（{zone_label}）",
            f"{zone_label} 为 {zone_base} 下的细分管制子区，须进一步核对对应 OZP 注释中的地积比率（PR）与退界要求。",
            f"Sub-Zone Control Remarks ({zone_label})",
            f"{zone_label} is a sub-zone under {zone_base}; check individual OZP Notes for site-specific Plot Ratio (PR) and setback remarks.",
        )

    # 2. Statutory Non-Building Area (NBA)
    if bhc_info.get("is_nba"):
        add_flag(
            "building_height_nba",
            "HIGH",
            "落入法定非建筑用地（NBA）",
            bhc_info["detail_zh"],
            "Statutory Non-Building Area (NBA)",
            bhc_info["detail_en"],
        )

    # 3. Man-made slope risk
    if cat1_slope_count > 0:
        add_flag(
            "geotechnical_slope",
            "HIGH",
            f"{buffer_m}m 内存在 {cat1_slope_count} 处生命后果第 1 类斜坡",
            f"共检出 {slopes_count} 处注册人造斜坡（其中 {cat1_slope_count} 处为 CTL Category 1 高后果等级，最近距离 {nearest_slope_m}m），前期尽调须重点评估土力工程（GIA）及边坡加固成本。",
            f"{cat1_slope_count} Consequence-to-Life Cat. 1 Slope(s) within {buffer_m}m",
            f"{slopes_count} registered man-made slopes detected ({cat1_slope_count} CTL Cat. 1, nearest {nearest_slope_m}m). Early Geotechnical Impact Assessment (GIA) recommended.",
        )
    elif slopes_count >= 3 or (nearest_slope_m is not None and nearest_slope_m <= 30.0):
        add_flag(
            "geotechnical_slope",
            "HIGH",
            f"{buffer_m}m 内斜坡密集或紧邻场地（共 {slopes_count} 处）",
            f"最近注册人造斜坡距离仅 {nearest_slope_m}m，建议尽早引入土力工程师开展斜坡稳定性与护土墙核查。",
            f"Dense / Adjacent Registered Slopes ({slopes_count} within {buffer_m}m)",
            f"Nearest registered slope is only {nearest_slope_m}m away; early geotechnical stability & retaining wall review advised.",
        )
    elif slopes_count > 0:
        add_flag(
            "geotechnical_slope",
            "MEDIUM",
            f"{buffer_m}m 内检出 {slopes_count} 处注册人造斜坡",
            f"最近斜坡距离 {nearest_slope_m}m，须核实斜坡养护责任方（SIMAR）及地界红线关系。",
            f"{slopes_count} Registered Man-Made Slope(s) within {buffer_m}m",
            f"Nearest slope at {nearest_slope_m}m; verify Slope Maintenance Responsibility (SIMAR) and lot boundary alignment.",
        )

    # 4. Heritage / Declared Monument proximity
    if heritage_count > 0:
        sev = "HIGH" if (nearest_heritage_m is not None and nearest_heritage_m <= 50.0) else "MEDIUM"
        add_flag(
            "heritage_conservation",
            sev,
            f"{buffer_m}m 内涉及 {heritage_count} 处法定古迹",
            f"最近法定古迹距离 {nearest_heritage_m}m，开发方案须评估《古物及古迹条例》要求及古物古迹办事处（AMO）文物影响评估（HIA）需求。",
            f"{heritage_count} Declared Monument(s) within {buffer_m}m",
            f"Nearest Declared Monument at {nearest_heritage_m}m; evaluate Antiquities and Monuments Ordinance compliance and AMO Heritage Impact Assessment (HIA).",
        )

    if not flags:
        add_flag(
            "overall",
            "LOW",
            "未触及明显高制约空间红线",
            f"地块位于 {zone_label} 常规可发展分区，且 {buffer_m}m 缓冲区内未检出注册人造斜坡、法定古迹及 NBA 限制。",
            "No Major Spatial Red-Line Triggered",
            f"Site lies in developable {zone_label} zoning with 0 registered slopes, 0 Declared Monuments, and no NBA restriction within {buffer_m}m.",
        )

    level_labels_zh = {
        "HIGH": "高制约风险",
        "MEDIUM": "中度制约风险",
        "LOW": "常规低风险",
    }
    level_labels_en = {
        "HIGH": "High Constraint",
        "MEDIUM": "Moderate Constraint",
        "LOW": "Low Constraint",
    }
    return {
        "overall_level": max_level,
        "overall_label_zh": level_labels_zh[max_level],
        "overall_label_en": level_labels_en[max_level],
        "flag_count": len(flags),
        "flags": flags,
    }


def analyze_site(lat: float, lon: float, buffer_m: int = 100) -> dict[str, Any]:
    """
    Deterministic spatial compliance & constraint analysis for a Hong Kong pilot coordinate.

    Parameters
    ----------
    lat : float
        Latitude in WGS84 (EPSG:4326), e.g., 22.2755
    lon : float
        Longitude in WGS84 (EPSG:4326), e.g., 114.1725
    buffer_m : int, default 100
        Buffer radius in meters (computed in HK1980 Grid EPSG:2326), clamped to [10, 500].

    Returns
    -------
    dict
        Deterministic JSON-serializable site analysis payload.
    """
    try:
        lat = float(lat)
        lon = float(lon)
        buffer_m = int(buffer_m)
    except (TypeError, ValueError):
        return {
            "status": "invalid_input",
            "message": "输入的经纬度或缓冲半径格式无效，请提供有效的数值坐标。",
        }

    if buffer_m < 10 or buffer_m > 500:
        buffer_m = max(10, min(500, buffer_m))

    if not _in_pilot_bbox(lat, lon):
        return {
            "status": "out_of_bounds",
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "buffer_m": buffer_m,
            "message": "当前点位位于试点区范围外（当前仅覆盖上环—中环—金钟—湾仔试点区）。",
            "message_en": "Point lies outside the Hong Kong Island pilot scope (Sheung Wan – Central – Admiralty – Wan Chai).",
        }

    layers = load_spatial_layers()
    ozp_2326: gpd.GeoDataFrame = layers["ozp_2326"]
    slopes_2326: gpd.GeoDataFrame = layers["slopes_2326"]
    heritage_2326: gpd.GeoDataFrame = layers["heritage_2326"]
    bhc_2326: gpd.GeoDataFrame = layers["bhc_2326"]
    ozp_rules: dict[str, Any] = layers["ozp_rules"]

    # Convert click point WGS84 -> HK1980 Grid (EPSG:2326) via cached Transformer (~0.02ms)
    x_2326, y_2326 = _WGS84_TO_HK1980.transform(lon, lat)
    pt_2326 = Point(x_2326, y_2326)
    hk_easting = round(float(x_2326), 2)
    hk_northing = round(float(y_2326), 2)

    # 1. Exact OZP parcel containment lookup using spatial index
    cand_ozp_idx = list(ozp_2326.sindex.query(pt_2326, predicate="intersects"))
    hit_ozp = ozp_2326.iloc[cand_ozp_idx] if cand_ozp_idx else ozp_2326.iloc[0:0]

    if hit_ozp.empty:
        return {
            "status": "out_of_bounds",
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "hk1980": {"easting": hk_easting, "northing": hk_northing},
            "buffer_m": buffer_m,
            "message": "当前点位位于水体（如维多利亚港海面）、未划定道路或试点区外。",
            "message_en": "Point falls on water (Victoria Harbour), unzoned roadway, or outside statutory land parcels.",
        }

    zone_row = hit_ozp.iloc[0]
    plan_no = _safe_str(zone_row.get("PLAN_NO"))
    zone_label = _safe_str(zone_row.get("ZONE_LABEL"))
    zone_base = _safe_str(zone_row.get("ZONE_BASE")) or zone_label
    desc_en = _safe_str(zone_row.get("DESC_ENG"))
    desc_zh = _safe_str(zone_row.get("DESC_CHT"))
    special_use_en = _safe_str(zone_row.get("SPUSE_ENG"))
    special_use_zh = _safe_str(zone_row.get("SPUSE_CHT"))
    matched_rule = ozp_rules.get(zone_base)

    # 1b. Exact Statutory Building Height Control (BHC: mPD / Storeys / NBA) lookup
    if not bhc_2326.empty:
        cand_bhc_idx = list(bhc_2326.sindex.query(pt_2326, predicate="intersects"))
        hit_bhc = bhc_2326.iloc[cand_bhc_idx] if cand_bhc_idx else bhc_2326.iloc[0:0]
    else:
        hit_bhc = bhc_2326.iloc[0:0]
    bhc_info = _parse_bhc_hits(hit_bhc)

    # 2. 100m (or custom buffer_m) Registered Man-made Slopes check in EPSG:2326
    buffer_geom = pt_2326.buffer(buffer_m)
    cand_slope_idx = list(slopes_2326.sindex.query(buffer_geom, predicate="intersects"))
    hit_slopes = slopes_2326.iloc[cand_slope_idx].copy() if cand_slope_idx else slopes_2326.iloc[0:0].copy()

    slope_items: list[dict[str, Any]] = []
    cat1_count = 0
    max_height_m: float | None = None

    if not hit_slopes.empty:
        hit_slopes["distance_m"] = hit_slopes.geometry.distance(pt_2326)
        hit_slopes = hit_slopes[hit_slopes["distance_m"] <= buffer_m].sort_values("distance_m")

        for _, row in hit_slopes.iterrows():
            ctl_cat = _safe_str(row.get("CTL_CAT"))
            if ctl_cat == "1":
                cat1_count += 1
            ht = _safe_float(row.get("OVERALL_HT"), 1)
            if ht is not None:
                max_height_m = ht if max_height_m is None else max(max_height_m, ht)
            slope_items.append(
                {
                    "slope_no": _safe_str(row.get("SLOPE_NO")),
                    "distance_m": round(float(row["distance_m"]), 1),
                    "ctl_cat": ctl_cat or "N/A",
                    "overall_ht_m": ht,
                    "overall_an_deg": _safe_float(row.get("OVERALL_AN"), 1),
                    "location": _safe_str(row.get("LOCATION")),
                    "maint_part": _safe_str(row.get("MAINT_PART")),
                    "lat": _safe_float(row.get("LAT"), 6),
                    "lon": _safe_float(row.get("LON"), 6),
                }
            )

    nearest_slope_m = slope_items[0]["distance_m"] if slope_items else None

    # 3. Declared Monuments (Heritage) check within buffer_m in EPSG:2326
    cand_her_idx = list(heritage_2326.sindex.query(buffer_geom, predicate="intersects"))
    hit_heritage = heritage_2326.iloc[cand_her_idx].copy() if cand_her_idx else heritage_2326.iloc[0:0].copy()

    heritage_items: list[dict[str, Any]] = []
    if not hit_heritage.empty:
        hit_heritage["distance_m"] = hit_heritage.geometry.distance(pt_2326)
        hit_heritage = hit_heritage[hit_heritage["distance_m"] <= buffer_m].sort_values("distance_m")

        for _, row in hit_heritage.iterrows():
            dec_year = row.get("DEC_YEAR")
            heritage_items.append(
                {
                    "file_ref": _safe_str(row.get("FILE_REF")),
                    "name_en": _safe_str(row.get("NAME")),
                    "name_zh": _safe_str(row.get("NAME_TC")),
                    "distance_m": round(float(row["distance_m"]), 1),
                    "address_zh": _safe_str(row.get("ADDRESS_TC")),
                    "dec_year": int(dec_year) if dec_year is not None and not pd.isna(dec_year) else None,
                    "detail_url": _safe_str(row.get("DETAIL")),
                    "lat": _safe_float(row.get("LAT"), 6),
                    "lon": _safe_float(row.get("LON"), 6),
                }
            )

    nearest_heritage_m = heritage_items[0]["distance_m"] if heritage_items else None

    # 4. Deterministic rule-based risk evaluation
    risk_summary = _evaluate_risk_flags(
        zone_base=zone_base,
        zone_label=zone_label,
        special_use_zh=special_use_zh,
        special_use_en=special_use_en,
        bhc_info=bhc_info,
        slopes_count=len(slope_items),
        cat1_slope_count=cat1_count,
        nearest_slope_m=nearest_slope_m,
        heritage_count=len(heritage_items),
        nearest_heritage_m=nearest_heritage_m,
        buffer_m=buffer_m,
    )

    return {
        "status": "ok",
        "query": {
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "hk1980_easting": hk_easting,
            "hk1980_northing": hk_northing,
            "crs_distance": "EPSG:2326 (HK1980 Grid)",
            "buffer_m": buffer_m,
        },
        "zoning": {
            "plan_no": plan_no,
            "zone_label": zone_label,
            "zone_base": zone_base,
            "is_subzone": zone_label != zone_base,
            "desc_en": desc_en,
            "desc_zh": desc_zh,
            "special_use_en": special_use_en,
            "special_use_zh": special_use_zh,
            "statutory_rules": matched_rule,
        },
        "building_height_control": bhc_info,
        "slopes": {
            "count": len(slope_items),
            "cat1_count": cat1_count,
            "nearest_distance_m": nearest_slope_m,
            "max_height_m": max_height_m,
            "items": slope_items[:30],
            "map_points": [
                {
                    "slope_no": sp["slope_no"],
                    "ctl_cat": sp["ctl_cat"],
                    "overall_ht_m": sp["overall_ht_m"],
                    "distance_m": sp["distance_m"],
                    "lat": sp["lat"],
                    "lon": sp["lon"],
                }
                for sp in slope_items
                if sp["lat"] is not None and sp["lon"] is not None
            ],
            "truncated": len(slope_items) > 30,
        },
        "heritage": {
            "count": len(heritage_items),
            "nearest_distance_m": nearest_heritage_m,
            "items": heritage_items,
        },
        "risk_summary": risk_summary,
    }


DISTRICT_PLAN_PREFIXES: dict[str, tuple[str, ...]] = {
    "上环": ("S/H3/",),
    "sheung wan": ("S/H3/",),
    "西营盘": ("S/H3/",),
    "中环": ("S/H4/",),
    "central": ("S/H4/",),
    "金钟": ("S/H4/", "S/H5/"),
    "admiralty": ("S/H4/", "S/H5/"),
    "湾仔": ("S/H5/", "S/H25/"),
    "wan chai": ("S/H5/", "S/H25/"),
    "铜锣湾": ("S/H6/", "S/H5/"),
    "causeway bay": ("S/H6/", "S/H5/"),
    "跑马地": ("S/H7/",),
    "happy valley": ("S/H7/",),
    "半山": ("S/H11/", "S/H12/"),
    "mid-levels": ("S/H11/", "S/H12/"),
    "山顶": ("S/H14/",),
    "peak": ("S/H14/",),
}


def search_pilot_sites(
    zone_base: str | None = None,
    district_hint: str | None = None,
    preference: str = "any",
    buffer_m: int = 100,
    limit: int = 3,
) -> dict[str, Any]:
    """
    Deterministically search verified land parcels in the Hong Kong pilot area.

    Parameters
    ----------
    zone_base : str | None
        Optional statutory base zone filter, e.g., "C", "R(A)", "R(B)", "G/IC", "O", "GB", "OU", "CDA".
    district_hint : str | None
        Optional district keyword, e.g., "中环", "湾仔", "上环", "半山", "金钟", "铜锣湾".
    preference : str
        "low_slope" (fewest/no slopes), "high_slope" (most slopes), "near_heritage" (near monuments), or "any".
    buffer_m : int
        Buffer radius in meters (10-500).
    limit : int
        Number of distinct parcels to return (1-5).
    """
    buffer_m = max(10, min(500, int(buffer_m or 100)))
    limit = max(1, min(5, int(limit or 3)))

    layers = load_spatial_layers()
    ozp_2326: gpd.GeoDataFrame = layers["ozp_2326"]
    slopes_2326: gpd.GeoDataFrame = layers["slopes_2326"]
    heritage_2326: gpd.GeoDataFrame = layers["heritage_2326"]

    df = ozp_2326[~ozp_2326["ZONE_BASE"].isin(["MRDJ", "NPPS", "MB"])].copy()

    if zone_base:
        zb = zone_base.strip().upper()
        matched = df[df["ZONE_BASE"].str.upper() == zb]
        if not matched.empty:
            df = matched

    if district_hint:
        hint = district_hint.strip().lower()
        prefixes: tuple[str, ...] = ()
        for k, pfx in DISTRICT_PLAN_PREFIXES.items():
            if k in hint:
                prefixes = pfx
                break
        if prefixes:
            sub = df[df["PLAN_NO"].str.startswith(prefixes)]
            if not sub.empty:
                df = sub

    if df.empty:
        return {"status": "empty", "count": 0, "sites": [], "message": "未找到符合条件的试点区地块。"}

    # Prefer substantial developable parcels first, then sample candidates
    df["area_m2"] = df.geometry.area
    df = df[df["area_m2"] >= 400].sort_values("area_m2", ascending=False).head(60)
    if df.empty:
        df = ozp_2326.head(20).copy()
        df["area_m2"] = df.geometry.area

    rep_2326 = df.geometry.representative_point()
    rep_4326 = gpd.GeoSeries(rep_2326, crs="EPSG:2326").to_crs(epsg=4326)

    scored: list[dict[str, Any]] = []
    for (idx, row), pt2326, pt4326 in zip(df.iterrows(), rep_2326, rep_4326):
        buf = pt2326.buffer(buffer_m)
        s_idx = list(slopes_2326.sindex.query(buf, predicate="intersects"))
        h_idx = list(heritage_2326.sindex.query(buf, predicate="intersects"))
        s_sub = slopes_2326.iloc[s_idx] if s_idx else slopes_2326.iloc[0:0]
        s_cnt = int((s_sub.geometry.distance(pt2326) <= buffer_m).sum()) if not s_sub.empty else 0
        cat1_cnt = int(((s_sub["CTL_CAT"] == "1") & (s_sub.geometry.distance(pt2326) <= buffer_m)).sum()) if not s_sub.empty else 0
        h_sub = heritage_2326.iloc[h_idx] if h_idx else heritage_2326.iloc[0:0]
        h_cnt = int((h_sub.geometry.distance(pt2326) <= buffer_m).sum()) if not h_sub.empty else 0

        scored.append(
            {
                "x": float(pt2326.x),
                "y": float(pt2326.y),
                "lat": round(float(pt4326.y), 6),
                "lon": round(float(pt4326.x), 6),
                "plan_no": _safe_str(row.get("PLAN_NO")),
                "zone_label": _safe_str(row.get("ZONE_LABEL")),
                "zone_base": _safe_str(row.get("ZONE_BASE")),
                "desc_zh": _safe_str(row.get("DESC_CHT")),
                "area_m2": round(float(row["area_m2"])),
                "slopes_count": s_cnt,
                "cat1_count": cat1_cnt,
                "heritage_count": h_cnt,
            }
        )

    pref = (preference or "any").strip().lower()
    if pref == "low_slope":
        scored.sort(key=lambda item: (item["cat1_count"], item["slopes_count"], -item["area_m2"]))
    elif pref == "high_slope":
        scored.sort(key=lambda item: (-item["cat1_count"], -item["slopes_count"], -item["area_m2"]))
    elif pref == "near_heritage":
        scored.sort(key=lambda item: (-item["heritage_count"], item["cat1_count"], -item["area_m2"]))
    else:
        scored.sort(key=lambda item: -item["area_m2"])

    # Pick spatially separated parcels (>= 160m apart) so pins never stack on top of each other
    chosen: list[dict[str, Any]] = []
    for cand in scored:
        if all(((cand["x"] - c["x"]) ** 2 + (cand["y"] - c["y"]) ** 2) ** 0.5 >= 160 for c in chosen):
            chosen.append(cand)
            if len(chosen) >= limit:
                break
    if len(chosen) < limit:
        for cand in scored:
            if cand not in chosen:
                chosen.append(cand)
                if len(chosen) >= limit:
                    break

    results: list[dict[str, Any]] = []
    for i, c in enumerate(chosen, start=1):
        full = analyze_site(c["lat"], c["lon"], buffer_m=buffer_m)
        if full.get("status") == "ok":
            results.append(
                {
                    "label": f"{c['zone_label']} · 地块 {i}",
                    "label_zh": f"{c['zone_label']} · 地块 {i}",
                    "label_en": f"{c['zone_label']} · Site {i}",
                    "lat": c["lat"],
                    "lon": c["lon"],
                    "buffer_m": buffer_m,
                    "plan_no": c["plan_no"],
                    "zone_label": c["zone_label"],
                    "zone_base": c["zone_base"],
                    "desc_zh": c["desc_zh"],
                    "bhc_display_zh": full["building_height_control"]["display_zh"],
                    "bhc_display_en": full["building_height_control"]["display_en"],
                    "slopes_count": full["slopes"]["count"],
                    "cat1_count": full["slopes"]["cat1_count"],
                    "nearest_slope_m": full["slopes"]["nearest_distance_m"],
                    "heritage_count": full["heritage"]["count"],
                    "risk_level": full["risk_summary"]["overall_level"],
                    "risk_label_zh": full["risk_summary"]["overall_label_zh"],
                }
            )

    return {
        "status": "ok",
        "count": len(results),
        "filter": {"zone_base": zone_base, "district_hint": district_hint, "preference": pref, "buffer_m": buffer_m},
        "sites": results,
    }


def main() -> None:
    print("=== PlanCheck HK · Module 1 Acceptance Test (spatial_engine.py) ===\n")
    for key, site in PILOT_PRESET_SITES.items():
        result = analyze_site(site["lat"], site["lon"], buffer_m=100)
        print(f"--- [{key}] {site['name_zh']} ({site['lat']}, {site['lon']}) ---")
        if result["status"] != "ok":
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            compact = {
                "status": result["status"],
                "hk1980": (
                    result["query"]["hk1980_easting"],
                    result["query"]["hk1980_northing"],
                ),
                "plan_no": result["zoning"]["plan_no"],
                "zone_label": result["zoning"]["zone_label"],
                "zone_base": result["zoning"]["zone_base"],
                "desc_zh": result["zoning"]["desc_zh"],
                "rule_matched": result["zoning"]["statutory_rules"] is not None,
                "slopes_100m": result["slopes"]["count"],
                "slopes_cat1": result["slopes"]["cat1_count"],
                "nearest_slope_m": result["slopes"]["nearest_distance_m"],
                "heritage_100m": result["heritage"]["count"],
                "nearest_heritage_m": result["heritage"]["nearest_distance_m"],
                "risk_level": result["risk_summary"]["overall_level"],
                "risk_flags": [f["title"] for f in result["risk_summary"]["flags"]],
            }
            print(json.dumps(compact, ensure_ascii=False, indent=2))
        print()


if __name__ == "__main__":
    main()
