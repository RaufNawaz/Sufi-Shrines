"""Strict variants: every judgment layer removed, so each finding can be re-estimated on data taken as published.

Rauf, 31 October 2026, for his thesis: the data must be verifiable, taken as it is, nothing synthetic. Most of
the research already is. Four places in it rest on a judgment (a person's or an LLM agent's), and this script
builds a version of each input without it:

1. Exposure kinds. The main set (archive pins + DOAM) is filtered to in-scope kinds. For 61 of its places the
   verified database takes the kind from the existence check's evidence (an LLM judge quoting web pages), not
   from the source record. Strict: kind from the source record only (the archive's category and site_type, or the
   source's own tradition), so n_strict_* counts every archive + DOAM place whose own record puts it in scope.
2. Election units. Constituencies are mapped to districts by scanning names against the district vocabulary and
   aiwan's published lineage; 56 seats from 1993 on use a hand-coded lineage or alias, and 124 are flagged
   uncertain. Strict: a unit is kept only if none of its seats in any election 1993-2024 is either.
3. Form 47. aiwan's figures were read from scanned forms by a vision model; CSSR's compilation is independent and
   typed. Strict: CSSR's Form-47 winner and runner-up votes against the revised count's first and second, with no
   name matching at all: the change in the leading margin, per 100 Form-47 valid votes (polled - rejected).
4. Auqaf matches. The register-to-place matches are judgments (recorded row by row in auqaf_match_verdicts.tsv, a
   25-of-25 spot check). There is no judgment-free version; strict keeps the matches whose automatic name score is
   1.0 (the candidate generator's own exact-name criterion), as a check that the result does not rest on the
   harder calls.

Writes stata/data/strict_hex.csv, strict_district.csv, strict_units.csv, form47_strict.csv; exits 1 on a failed check.
"""
from __future__ import annotations

import sys
from pathlib import Path

import h3
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent
GIS = R.parent
D = R / "stata" / "data"
fails = []


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        fails.append(name)


IN_SCOPE = {"sufi_shrine_or_saints_tomb", "muslim_tomb_or_shrine", "hindu_temple_or_samadhi",
            "sikh_gurdwara_or_samadhi", "nanakpanthi_udasi_darbar", "jain_temple"}
TRADITION_KIND = {"muslim": "muslim_tomb_or_shrine", "hindu": "hindu_temple_or_samadhi",
                  "sikh": "sikh_gurdwara_or_samadhi", "jain": "jain_temple", "secular": "secular_tomb_or_memorial"}

# ---- 1. exposure with kinds from the source records only ----------------------------------------
pl = pd.read_csv(R / "exposure" / "exposure_places.csv", dtype={"place_id": str})
v = pd.read_csv(GIS / "shrine_sources" / "verified_db" / "shrines_verified.csv", dtype=str).fillna("")
note = v.set_index("place_id").note
pl["kind_from_check"] = pl.place_id.map(note).fillna("").str.contains("kind from the existence check")
pl["kind_strict"] = np.where(pl.kind_from_check, pl.tradition.map(TRADITION_KIND).fillna("unclear"), pl.kind)
# The name rule for Buddhist/Christian sites is mechanical (a word list), so it stays.
pl.loc[pl.kind.eq("buddhist_or_christian_out_of_scope"), "kind_strict"] = "buddhist_or_christian_out_of_scope"
main = pl.sources.fillna("").str.contains(r"(?:^|;\s*)(?:archive|doam)(?:$|;)", regex=True)
ins = pl.kind_strict.isin(IN_SCOPE)
trad = np.where(pl.kind_strict.eq("nanakpanthi_udasi_darbar"), "sikh", pl.tradition)
pl["n_strict_main"] = (main & ins).astype(int)
pl["n_strict_main_muslim"] = (main & ins & (trad == "muslim")).astype(int)
pl["n_strict_main_hindu"] = (main & ins & (trad == "hindu")).astype(int)
pl["n_strict_main_sikh"] = (main & ins & (trad == "sikh")).astype(int)
check("61 main-set places whose kind came from the existence check", int((pl.kind_from_check & main).sum()) > 0,
      f"{int((pl.kind_from_check & main).sum())} of them")
