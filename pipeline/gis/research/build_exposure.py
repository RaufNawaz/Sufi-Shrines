"""Shrine-exposure measures per district and tehsil, for the research panel.

Reads (all read-only):
  shrine_sources/verified_db/shrines_verified.csv   one row per place, with its sources
  shrines_foundation.gpkg  layers admin_tehsil, admin_district
  shrine_sources/registers/gazetteer_shrines_malik_mirza.csv  (colonial Punjab gazetteer shrines)
  atlas/atlas_district.csv, atlas/atlas_tehsil.csv            (population, area)

Writes research/exposure/{exposure_district,exposure_tehsil,exposure_places,gazetteer_tehsil_map}.csv
and checks.csv. Exits non-zero if a hard check fails.

Exposure sets (Rauf, 31 Oct 2026): MAIN = the archive's pinned sites plus DOAM's inventory, every
tradition in scope; archive alone, DOAM alone, OSM, GeoNames, Wikidata and the colonial gazetteer
are robustness measures, each built separately so their different biases can be compared.

In scope: shrines, saints' tombs, Muslim tombs-or-shrines, Hindu temples and samadhis, Sikh
gurdwaras and samadhis, Nanakpanthi/Udasi darbars, Jain temples. Out: mosques only, graveyards,
secular tombs, Buddhist/Christian, and `unclear` kind.
"""
from __future__ import annotations

import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

GIS = Path(__file__).resolve().parents[1]
OUT = GIS / "research" / "exposure"
OUT.mkdir(parents=True, exist_ok=True)

IN_SCOPE = {
    "sufi_shrine_or_saints_tomb", "muslim_tomb_or_shrine", "hindu_temple_or_samadhi",
    "sikh_gurdwara_or_samadhi", "nanakpanthi_udasi_darbar", "jain_temple",
}
checks: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    checks.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f" ({detail})" if detail else ""))


v = pd.read_csv(GIS / "shrine_sources/verified_db/shrines_verified.csv", dtype=str)
v["lat"] = pd.to_numeric(v["lat"], errors="coerce")
v["lon"] = pd.to_numeric(v["lon"], errors="coerce")
src = v["sources"].fillna("")
for s in ["archive", "doam", "osm", "geonames", "wikidata", "colonial_gazetteer", "malik_mirza_politics"]:
    v["src_" + s] = src.str.contains(rf"(?:^|;\s*){s}(?:$|;)", regex=True)
v["in_scope"] = v["kind"].isin(IN_SCOPE)
v["trad"] = np.select(
    [v["kind"].eq("nanakpanthi_udasi_darbar"), v["tradition"].isin(["muslim", "hindu", "sikh", "jain"])],
    ["sikh", v["tradition"]], default="other")
v["saint"] = v["kind"].eq("sufi_shrine_or_saints_tomb")
v["final"] = v["in_final"].eq("yes")

pts = v[v["lat"].notna()].copy()
gpts = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts.lon, pts.lat), crs="EPSG:4326")
teh = gpd.read_file(GIS / "shrines_foundation.gpkg", layer="admin_tehsil")[
    ["tehsil_code", "tehsil_name", "district_code", "province_code", "geometry"]]
j = gpd.sjoin(gpts, teh.rename(columns={"district_code": "district_pip"}), how="left", predicate="within")
j = j[~j.index.duplicated(keep="first")]
pts = pd.DataFrame(j.drop(columns=["geometry", "index_right"]))
check("every pinned place falls in a tehsil", pts["tehsil_code"].notna().mean() > 0.995,
      f"{pts['tehsil_code'].isna().sum()} outside")
agree = (pts["district_code"] == pts["district_pip"]) | pts["district_code"].isna()
check("db district equals point-in-polygon district", agree.mean() > 0.98,
      f"{(~agree).sum()} disagree of {len(pts)}")
pts["district_code"] = pts["district_pip"].fillna(pts["district_code"])

