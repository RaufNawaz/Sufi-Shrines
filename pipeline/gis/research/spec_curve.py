"""Specification curves for the findings that stand (A, B1, D), after Simonsohn, Simmons and Nelson (2020).

Each finding is re-estimated under every combination of:
  source of the shrine count (each source on its own, including those with opposite wealth biases),
  transform (log(1 + count) with log population as a control, or asinh of the count per 100k),
  control set (nested), and fixed effects.
The coefficient is standardised (SD of outcome per SD of regressor). SEs: HC1 for district models,
clustered by district for hexagons. Every specification is kept: the point is to show how much a result
rests on choices, not to find the one that works.

Writes research/robustness/spec_curve_<id>.csv, spec_curve_summary.csv, and adds a "robustness" block to
research/findings/findings.json (run after summarize_findings.py).
"""
from __future__ import annotations

import itertools
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

warnings.simplefilter("ignore", pd.errors.PerformanceWarning)
R = Path(__file__).resolve().parent
D = R / "stata" / "data"
OUT = R / "robustness"
OUT.mkdir(exist_ok=True)
GEO = ["elev_mean_m", "tri_mean_m", "dist_river_hr100_km", "precip_annual_mm", "temp_mean_c"]


def demean(df, cols, fe):
    if fe is None:
        return df[cols] - df[cols].mean()
    return df[cols] - df.groupby(fe)[cols].transform("mean")


def fit(df, y, x, ctrl, fe, cluster=None):
    cols = [y, x] + ctrl
    d = df.dropna(subset=cols + ([fe] if fe else []) + ([cluster] if cluster else []))
    d = d.copy()
    for c in [y, x]:
        d[c] = (d[c] - d[c].mean()) / d[c].std()
    m = demean(d, cols, fe)
    X = m[[x] + ctrl].to_numpy()
    Y = m[y].to_numpy()
    n, k = X.shape
    k_fe = d[fe].nunique() if fe else 1
    XtXi = np.linalg.pinv(X.T @ X)
    b = XtXi @ X.T @ Y
    e = Y - X @ b
    if cluster:
        g = d[cluster].to_numpy()
        S = np.zeros((k, k))
        for gg in np.unique(g):
            s = (X[g == gg] * e[g == gg, None]).sum(0)
            S += np.outer(s, s)
        G = len(np.unique(g))
        V = G / (G - 1) * (n - 1) / (n - k - k_fe) * XtXi @ S @ XtXi
        df_ = G - 1
    else:
        V = n / (n - k - k_fe) * XtXi @ ((X * e[:, None] ** 2).T @ X) @ XtXi
        df_ = n - k - k_fe
    se = np.sqrt(V[0, 0])
    return b[0], se, 2 * stats.t.sf(abs(b[0] / se), df_), n


def curve(name, df, y, sources, ctrl_sets, fes, pop, cluster=None, extra_rows=None):
    rows = []
    for (src, (cname, ctrl), fe, tr) in itertools.product(sources, ctrl_sets.items(), fes, ["log1p", "asinh_pc"]):
        d = df.copy()
        if tr == "log1p":
            d["_x"] = np.log1p(d[src])
            c = ctrl + ["_lpop"]
        else:
            d["_x"] = np.arcsinh(d[src] / d[pop] * 1e5)
            c = ctrl
        d["_lpop"] = np.log(d[pop])
        c = [v for v in c if v in d.columns]
        if d["_x"].std() == 0:
            continue
        b, se, p, n = fit(d, y, "_x", c, fe, cluster)
        rows.append(dict(finding=name, outcome=y, source=src, controls=cname, fe=fe or "none", transform=tr,
                         b=b, se=se, p=p, n=n))
    return pd.DataFrame(rows)


out = []
# ---- B1: land, districts ----
d = pd.read_csv(D / "district.csv")
d = d[d.pop_used > 0]
d["larea"] = np.log(d.area_km2)
d["lmosq"] = np.log1p(d.n_osm_mosque)
B1src = ["n_main_muslim", "n_main_saint", "n_archive_muslim_t", "n_doam_muslim_t", "n_osm_muslim_t",
         "n_geonames_muslim_t", "n_wikidata_muslim_t", "n_final_muslim_t"]