print("main-set Muslim count: as built", int(pl.n_main_muslim.sum()), "| strict", int(pl.n_strict_main_muslim.sum()))
S = ["n_strict_main", "n_strict_main_muslim", "n_strict_main_hindu", "n_strict_main_sikh"]
pl["h3"] = [h3.latlng_to_cell(a, b, 6) for a, b in zip(pl.lat, pl.lon)]
hx = pd.read_csv(D / "hex.csv", usecols=["h3_id"], dtype=str)
hs = pl.groupby("h3")[S].sum().reindex(hx.h3_id).fillna(0).astype(int)
hs.index.name = "h3_id"
hs.reset_index().to_csv(D / "strict_hex.csv", index=False, lineterminator="\n")
dd = pd.read_csv(D / "district.csv", usecols=["district_code"], dtype=str)
ds = pl.groupby("district_code")[S].sum().reindex(dd.district_code).fillna(0).astype(int)
ds.index.name = "district_code"
# Substitutions the provenance audit found (research/provenance/README.md), flagged so a model can drop them:
#   child_<survey>  a district carved out after the survey, given its parent's value by the outcome builder
#   mics_shared     a MICS district estimate that serves more than one atlas district
#   census_pop      1 if the 2023 census gives the district's population (else Kontur's modelled count is used)
OUTC = GIS / "outcomes"
for f, col in [("pslm", "pslm_parent"), ("pslm15", "pslm15_parent"), ("nns", "nns_parent"), ("mpi", "mpi_parent"),
               ("undp_hdi", "hdi_parent"), ("wb_poverty", "wb_parent")]:
    o = pd.read_csv(OUTC / f"outcomes_{f}_district.csv", dtype=str)
    kids = set(o.loc[o[col].notna() & o[col].ne(""), "district_code"])
    ds[f"child_{f}"] = ds.index.isin(kids).astype(int)
mi = pd.read_csv(OUTC / "outcomes_mics_district.csv", dtype=str)
shared = mi[mi.mics_district.notna()].groupby("mics_district").district_code.transform("size") > 1
ds["mics_shared"] = ds.index.isin(set(mi.loc[mi.mics_district.notna()][shared].district_code)).astype(int)
atl = pd.read_csv(GIS / "atlas" / "atlas_district.csv", dtype={"district_code": str}).set_index("district_code")
ds["census_pop"] = atl.pop2023.reindex(ds.index).notna().astype(int)
print("child districts:", {c: int(ds[c].sum()) for c in ds.columns if c.startswith("child_")},
      "| MICS shared:", int(ds.mics_shared.sum()), "| census population:", int(ds.census_pop.sum()), "of", len(ds))
ds.reset_index().to_csv(D / "strict_district.csv", index=False, lineterminator="\n")
at = pd.read_csv(GIS / "atlas" / "atlas_tehsil.csv", dtype={"tehsil_code": str}, usecols=["tehsil_code", "pop2023"])
at["census_pop"] = at.pop2023.notna().astype(int)
at[["tehsil_code", "census_pop"]].to_csv(D / "strict_tehsil.csv", index=False, lineterminator="\n")
print("tehsils with a census population:", int(at.census_pop.sum()), "of", len(at))
check("strict hex counts sum to the places", int(hs.n_strict_main.sum()) == int(pl.loc[pl.h3.isin(hx.h3_id), "n_strict_main"].sum()))