# ---- measures -----------------------------------------------------------------------------
S = pts["in_scope"]
MEASURES = {
    # main
    "n_main": S & (pts.src_archive | pts.src_doam),
    "n_main_muslim": S & (pts.src_archive | pts.src_doam) & pts.trad.eq("muslim"),
    "n_main_saint": S & (pts.src_archive | pts.src_doam) & pts.saint,
    "n_main_hindu": S & (pts.src_archive | pts.src_doam) & pts.trad.eq("hindu"),
    "n_main_sikh": S & (pts.src_archive | pts.src_doam) & pts.trad.eq("sikh"),
    "n_main_nonmuslim": S & (pts.src_archive | pts.src_doam) & pts.trad.isin(["hindu", "sikh", "jain"]),
    # robustness, one source each
    "n_archive": S & pts.src_archive,
    "n_doam": S & pts.src_doam,
    "n_doam_muslim": S & pts.src_doam & pts.trad.eq("muslim"),
    "n_osm": S & pts.src_osm,
    "n_osm_muslim": S & pts.src_osm & pts.trad.isin(["muslim"]),
    "n_geonames": pts.src_geonames & pts.kind.isin(IN_SCOPE | {"unclear"}),
    "n_wikidata": S & pts.src_wikidata,
    "n_final": S & pts.final,
    "n_final_muslim": S & pts.final & pts.trad.eq("muslim"),
    "n_gazetteer_db": pts.src_colonial_gazetteer,
}
# source x tradition, so a tradition's pattern can be checked in every source on its own
for _s in ["archive", "doam", "osm", "wikidata", "final"]:
    _m = pts["final"] if _s == "final" else pts["src_" + _s]
    for _t in ["muslim", "hindu", "sikh"]:
        MEASURES[f"n_{_s}_{_t}_t"] = S & _m & pts.trad.eq(_t)
    MEASURES[f"n_{_s}_saint_t"] = _m & pts.saint
# GeoNames carries no tradition: SHRN/TMB features are overwhelmingly Muslim, TMPL Hindu/Sikh
MEASURES["n_geonames_muslim_t"] = pts.src_geonames & pts.trad.isin(["muslim"])
MEASURES["n_geonames_hindu_t"] = pts.src_geonames & pts.trad.isin(["hindu"])
for k, m in MEASURES.items():
    pts[k] = m.astype(int)
pts.to_csv(OUT / "exposure_places.csv", index=False, lineterminator="\n",
           columns=["place_id", "name", "tradition", "kind", "lat", "lon", "tehsil_code", "district_code",
                    "province_code", "sources", "tier", "in_final", *MEASURES])

# ---- colonial gazetteer (Malik & Mirza WP30 App. 1): tehsil as written -> modern tehsil ------
gz = pd.read_csv(GIS / "shrine_sources/registers/gazetteer_shrines_malik_mirza.csv", dtype=str)
dist = pd.read_csv(GIS / "atlas/atlas_district.csv", usecols=["district_code", "district_name", "province_code"])
punjab_teh = teh[teh["province_code"] == "PK6"] if (teh["province_code"] == "PK6").any() else teh
COLONIAL_TO_MODERN = {  # renamed colonial districts; documented, not inferred from shrine names
    "Montgomery": "Sahiwal", "Lyallpur": "Faisalabad", "Shahpur": "Sargodha", "Campbellpur": "Attock",
    "Dera Ghazi Khan": "Dera Ghazi Khan", "D.G. Khan": "Dera Ghazi Khan",
}


# Flagged by hand: Allahabad (Bahawalpur State) is a town now in Liaquatpur tehsil, Rahim Yar Khan
# district, not in Bahawalpur district. A geographic placement, listed so it can be checked.
MANUAL = {"Allahbad": "Rahim Yar Khan", "Layyah": "Leiah"}  # Leiah: the atlas spelling of Layyah


def norm(s: str) -> str:
    return re.sub(r"[^a-z]", "", str(s).lower())


