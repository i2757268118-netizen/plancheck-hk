"""
PlanCheck HK - Phase 1 Data Cleaning & Clipping Script
Cleans and clips official Hong Kong CSDI spatial datasets into the
Sheung Wan - Central - Admiralty - Wan Chai pilot bounding box.
"""

from pathlib import Path
import re
import tempfile
import zipfile

import geopandas as gpd
import pandas as pd
from shapely import set_precision
from shapely.geometry import box

# Pilot area: Sheung Wan + Central + Admiralty + Wan Chai + part of Victoria Harbour
PILOT_BOUNDS = (114.148, 22.270, 114.188, 22.290)
PILOT_BBOX = box(*PILOT_BOUNDS)

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR.parent / "raw_data"
OUT_DIR = PROJECT_DIR / "data"


def _normalize_zone_base(label: str) -> str:
    """Map sub-zone labels like 'R(A)8', 'C(2)', 'G/IC(1)' to their base zone ('R(A)', 'C', 'G/IC')."""
    s = label.strip()
    # e.g. R(A)8 -> R(A), R(C)2 -> R(C)
    m = re.match(r"^([A-Z]+(?:/[A-Z]+)?\([A-Z]\))\d+$", s)
    if m:
        return m.group(1)
    # e.g. C(1) -> C, G/IC(2) -> G/IC, OU(3) -> OU, CDA(2) -> CDA
    m = re.match(r"^([A-Z]+(?:/[A-Z]+)?)\(\d+\)$", s)
    if m:
        return m.group(1)
    return s


def _simplify_in_meters(gdf: gpd.GeoDataFrame, tolerance_m: float = 1.0) -> gpd.GeoDataFrame:
    """Simplify geometries in HK1980 Grid (meters) while preserving topology, then project back to WGS84."""
    if gdf.empty or tolerance_m <= 0:
        return gdf
    gdf_m = gdf.to_crs(epsg=2326)
    gdf_m["geometry"] = gdf_m.geometry.simplify(tolerance_m, preserve_topology=True)
    gdf_wgs = gdf_m.to_crs(epsg=4326)
    return _keep_polygonal(gdf_wgs)


def _save_compact_geojson(gdf: gpd.GeoDataFrame, out_path: Path) -> float:
    """Snap to 7-decimal grid (~1 cm), enforce topology validity, and write compact GeoJSON."""
    gdf = gdf.copy()
    gdf["geometry"] = set_precision(gdf.geometry.values, grid_size=1e-7)
    gdf = _keep_polygonal(gdf)
    gdf.to_file(
        out_path,
        driver="GeoJSON",
        layer_options={"COORDINATE_PRECISION": "7", "RFC7946": "YES"},
    )
    return out_path.stat().st_size / 1024


def _clean_text_series(series: pd.Series) -> pd.Series:
    return (
        series.fillna("")
        .astype(str)
        .apply(lambda s: " ".join(s.split()))
    )