# ---- 2. election units with no hand-coded or uncertain seat ------------------------------------------
cw = pd.read_csv(R / "elections" / "constituency_district_crosswalk.tsv", sep="\t", dtype=str)
cw = cw[(cw.year.astype(int) >= 1993) & cw.assembly.eq("national")]
bad = cw[cw.method.str.contains("manual") | cw.uncertain.eq("1")]
bad_codes = {c for g in bad.district_codes.dropna() for c in g.split("+")}
u = pd.read_csv(D / "elections_units.csv", usecols=["unit"], dtype=str).drop_duplicates()
u["strict"] = u.unit.map(lambda s: int(not (set(s.replace("FR:", "").split("+")) & bad_codes)))
u.to_csv(D / "strict_units.csv", index=False, lineterminator="\n")
print(f"election units: {len(u)}; strict (no manual or uncertain seat 1993-2024): {int(u.strict.sum())}; "
      f"seats flagged {len(bad)}")
check("some units survive the strict rule", u.strict.sum() >= 20, f"{int(u.strict.sum())}")

# ---- 3. Form 47 from CSSR only, no name matching -----------------------------------------------------
x = pd.read_excel(GIS / "sources" / "elections" / "cssr_form47_2024" / "cssr_form47_2024.xlsx", header=None)
x = x[x[1].astype(str).str.match(r"\s*NA\s*-?\s*\d+")].copy()
x["seat"] = "NA-" + x[1].astype(str).str.extract(r"(\d+)")[0]
num = lambda s: pd.to_numeric(s, errors="coerce")
f = pd.DataFrame({"seat": x.seat, "w": num(x[9]), "r": num(x[10]), "polled": num(x[6]), "rejected": num(x[11])})
f = f.dropna(subset=["w", "r", "polled", "rejected"]).set_index("seat")
f["valid"] = f.polled - f.rejected
c = pd.read_csv(R / "elections" / "elections_candidates.csv", low_memory=False)
c = c[(c.year == 2024) & (c.assembly == "national")]
top = c.sort_values("votes", ascending=False).groupby("constituency_number").votes.apply(lambda s: list(s.head(2)) + [np.nan] * (2 - len(s.head(2))))
f["rev1"] = top.reindex(f.index).map(lambda l: l[0])
f["rev2"] = top.reindex(f.index).map(lambda l: l[1])
f["d_lead_strict"] = 100 * ((f.rev1 - f.rev2) - (f.w - f.r)) / f.valid
f["abs_d_lead_strict"] = f.d_lead_strict.abs()
f["d_top2_strict"] = 100 * ((f.rev1 + f.rev2) - (f.w + f.r)) / f.valid
seats = pd.read_csv(D / "form47_seats.csv").set_index("seat")
f = f.join(seats[[k for k in seats.columns if k.startswith("n_") or k in
                  ("province", "district_group", "pop_used", "area_km2", "urban_share", "registered", "turnout_f47",
                   "margin_f47", "seats_in_group", "clean")]], how="inner")
f.reset_index().to_csv(D / "form47_strict.csv", index=False, lineterminator="\n")
check("CSSR-only Form-47 rows", len(f) >= 260, f"{len(f)} seats")
print(f[["d_lead_strict", "abs_d_lead_strict", "d_top2_strict"]].describe().round(3).to_string())

# ---- 4. Auqaf matches with an exact automatic name score ---------------------------------------------
av = pd.read_csv(R / "auqaf" / "auqaf_match_verdicts.tsv", sep="\t", dtype=str)
m = av[av.verdict.eq("match")].copy()
m["score"] = pd.to_numeric(m.score, errors="coerce")
exact = set(m.loc[m.score >= 1.0, "candidate_place_id"])
pl["n_auqaf_exact"] = pl.place_id.isin(exact).astype(int)
ha = pl.groupby("h3").n_auqaf_exact.sum().reindex(hx.h3_id).fillna(0).astype(int)
sh = pd.read_csv(D / "strict_hex.csv", dtype={"h3_id": str})
sh["n_auqaf_exact"] = ha.values
sh.to_csv(D / "strict_hex.csv", index=False, lineterminator="\n")
print(f"Auqaf matches: {m.candidate_place_id.nunique()} places; exact name score: {len(exact)}")
sys.exit(1 if fails else 0)
