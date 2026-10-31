"""Round 1b: is the pattern a tradition split, and does it survive urbanisation and every source?

For key outcomes, fits (district: province FE; tehsil: district FE; HC1)

    z(y) = b_mus*z(log1p M) + b_hin*z(log1p H) + b_sik*z(log1p S) + log pop + log area [+ urban] + FE

with M/H/S counted from ONE source at a time (archive, DOAM, OSM, GeoNames, Wikidata, final set,
main = archive+DOAM). The three traditions enter jointly, so each is net of the others: a Hindu-temple
coefficient is "more temples, same number of Muslim shrines". Control set "urban" adds the census
urban share (or, where the census is missing, nothing — those units drop).

Writes research/round1/tradition_split_{district,tehsil}.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

GIS = Path(__file__).resolve().parents[1]
OUT = GIS / "research" / "round1"

KEY_OUTCOMES = [
    "literacy", "literacy_female", "literacy_male", "youth_literacy_male_15_24", "youth_literacy_female_15_24",
    "literacy_gender_gap", "never_attended_school", "out_of_school_5_16_female", "mics_reading_skills",
    "girls_15_19_ever_married", "women_20_24_ever_married", "child_woman_ratio",
    "rwi_popw", "ntl_2023_popw", "wb_poverty_rate", "mpi_headcount_2020", "gdp_pc_2023_popw",
    "pslm_hh_own_agri_land", "pslm_hh_own_cattle", "one_room_home", "no_toilet", "housing_kacha",
    "private_facilities_per_100k", "dhsms_vacc_dpt3", "mics_dtp3", "mics_birth_registration",
    "dhsms_women_literate", "dhsms_men_literate", "share_pop_flooded_2022", "conflict_deaths_per_100k",
    "pslm_women_working", "pslm_satisfied_police",
]
SOURCES = {
    "main": ("n_main_muslim", "n_main_hindu", "n_main_sikh"),
    "archive": ("n_archive_muslim_t", "n_archive_hindu_t", "n_archive_sikh_t"),
    "doam": ("n_doam_muslim_t", "n_doam_hindu_t", "n_doam_sikh_t"),
    "osm": ("n_osm_muslim_t", "n_osm_hindu_t", "n_osm_sikh_t"),
    "geonames": ("n_geonames_muslim_t", "n_geonames_hindu_t", None),
    "wikidata": ("n_wikidata_muslim_t", "n_wikidata_hindu_t", "n_wikidata_sikh_t"),
    "final": ("n_final_muslim_t", "n_final_hindu_t", "n_final_sikh_t"),
}


def fit(y, X, names):
    n, k = X.shape
    Q, R = np.linalg.qr(X)
    if np.min(np.abs(np.diag(R))) < 1e-10:
        return None
    b = np.linalg.solve(R, Q.T @ y)
    e = y - X @ b
    Ri = np.linalg.inv(R)
    XtXi = Ri @ Ri.T
    V = n / (n - k) * XtXi @ ((X * e[:, None] ** 2).T @ X) @ XtXi
    se = np.sqrt(np.diag(V))
    return {nm: (b[i], se[i], 2 * stats.t.sf(abs(b[i] / se[i]), n - k)) for i, nm in enumerate(names)}


def z(s):
    return (s - s.mean()) / s.std() if s.std() > 0 else s * 0


def run(level, key, fe):
    a = pd.read_csv(GIS / f"atlas/atlas_{level}.csv")
    ex = pd.read_csv(GIS / f"research/exposure/exposure_{level}.csv")
    d = a.merge(ex[[key, "pop_used"] + [c for c in ex.columns if c.startswith("n_") and c not in a.columns]],
                on=key, how="left")
    rows = []
    for y in KEY_OUTCOMES:
        if y not in d:
            continue
        for src, trio in SOURCES.items():
            for ctrl in ["base", "urban"]:
                cols = [c for c in trio if c]
                need = [y, "pop_used", "area_km2", fe] + cols + (["urban_share"] if ctrl == "urban" else [])
                s = d[need].dropna()
                s = s[s.pop_used > 0]
                if len(s) < 50:
                    continue
                Xs, names = [np.ones(len(s))], ["const"]
                for c, t in zip(trio, ["muslim", "hindu", "sikh"]):
                    if c and np.log1p(s[c]).std() > 0:
                        Xs.append(z(np.log1p(s[c])).to_numpy()); names.append(t)
                Xs += [np.log(s.pop_used), np.log(s.area_km2)]; names += ["lpop", "larea"]
                if ctrl == "urban":
                    Xs.append(s.urban_share.to_numpy()); names.append("urban")
                F = pd.get_dummies(s[fe].astype(str), drop_first=True, dtype=float).to_numpy()
                X = np.column_stack(Xs + ([F] if F.size else []))
                names += [f"fe{i}" for i in range(F.shape[1])]
                r = fit(z(s[y]).to_numpy(), X, names)
                if r is None:
                    continue
                for t in ["muslim", "hindu", "sikh"]:
                    if t in r:
                        b, se, p = r[t]
                        rows.append(dict(level=level, outcome=y, source=src, controls=ctrl, tradition=t,
                                         beta_sd=b, se=se, p=p, n=len(s)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / f"tradition_split_{level}.csv", index=False, lineterminator="\n")
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    for level, key, fe in [("district", "district_code", "province_code"), ("tehsil", "tehsil_code", "district_code")]:
        o = run(level, key, fe)
        for ctrl in ["base", "urban"]:
            t = o[o.controls == ctrl].pivot_table(index=["outcome", "tradition"], columns="source",
                                                  values="beta_sd").round(2)
            sig = o[o.controls == ctrl].pivot_table(index=["outcome", "tradition"], columns="source", values="p")
            star = t.astype(str) + np.where(sig < .01, "**", np.where(sig < .05, "*", "")).astype(object)
            print(f"\n######## {level} / {ctrl}")
            print(star[["main", "archive", "doam", "osm", "geonames", "wikidata", "final"]].to_string())