ctrl = {"size": ["larea"], "+urban": ["larea", "urban_share"], "+urban+mosques": ["larea", "urban_share", "lmosq"],
        "+urban+mosques+geography": ["larea", "urban_share", "lmosq"] + GEO}
out.append(curve("B1", d, "pslm_hh_own_agri_land", B1src, ctrl, ["province_code", None], "pop_used"))
# ---- D: Punjab districts, literacy on Hindu temples (net of Muslim shrines) ----
p = d[d.province_code == "PK6"].copy()
p["lmus"] = np.log1p(p.n_main_muslim)
ctrlD = {"size+muslim": ["larea", "lmus"], "+urban": ["larea", "lmus", "urban_share"],
         "+urban+location+language": ["larea", "lmus", "urban_share", "cx_m", "cy_m", "lang_saraiki", "lang_punjabi"],
         "+all+geography": ["larea", "lmus", "urban_share", "cx_m", "cy_m", "lang_saraiki", "lang_punjabi"] + GEO}
for y in ["literacy", "mics_reading_skills"]:
    out.append(curve("D", p, y, ["n_main_hindu", "n_archive_hindu_t", "n_doam_hindu_t", "n_osm_hindu_t"], ctrlD,
                     [None], "pop_used"))
# ---- A: hexagons, within district / tehsil ----
h = pd.read_csv(D / "hex.csv", dtype={"h3_id": str})
h = h[h.pop_kontur_2023 > 0]
h["lmosq"] = np.log1p(h.n_osm_mosque)
for s in ["n_main_muslim", "n_archive_muslim_t", "n_doam_muslim_t", "n_osm_muslim_t", "n_geonames_muslim_t",
          "n_wikidata_muslim_t", "n_final_muslim_t"]:
    h["any_" + s] = (h[s] > 0).astype(float)
ctrlA = {"population": [], "+mosques": ["lmosq"], "+mosques+geography": ["lmosq"] + GEO}
for y in ["ntl_2023_popw", "rwi_popw", "dhsms_women_literate"]:
    rows = []
    for src, (cname, c), fe in itertools.product([c for c in h.columns if c.startswith("any_n_")], ctrlA.items(),
                                                 ["district_code", "tehsil_code"]):
        h["_lpop"] = np.log(h.pop_kontur_2023)
        cc = [v for v in c if v in h.columns] + ["_lpop"]
        b, se, pv, n = fit(h, y, src, cc, fe, cluster="district_code")
        rows.append(dict(finding="A", outcome=y, source=src.replace("any_", ""), controls=cname, fe=fe,
                         transform="any shrine in cell", b=b, se=se, p=pv, n=n))
    out.append(pd.DataFrame(rows))

allc = pd.concat(out, ignore_index=True)
for f, g in allc.groupby("finding"):
    g.sort_values("b").to_csv(OUT / f"spec_curve_{f}.csv", index=False, lineterminator="\n")
summ = allc.groupby(["finding", "outcome"]).apply(lambda g: pd.Series(dict(
    n_specs=len(g), median_b=g.b.median(), share_positive=(g.b > 0).mean(),
    share_sig_positive=((g.b > 0) & (g.p < .05)).mean(), share_sig_negative=((g.b < 0) & (g.p < .05)).mean(),
    min_b=g.b.min(), max_b=g.b.max())), include_groups=False).reset_index()
summ.to_csv(OUT / "spec_curve_summary.csv", index=False, lineterminator="\n")
print(summ.round(3).to_string(index=False))

fj = R / "findings/findings.json"
if fj.exists():
    F = json.loads(fj.read_text(encoding="utf-8"))
    for f in F["findings"]:
        s = summ[summ.finding == f["id"]]
        if len(s):
            f["robustness"] = [dict(outcome=r.outcome, n_specs=int(r.n_specs), median_b=round(r.median_b, 4),
                                    share_positive=round(r.share_positive, 3),
                                    share_sig_positive=round(r.share_sig_positive, 3),
                                    share_sig_negative=round(r.share_sig_negative, 3),
                                    min_b=round(r.min_b, 4), max_b=round(r.max_b, 4)) for r in s.itertuples()]
            f["robustness_note"] = ("Specification curve: every combination of shrine source, transform, controls "
                                    "and fixed effects; b in SD units. research/robustness/spec_curve_"
                                    f"{f['id']}.csv lists each one.")
    fj.write_text(json.dumps(F, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
sys.exit(0)
