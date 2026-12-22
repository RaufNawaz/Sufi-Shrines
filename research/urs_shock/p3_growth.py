"""Phase 3, Study G: have places with an Auqaf urs grown faster? Exactly as PHASE3_PLAN.md specifies.

Units: H3 r6 hexagons of the research panels in Punjab (PK6) and Sindh (PK7).
Treatment T: the hexagon holds an Auqaf urs calendar entry with verdict 'match' and a point
(pipeline/gis/research/urs/auqaf_urs_matches.csv). Robustness: 'match' or 'possible'.
Samples: G-main (Muslim-shrine hexagons, n_main_muslim >= 1, or T), G-all, G-auqaf (n_auqaf_any >= 1 or T);
all exclude hexagons within 15 km of a GeoNames place of 1,000,000 or more (robustness: included).
Outcomes: G1 dlog(1+VIIRS) 2013-14 -> 2023-24 (main); G2 dlog(1+DMSP DN) 1992 -> 2012; G3 dlog(1+built ha)
1975 -> 2020; G4 dlog(1+GHSL pop) 1975 -> 2020; G5 census population growth 2017-23 (tehsil, %/yr).
Model: OLS, district FE (within transformation, singletons dropped), controls fixed in the plan, CR1 clustered
by district, p from t(G-1).

Writes results/p3_growth.md, results/p3_growth.csv, results/p3_growth_dose.csv. Exits 1 on a failed check.
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import md_table  # noqa: E402
from p2_estimate import ols_cr1  # noqa: E402
from p2_sample import GEONAMES, GN_COLS, haversine_km  # noqa: E402

REPO = HERE.parents[1]
GIS = REPO / "pipeline" / "gis"
R = GIS / "research"
RES = HERE / "results"
PROVS = ["PK6", "PK7"]
CITY_POP, CITY_KM = 1_000_000, 15.0
GEO = ["elev_mean_m", "tri_mean_m", "dist_river_hr100_km", "precip_annual_mm", "temp_mean_c"]
OUTCOMES = {
    "G1": ("dlog(1+VIIRS radiance) 2013-14 to 2023-24", "l_rad_1314"),
    "G2": ("dlog(1+DMSP DN) 1992 to 2012", "l_dn_1992"),
    "G3": ("dlog(1+built-up ha) 1975 to 2020", "l_built_1975"),
    "G4": ("dlog(1+GHSL population) 1975 to 2020", "l_pop_1975"),
}
BASE = ["l_built_1975", "l_pop_1975", "l_dn_1992", "n_main_muslim"] + GEO


def treated_points(verdicts: list[str]) -> pd.DataFrame:
    m = pd.read_csv(R / "urs" / "auqaf_urs_matches.csv")
    x = m[m["verdict"].isin(verdicts) & m["lat"].notna()].copy()
    x["h3_id"] = [h3.latlng_to_cell(a, b, 6) for a, b in zip(x["lat"], x["lon"])]
    return x


def city_flag(lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    gn = pd.read_csv(GEONAMES, sep="\t", names=GN_COLS, dtype={"admin1": str}, quoting=3, keep_default_na=False)
    gn = gn[gn["fclass"] == "P"]
    c = gn[pd.to_numeric(gn["population"], errors="coerce").fillna(0) >= CITY_POP]
    return np.array([haversine_km(a, b, c["lat"].to_numpy(), c["lon"].to_numpy()).min() <= CITY_KM for a, b in zip(lat, lon)])


def hex_panel() -> pd.DataFrame:
    h = pd.read_csv(R / "stata" / "data" / "hex.csv",
                    usecols=["h3_id", "district_code", "province_code", "lat", "lon", "n_main_muslim", "n_auqaf_any"] + GEO)
    h = h[h["province_code"].isin(PROVS)].copy()
    hh = pd.read_csv(R / "stata" / "data" / "hex_history.csv", usecols=["h3_id", "dn_1992", "dn_2012", "rad_1314", "rad_2324"])
    g = pd.read_csv(R / "satellite" / "ghsl_hex.csv.gz", usecols=["h3_id", "epoch", "built_km2", "pop_ghs"])
    g = g[g["epoch"].isin([1975, 2020])].pivot(index="h3_id", columns="epoch", values=["built_km2", "pop_ghs"])
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    h = h.merge(hh, on="h3_id", how="left").merge(g, left_on="h3_id", right_index=True, how="left")
    h["l_rad_1314"], h["l_rad_2324"] = np.log1p(h["rad_1314"]), np.log1p(h["rad_2324"])
    h["l_dn_1992"], h["l_dn_2012"] = np.log1p(h["dn_1992"]), np.log1p(h["dn_2012"])
    h["l_built_1975"], h["l_built_2020"] = np.log1p(100 * h["built_km2_1975"]), np.log1p(100 * h["built_km2_2020"])
    h["l_pop_1975"], h["l_pop_2020"] = np.log1p(h["pop_ghs_1975"]), np.log1p(h["pop_ghs_2020"])
    h["G1"] = h["l_rad_2324"] - h["l_rad_1314"]
    h["G2"] = h["l_dn_2012"] - h["l_dn_1992"]
    h["G3"] = h["l_built_2020"] - h["l_built_1975"]
    h["G4"] = h["l_pop_2020"] - h["l_pop_1975"]
    h["city"] = city_flag(h["lat"].to_numpy(), h["lon"].to_numpy())
    return h


def fe_ols(df: pd.DataFrame, y: str, xs: list[str], fe: str, cl: str):
    d = df[list(dict.fromkeys([y, fe, cl] + xs))].dropna()
    d = d[d.groupby(fe)[y].transform("size") > 1]
    if len(d) < 10 or d[xs[0]].std() == 0:
        return None
    Z = d[[y] + xs] - d.groupby(fe)[[y] + xs].transform("mean")
    keep = [x for x in xs if Z[x].abs().sum() > 1e-12]
    if xs[0] not in keep:
        return None
    b, se, _ = ols_cr1(Z[y].to_numpy(), Z[keep].to_numpy(), d[cl].to_numpy())
    G = d[cl].nunique()
    t = b[0] / se[0]
    return {"b": b[0], "se": se[0], "p": 2 * stats.t.sf(abs(t), G - 1), "n": len(d), "n_treated": int((d[xs[0]] > 0).sum()),
            "clusters": G, "resid_frame": d}


def main() -> None:
    checks: list[tuple[str, bool]] = []
    h = hex_panel()
    tp = {"match": treated_points(["match"]), "match+possible": treated_points(["match", "possible"])}
    for k, x in tp.items():
        h[f"T_{k}"] = h["h3_id"].isin(set(x["h3_id"])).astype(int)
        h[f"n_urs_{k}"] = h["h3_id"].map(x.groupby("h3_id").size()).fillna(0)
    checks.append(("every matched urs point in Punjab or Sindh falls in a panel hexagon",
                   set(tp["match"]["h3_id"]) <= set(h["h3_id"])))
    checks.append(("treatment count is the plan's 55", int(h["T_match"].sum()) == 55))

    samples = {
        "G-main": lambda d, t: d[(d["n_main_muslim"] >= 1) | (d[t] == 1)],
        "G-all": lambda d, t: d,
        "G-auqaf": lambda d, t: d[(d["n_auqaf_any"] >= 1) | (d[t] == 1)],
    }
    rows = []

    def run(label, sample, tcol, cities, controls=True):
        d = samples[sample](h, tcol)
        if not cities:
            d = d[~d["city"]]
        for g, (desc, base) in OUTCOMES.items():
            xs = [tcol] + (list(dict.fromkeys([base] + BASE)) if controls else [])
            r = fe_ols(d, g, xs, "district_code", "district_code")
            if r is None:
                continue
            dd = r.pop("resid_frame")
            rows.append({"row": label, "sample": sample, "treatment": tcol[2:], "cities": "in" if cities else "out",
                         "controls": "plan" if controls else "FE only", "outcome": g, "desc": desc,
                         "mean_treated": dd.loc[dd[tcol] == 1, g].mean(), "mean_other": dd.loc[dd[tcol] == 0, g].mean(), **r})

    run("main", "G-main", "T_match", False)
    run("all hexagons", "G-all", "T_match", False)
    run("Auqaf-administered only", "G-auqaf", "T_match", False)
    run("match or possible", "G-main", "T_match+possible", False)
    run("cities included", "G-main", "T_match", True)
    run("FE only, no controls", "G-main", "T_match", False, controls=False)
    out = pd.DataFrame(rows)

    # G5: tehsil census growth on the number of urs places
    teh = gpd.read_file(GIS / "boundaries" / "pk_tehsils.gpkg").to_crs(4326)
    pts = tp["match"]
    pts = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts["lon"], pts["lat"]), crs=4326)
    j = gpd.sjoin(pts, teh[["tehsil_code", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    t = pd.read_csv(R / "stata" / "data" / "tehsil.csv", usecols=["tehsil_code", "district_code", "province_code", "pop2023", "pop_growth_17_23"])
    ex = pd.read_csv(R / "exposure" / "exposure_tehsil.csv", usecols=["tehsil_code", "n_main_muslim"])
    t = t[t["province_code"].isin(PROVS)].merge(ex, on="tehsil_code", how="left")
    t["n_urs"] = t["tehsil_code"].map(j.groupby("tehsil_code").size()).fillna(0)
    t["l_pop2017"] = np.log(t["pop2023"] / (1 + t["pop_growth_17_23"] / 100) ** 6)
    cen = teh.set_index("tehsil_code").to_crs(32642).centroid.to_crs(4326)
    t["lat"], t["lon"] = t["tehsil_code"].map(cen.y), t["tehsil_code"].map(cen.x)
    t["city"] = city_flag(t["lat"].to_numpy(), t["lon"].to_numpy())
    for cities in (False, True):
        tt = t if cities else t[~t["city"]]
        r = fe_ols(tt, "pop_growth_17_23", ["n_urs", "l_pop2017", "n_main_muslim"], "district_code", "district_code")
        if r is not None:
            dd = r.pop("resid_frame")
            out = pd.concat([out, pd.DataFrame([{
                "row": "main" if not cities else "cities included", "sample": "tehsils", "treatment": "n urs places",
                "cities": "in" if cities else "out", "controls": "plan", "outcome": "G5",
                "desc": "census population growth 2017-23, %/yr (tehsil)",
                "mean_treated": dd.loc[dd["n_urs"] > 0, "pop_growth_17_23"].mean(),
                "mean_other": dd.loc[dd["n_urs"] == 0, "pop_growth_17_23"].mean(), **r}])], ignore_index=True)
    checks.append(("tehsil growth rows exist", (out["outcome"] == "G5").any()))
    out.to_csv(RES / "p3_growth.csv", index=False)

    # dose (exploratory): urs days among treated; the ten Phase 2 shrines' light estimate against G1's residual
    d = samples["G-main"](h, "T_match")
    d = d[~d["city"]]
    xs = list(dict.fromkeys(["l_rad_1314"] + BASE))
    dz = d[["G1", "district_code"] + xs].dropna()
    dz = dz[dz.groupby("district_code")["G1"].transform("size") > 1]
    Z = dz[["G1"] + xs] - dz.groupby("district_code")[["G1"] + xs].transform("mean")
    beta = np.linalg.lstsq(Z[xs].to_numpy(), Z["G1"].to_numpy(), rcond=None)[0]
    resid = pd.Series(Z["G1"].to_numpy() - Z[xs].to_numpy() @ beta, index=dz.index)
    d = d.assign(G1_resid=resid)
    dates = pd.read_csv(R / "urs" / "auqaf_urs_dates.csv")
    nd = dates.assign(n=lambda x: x["day_end"].fillna(x["day_start"]) - x["day_start"] + 1).groupby("entry_id")["n"].max()
    x = tp["match"].assign(urs_days=lambda q: q["entry_id"].map(nd)).groupby("h3_id")["urs_days"].max()
    dose = d[d["T_match"] == 1][["h3_id", "G1", "G1_resid"]].assign(urs_days=lambda q: q["h3_id"].map(x))
    dd = dose.dropna()
    rho_days = stats.spearmanr(dd["urs_days"], dd["G1_resid"]) if len(dd) > 4 else None
    p2 = pd.read_csv(RES / "p2_A_shrines.csv")
    s = pd.read_csv(HERE / "inputs" / "p2_sample.csv")
    s = s[s["stratum"] == "town"]
    s["h3_id"] = [h3.latlng_to_cell(a, b, 6) for a, b in zip(s["lat"], s["lon"])]
    m10 = s[["shrine_id", "h3_id"]].merge(p2[["shrine_id", "mean"]], on="shrine_id").merge(d[["h3_id", "G1_resid"]], on="h3_id", how="left")
    mm = m10.dropna()
    rho10 = stats.spearmanr(mm["mean"], mm["G1_resid"]) if len(mm) > 4 else None
    dose.to_csv(RES / "p3_growth_dose.csv", index=False)
    m10.to_csv(RES / "p3_growth_p2shrines.csv", index=False)

    show = out[["row", "sample", "treatment", "cities", "controls", "outcome", "b", "se", "p", "n", "n_treated", "clusters",
                "mean_treated", "mean_other"]]
    lines = ["# Phase 3, Study G: long-run growth of urs places", "",
             "Coefficient on T (the hexagon holds a matched Auqaf urs place; for G5, the number of urs places in the tehsil). "
             "District FE, CR1 by district, p from t(G-1). Outcomes are log changes (G1-G4) or %/yr (G5). "
             "`mean_treated` / `mean_other` are raw means of the outcome in the estimation sample.", "",
             "Outcomes: " + "; ".join(f"{k} {v[0]}" for k, v in OUTCOMES.items()) + "; G5 census population growth 2017-23 (%/yr, tehsil).", "",
             md_table(show), "",
             "## Dose (exploratory)", "",
             f"Among treated hexagons in G-main (cities out), Spearman of urs days in the calendar against G1's residual: "
             + (f"rho {rho_days.statistic:.3f}, p {rho_days.pvalue:.3f}, n {len(dd)}" if rho_days else "too few"), "",
             "The ten Phase 2 shrines, Phase 2 light estimate against G1's residual (n = "
             + f"{len(mm)}): " + (f"rho {rho10.statistic:.3f}, p {rho10.pvalue:.3f}" if rho10 else "too few"), "",
             md_table(m10), ""]
    lines += [("PASS " if ok else "FAIL ") + n for n, ok in checks]
    (RES / "p3_growth.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if not all(ok for _, ok in checks):
        sys.exit(1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
