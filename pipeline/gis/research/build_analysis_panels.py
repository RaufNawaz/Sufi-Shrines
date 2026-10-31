"""Analysis-ready panels for Stata: hexagon, tehsil, district, and the district x election panel.

Joins (each optional: a missing input is reported, never invented):
  research/exposure/*            shrine counts by source and tradition (build_exposure.py)
  atlas + gpkg atlas_grid_h3_r6  outcomes
  OSM places of worship          placebo: mosques per hexagon (sources/shrine_dbs/counts/osm_effort.json)
  research/geography/*           pre-determined geography (subagent)
  research/auqaf/*               Auqaf-administered places and district counts (subagent)
  research/elections/*           district x election panel (subagent)

Writes research/stata/data/{hex,tehsil,district,elections}.csv and panels_manifest.csv.
Column names are kept <= 32 characters so Stata keeps them as they are.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import h3
import numpy as np
import pandas as pd
import pyogrio
from scipy.spatial import cKDTree

GIS = Path(__file__).resolve().parents[1]
R = GIS / "research"
OUT = R / "stata" / "data"
OUT.mkdir(parents=True, exist_ok=True)
manifest = []


def note(what, status, detail=""):
    manifest.append((what, status, detail))
    print(f"{status:8s} {what} {detail}")


def short(df):
    long = [c for c in df.columns if len(c) > 32]
    if long:
        raise SystemExit(f"column names over 32 chars: {long}")
    return df


places = pd.read_csv(R / "exposure/exposure_places.csv")
places["h3"] = [h3.latlng_to_cell(a, b, 6) for a, b in zip(places.lat, places.lon)]
EXPO = [c for c in places.columns if c.startswith("n_")]

# Auqaf (optional): place ids judged a match to a register row
auq_path = R / "auqaf/auqaf_match_verdicts.tsv"
if auq_path.exists():
    av = pd.read_csv(auq_path, sep="\t", dtype=str)
    vcol = next((c for c in av.columns if c.lower() == "verdict"), None)
    pcol = next((c for c in av.columns if "place_id" in c.lower()), None)
    auq_ids = set(av.loc[av[vcol].str.lower().eq("match"), pcol].dropna()) if vcol and pcol else set()
    places["n_auqaf"] = (places.place_id.isin(auq_ids) & places.n_main_muslim.astype(bool)).astype(int)
    places["n_auqaf_any"] = places.place_id.isin(auq_ids).astype(int)
    places["n_indep_muslim"] = ((places.n_main_muslim == 1) & (places.n_auqaf_any == 0)).astype(int)
    EXPO += ["n_auqaf", "n_auqaf_any", "n_indep_muslim"]
    note("auqaf matches", "joined", f"{len(auq_ids)} places matched")
else:
    note("auqaf matches", "missing", str(auq_path))

# prominence of a place: independent sources, gazetteer listing (pre-determined size proxies)
places["n_prominent"] = ((places.n_main_muslim == 1) & (places.sources.str.count(";") >= 2)).astype(int)
EXPO.append("n_prominent")

# ---------------- hexagon -----------------------------------------------------------------
g = pyogrio.read_dataframe(GIS / "shrines_foundation.gpkg", layer="atlas_grid_h3_r6", read_geometry=False)
HEX_OUT = ["ntl_2023_popw", "ntl_2013_popw", "ntl_change_13_23", "rwi_popw", "gdp_pc_2023_popw",
           "dhsms_women_literate", "dhsms_men_literate", "dhsms_stunted", "dhsms_vacc_dpt3",
           "private_facilities_per_100k", "travel_city_min_popw", "share_pop_flooded_2010",
           "share_pop_flooded_2022", "pop_kontur_2023", "road_density_popw", "km_to_gov_primary_popw"]
g = g[["h3_id", "tehsil_code", "district_code", "province_code", "cx_m", "cy_m"] + HEX_OUT]
hx = places.groupby("h3")[EXPO].sum()
g = g.set_index("h3_id").join(hx)
g[EXPO] = g[EXPO].fillna(0)
mosq = json.load(open(GIS / "sources/shrine_dbs/counts/osm_effort.json", encoding="utf-8"))["elements"]
ml = [(e.get("lat") or e.get("center", {}).get("lat"), e.get("lon") or e.get("center", {}).get("lon")) for e in mosq]
mh = pd.Series([h3.latlng_to_cell(a, b, 6) for a, b in ml if a is not None]).value_counts()
g["n_osm_mosque"] = mh.reindex(g.index).fillna(0)
note("osm mosques (placebo)", "joined", f"{int(g.n_osm_mosque.sum())} of {len(mosq)} in grid")
# distance from each hexagon centre to the nearest main-set Muslim shrine (km), on the projected plane
cent = places[places.n_main_muslim == 1].h3.unique()
hexxy = g[["cx_m", "cy_m"]].to_numpy()
sx = g.loc[g.index.isin(cent), ["cx_m", "cy_m"]].to_numpy()
tree = cKDTree(sx)
g["km_to_main_muslim"] = tree.query(hexxy)[0] / 1000
for src in ["osm_muslim_t", "geonames_muslim_t"]:
    c = places[places["n_" + src] == 1].h3.unique()
    t2 = cKDTree(g.loc[g.index.isin(c), ["cx_m", "cy_m"]].to_numpy())
    g["km_to_" + src.replace("_t", "")] = t2.query(hexxy)[0] / 1000
lat, lon = zip(*[h3.cell_to_latlng(i) for i in g.index])
g["lat"], g["lon"] = lat, lon
# geography: the hexagon's own values (geography_h3r6.csv); a hexagon missing there takes its tehsil's
geo = R / "geography/geography_tehsil.csv"
geo_h = R / "geography/geography_h3r6.csv"
GEO_COLS = ["elev_mean_m", "elev_sd_m", "tri_mean_m", "dist_river_hr100_km", "dist_river_ne_km",
            "precip_annual_mm", "temp_mean_c", "gaez_wheat_rainfed_high", "gaez_wetrice_rainfed_high"]
if geo.exists():
    gt = pd.read_csv(geo, dtype={"tehsil_code": str})
    gcols = [c for c in GEO_COLS if c in gt]
    g = g.join(gt.set_index("tehsil_code")[gcols], on="tehsil_code")
    if geo_h.exists():
        gh = pd.read_csv(geo_h)
        hk = next(c for c in gh.columns if c in {"h3_id", "h3", "h3_r6", "cell"})
        gh = gh.set_index(hk)[[c for c in gcols if c in gh]]
        filled = gh.reindex(g.index)
        g.update(filled)  # own values where the hexagon has them; tehsil values stay only where it has none
        note("geography hex", "joined", f"own values for {filled.notna().all(axis=1).sum()} cells, tehsil fallback for the rest")
    else:
        note("geography hex (from tehsil)", "joined")
else:
    note("geography hex", "missing", str(geo))
g = g.rename(columns={c: c[:32] for c in g.columns})
g.index.name = "h3_id"
short(g).reset_index().to_csv(OUT / "hex.csv", index=False, lineterminator="\n")
note("hex.csv", "written", f"{len(g)} rows x {g.shape[1]} cols")

# ---------------- tehsil / district ---------------------------------------------------------
for level, key in [("tehsil", "tehsil_code"), ("district", "district_code")]:
    a = pd.read_csv(GIS / f"atlas/atlas_{level}.csv")
    ex = pd.read_csv(R / f"exposure/exposure_{level}.csv")
    ex = ex[[key, "pop_used", "punjab"] + [c for c in ex.columns if c.startswith(("n_",)) and c not in a.columns]
            + [c for c in ex.columns if c.startswith("gazetteer_")]]
    d = a.merge(ex, on=key, how="left")
    extra = places.groupby(key)[[c for c in EXPO if c not in d.columns]].sum()
    d = d.merge(extra, left_on=key, right_index=True, how="left")
    for c in extra.columns:
        d[c] = d[c].fillna(0)
    mosque_level = g.groupby(key)["n_osm_mosque"].sum()
    d["n_osm_mosque"] = d[key].map(mosque_level).fillna(0)
    gp = R / f"geography/geography_{level}.csv"
    if gp.exists():
        d = d.merge(pd.read_csv(gp), on=key, how="left", suffixes=("", "_geo"))
        note(f"geography {level}", "joined")
    else:
        note(f"geography {level}", "missing", str(gp))
    if level == "district":
        ad = R / "auqaf/auqaf_district_counts.csv"
        if ad.exists():
            d = d.merge(pd.read_csv(ad).add_prefix("auqreg_").rename(columns={"auqreg_district_code": key}),
                        on=key, how="left")
            note("auqaf district counts", "joined")
    d = d[[c for c in d.columns if not c.endswith(("_name", "_parent", "_district", "_survey"))
           or c in {"district_name", "tehsil_name"}]]
    d = d.rename(columns={c: c[:32] for c in d.columns})
    d = d.loc[:, ~d.columns.duplicated()]
    short(d).to_csv(OUT / f"{level}.csv", index=False, lineterminator="\n")
    note(f"{level}.csv", "written", f"{len(d)} rows x {d.shape[1]} cols")

# ---------------- elections -----------------------------------------------------------------
ep = R / "elections/elections_district_panel.csv"
if ep.exists():
    e = pd.read_csv(ep)
    dist = pd.read_csv(OUT / "district.csv")
    keep = ["district_code", "province_code", "pop_used", "area_km2", "urban_share", "literacy",
            "n_main", "n_main_muslim", "n_main_saint", "n_main_hindu", "n_main_sikh", "n_archive", "n_doam",
            "n_osm", "n_geonames", "n_gazetteer", "n_osm_mosque"]
    keep += [c for c in dist.columns if c.startswith(("n_auqaf", "n_indep", "n_prominent"))]
    keep = [c for c in dict.fromkeys(keep) if c in dist.columns]
    dk = next((c for c in e.columns if c in {"district_code", "district_group", "district_key"}), None)
    e = e.merge(dist[keep], left_on=dk, right_on="district_code", how="left") if dk else e
    e = e.rename(columns={c: c[:32] for c in e.columns})
    e = e.loc[:, ~e.columns.duplicated()]
    short(e).to_csv(OUT / "elections.csv", index=False, lineterminator="\n")
    note("elections.csv", "written", f"{len(e)} rows; key {dk}")
else:
    note("elections panel", "missing", str(ep))

pd.DataFrame(manifest, columns=["item", "status", "detail"]).to_csv(OUT / "panels_manifest.csv", index=False,
                                                                     lineterminator="\n")
sys.exit(0)
