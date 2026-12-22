"""Phase 2: the shrine sample and each shrine's control towns, by a fixed rule.

Written 7 November 2026, before any Phase 2 radiance was extracted or looked at, so
that neither the sample nor the controls can be chosen by their results.

Sample rule (all of):
  1. An entry in the Punjab or Sindh Auqaf urs calendar
     (pipeline/gis/research/urs/auqaf_urs_matches.csv) matched to a place with a point
     and marked design_hijri = 1, i.e. dated in the Hijri calendar.
  2. Day precision (the calendar names the day, not only the month), so day 0 exists.
  3. Not in a city: no GeoNames populated place of 1,000,000 or more within 15 km.
     In a megacity a 1 km core around one shrine cannot be told from the city's own
     illumination, other shrines' urs lie a few hundred metres away (Lahore has 19
     entries), and city wide Mawlid and Muharram lighting is not matched by small
     control towns. The city entries are listed in the output with stratum = city and
     are not analysed in Phase 2.

Control rule, per shrine (all of):
  a. GeoNames feature class P with population >= 10,000 and < 1,000,000
     (pipeline/gis/sources/shrine_dbs/refetch_2026-11-01/PK.txt), and not a destroyed
     place (PPLW), a section of a place (PPLX), a historical or abandoned one (PPLH,
     PPLQ). GeoNames' 2026 edits appear to carry tehsil census totals on some town rows
     (Sinjhoro 354,709), so the population is used only as a floor, never as a size.
  b. Same province as the shrine (pipeline/gis/boundaries/pk_provinces.gpkg).
  c. 25 to 150 km from the shrine (great circle).
  d. No Auqaf calendar place (any calendar, any date) and no archive site
     (data/shrines.csv, any category) within 5 km of the town centre: a town with its
     own festival cannot stand for "no festival".
  e. At least 25 km from every sample shrine, so no control sits in another shrine's
     festival.
  f. Towns closer than 5 km to an already chosen control are skipped (one town, one
     control).
  The 4 nearest that pass. Each control is a 2 km buffer round the GeoNames centre,
  as in Phase 1, where that buffer reproduced the cloud session's controls.

Writes inputs/p2_sample.csv and inputs/p2_controls.csv, and exits 1 if any check fails.
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
URS = REPO / "pipeline" / "gis" / "research" / "urs"
GEONAMES = REPO / "pipeline" / "gis" / "sources" / "shrine_dbs" / "refetch_2026-11-01" / "PK.txt"
PROV = REPO / "pipeline" / "gis" / "boundaries" / "pk_provinces.gpkg"
ARCHIVE = REPO / "data" / "shrines.csv"

CITY_POP, CITY_KM = 1_000_000, 15.0
CTRL_MIN_POP = 10_000
CTRL_KM = (25.0, 150.0)
CTRL_CLEAR_KM = 5.0
CTRL_FROM_SAMPLE_KM = 25.0
N_CTRL = 4
NOT_TOWN = {"PPLW", "PPLX", "PPLH", "PPLQ"}

GN_COLS = [
    "geonameid", "name", "asciiname", "alternatenames", "lat", "lon", "fclass", "fcode", "cc", "cc2",
    "admin1", "admin2", "admin3", "admin4", "population", "elevation", "dem", "tz", "moddate",
]


def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(a))


def province_of(lat, lon, prov: gpd.GeoDataFrame) -> pd.Series:
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lon, lat), crs=4326)
    j = gpd.sjoin(pts, prov[["province_name", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    return j["province_name"].reindex(pts.index)


def main() -> None:
    checks: list[tuple[str, bool, str]] = []
    prov = gpd.read_file(PROV).to_crs(4326)

    m = pd.read_csv(URS / "auqaf_urs_matches.csv")
    d = pd.read_csv(URS / "auqaf_urs_dates.csv")
    hij = d[(d["calendar"] == "hijri")].sort_values(["entry_id", "obs_no"]).groupby("entry_id").first()
    cand = m[(m["design_hijri"] == 1) & m["lat"].notna()].merge(
        hij[["month", "day_start", "day_end", "precision"]], left_on="entry_id", right_index=True, how="left"
    )
    cand = cand[cand["precision"] == "day"].copy()

    gn = pd.read_csv(GEONAMES, sep="\t", names=GN_COLS, dtype={"admin1": str}, quoting=3, keep_default_na=False)
    gn = gn[gn["fclass"] == "P"].copy()
    gn["population"] = pd.to_numeric(gn["population"], errors="coerce").fillna(0)
    cities = gn[gn["population"] >= CITY_POP]

    def nearest_city(r):
        dk = haversine_km(r.lat, r.lon, cities["lat"].to_numpy(), cities["lon"].to_numpy())
        i = int(np.argmin(dk))
        return pd.Series({"nearest_city": cities.iloc[i]["name"], "nearest_city_km": float(dk[i])})

    cand = pd.concat([cand.reset_index(drop=True), cand.reset_index(drop=True).apply(nearest_city, axis=1)], axis=1)
    cand["stratum"] = np.where(cand["nearest_city_km"] <= CITY_KM, "city", "town")
    cand["province"] = province_of(cand["lat"].to_numpy(), cand["lon"].to_numpy(), prov).to_numpy()
    cand["day_end"] = cand["day_end"].fillna(cand["day_start"]).astype(int)
    cand["n_days"] = cand["day_end"] - cand["day_start"].astype(int) + 1
    sample = cand.rename(columns={"entry_id": "shrine_id", "name_as_written": "name", "place_name": "place"})
    keep = ["shrine_id", "name", "place", "province", "lat", "lon", "month", "day_start", "day_end", "n_days",
            "stratum", "nearest_city", "nearest_city_km"]
    sample = sample[keep].sort_values(["stratum", "shrine_id"], ascending=[False, True]).reset_index(drop=True)
    sample["month"] = sample["month"].astype(int)
    sample["day_start"] = sample["day_start"].astype(int)
    town = sample[sample["stratum"] == "town"]

    # exclusion points for controls: every Auqaf place with a point, every archive site
    ex_auqaf = m[m["lat"].notna()][["lat", "lon"]]
    a = pd.read_csv(ARCHIVE)
    a = a.rename(columns={"Latitude": "lat", "Longitude": "lon"})
    a["lat"] = pd.to_numeric(a["lat"], errors="coerce")
    a["lon"] = pd.to_numeric(a["lon"], errors="coerce")
    ex_arch = a[a["lat"].notna() & a["lon"].notna()][["lat", "lon"]]
    ex = pd.concat([ex_auqaf, ex_arch], ignore_index=True)

    pool = gn[(gn["population"] >= CTRL_MIN_POP) & (gn["population"] < CITY_POP) & ~gn["fcode"].isin(NOT_TOWN)].copy()
    pool["province"] = province_of(pool["lat"].to_numpy(), pool["lon"].to_numpy(), prov).to_numpy()

    def min_km(lat, lon, pts):
        return float(np.min(haversine_km(lat, lon, pts["lat"].to_numpy(), pts["lon"].to_numpy())))

    pool["km_to_festival_site"] = [min_km(r.lat, r.lon, ex) for r in pool.itertuples()]
    pool["km_to_sample_shrine"] = [min_km(r.lat, r.lon, town) for r in pool.itertuples()]

    rows = []
    for s in town.itertuples():
        p = pool[pool["province"] == s.province].copy()
        p["km"] = haversine_km(s.lat, s.lon, p["lat"].to_numpy(), p["lon"].to_numpy())
        p = p[(p["km"] >= CTRL_KM[0]) & (p["km"] <= CTRL_KM[1])]
        p = p[(p["km_to_festival_site"] > CTRL_CLEAR_KM) & (p["km_to_sample_shrine"] >= CTRL_FROM_SAMPLE_KM)]
        chosen = []
        for r in p.sort_values("km").itertuples():
            if any(haversine_km(r.lat, r.lon, c.lat, c.lon) < CTRL_CLEAR_KM for c in chosen):
                continue
            chosen.append(r)
            if len(chosen) == N_CTRL:
                break
        for rank, r in enumerate(chosen, 1):
            rows.append({
                "shrine_id": s.shrine_id, "rank": rank, "control": f"gn{r.geonameid}", "geonameid": r.geonameid,
                "town": r.name, "lat": r.lat, "lon": r.lon, "population_geonames": int(r.population),
                "km_from_shrine": round(r.km, 2), "km_to_nearest_festival_site": round(r.km_to_festival_site, 2),
                "km_to_nearest_sample_shrine": round(r.km_to_sample_shrine, 2),
            })
        checks.append((f"{s.shrine_id} has {N_CTRL} controls", len(chosen) == N_CTRL, f"{len(chosen)} found"))
    ctrl = pd.DataFrame(rows)

    checks.append(("sample shrines in a province", bool(sample["province"].notna().all()), ""))
    checks.append(("town stratum has 10 shrines", len(town) == 10, f"{len(town)}: {', '.join(town['shrine_id'])}"))
    checks.append(("Sehwan in the sample", "SD-27" in set(town["shrine_id"]), ""))
    checks.append(("controls clear of festival sites", bool((ctrl["km_to_nearest_festival_site"] > CTRL_CLEAR_KM).all()), ""))

    out = HERE / "inputs"
    sample.to_csv(out / "p2_sample.csv", index=False)
    ctrl.to_csv(out / "p2_controls.csv", index=False)
    pd.set_option("display.width", 220)
    print(sample.to_string())
    print(ctrl[["shrine_id", "rank", "town", "population_geonames", "km_from_shrine", "km_to_nearest_festival_site"]].to_string())
    bad = [c for c in checks if not c[1]]
    for name, ok, note in checks:
        print(("PASS " if ok else "FAIL ") + name + (f" ({note})" if note else ""))
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
