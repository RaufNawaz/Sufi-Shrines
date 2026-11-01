"""Write the reviewed colonial -> modern mapping of the 142 gazetteer shrines (Malik and Mirza 2015, App. 1).

Replaces the fuzzy tehsil-name matcher that build_exposure.py used until 31 October 2026. That matcher sent
"Khaipur" (11 shrines) to Khanpur at a score of 0.857 when the 1908 Imperial Gazetteer's Khairpur tahsil is meant,
broke a tie between two modern "Sahiwal" tehsils by an unstable sort, and could not reach Islamabad
(colonial_mapping_README.md). Rauf's standard (31 Oct 2026): spatially verifiable, and a historian would agree.

Each row's assignment, in order of evidence:
  matched_point     the row has a hand-judged `match` to a place of the verified database with a point; the
                    tehsil and district are that point's polygons (spatially verifiable directly)
  hq_tehsil_proxy   the colonial tahsil's headquarters town, placed in today's tehsil (GeoNames / Nominatim point,
                    cited in colonial_mapping_evidence.csv with the Imperial Gazetteer, 1908); a proxy, because
                    the 1908 tahsils were larger than today's
  district_only     only the colonial district is given; its successor district per the Imperial Gazetteer
  ambiguous         the successor district itself cannot be decided (Shahpur with no tahsil: Sargodha or
                    Khushab); excluded from the counts and listed
Reads gazetteer_tehsil_map.csv as it stood before this change (the fuzzy matcher's output, kept for the record as
gazetteer_tehsil_map_fuzzy_2026-10-31.csv), the verified database and exposure_places.csv; writes
gazetteer_mapping_reviewed.csv. Run once; build_exposure.py reads the result.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
old = pd.read_csv(HERE / "gazetteer_tehsil_map_fuzzy_2026-10-31.csv", dtype=str).fillna("")
teh = pd.read_csv(GIS / "atlas" / "atlas_tehsil.csv", dtype=str)[["tehsil_code", "tehsil_name", "district_code"]]
tname = dict(zip(teh.tehsil_code, teh.tehsil_name))
tdist = dict(zip(teh.tehsil_code, teh.district_code))

# matched points: verified-DB places whose colonial_gazetteer cell has "match: row N"
v = pd.read_csv(GIS / "shrine_sources" / "verified_db" / "shrines_verified.csv", dtype=str).fillna("")
pl = pd.read_csv(HERE / "exposure_places.csv", dtype=str).fillna("").set_index("place_id")
pts = {}
for _, r in v[v.colonial_gazetteer.str.contains("match:")].iterrows():
    if r.place_id not in pl.index or not pl.at[r.place_id, "tehsil_code"]:
        continue
    for cell in r.colonial_gazetteer.split(" | "):
        m = re.match(r"match: row (\d+)", cell)
        if m:
            pts.setdefault(m.group(1), set()).add((pl.at[r.place_id, "tehsil_code"], pl.at[r.place_id, "district_code"],
                                                   r.place_id))

EVID = "colonial_mapping_evidence.csv"
UNIT = {  # unit-level corrections and refinements from colonial_mapping_evidence.csv (31 Oct 2026)
    ("Bahawalpur", "Khaipur"): ("PK60304", "corrected: the 1908 Khairpur tahsil (IGI Punjab II p. 345, HQ 29°35'N "
                                           "72°18'E p. 352), not Khanpur; was fuzzy-matched to Khanpur (0.857)"),
    ("Bahawalpur", "Ahmadpur"): ("PK60301", "refined: Ahmadpur East; the 1908 tahsil contains Uch (IGI), and the four "
                                            "matched Uch points agree"),
    ("Bahawalpur", "Allahbad"): ("PK62802", "refined: Liaqatpur, where Allahabad town lies"),
    ("Shahpur", "Sahiwal"): ("PK63203", "pinned: Sahiwal tehsil of Sargodha district (two modern tehsils are named "
                                        "Sahiwal; the other is in Sahiwal district)"),
}
rows = []
for _, r in old.iterrows():
    tc, dc, basis, note = r.tehsil_code, r.district_code, "", ""
    key = (r.colonial_district, r.tehsil_as_written)
    if key in UNIT:
        tc, note = UNIT[key]
        dc = tdist[tc]
    basis = "hq_tehsil_proxy" if tc else "district_only"
    p = pts.get(r.row, set())
    if len({(a, b) for a, b, _ in p}) == 1:
        a, b, ids = next(iter(p))[0], next(iter(p))[1], ",".join(sorted(x[2] for x in p))
        if a != tc:
            note = (note + "; " if note else "") + f"moved from {tc or 'district only'} to the matched point's tehsil"
        tc, dc, basis = a, b, "matched_point"
        note = (note + "; " if note else "") + f"point(s) {ids}"
    elif len(p) > 1:
        note = (note + "; " if note else "") + ("matched points disagree (" + ", ".join(sorted(f"{x[2]}:{x[0]}" for x in p))
                                               + "); headquarters assignment kept")
    if r.colonial_district == "Shahpur" and not r.tehsil_as_written:
        tc, dc, basis = "", "", "ambiguous"
        note = "Shahpur with no tahsil: successor district Sargodha or Khushab cannot be decided; not counted"
    rows.append(dict(row=r.row, colonial_district=r.colonial_district, tehsil_as_written=r.tehsil_as_written,
                     tehsil_code=tc, tehsil_name=tname.get(tc, ""), district_code=dc, basis=basis, note=note,
                     fuzzy_tehsil_code=r.tehsil_code, evidence=EVID))
out = pd.DataFrame(rows)
out.to_csv(HERE / "gazetteer_mapping_reviewed.csv", index=False, lineterminator="\n")
print(out.basis.value_counts().to_dict())
print("changed from the fuzzy matcher:", int((out.tehsil_code != out.fuzzy_tehsil_code).sum()), "rows;",
      "district changed:", int((out.district_code != old.district_code).sum()))
