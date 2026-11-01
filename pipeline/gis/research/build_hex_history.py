"""Hexagon settlement history and growth from the satellite panels, for R2_settlement.do.

Round 2's scan (explore_round2.py) found shrine cells already more built-up in 1975 and brighter in 1992, and
brightening less since. Two cautions shape the variables:
  * the harmonized annual series (Li et al. 2020) is capped at DN 63, so a bright cell cannot register growth;
    growth after 2013 is therefore measured on the VIIRS monthly composites' radiance, which is not capped
    (annual mean of the monthly means, two-year averages 2013-14 and 2023-24 to damp noise), and the DMSP-era
    change 1992->2012 is kept only for cells far below the cap (mean DN < 30 in both years: dmsp_uncapped);
  * GHSL is used at its observed epochs only (1975, 1990, 2000).
Writes stata/data/hex_history.csv (one row per populated hexagon).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent
SAT = R / "satellite"
D = R / "stata" / "data"

hx = pd.read_csv(D / "hex.csv", usecols=["h3_id", "pop_kontur_2023"], dtype={"h3_id": str})
hx = hx[hx.pop_kontur_2023 > 0].set_index("h3_id")

g = pd.read_csv(SAT / "ghsl_hex.csv.gz", dtype={"h3_id": str})
g = g[g.epoch_basis.str.startswith("observed")]
b = g.pivot_table(index="h3_id", columns="epoch", values="built_share")
p = g.pivot_table(index="h3_id", columns="epoch", values="pop_ghs")
out = pd.DataFrame(index=hx.index)
for e in (1975, 1990, 2000):
    out[f"built_{e}"] = b[e]
    out[f"popghs_{e}"] = p[e]

n = pd.read_csv(SAT / "ntl_annual_hex.csv.gz", dtype={"h3_id": str})
n = n[n.main_series == 1].pivot_table(index="h3_id", columns="year", values="ntl_mean")
out["dn_1992"] = n[1992]
out["dn_2012"] = n[2012]
out["dmsp_uncapped"] = ((n[1992] < 30) & (n[2012] < 30)).astype(int)

m = pd.read_csv(SAT / "ntl_monthly_hex.csv.gz", dtype={"h3_id": str})
m["year"] = m.ym.astype(str).str[:4].astype(int)
ya = m.groupby(["h3_id", "year"]).rad_mean.mean().unstack()
out["rad_1314"] = ya[[2013, 2014]].mean(axis=1)
out["rad_2324"] = ya[[2023, 2024]].mean(axis=1)
out["n_months_1314"] = m[m.year.isin([2013, 2014])].groupby("h3_id").size()
out["n_months_2324"] = m[m.year.isin([2023, 2024])].groupby("h3_id").size()

out = out.reset_index()
out.to_csv(D / "hex_history.csv", index=False, lineterminator="\n")

# district level, for H5 (are B1 and D settlement history too?): the same observed epochs and DMSP 1992
gd = pd.read_csv(SAT / "ghsl_district.csv", dtype={"district_code": str})
gd = gd[gd.epoch_basis.str.startswith("observed")]
bd = gd.pivot_table(index="district_code", columns="epoch", values="built_share")
pdd = gd.pivot_table(index="district_code", columns="epoch", values="pop_ghs")
nd = pd.read_csv(SAT / "ntl_annual_district.csv", dtype={"district_code": str})
nd = nd[nd.main_series == 1].pivot_table(index="district_code", columns="year", values="ntl_mean")
dh = pd.DataFrame({"built_1975": bd[1975], "popghs_1975": pdd[1975], "dn_1992": nd[1992], "built_2000": bd[2000]})
dh.reset_index().to_csv(D / "district_history.csv", index=False, lineterminator="\n")
print(len(dh), "districts with history")
ok = out.h3_id.is_unique and out.built_1975.notna().mean() > 0.99 and out.rad_1314.notna().mean() > 0.99
print(len(out), "hexagons;", out[["built_1975", "dn_1992", "rad_1314", "rad_2324"]].describe().round(3).to_string())
print("DMSP-uncapped cells:", int(out.dmsp_uncapped.sum()))
sys.exit(0 if ok else 1)