rows = []
for _, r in gz.iterrows():
    t = norm(r["tehsil_as_written"])
    cand = punjab_teh.assign(score=punjab_teh["tehsil_name"].map(lambda x: SequenceMatcher(None, norm(x), t).ratio()))
    best = cand.sort_values("score", ascending=False).iloc[0]
    if best["score"] >= 0.85:
        rows.append((r["row"], r["colonial_district"], r["tehsil_as_written"], best["tehsil_code"],
                     best["tehsil_name"], best["district_code"], "tehsil_name", round(best["score"], 3)))
        continue
    # a tehsil that is now a district of its own (Layyah), then the renamed colonial district
    dm = dist[dist["district_name"].map(norm) == t]
    if not len(dm) and r["tehsil_as_written"] in MANUAL:
        dm = dist[dist["district_name"] == MANUAL[r["tehsil_as_written"]]]
    if not len(dm):
        cd = COLONIAL_TO_MODERN.get(r["colonial_district"], r["colonial_district"])
        dm = dist[dist["district_name"].map(norm) == norm(cd)]
    rows.append((r["row"], r["colonial_district"], r["tehsil_as_written"], "", "",
                 dm["district_code"].iloc[0] if len(dm) else "", "colonial_district" if len(dm) else "unmapped",
                 round(best["score"], 3)))
gmap = pd.DataFrame(rows, columns=["row", "colonial_district", "tehsil_as_written", "tehsil_code", "tehsil_name",
                                   "district_code", "method", "best_tehsil_score"])
gmap.to_csv(OUT / "gazetteer_tehsil_map.csv", index=False, lineterminator="\n")
check("gazetteer rows mapped to a district", (gmap["district_code"] != "").mean() > 0.9,
      f"{(gmap['district_code'] == '').sum()} unmapped of {len(gmap)}")
att = pd.to_numeric(gz.set_index("row")["fair_attendance_as_written"].str.replace(",", ""), errors="coerce")
gmap["attendance"] = gmap["row"].map(att)

# ---- aggregate ----------------------------------------------------------------------------
def agg(level: str, key: str) -> pd.DataFrame:
    a = pts.groupby(key)[list(MEASURES)].sum()
    g = gmap[gmap[key] != ""].groupby(key).agg(n_gazetteer=("row", "size"), gazetteer_attendance=("attendance", "sum"))
    a = a.join(g, how="outer")
    return a.fillna(0)


for level, key, atlas in [("district", "district_code", "atlas/atlas_district.csv"),
                          ("tehsil", "tehsil_code", "atlas/atlas_tehsil.csv")]:
    base = pd.read_csv(GIS / atlas, usecols=lambda c: c in {key, "district_code", "province_code", "area_km2",
                                                           "pop2023", "pop_kontur_2023", "district_name",
                                                           "tehsil_name"})
    e = base.set_index(key).join(agg(level, key) if key in pts else None)
    cols = list(MEASURES) + ["n_gazetteer", "gazetteer_attendance"]
    e[cols] = e[cols].fillna(0)
    pop = e["pop2023"].fillna(e["pop_kontur_2023"])
    e["pop_used"] = pop
    ncols = list(MEASURES) + ["n_gazetteer"]
    extra = pd.concat(
        [e[ncols].div(pop, axis=0).mul(1e5).rename(columns=lambda c: c.replace("n_", "pc_", 1)),   # per 100k
         e[ncols].div(e["area_km2"], axis=0).mul(1e3).rename(columns=lambda c: c.replace("n_", "pa_", 1)),  # per 1000 km2
         (e[ncols] > 0).astype(int).rename(columns=lambda c: c.replace("n_", "any_", 1))], axis=1)
    e = pd.concat([e, extra], axis=1)
    e["punjab"] = (e["province_code"] == "PK6").astype(int)
    e.reset_index().to_csv(OUT / f"exposure_{level}.csv", index=False, lineterminator="\n")
    tot = int(pts.loc[pts["n_main"] == 1, key].notna().sum())
    check(f"{level}: n_main sums to the places assigned", int(e["n_main"].sum()) == tot, f"{tot}")
    print(level, len(e), "units;", e[["n_main", "n_archive", "n_doam", "n_osm", "n_geonames", "n_gazetteer"]].sum().to_dict())

check("archive pinned sites in scope ~169", 140 <= int(pts.loc[pts.src_archive & S].shape[0]) <= 175,
      str(int(pts.loc[pts.src_archive & S].shape[0])))
pd.DataFrame(checks, columns=["check", "pass", "detail"]).to_csv(OUT / "checks.csv", index=False, lineterminator="\n")
sys.exit(0 if all(c[1] for c in checks) else 1)
