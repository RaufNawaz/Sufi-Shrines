"""Round 2: the exploratory scan again, on the data added since round 1.

Rauf's brief (31 October 2026, first prompt): act as an agent that explores the data, finds correlations, tests
them and, where they stand, builds econometric models. Round 1 (explore_round1.py) scanned the welfare atlas.
Round 2 scans what is new, with the same filters:

  New outcomes
    satellite   night lights 1992-2024 (Li et al. 2020 harmonized series): level in 1992, change within each sensor
                (DMSP 1992->2012; VIIRS-based 2014->2024), so the 2013/14 seam never enters a difference; GHSL
                built-up surface and population at the OBSERVED epochs only (1975, 1990, 2000; the other epochs are
                interpolated or extrapolated by the producer and are not used): built share in 1975, change
                1975->2000, people per built km2.
    elections   adaad.org's 2024 TLP seat file (TLP share; TLP above the margin), the 2024 revision from Form 47
                to the final count (build_form47_panel.py), averaged to districts.
  New exposures
    n_auqaf     places on a provincial Auqaf register (matched row by row; Rauf ruled it a source)
    n_prominent main-set Muslim places recorded by 3+ independent sources
    n_final     the verified final set, which now includes the register as a source
  Same model and filters as round 1: z(outcome) on z(log1p count), log population and area, province FE
  (district) or district FE (tehsil, hexagon); HC1 (district, tehsil) or clustered by district (hexagon);
  Benjamini-Hochberg q within each exposure; and source concordance, OSM (wealth-biased coverage) against
  GeoNames (poverty-biased) and the archive and DOAM separately.

Writes research/round2/scan_{district,tehsil,hex}.csv, concordance_{level}.csv, candidates.csv.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent
GIS = R.parent
D = R / "stata" / "data"
SAT = R / "satellite"
OUT = R / "round2"
OUT.mkdir(exist_ok=True)

EXPOSURES = ["n_main", "n_main_muslim", "n_main_saint", "n_main_hindu", "n_main_sikh", "n_auqaf", "n_prominent",
             "n_final", "n_archive_muslim_t", "n_doam_muslim_t", "n_osm_muslim_t", "n_geonames_muslim_t",
             "n_wikidata_muslim_t", "n_archive", "n_doam", "n_osm", "n_geonames"]
CONCORD = ["n_archive_muslim_t", "n_doam_muslim_t", "n_osm_muslim_t", "n_geonames_muslim_t"]


def bh(p):
    p = p.copy()
    m = p.notna().sum()
    o = p.dropna().sort_values()
    q = (o * m / np.arange(1, m + 1))[::-1].cummin()[::-1].clip(upper=1)
    out = pd.Series(np.nan, index=p.index)
    out[q.index] = q
    return out


def satellite(level, key):
    """Satellite outcomes, wide, one row per unit."""
    suf = ".csv.gz" if level == "hex" else ".csv"
    n = pd.read_csv(SAT / f"ntl_annual_{level}{suf}", dtype={key: str})
    n = n[n.main_series == 1]
    w = n.pivot_table(index=key, columns="year", values="ntl_mean")
    lit = n.pivot_table(index=key, columns="year", values="share_area_lit_gt7")
    o = pd.DataFrame(index=w.index)
    o["sat_ntl_1992"] = w[1992]
    o["sat_lit_area_1992"] = lit[1992]
    o["sat_ntl_dmsp_chg_92_12"] = np.log1p(w[2012]) - np.log1p(w[1992])
    o["sat_ntl_viirs_chg_14_24"] = np.log1p(w[2024]) - np.log1p(w[2014])
    o["sat_lit_area_chg_92_12"] = lit[2012] - lit[1992]
    g = pd.read_csv(SAT / f"ghsl_{level}{suf}", dtype={key: str})
    g = g[g.epoch_basis.str.startswith("observed")]
    b = g.pivot_table(index=key, columns="epoch", values="built_share")
    p = g.pivot_table(index=key, columns="epoch", values="pop_ghs")
    o["sat_built_share_1975"] = b[1975]
    o["sat_built_chg_75_00"] = b[2000] - b[1975]
    o["sat_pop_ghs_growth_75_00"] = np.log1p(p[2000]) - np.log1p(p[1975])
    o["sat_built_share_2000"] = b[2000]
    return o


def elections_district():
    out = {}
    f = pd.read_csv(D / "form47_seats.csv")
    t = pd.read_csv(D / "adaad_tlp_margin_seats_2024.csv").rename(columns={"na": "seat"})
    f = f.merge(t[["seat", "tlp_pct", "above_margin"]], on="seat", how="left")
    f["tlp_above"] = f.above_margin.astype(str).eq("True").astype(float)
    rows = []
    for _, r in f.iterrows():
        for c in str(r.district_group).split("+"):
            rows.append(dict(district_code=c, el_tlp_pct_2024=r.tlp_pct, el_tlp_above_2024=r.tlp_above,
                             el_f47_abs_revision=r.abs_d_margin, el_f47_valid_added=r.d_valid,
                             el_title_in_top2_2024=r.title_in_top2))
    e = pd.DataFrame(rows).groupby("district_code").mean()
    return e


def ols(y, X, groups=None):
    n, k = X.shape
    Q, Rm = np.linalg.qr(X)
    if np.min(np.abs(np.diag(Rm))) < 1e-10:
        return np.nan, np.nan, 0
    b = np.linalg.solve(Rm, Q.T @ y)
    e = y - X @ b
    Ri = np.linalg.inv(Rm)
    XtXi = Ri @ Ri.T
    if groups is None:
        V = n / (n - k) * XtXi @ ((X * e[:, None] ** 2).T @ X) @ XtXi
        df = n - k
    else:
        S = np.zeros((k, k))
        for gg in np.unique(groups):
            s = (X[groups == gg] * e[groups == gg, None]).sum(0)
            S += np.outer(s, s)
        G = len(np.unique(groups))
        V = G / (G - 1) * (n - 1) / (n - k) * XtXi @ S @ XtXi
        df = G - 1
    return b[1], np.sqrt(V[1, 1]), df


def demean(M, g):
    return M - pd.DataFrame(M).groupby(g).transform("mean").to_numpy()


def scan(level, key, fe, pop, outcomes, d, cluster=None):
    from scipy import stats
    rows = []
    for ex in EXPOSURES:
        if ex not in d:
            continue
        for y in outcomes:
            s = d[[y, ex, pop, "area_km2", fe] + ([cluster] if cluster and cluster != fe else [])].dropna()
            s = s[s[pop] > 0]
            if len(s) < 40 or s[ex].sum() == 0 or s[y].std() == 0:
                continue
            yz = ((s[y] - s[y].mean()) / s[y].std()).to_numpy()
            x = np.log1p(s[ex]) if not ex.startswith("any_") else s[ex]
            if x.std() == 0:
                continue
            xz = ((x - x.mean()) / x.std()).to_numpy()
            C = np.column_stack([np.log(s[pop]), np.log(s["area_km2"])])
            M = np.column_stack([yz, xz, C])
            M = demean(M, s[fe].to_numpy())
            X = np.column_stack([np.ones(len(s)), M[:, 1:]])
            b, se, df = ols(M[:, 0], X, s[cluster].to_numpy() if cluster else None)
            if not np.isfinite(se) or se == 0:
                continue
            df = df - s[fe].nunique() if not cluster else df
            if df < 10:
                continue
            rows.append(dict(level=level, exposure=ex, outcome=y, n=len(s), beta_sd=b, se=se, t=b / se,
                             p=2 * stats.t.sf(abs(b / se), df)))
    r = pd.DataFrame(rows)
    r["q_bh"] = r.groupby("exposure")["p"].transform(bh)
    r.to_csv(OUT / f"scan_{level}.csv", index=False, lineterminator="\n")
    w = r[r.exposure.isin(CONCORD)].pivot_table(index="outcome", columns="exposure", values="t")
    w = w.reindex(columns=CONCORD)
    sign = np.sign(w)
    w["all_same_sign"] = np.where((sign == 1).all(axis=1), 1, np.where((sign == -1).all(axis=1), -1, 0))
    w["n_sig_same_sign"] = ((w[CONCORD].abs() >= 1.96) & (sign.eq(w["all_same_sign"], axis=0))).sum(axis=1)
    w["osm_geonames_agree"] = np.sign(w["n_osm_muslim_t"]) == np.sign(w["n_geonames_muslim_t"])
    main = r[r.exposure == "n_main_muslim"].set_index("outcome")[["beta_sd", "p", "q_bh", "n"]].add_prefix("main_")
    w = w.join(main).reset_index()
    w.insert(0, "level", level)
    w.sort_values("main_p").to_csv(OUT / f"concordance_{level}.csv", index=False, lineterminator="\n")
    return r, w


if __name__ == "__main__":
    allc = []
    # district
    d = pd.read_csv(D / "district.csv", dtype={"district_code": str})
    d = d.join(satellite("district", "district_code"), on="district_code").join(elections_district(), on="district_code")
    out_d = [c for c in d.columns if c.startswith(("sat_", "el_"))]
    _, w = scan("district", "district_code", "province_code", "pop_used", out_d, d)
    allc.append(w)
    # tehsil
    t = pd.read_csv(D / "tehsil.csv", dtype={"tehsil_code": str, "district_code": str})
    t = t.join(satellite("tehsil", "tehsil_code"), on="tehsil_code")
    out_t = [c for c in t.columns if c.startswith("sat_")]
    _, w = scan("tehsil", "tehsil_code", "district_code", "pop_used", out_t, t)
    allc.append(w)
    # hexagon: presence of a shrine in the cell, district FE, clustered by district
    h = pd.read_csv(D / "hex.csv", dtype={"h3_id": str, "district_code": str})
    h = h[h.pop_kontur_2023 > 0].join(satellite("hex", "h3_id"), on="h3_id")
    if "area_km2" not in h:
        import h3
        h["area_km2"] = [h3.cell_area(c, "km^2") for c in h.h3_id]
    for ex in EXPOSURES:
        if ex in h:
            h[ex] = (h[ex] > 0).astype(float)  # any shrine in the cell
    out_h = [c for c in h.columns if c.startswith("sat_")]
    _, w = scan("hex", "h3_id", "district_code", "pop_kontur_2023", out_h, h, cluster="district_code")
    allc.append(w)
    c = pd.concat(allc, ignore_index=True)
    c["candidate"] = (c.main_q_bh < 0.10) & (c.all_same_sign != 0) & (c.n_sig_same_sign >= 2)
    c.sort_values(["candidate", "main_p"], ascending=[False, True]).to_csv(OUT / "candidates.csv", index=False,
                                                                         lineterminator="\n")
    pd.set_option("display.width", 250)
    print(c[["level", "outcome", "main_beta_sd", "main_p", "main_q_bh", "all_same_sign", "n_sig_same_sign",
             "osm_geonames_agree", "candidate"]].sort_values("main_p").round(4).to_string(index=False))
