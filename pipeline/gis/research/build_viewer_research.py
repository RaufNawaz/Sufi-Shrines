"""The research layer for the GIS viewer: research/viewer/research_payload.json.

{ "indicators": [ {key, label, group, good, def, units} ...],   the viewer's own indicator shape
  "values":     { "hex": {h3: {key: v}}, "tehsil": {code: {...}}, "district": {code: {...}} },
  "findings":   research/findings/findings.json }

Every research indicator's key starts with rs_ and its group is RESEARCH_GROUP, so the page can list
them apart and nothing collides with the atlas. Residual maps are computed here by the same OLS the
do-files run (fixed effects removed by demeaning), on the controls named in each definition.
pipeline/gis/viewer/rebuild_from_embedded.py --research <this file> puts it into the page.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore", pd.errors.PerformanceWarning)
R = Path(__file__).resolve().parent
D = R / "stata" / "data"
OUT = R / "viewer"
OUT.mkdir(exist_ok=True)
GROUP = "Research: shrines and welfare"
inds, vals = [], {"hex": {}, "tehsil": {}, "district": {}}


def add(key, label, good, definition, unit, series: pd.Series):
    if key not in [i["key"] for i in inds]:
        inds.append(dict(key=key, label=label, group=GROUP, good=good, definition=definition, units=[]))
    ind = next(i for i in inds if i["key"] == key)
    if unit not in ind["units"]:
        ind["units"].append(unit)
    for k, v in series.items():
        if v is None or (isinstance(v, float) and not math.isfinite(v)):
            continue
        vals[unit].setdefault(str(k), {})[key] = round(float(v), 4)


def resid_fe(df, y, xs, fe):
    d = df[[y] + xs + [fe]].dropna()
    dm = d[[y] + xs].groupby(d[fe]).transform(lambda s: s - s.mean())
    X = dm[xs].to_numpy()
    b = np.linalg.lstsq(X, dm[y].to_numpy(), rcond=None)[0]
    return pd.Series(dm[y].to_numpy() - X @ b, index=d.index)


SRC = "Shrine places: the verified database's archive and DOAM records with a point (main set)."

# ---------------- hexagon ----------------
h = pd.read_csv(D / "hex.csv", dtype={"h3_id": str, "district_code": str})
h = h[h.pop_kontur_2023 > 0].set_index("h3_id")
add("rs_any_shrine_muslim", "Muslim shrine in the cell (main set)", None,
    "1 if the H3 cell holds at least one Muslim shrine of the main set (archive + DOAM), else 0. " + SRC,
    "hex", (h.n_main_muslim > 0).astype(int))
add("rs_n_shrine_main", "Shrines in the cell, all traditions (main set)", None,
    "Count of main-set places (archive + DOAM) of every tradition in the cell.", "hex", h.n_main)
add("rs_km_to_shrine", "Distance to the nearest Muslim shrine (km)", None,
    "Distance from the cell centre to the nearest cell holding a main-set Muslim shrine, km.", "hex",
    h.km_to_main_muslim)
add("rs_n_osm_mosque", "OSM mosques in the cell (placebo)", None,
    "OpenStreetMap places of worship tagged Muslim or untagged, in the cell: the placebo in design A.", "hex",
    h.n_osm_mosque)
if "n_auqaf" in h:
    add("rs_any_auqaf", "Auqaf-administered shrine in the cell", None,
        "1 if the cell holds a main-set Muslim shrine matched to the Punjab or Sindh Auqaf register "
        "(research/auqaf/, verdict 'match').", "hex", (h.n_auqaf > 0).astype(int))
h["lpop"] = np.log(h.pop_kontur_2023)
h["lmosq"] = np.log1p(h.n_osm_mosque)
add("rs_resid_ntl", "Night lights unexplained by population, district and mosques", True,
    "Residual of 2023 night lights (population-weighted) on log population and log(1 + OSM mosques), "
    "with district fixed effects (design A). Positive: brighter than its district, size and mosques predict.",
    "hex", resid_fe(h, "ntl_2023_popw", ["lpop", "lmosq"], "district_code"))

# ---------------- tehsil ----------------
t = pd.read_csv(D / "tehsil.csv", dtype={"tehsil_code": str}).set_index("tehsil_code")
for k, lab, col in [("rs_n_main", "Shrines, all traditions (main set)", "n_main"),
                    ("rs_n_main_muslim", "Muslim shrines (main set)", "n_main_muslim"),
                    ("rs_n_main_hindu", "Hindu temples (main set)", "n_main_hindu"),
                    ("rs_n_gazetteer", "Colonial gazetteer shrines (Punjab)", "n_gazetteer")]:
    add(k, lab, None, f"Count of {lab.lower()} in the unit. " + (SRC if "gazetteer" not in k else
        "Malik and Mirza (2015), WP 30, Appendix 1, mapped to modern tehsils (research/exposure/gazetteer_tehsil_map.csv)."),
        "tehsil", t[col])
add("rs_pc_main_muslim", "Muslim shrines per 100k people (main set)", None,
    "Main-set Muslim shrines per 100,000 people (census 2023, else Kontur 2023).", "tehsil",
    t.n_main_muslim / t.pop_used * 1e5)

# ---------------- district ----------------
d = pd.read_csv(D / "district.csv", dtype={"district_code": str}).set_index("district_code")
for k, lab, col in [("rs_n_main", "Shrines, all traditions (main set)", "n_main"),
                    ("rs_n_main_muslim", "Muslim shrines (main set)", "n_main_muslim"),
                    ("rs_n_main_hindu", "Hindu temples (main set)", "n_main_hindu"),
                    ("rs_n_main_sikh", "Sikh gurdwaras and samadhis (main set)", "n_main_sikh"),
                    ("rs_n_gazetteer", "Colonial gazetteer shrines (Punjab)", "n_gazetteer"),
                    ("rs_n_osm_shrine", "Shrines in OpenStreetMap", "n_osm"),
                    ("rs_n_geonames_shrine", "Shrines in GeoNames", "n_geonames")]:
    add(k, lab, None, f"Count of {lab.lower()} in the unit.", "district", d[col])
add("rs_pc_main_muslim", "Muslim shrines per 100k people (main set)", None,
    "Main-set Muslim shrines per 100,000 people (census 2023, else Kontur 2023).", "district",
    d.n_main_muslim / d.pop_used * 1e5)
if "auqreg_auqaf_rows_with_district" in d:
    add("rs_n_auqaf_register", "Auqaf register shrines placed in the district", None,
        "Rows of the Punjab and Sindh Auqaf registers given a district (stated, matched place, or a locality "
        "in the entry; research/auqaf/). Not a district total: most rows have no district.", "district",
        d.auqreg_auqaf_rows_with_district)
d["lpop"], d["larea"] = np.log(d.pop_used), np.log(d.area_km2)
add("rs_resid_land", "Farmland ownership unexplained by size, urbanisation and province", True,
    "Residual of the share of households owning agricultural land (PSLM 2019-20) on log population, log area "
    "and urban share, with province fixed effects (design B1, without shrines).", "district",
    resid_fe(d, "pslm_hh_own_agri_land", ["lpop", "larea", "urban_share"], "province_code"))

# elections: each district takes the value of the election unit (district group) holding it that year
ep = R / "elections/elections_district_panel.csv"
if ep.exists():
    e = pd.read_csv(ep, keep_default_na=False, na_values=[""])
    e = e[e.assembly.isin(["NA", "national"])]
    rows = []
    for _, r in e.iterrows():
        for code in str(r.district_group).split("+"):
            rows.append(dict(district_code=code, year=r.year, **{c: r[c] for c in
                        ["vs_barelvi", "vs_deobandi", "vs_religious_total", "seatshare_title_strict", "turnout"]}))
    ed = pd.DataFrame(rows)
    for yr in [2018, 2024]:
        s = ed[ed.year == yr].groupby("district_code").vs_barelvi.first()
        add(f"rs_vs_barelvi_{yr}", f"Barelvi parties' vote share, NA {yr}", None,
            f"Vote share of Barelvi parties (TLP, JUP factions, Sunni Tehreek, Sunni Ittehad Council...) in the "
            f"National Assembly election of {yr}, for the election unit containing the district (research/elections/).",
            "district", s)
    s = ed[ed.year == 2002].groupby("district_code").vs_religious_total.first()
    add("rs_vs_religious_2002", "Religious parties' vote share, NA 2002", None,
        "JI, JUI factions, Barelvi parties, MMA and other religious parties, 2002, for the election unit containing "
        "the district.", "district", s)
    s = ed[ed.year >= 1993].groupby("district_code").seatshare_title_strict.mean()
    add("rs_ss_title_strict_mean", "Seats won by spiritual-title candidates, mean 1993-2024", None,
        "Share of the unit's NA seats won by a candidate whose name carries Pir, Makhdoom, Sahibzada, Diwan, "
        "Sajjada, Gaddi Nashin or Pirzada, averaged over 1993-2024. Names are the only evidence: 'Pir' is also a "
        "first name.", "district", s)

# ---------------- settlement history (round 2) ----------------
hh = D / "hex_history.csv"
if hh.exists():
    hist = pd.read_csv(hh, dtype={"h3_id": str}).set_index("h3_id")
    add("rs_built_1975", "Built-up share 1975 (GHSL, observed epoch)", None,
        "Share of the cell built up in 1975, from the JRC's Global Human Settlement Layer R2023A (Landsat, an observed "
        "epoch). Shrine cells were already more built up then: the local premium is old settlement (finding A).",
        "hex", hist.built_1975)
    add("rs_dn_1992", "Night lights 1992 (DMSP, harmonized)", None,
        "Mean DN in 1992, Li et al. (2020) harmonized series (DMSP-OLS; capped at 63).", "hex", hist.dn_1992)

# ---------------- 2024: Form 47 against the revised count ----------------
fp = D / "form47_seats.csv"
if fp.exists():
    f = pd.read_csv(fp)
    rows = []
    for _, r in f.iterrows():
        for code in str(r.district_group).split("+"):
            rows.append(dict(district_code=code, abs_d_margin=r.abs_d_margin, d_valid=r.d_valid,
                             reversal=r.reversal))
    fd = pd.DataFrame(rows).groupby("district_code")
    add("rs_f47_abs_revision", "2024: how far the revision moved the margin (mean per seat)", None,
        "Mean over the seats of the district's election unit of |change in the winner's lead|, revised count minus "
        "Form 47, per 100 Form-47 valid votes (build_form47_panel.py). Form 47 is the result of record.",
        "district", fd.abs_d_margin.mean())
    add("rs_f47_reversal", "2024: a seat whose Form-47 winner lost in the revised count", None,
        "1 if any seat of the district's election unit was won on Form 47 by a candidate who is not first in the "
        "revised count (NA-79, NA-81, NA-154, NA-251, NA-261).", "district", fd.reversal.max())

# only units the viewer has (election units such as "FR:..." Frontier Regions are not map units)
KNOWN = {"hex": set(h.index), "tehsil": set(t.index), "district": set(d.index)}
for u in vals:
    dropped = sorted(set(vals[u]) - KNOWN[u])
    if dropped:
        print(f"{u}: dropped {len(dropped)} ids the map does not have: {dropped[:5]}")
    vals[u] = {k: v for k, v in vals[u].items() if k in KNOWN[u]}

findings = json.loads((R / "findings/findings.json").read_text(encoding="utf-8"))
# every indicator a finding's view names must exist at that unit, or the view is broken
known = {(i["key"], u) for i in inds for u in i["units"]}
bad = [(f["id"], v["label"], k) for f in findings["findings"] for v in f["views"] for k in v["indicators"]
       if k.startswith("rs_") and (k, v["unit"]) not in known]
if bad:
    print("views name research indicators that do not exist at their unit:", bad)
    sys.exit(1)
payload = dict(group=GROUP, indicators=inds, values=vals, findings=findings)
(OUT / "research_payload.json").write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False),
                                           encoding="utf-8")
print(f"{len(inds)} research indicators; values: " + ", ".join(f"{u} {len(v)}" for u, v in vals.items()))
