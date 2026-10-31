"""Round 1: a broad, exploratory scan of shrine exposure against every welfare indicator.

For every (outcome, exposure) pair at district and at tehsil level:

    z(outcome) = b * z(log1p(count)) + log(pop) + log(area) + FE + e,  HC1 SEs

FE = province at district level; district at tehsil level (comparisons within a district, the
stronger design: it removes everything common to a district, including how hard a source looked
there). b is "SDs of outcome per SD of log shrine count, holding population and area".

The point is curiosity, not proof. Two filters make a pattern worth testing:
  * Benjamini-Hochberg q < 0.10 within each exposure's family of outcomes;
  * **source concordance**: the sign agrees across sources built with opposite biases. OSM's
    shrine mapping rises with wealth and GeoNames' falls with it (district_counts/README.md), so a
    welfare correlation that has the same sign in both is unlikely to be documentation bias.

Writes research/round1/scan_{district,tehsil}.csv and concordance_{district,tehsil}.csv.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

GIS = Path(__file__).resolve().parents[1]
OUT = GIS / "research" / "round1"
OUT.mkdir(parents=True, exist_ok=True)

EXPOSURES = ["n_main", "n_main_muslim", "n_main_saint", "n_main_hindu", "n_main_sikh", "n_main_nonmuslim",
             "n_archive", "n_doam", "n_osm", "n_geonames", "n_wikidata", "n_final", "n_gazetteer"]
CONCORD = ["n_archive", "n_doam", "n_osm", "n_geonames"]
SKIP_PREFIX = ("n_", "pc_", "pa_", "any_", "cx_", "cy_", "census_pop", "pop", "area", "heigit_pop",
               "households", "immunisation_children", "sites_per", "rwi_cell_share", "ipc_analysis")
SKIP_SUB = ("_se", "_moe", "small_n", "_name", "_parent", "_district", "_survey")


def fe_dummies(g: pd.Series) -> np.ndarray:
    d = pd.get_dummies(g.astype(str), drop_first=True, dtype=float)
    return d.to_numpy()


def ols_hc1(y, X):
    n, k = X.shape
    Q, R = np.linalg.qr(X)
    if np.min(np.abs(np.diag(R))) < 1e-10:
        return np.nan, np.nan
    b = np.linalg.solve(R, Q.T @ y)
    e = y - X @ b
    Rinv = np.linalg.inv(R)
    XtXi = Rinv @ Rinv.T
    meat = (X * e[:, None] ** 2).T @ X
    V = n / (n - k) * XtXi @ meat @ XtXi
    return b[1], np.sqrt(V[1, 1])


def tdist_p(t, df):
    from scipy import stats
    return 2 * stats.t.sf(abs(t), df)


def bh(p: pd.Series) -> pd.Series:
    p = p.copy()
    m = p.notna().sum()
    order = p.dropna().sort_values()
    q = (order * m / np.arange(1, m + 1))[::-1].cummin()[::-1].clip(upper=1)
    out = pd.Series(np.nan, index=p.index)
    out[q.index] = q
    return out


def scan(level: str, key: str, fe: str) -> pd.DataFrame:
    atlas = pd.read_csv(GIS / f"atlas/atlas_{level}.csv")
    ex = pd.read_csv(GIS / f"research/exposure/exposure_{level}.csv")
    keep = [key] + [c for c in ex.columns if c.startswith(("n_",)) and c not in atlas.columns] + ["pop_used"]
    d = atlas.merge(ex[keep], on=key, how="left")
    if fe == "district_code" and "district_code" not in d:
        raise SystemExit("no district code")
    cat = pd.read_csv(GIS / "atlas/indicator_catalog.tsv", sep="\t")
    label = dict(zip(cat["key"], cat["label"]))
    theme = dict(zip(cat["key"], cat["theme"]))
    hib = dict(zip(cat["key"], cat.get("higher_is_better", pd.Series(dtype=str))))
    outcomes = [c for c in d.columns
                if pd.api.types.is_numeric_dtype(d[c]) and not c.startswith(SKIP_PREFIX)
                and not any(s in c for s in SKIP_SUB) and c not in EXPOSURES and d[c].notna().sum() >= 60
                and d[c].nunique() > 5]
    rows = []
    for ex_name in EXPOSURES:
        if ex_name not in d:
            continue
        for y in outcomes:
            s = d[[y, ex_name, "pop_used", "area_km2", fe]].dropna()
            if ex_name == "n_gazetteer":  # colonial Punjab only
                s = s[d.loc[s.index, "province_code"] == "PK6"]
            s = s[s["pop_used"] > 0]
            if len(s) < 40 or s[ex_name].sum() == 0:
                continue
            yz = (s[y] - s[y].mean()) / s[y].std()
            x = np.log1p(s[ex_name])
            if x.std() == 0:
                continue
            xz = (x - x.mean()) / x.std()
            ctrl = np.column_stack([np.log(s["pop_used"]), np.log(s["area_km2"])])
            fed = fe_dummies(s[fe]) if fe in s and s[fe].nunique() > 1 else np.empty((len(s), 0))
            X = np.column_stack([np.ones(len(s)), xz, ctrl, fed])
            b, se = ols_hc1(yz.to_numpy(), X)
            if not np.isfinite(se) or se == 0:
                continue
            df = len(s) - X.shape[1]
            if df < 10:
                continue
            rho = pd.Series(s[ex_name] / s["pop_used"]).corr(s[y], method="spearman")
            rows.append(dict(level=level, exposure=ex_name, outcome=y, label=label.get(y, y), theme=theme.get(y, ""),
                             higher_is_better=hib.get(y, ""), n=len(s), beta_sd=b, se=se, t=b / se,
                             p=tdist_p(b / se, df), spearman_per_capita=rho))
    r = pd.DataFrame(rows)
    r["q_bh"] = r.groupby("exposure")["p"].transform(bh)
    r.to_csv(OUT / f"scan_{level}.csv", index=False, lineterminator="\n")
    # concordance across independently biased sources
    w = r[r.exposure.isin(CONCORD)].pivot_table(index=["outcome", "label", "theme"], columns="exposure",
                                                values="t").reset_index()
    sign = np.sign(w[CONCORD])
    w["n_sources_same_sign_sig"] = 0
    for direction in (1, -1):
        hits = ((sign == direction) & (w[CONCORD].abs() >= 1.645)).sum(axis=1)
        agree = (sign == direction).sum(axis=1)
        w.loc[agree == len(CONCORD), "all_same_sign"] = direction
        w["n_sources_same_sign_sig"] = np.maximum(w["n_sources_same_sign_sig"], hits.where(agree == len(CONCORD), 0))
    main = r[r.exposure == "n_main"].set_index("outcome")[["beta_sd", "p", "q_bh", "n"]].add_prefix("main_")
    w = w.join(main, on="outcome")
    w["osm_geonames_agree"] = np.sign(w["n_osm"]) == np.sign(w["n_geonames"])
    w.sort_values("main_p").to_csv(OUT / f"concordance_{level}.csv", index=False, lineterminator="\n")
    return r


if __name__ == "__main__":
    rd = scan("district", "district_code", "province_code")
    rt = scan("tehsil", "tehsil_code", "district_code")
    for lvl, r in [("district", rd), ("tehsil", rt)]:
        print(f"\n== {lvl}: {len(r)} tests; main q<0.10:", ((r.exposure == 'n_main') & (r.q_bh < .1)).sum())