def _add_centroid_lat_lon(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if gdf.empty:
        gdf["LAT"] = pd.Series(dtype=float)
        gdf["LON"] = pd.Series(dtype=float)
        return gdf
    centroids_2326 = gdf.to_crs(epsg=2326).geometry.centroid
    centroids_4326 = gpd.GeoSeries(centroids_2326, crs="EPSG:2326").to_crs(epsg=4326)
    gdf["LAT"] = centroids_4326.y.round(6)
    gdf["LON"] = centroids_4326.x.round(6)
    return gdf


def _keep_polygonal(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if gdf.empty:
        return gdf
    gdf = gdf[~gdf.geometry.isna() & ~gdf.geometry.is_empty].copy()
    gdf["geometry"] = gdf.geometry.make_valid()
    # Extract only Polygon / MultiPolygon if make_valid created GeometryCollections
    poly_types = {"Polygon", "MultiPolygon"}
    mask = gdf.geometry.geom_type.isin(poly_types)
    if not mask.all():
        def extract_polys(geom):
            if geom.geom_type in poly_types:
                return geom
            if geom.geom_type == "GeometryCollection":
                polys = [g for g in geom.geoms if g.geom_type in poly_types]
                if not polys:
                    return None
                if len(polys) == 1:
                    return polys[0]
                from shapely.ops import unary_union
                return unary_union(polys)
            return None

        gdf["geometry"] = gdf.geometry.apply(extract_polys)
        gdf = gdf[~gdf.geometry.isna() & ~gdf.geometry.is_empty].copy()
    return gdf


def build_ozp_pilot() -> gpd.GeoDataFrame:
    print("\n[1/3] Processing OZP (Statutory Outline Zoning Plans)...")
    zip_files = sorted((RAW_DIR / "ozp_zips").glob("*.zip"))
    frames = []

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        for zp in zip_files:
            with zipfile.ZipFile(zp) as zf:
                zone_members = [n for n in zf.namelist() if n.endswith("ZONE.json")]
                if not zone_members:
                    print(f"  - Skip {zp.name} (no ZONE.json)")
                    continue
                member = zone_members[0]
                extracted = tmp_path / f"{zp.stem}_ZONE.json"
                extracted.write_bytes(zf.read(member))

            gdf = gpd.read_file(extracted)
            # CSDI OZP Esri JSON uses HK1980 Grid (wkid 102140 / EPSG:2326)
            if gdf.crs is None:
                gdf = gdf.set_crs(epsg=2326)
            else:
                gdf = gdf.to_crs(epsg=2326)
            gdf = gdf.to_crs(epsg=4326)
            gdf = _keep_polygonal(gdf)
            clipped = gpd.clip(gdf, PILOT_BBOX)
            clipped = _keep_polygonal(clipped)

            if not clipped.empty:
                print(f"  + {zp.name}: kept {len(clipped)} / {len(gdf)} features")
                frames.append(clipped)
            else:
                print(f"  - {zp.name}: 0 features in pilot bbox")

    if not frames:
        raise RuntimeError("No OZP features fell inside the pilot bounding box.")

    ozp = pd.concat(frames, ignore_index=True)
    ozp = gpd.GeoDataFrame(ozp, geometry="geometry", crs="EPSG:4326")

    keep_cols = ["PLAN_NO", "ZONE_LABEL", "DESC_ENG", "DESC_CHT", "SPUSE_ENG", "SPUSE_CHT"]
    valid_cols = [c for c in keep_cols if c in ozp.columns]
    for col in valid_cols:
        ozp[col] = _clean_text_series(ozp[col])

    # Drop empty zone labels if any
    ozp = ozp[ozp["ZONE_LABEL"] != ""].copy()
    ozp["ZONE_BASE"] = ozp["ZONE_LABEL"].apply(_normalize_zone_base)
    ozp = _simplify_in_meters(ozp, tolerance_m=1.0)
    ozp = ozp[["PLAN_NO", "ZONE_LABEL", "ZONE_BASE"] + [c for c in ["DESC_ENG", "DESC_CHT", "SPUSE_ENG", "SPUSE_CHT"] if c in ozp.columns] + ["geometry"]].reset_index(drop=True)

    out_path = OUT_DIR / "ozp_pilot.geojson"
    size_kb = _save_compact_geojson(ozp, out_path)
    print(f"  => Saved {out_path.name}: {len(ozp)} features, {size_kb:.1f} KB")
    return ozp


def build_slopes_pilot() -> gpd.GeoDataFrame:
    print("\n[2/3] Processing CEDD Registered Man-made Slopes...")
    slope_src = RAW_DIR / "Slope_Slopes_converted.geojson"
    gdf = gpd.read_file(slope_src, bbox=PILOT_BOUNDS)
    if gdf.crs is None:
        gdf = gdf.set_crs(epsg=4326)
    else:
        gdf = gdf.to_crs(epsg=4326)

    gdf = _keep_polygonal(gdf)
    clipped = gpd.clip(gdf, PILOT_BBOX)
    clipped = _keep_polygonal(clipped)
    clipped = _add_centroid_lat_lon(clipped)

    keep_cols = [
        "SLOPE_NO",
        "DISTRICT",
        "CTL_CAT",
        "LOCATION",
        "OVERALL_HT",
        "OVERALL_AN",
        "MAINT_PART",
        "CREST_FACI",
        "TOE_FACI",
        "LAT",
        "LON",
    ]
    valid_cols = [c for c in keep_cols if c in clipped.columns]

    text_cols = ["SLOPE_NO", "DISTRICT", "CTL_CAT", "LOCATION", "MAINT_PART", "CREST_FACI", "TOE_FACI"]
    for col in text_cols:
        if col in clipped.columns:
            clipped[col] = _clean_text_series(clipped[col])

    for num_col in ["OVERALL_HT", "OVERALL_AN"]:
        if num_col in clipped.columns:
            clipped[num_col] = pd.to_numeric(clipped[num_col], errors="coerce").round(2)

    clipped = _simplify_in_meters(clipped, tolerance_m=0.5)
    clipped = clipped[valid_cols + ["geometry"]].reset_index(drop=True)

    out_path = OUT_DIR / "slopes_pilot.geojson"
    size_kb = _save_compact_geojson(clipped, out_path)
    print(f"  => Saved {out_path.name}: {len(clipped)} features, {size_kb:.1f} KB")
    return clipped


def build_heritage_pilot() -> gpd.GeoDataFrame:
    print("\n[3/3] Processing Declared Monuments (Heritage)...")
    dm_src = RAW_DIR / "DM_20260130_DM_20260130_150858_converted.geojson"
    gdf = gpd.read_file(dm_src, bbox=PILOT_BOUNDS)
    if gdf.crs is None:
        gdf = gdf.set_crs(epsg=4326)
    else:
        gdf = gdf.to_crs(epsg=4326)

    gdf = _keep_polygonal(gdf)
    clipped = gpd.clip(gdf, PILOT_BBOX)
    clipped = _keep_polygonal(clipped)
    clipped = _add_centroid_lat_lon(clipped)

    keep_cols = [
        "FILE_REF",
        "NAME",
        "NAME_TC",
        "ADDRESS",
        "ADDRESS_TC",
        "DISTRICT",
        "DEC_YEAR",
        "DETAIL",
        "LAT",
        "LON",
    ]
    valid_cols = [c for c in keep_cols if c in clipped.columns]
    for col in ["FILE_REF", "NAME", "NAME_TC", "ADDRESS", "ADDRESS_TC", "DISTRICT", "DETAIL"]:
        if col in clipped.columns:
            clipped[col] = _clean_text_series(clipped[col])

    clipped = _simplify_in_meters(clipped, tolerance_m=0.5)
    clipped = clipped[valid_cols + ["geometry"]].reset_index(drop=True)

    out_path = OUT_DIR / "heritage_pilot.geojson"
    size_kb = _save_compact_geojson(clipped, out_path)
    print(f"  => Saved {out_path.name}: {len(clipped)} features, {size_kb:.1f} KB")
    return clipped


def build_bhc_pilot() -> gpd.GeoDataFrame:
    print("\n[4/4] Processing BHC (Statutory Building Height Control - mPD / Storeys / NBA)...")
    zip_files = sorted((RAW_DIR / "ozp_zips").glob("*.zip"))
    frames = []

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        for zp in zip_files:
            with zipfile.ZipFile(zp) as zf:
                # Pick main plan BHC.json (skip R_* amendment folders to avoid duplicate polygons)
                bhc_members = [
                    n for n in zf.namelist()
                    if n.endswith("BHC.json") and not Path(n).parts[0].startswith("R_")
                ]
                if not bhc_members:
                    continue
                member = bhc_members[0]
                extracted = tmp_path / f"{zp.stem}_BHC.json"
                extracted.write_bytes(zf.read(member))

            gdf = gpd.read_file(extracted)
            if gdf.crs is None:
                gdf = gdf.set_crs(epsg=2326)
            else:
                gdf = gdf.to_crs(epsg=2326)
            gdf = gdf.to_crs(epsg=4326)
            gdf = _keep_polygonal(gdf)
            clipped = gpd.clip(gdf, PILOT_BBOX)
            clipped = _keep_polygonal(clipped)

            if not clipped.empty:
                print(f"  + {zp.name}: kept {len(clipped)} / {len(gdf)} BHC features")
                frames.append(clipped)

    if not frames:
        raise RuntimeError("No BHC features fell inside the pilot bounding box.")

    bhc = pd.concat(frames, ignore_index=True)
    bhc = gpd.GeoDataFrame(bhc, geometry="geometry", crs="EPSG:4326")

    keep_cols = ["PLAN_NO", "BHC_TYPE", "BHC_VALUE"]
    valid_cols = [c for c in keep_cols if c in bhc.columns]
    for col in valid_cols:
        bhc[col] = _clean_text_series(bhc[col])

    bhc = bhc[bhc["BHC_TYPE"] != ""].copy()
    bhc = _simplify_in_meters(bhc, tolerance_m=0.8)
    bhc = bhc[valid_cols + ["geometry"]].reset_index(drop=True)

    out_path = OUT_DIR / "bhc_pilot.geojson"
    size_kb = _save_compact_geojson(bhc, out_path)
    print(f"  => Saved {out_path.name}: {len(bhc)} features, {size_kb:.1f} KB")
    return bhc


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Pilot BBOX (EPSG:4326): {PILOT_BOUNDS}")

    ozp = build_ozp_pilot()
    slopes = build_slopes_pilot()
    heritage = build_heritage_pilot()
    bhc = build_bhc_pilot()

    total_kb = sum(
        (OUT_DIR / fn).stat().st_size / 1024
        for fn in ["ozp_pilot.geojson", "slopes_pilot.geojson", "heritage_pilot.geojson", "bhc_pilot.geojson"]
    )
    print("\n================ SUMMARY ================")
    print(f"OZP polygons     : {len(ozp)}")
    print(f"Slope features   : {len(slopes)}")
    print(f"Heritage polygons: {len(heritage)}")
    print(f"BHC polygons     : {len(bhc)}")
    print(f"Total GeoJSON    : {total_kb / 1024:.2f} MB ({total_kb:.1f} KB)")
    print("\nBase ZONE_BASE distribution in pilot area:")
    base_summary = (
        ozp.groupby("ZONE_BASE", dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )
    print(base_summary.to_string(index=False))


if __name__ == "__main__":
    main()
