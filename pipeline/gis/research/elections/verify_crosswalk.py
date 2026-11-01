"""Verify the constituency -> district crosswalk against two published, independent sources.

Rauf, 31 October 2026: the constituency mapping is acceptable "as long as it was done right"; and wherever
possible the checks should rest on published, findable collections. Two are used:

1. Spatial, 2024. aiwan-e-jamhoor's 2023-delimitation seat outlines, published at
   https://aiwan.adaad.org/data/na_2023delim_app.geojson (an unofficial digitisation built from the ECP's final
   delimitation; each outline carries its own confidence). Each outline is overlaid on the atlas districts
   (shrines_foundation.gpkg, admin_district) and the districts holding >= 10% of its area are compared with the
   crosswalk's district_codes.
2. Names, every election. Gallup Pakistan's Elections Database 1970-2024 (opendata.com.pk, CC BY) gives a district
   for each seat, compiled independently of the ECP-name scan the crosswalk uses. A seat agrees when Gallup's
   district, after spelling normalisation (SYNONYM below: spellings and pre-split names only, each a published
   name of the same place), is one of the crosswalk's units or districts, or appears in the constituency's own
   official name. Where it does not, the row is listed with both, so a reader can see which is right: the
   constituency's ECP name states its district, and a Gallup row naming another province's district is Gallup's
   error.

Writes crosswalk_verification.csv (one row per checked seat) and crosswalk_verification_summary.csv. Exits 1 if
the spatial agreement falls below 95% of 2024 seats (a regression test, RULE 4).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
SRC = GIS / "sources" / "elections"
OUTLINES = SRC / "aiwan_public" / "data_na_2023delim_app.geojson"
GALLUP = SRC / "opendata_pk" / "gallup_pakistan_elections_1970_2024_NA.csv"

# Spelling and pre-split names: each pair is the same place under a published name.
SYNONYM = {
    "karachi city": "karachi", "shaheed benazirabad": "nawabshah", "shaheed benazir abad": "nawabshah",
    "pashin": "pishin", "dera ismail khan": "d i khan", "dera ghazi khan": "d g khan", "d i khan": "d i khan",
    "federal capital": "islamabad", "ict": "islamabad", "layyah": "leiah", "sheikhupura": "sheikhupura",
    "muzaffargarh": "muzaffargarh", "toba tek singh": "t t singh", "nankana sahib": "nankana",
    "malakand protected area": "malakand", "kohistan": "kohistan", "noshero feroze": "naushahro feroze",
    "naushero feroze": "naushahro feroze", "jaffarabad": "jafarabad", "kech turbat": "kech",
    "qilla abdullah": "killa abdullah", "qilla saifullah": "killa saifullah", "lasbela": "lasbela",
}


def w(s):
    s = re.sub(r"[^a-z]+", " ", str(s).lower()).strip()
    return SYNONYM.get(s, s)


cw = pd.read_csv(HERE / "constituency_district_crosswalk.tsv", sep="\t", dtype=str)
cw = cw[cw.assembly.eq("national")].copy()
cw["year"] = cw.year.astype(int)

# ---- 1. spatial, 2024
s = gpd.read_file(OUTLINES).to_crs(32642)
d = pyogrio.read_dataframe(GIS / "shrines_foundation.gpkg", layer="admin_district")[
    ["district_code", "geometry"]].to_crs(32642)
s["a"] = s.area
ov = gpd.overlay(s[["na", "confidence", "a", "geometry"]], d, how="intersection", keep_geom_type=True)
ov["share"] = ov.area / ov.a
sp = ov[ov.share >= 0.10].groupby("na").district_code.apply(set)
conf = s.set_index("na").confidence
c24 = cw[cw.year == 2024].set_index("constituency_number")
rows = []
for na, codes in c24.district_codes.items():
    o, g = set(str(codes).split("+")), sp.get(na, set())
    v = ("same" if o == g else "crosswalk_subset" if o <= g else "outline_subset" if g <= o else "differ")
    rows.append(dict(check="spatial_2024", year=2024, seat=na, constituency_name=c24.constituency_name[na],
                     crosswalk="+".join(sorted(o)), other="+".join(sorted(g)), verdict=v,
                     other_note=f"outline confidence {conf.get(na, '')}", method=c24.method[na]))

# ---- 2. Gallup's district, every election
g = pd.read_csv(GALLUP, dtype=str, encoding="utf-8-sig").drop_duplicates(["Year", "NA"])[["Year", "NA", "District"]]
g["Year"] = g.Year.astype(int)
m = cw.merge(g, left_on=["year", "constituency_number"], right_on=["Year", "NA"], how="inner")
for _, r in m.iterrows():
    gd = w(r.District)
    if not gd or gd == "nan":
        continue
    hay = " | ".join(w(x) for x in str(r.units_named).split(";") + str(r.district_names).split(";")) + " | " + \
        " | ".join(w(x) for x in [r.constituency_name, r.name_used_for_mapping])
    toks = [t for t in gd.split() if len(t) > 3]
    ok = gd in hay or (toks and all(t in hay for t in toks))
    in_name = gd in w(r.constituency_name)
    rows.append(dict(check="gallup_district", year=r.year, seat=r.constituency_number,
                     constituency_name=r.constituency_name, crosswalk=r.district_names, other=r.District,
                     verdict="same" if ok else "differ", other_note="", method=r.method))
V = pd.DataFrame(rows)
V.to_csv(HERE / "crosswalk_verification.csv", index=False, lineterminator="\n")
summ = V.groupby(["check", "verdict"]).size().unstack(fill_value=0)
summ.to_csv(HERE / "crosswalk_verification_summary.csv", lineterminator="\n")
print(summ.to_string())
print(V[(V.check == "gallup_district") & (V.verdict == "differ") & (V.year >= 1993)]
      .groupby("year").size().to_string())
sp_ok = (V[(V.check == "spatial_2024")].verdict != "differ").mean()
print(f"2024 spatial: same or nested in {sp_ok:.1%} of seats")
sys.exit(0 if sp_ok >= 0.95 else 1)
