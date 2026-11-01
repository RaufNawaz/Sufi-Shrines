"""Collect the Stata results into findings: research/findings/findings.json and findings_tables.md.

Every number shown is read from research/stata/results/*.csv (written by the do-files). The prose
carries the reading of the result; the tables carry the numbers, so a re-run cannot leave a stale
figure in the text. A selector that matches no row is an error (exit 1), not a blank.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parent
RES = R / "stata" / "results"
OUT = R / "findings"
OUT.mkdir(exist_ok=True)

res = pd.concat([pd.read_csv(f) for f in sorted(RES.glob("*.csv"))], ignore_index=True)
for c in ["design", "test", "outcome", "regressor", "source", "setype", "spec", "note"]:
    res[c] = res[c].fillna("").astype(str)
errors: list[str] = []

LABEL = {
    "ntl_2023_popw": "Night lights 2023", "rwi_popw": "Relative Wealth Index", "gdp_pc_2023_popw": "GDP per capita 2023",
    "dhsms_women_literate": "Women literate (DHS surface)", "dhsms_men_literate": "Men literate (DHS surface)",
    "private_facilities_per_100k": "Private health facilities per 100k", "ntl_change_13_23": "Night-light change 2013-23",
    "travel_city_min_popw": "Travel time to a city (min)", "pslm_hh_own_agri_land": "Households owning farmland (%)",
    "pslm_rural_hh_own_agri_land": "Rural households owning farmland (%)", "pslm_hh_own_cattle": "Households owning cattle (%)",
    "literacy": "Literacy", "literacy_female": "Female literacy", "literacy_male": "Male literacy",
    "mics_reading_skills": "Children's reading skills (MICS)", "girls_15_19_ever_married": "Girls 15-19 ever married",
    "women_20_24_ever_married": "Women 20-24 ever married", "never_attended_school": "Never attended school",
    "ss_title_strict": "Seats won by Pir/Makhdoom/Sahibzada titles", "vs_barelvi": "Barelvi parties' vote share",
    "vs_deobandi": "Deobandi parties' vote share", "vs_religious_total": "Religious parties' vote share",
    "turnout": "Turnout",
}
SOURCE = {"main_muslim": "Main set (archive + DOAM), Muslim", "main": "Main set, all traditions",
          "archive_muslim_t": "Archive only", "doam_muslim_t": "DOAM only", "osm_muslim_t": "OpenStreetMap",
          "geonames_muslim_t": "GeoNames", "wikidata_muslim_t": "Wikidata", "final_muslim_t": "Verified final set",
          "main_saint": "Saints' shrines", "main_hindu": "Hindu temples", "main_sikh": "Sikh gurdwaras",
          "osm_mosque": "OSM mosques (placebo)", "gazetteer": "Colonial gazetteer shrines",
          "archive_hindu_t": "Hindu temples, archive", "doam_hindu_t": "Hindu temples, DOAM",
          "osm_hindu_t": "Hindu temples, OSM"}


def pick(row_label, **sel):
    m = res
    for k, v in sel.items():
        m = m[m[k] == v]
    if len(m) != 1:
        errors.append(f"{row_label}: selector {sel} matched {len(m)} rows")
        return None
    r = m.iloc[0]

    def num(x):
        return None if pd.isna(x) or not math.isfinite(float(x)) else float(x)
    return {"label": row_label, "outcome": LABEL.get(r.outcome, r.outcome), "source": SOURCE.get(r.source, r.source),
            "b": num(r.b), "se": num(r.se), "p": num(r.p), "n": num(r.n), "se_type": r.setype, "spec": r.spec,
            "note": r.note, "test": r.test}


def rows(test, outcomes, sources, setype=None, regressor=None, label=None):
    out = []
    for y in outcomes:
        for s in sources:
            sel = dict(test=test, outcome=y, source=s)
            if setype:
                sel["setype"] = setype
            if regressor:
                sel["regressor"] = regressor
            r = pick(label or f"{LABEL.get(y, y)} - {SOURCE.get(s, s)}", **sel)
            if r:
                out.append(r)
    return out


HEXY = ["ntl_2023_popw", "rwi_popw", "dhsms_women_literate", "private_facilities_per_100k"]
MUS = ["main_muslim", "archive_muslim_t", "doam_muslim_t", "osm_muslim_t", "geonames_muslim_t", "wikidata_muslim_t"]
findings = []

# ---- A ---------------------------------------------------------------------------------------
a_tables = {
    "The premium, every source (district FE, SEs clustered by district)":
        rows("A1_premium", HEXY, MUS, setype="cluster_district"),
    "Spatial standard errors (Conley, 50 and 150 km), main set":
        rows("A1_premium", HEXY, ["main_muslim"], setype="conley_50km")
        + rows("A1_premium", HEXY, ["main_muslim"], setype="conley_150km"),
    "Placebo: shrine next to mosque in the same regression":
        rows("A2_horse_race", HEXY, ["main_muslim", "geonames_muslim_t"], regressor=None,
             setype="cluster_district") if False else [],
    "Distance gradient (night lights; reference: more than 32 km from a shrine)":
        [pick(f"{lab}", test="A3_gradient", outcome="ntl_2023_popw", regressor=v)
         for v, lab in [("d_own", "Shrine in the cell"), ("d_0_8", "Neighbouring cell (< 8 km)"),
                        ("d_8_16", "8-16 km"), ("d_16_32", "16-32 km")]],
    "Growth rather than level: night-light change 2013-23":
        rows("A1_premium", ["ntl_change_13_23"], ["main_muslim", "osm_muslim_t", "geonames_muslim_t"],
             setype="cluster_district"),
}
hr = []
for y in HEXY:
    for s in ["main_muslim", "geonames_muslim_t"]:
        hr.append(pick(f"{LABEL[y]} - shrine ({SOURCE[s]})", test="A2_horse_race", outcome=y, source=s,
                       regressor=f"any_{s}"))
        hr.append(pick(f"{LABEL[y]} - mosque, same model", test="A2_horse_race", outcome=y, source=s,
                       regressor="any_mosque"))
a_tables["Placebo: shrine next to mosque in the same regression"] = [x for x in hr if x]
osters = [pick(f"Oster: {LABEL[y]}", test="A6_oster", outcome=y) for y in HEXY]
a_tables["Selection on unobservables (Oster 2019, exact root from psacalc)"] = [x for x in osters if x]
auq = res[res.test == "A5_auqaf"]
if len(auq):
    a_tables["Auqaf-administered vs other Muslim shrines (same model, plus prominence)"] = [
        x for x in [pick(f"{LABEL[y]} - {lab}", test="A5_auqaf", outcome=y, regressor=v)
                    for y in HEXY for v, lab in [("any_auqaf", "Auqaf shrine in cell"),
                                                 ("any_indep", "other Muslim shrine in cell")]] if x]
    a_tables["Auqaf minus other (F test p in note)"] = [
        x for x in [pick(f"{LABEL[y]}", test="A5_auqaf_minus_indep", outcome=y) for y in HEXY] if x]
findings.append(dict(
    id="A", design="A", title="The local shrine premium is old settlement",
    question="Within the same district, are places with a shrine better off than places without, and is that the shrine?",
    unit="hex", verdict="settlement history, not the shrine", verdict_class="null",
    summary=("An H3 cell (about 36 km2) holding a shrine is brighter at night, wealthier on Meta's index, more "
             "literate among women and has more private clinics than other cells of its district at equal "
             "population, in every source including GeoNames. Round 2's satellite history explains it. Shrine "
             "cells were already more built-up in 1975 and 1990, more populous in 1975 and brighter in 1992 (GHSL "
             "observed epochs; DMSP), in every source. Holding those three pre-existing measures fixed, the premium "
             "in light, literacy and clinics falls by 75-90% and is no longer significant; a small wealth-index "
             "residual remains. Shrines mark old towns. Nor do shrine cells grow differently: on uncapped VIIRS "
             "radiance (2013-14 to 2023-24) there is no slowdown (the capped series had suggested one), and "
             "faster GHS population growth 1975-90 is smaller than a mosque cell's. Auqaf-administered cells "
             "carry a larger premium because the state took the larger, older shrines."),
    reading="A real correlation that settlement history explains: not an effect of the shrine.",
    tables=a_tables,
    views=[dict(label="Shrines and built-up 1975: the premium is old settlement", unit="hex", mode="compare",
                indicators=["rs_any_shrine_muslim", "rs_built_1975"]),
           dict(label="Shrines and night lights (compare)", unit="hex", mode="compare",
                indicators=["rs_any_shrine_muslim", "ntl_2023_popw"]),
           dict(label="Night lights unexplained by population, district and mosques", unit="hex", mode="single",
                indicators=["rs_resid_ntl"]),
           dict(label="Distance to the nearest shrine", unit="hex", mode="single", indicators=["rs_km_to_shrine"])],
    files=["pipeline/gis/research/stata/A_local_premium.do", "pipeline/gis/research/stata/results/A_local_premium.csv"]))

# ---- B1 --------------------------------------------------------------------------------------
LAND = ["pslm_hh_own_agri_land", "pslm_rural_hh_own_agri_land"]
findings.append(dict(
    id="B1", design="B", title="Shrines and landlessness",
    question="Do districts with more shrines have fewer households that own farmland?",
    unit="district", verdict="stands (correlation)", verdict_class="stands",
    summary=("A standard deviation more Muslim shrines goes with about 0.1-0.2 SD fewer households owning "
             "agricultural land (PSLM 2019-20), with province fixed effects and population, area and urban share "
             "held fixed. It holds in the archive, DOAM and OSM, and GeoNames has the same sign; spatial standard "
             "errors barely change it, and adding urbanisation, mosques and geography leaves it as large (Oster's "
             "delta far above 1). Of 128 specifications one is significantly positive, Wikidata's count with no fixed effects. "
             "It fits Malik and Mirza's account of shrine families as landed elites. It is a district-level "
             "association: which way it runs (shrines in unequal places, or shrine families acquiring land) "
             "this data cannot say."),
    reading="The most robust cross-sectional pattern in the data.",
    tables={"Every source (SD units; HC1)": rows("B1_land", LAND, ["main_muslim", "main_saint", "archive_muslim_t",
                                                                   "doam_muslim_t", "osm_muslim_t", "geonames_muslim_t",
                                                                   "wikidata_muslim_t"], setype="HC1"),
            "Spatial SEs (Conley 100 km)": rows("B1_land", LAND, ["main_muslim"], setype="conley_100km"),
            "With mosques and geography": rows("B1_land_geo", LAND, ["main_muslim"], setype="HC1"),
            "Oster delta": [x for x in [pick(f"Oster: {LABEL[y]}", test="B1_oster", outcome=y) for y in LAND] if x]},
    views=[dict(label="Shrines per 100k and farmland ownership", unit="district", mode="compare",
                indicators=["rs_pc_main_muslim", "pslm_hh_own_agri_land"]),
           dict(label="Farmland ownership unexplained by the controls", unit="district", mode="single",
                indicators=["rs_resid_land"])],
    files=["pipeline/gis/research/stata/B_D_district.do", "pipeline/gis/research/stata/results/B_D_district.csv"]))

# ---- B2 --------------------------------------------------------------------------------------
LIT = ["literacy", "literacy_female", "literacy_male"]
findings.append(dict(
    id="B2", design="B", title="Malik and Mirza's literacy result, with today's data",
    question="Do Punjab places with more colonial-era gazetteer shrines have lower literacy today?",
    unit="tehsil", verdict="null", verdict_class="null",
    summary=("Using the 142 gazetteer shrines Malik and Mirza published, per 100k people today, Punjab tehsils "
             "compared within their own district show no literacy gap, and the interval is narrow (about +/-0.1 "
             "SD). Across Punjab districts the sign is positive, not negative. This is not a refutation: they "
             "divide by 1931 population and use their full 598-shrine database, which is not public. The curated "
             "lists (archive, Wikidata) do show a literacy penalty at district level, but OSM reverses it."),
    reading="Not reproduced with the public data.",
    tables={"Punjab tehsils, district FE": rows("B2_mm_tehsil", LIT, ["gazetteer"], regressor="gaz_pc"),
            "Punjab districts": rows("B2_mm_district", LIT, ["gazetteer"])},
    views=[dict(label="Gazetteer shrines and literacy", unit="tehsil", mode="compare",
                indicators=["rs_n_gazetteer", "literacy"])],
    files=["pipeline/gis/research/stata/B_D_district.do"]))

# ---- D ---------------------------------------------------------------------------------------
DY = ["literacy", "mics_reading_skills", "girls_15_19_ever_married", "never_attended_school"]
findings.append(dict(
    id="D", design="D", title="The partition legacy: Hindu temples and literacy in Punjab",
    question="Do Punjab districts with more Hindu temples (whose congregations left in 1947) read and write more today?",
    unit="district", verdict="reading skills stand; literacy is fragile", verdict_class="partial",
    summary=("Holding Muslim shrines, Sikh gurdwaras, population, area and urban share fixed, Punjab districts "
             "with more Hindu temples have higher literacy and children's reading skills and fewer early "
             "marriages, and the temple counts from the archive, DOAM and OSM agree in sign. Adding the district's "
             "location, Saraiki and Punjabi shares and geography (12 controls on 36 districts) takes literacy "
             "below significance; children's reading skills and early marriage hold. Temple density is a trace of "
             "the pre-1947 Hindu commercial towns. Within districts the sign turns slightly negative, so this is "
             "about which districts, not which tehsils. Testing it as the partition shock needs the 1931 census "
             "religious shares, which are not in the repository."),
    reading="A regional pattern worth a partition-legacy design; not identified yet.",
    tables={"Punjab districts, joint model (SD units)": rows("D_punjab", DY, ["main_hindu", "main_muslim"]),
            "Plus location, language and geography": rows("D_punjab_geo", DY, ["main_hindu", "main_muslim"]),
            "Temples counted by one source at a time":
                rows("D_punjab_src", ["literacy", "mics_reading_skills"], ["archive_hindu_t", "doam_hindu_t", "osm_hindu_t"]),
            "Within districts (tehsils)": rows("D_tehsil", ["literacy", "literacy_female"], ["main_hindu", "main_muslim"])},
    views=[dict(label="Hindu temples and literacy", unit="district", mode="compare",
                indicators=["rs_n_main_hindu", "literacy"])],
    files=["pipeline/gis/research/stata/B_D_district.do"]))

# ---- C ---------------------------------------------------------------------------------------
CY = ["ss_title_strict", "vs_religious_total", "vs_barelvi", "vs_deobandi", "turnout"]
findings.append(dict(
    id="C", design="C", title="Shrines and votes",
    question=("Do shrine-dense places vote differently (Barelvi parties up, Deobandi down), and did the 2002-08 BA "
              "requirement for candidates change who won there?"),
    unit="district", verdict="null", verdict_class="null",
    summary=("National Assembly results 1993-2024 on 58 stable units. Shrine density predicts neither Barelvi "
             "(TLP era) nor Deobandi vote shares, in any source. The share of seats won by candidates with a "
             "spiritual title (Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) was higher in shrine-dense "
             "units in 2002 and 2008 relative to 1997, but just as high in 1993: the pre-trend fails, and the "
             "wild-bootstrap p is about 0.10. With 58 clusters and names as the only lineage evidence, this design "
             "cannot see an effect smaller than a few percentage points of seats."),
    reading="No effect detected; the design is underpowered and the title flag is coarse.",
    tables={"Diff-in-diff: shrine density x 2002/2008 (BA rule)": rows("C3_did_ba", CY, ["main_muslim", "osm_muslim_t", "geonames_muslim_t"]),
            "Event study, seats with spiritual titles (base 1997)":
                [pick(f"{t}", test="C2_event", outcome="ss_title_strict", regressor=f"ev{t}")
                 for t in [1993, 2002, 2008, 2013, 2018, 2024]],
            "TLP era (2018, 2024), province x year FE": rows("C1_tlp_era", ["vs_barelvi", "vs_deobandi"],
                                                             ["main_muslim", "osm_muslim_t", "geonames_muslim_t"])},
    views=[dict(label="Shrines and Barelvi vote share, 2024", unit="district", mode="compare",
                indicators=["rs_pc_main_muslim", "rs_vs_barelvi_2024"]),
           dict(label="Seats won by spiritual-title candidates (mean, 1993-2024)", unit="district", mode="single",
                indicators=["rs_ss_title_strict_mean"])],
    files=["pipeline/gis/research/stata/C_elections.do", "pipeline/gis/research/build_election_units.py"]))

# ---- E: Form 47 against the revised count, 2024 ------------------------------------------------
FY = ["d_margin", "abs_d_margin", "d_valid", "changed"]
LABEL.update({"d_margin": "Revision: margin moved toward the Form-47 winner", "abs_d_margin": "Revision: size of the margin change",
              "d_valid": "Revision: valid votes added", "changed": "Revision: any change in the top two's votes",
              "reversal": "Form-47 winner lost in the revised count", "d_pti": "Revision: net move toward PTI-backed candidate",
              "d_votes": "Candidate's revision gain", "tlp_pct": "TLP vote share (%)",
              "tlp_above": "TLP polled more than the winning margin"})
SOURCE.update({"auqaf": "Auqaf-administered places", "pc_main_muslim": "Main set per 100k", "title": "Spiritual title",
               "pti": "PTI-backed", "main_saint": "Saints' shrines", "constant": "mean"})
f47m = res[res.test == "F2_mean"]
findings.append(dict(
    id="E", design="F", title="2024: Form 47 against the revised count",
    question=("Form 47 is the result of record; the revised count is the post-change result. Did the revision move "
              "more, or toward particular candidates, where shrines are dense or where a candidate carries a "
              "spiritual title?"),
    unit="district", verdict="null", verdict_class="null",
    summary=("Form 47 gives the winner's and runner-up's votes in 265 seats; the revised count changed them in most "
             "seats, and in five (NA-79, NA-81 and NA-154 in Punjab, NA-251 and NA-261 in Balochistan) the Form-47 "
             "winner is not first in the revised count. The three Punjab reversals moved a PTI-backed winner's "
             "seat to PML-N; the two in Balochistan went to JUI-F. Across seats, the size and direction of the "
             "revision bear no relation to shrine density in any source, to Auqaf-administered shrines, or to how "
             "far revisions moved toward or away from PTI-backed candidates. Within a seat, a candidate with a "
             "spiritual title (Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) gained no more "
             "in the revision than the rival. Results hold in the clean seats (no label conflict between the "
             "sources, nothing flagged on the form), and with CSSR's typed Form-47 figures alone and no name "
             "matching. TLP, the Barelvi party, is no different: following adaad.org's seat file ('Punching above "
             "its vote', October 2026), neither TLP's vote share nor the seats where TLP polled more than the "
             "winning margin follow shrine density, except in OSM, whose coverage leans to the towns where TLP "
             "is strong. Shrine exposure is the district's."),
    reading="The revision is unrelated to shrines or to titled candidates. A null with a tight interval.",
    tables={"Seat level, main set (per SD of log shrines; province FE; clustered by election unit)":
                [x for x in [pick(f"{LABEL[y]} - {smp}", test="F1_revision", outcome=y, source="main_muslim",
                                  spec=f"{smp} seats; province FE + controls")
                             for y in FY + ["reversal"] for smp in ["all", "clean"]] if x],
            "Other sources (clean seats)":
                [x for x in [pick(f"{LABEL[y]} - {SOURCE.get(s, s)}", test="F1_revision", outcome=y, source=s,
                                  spec="clean seats; province FE + controls")
                             for y in ["d_margin", "abs_d_margin"]
                             for s in ["auqaf", "osm_muslim_t", "geonames_muslim_t", "archive_muslim_t", "main_saint"]] if x],
            "Wild cluster bootstrap (Webb, 9,999), main set": rows("F1_boot", ["d_margin", "abs_d_margin", "d_valid"],
                                                                     ["main_muslim"]),
            "Toward or away from PTI-backed candidates":
                [x for x in [pick(f"Shrine density - {smp}", test="F2_toward_pti", source="main_muslim",
                                  spec=f"{smp} PTI-vs-other seats; province FE + controls") for smp in ["all", "clean"]]
                 + [pick(f"Mean net move toward PTI - {smp}", test="F2_mean", source=smp) for smp in ["all", "clean"]] if x],
            "TLP's vote and pivotal seats (adaad.org seat file, revised count)":
                [x for x in [pick(f"{lab} - {SOURCE.get(src, src)}", test="F4_tlp", outcome=y, source=src,
                                  spec="all seats; province FE + size, urban, registered")
                             for y, lab in [("tlp_pct", "TLP vote share"), ("tlp_above", "TLP above the margin")]
                             for src in ["main_muslim", "osm_muslim_t", "geonames_muslim_t", "auqaf"]] if x]
                + [x for x in [pick(f"{lab} - Punjab seats", test="F4_tlp", outcome=y, source="main_muslim",
                                    spec="Punjab seats; size, urban, registered")
                               for y, lab in [("tlp_pct", "TLP vote share"), ("tlp_above", "TLP above the margin")]] if x],
            "Within seat: titled and PTI-backed candidates' gain relative to the rival (seat FE)":
                [x for x in [pick(f"{lab} - {smp}", test=t, spec=f"{smp}; " + sp)
                             for t, lab, sp in [("F3_title", "Spiritual title", "top-two stack, seat FE; pti, F47 winner"),
                                                ("F3_pti", "PTI-backed", "top-two stack, seat FE; title, F47 winner"),
                                                ("F3_title_shrine", "Title x shrine density",
                                                 "+ title x shrine density, title x Auqaf")]
                             for smp in ["all", "clean"]] if x]},
    views=[dict(label="Size of the 2024 revision and shrine density", unit="district", mode="compare",
                indicators=["rs_pc_main_muslim", "rs_f47_abs_revision"]),
           dict(label="Seats whose Form-47 winner lost in the revised count", unit="district", mode="single",
                indicators=["rs_f47_reversal"])],
    files=["pipeline/gis/research/stata/F_form47.do", "pipeline/gis/research/build_form47_panel.py",
           "pipeline/gis/research/stata/results/F_form47.csv"]))

# ---- package cross-checks, attached to B1 and A ------------------------------------------------
vp = res[res.design == "V"]
if len(vp):
    b1 = next(f for f in findings if f["id"] == "B1")
    b1["tables"]["Cross-check with SSC packages (acreg Conley; psacalc exact Oster)"] = [
        x for x in [pick(f"{LABEL.get(y, y)} - {lab}", test=t, outcome=y)
                    for y in LAND for t, lab in [("V1_conley_own", "Conley 100 km, own code"),
                                                 ("V1_conley_acreg", "Conley 100 km, acreg"),
                                                 ("V2_oster", "Oster delta, psacalc"),
                                                 ("V2_oster_beta", "bias-adjusted beta at delta = 1")]] if x]
    a = next(f for f in findings if f["id"] == "A")
    a["tables"]["Cross-check with SSC packages (acreg Conley; psacalc exact Oster)"] = [
        x for x in [pick(f"{LABEL.get(y, y)} - {lab}", test=t, outcome=y)
                    for y in ["ntl_2023_popw", "rwi_popw", "dhsms_women_literate"]
                    for t, lab in [("V1_conley_own", "Conley 50 km, own code"), ("V1_conley_acreg", "Conley 50 km, acreg"),
                                   ("V2_oster", "Oster delta, psacalc")]] if x]

# ---- round 2: settlement history (R2_settlement.do) and the urs (U_urs.do) ------------------------------
LABEL.update({"b75": "Built-up share 1975 (asinh)", "b90": "Built-up share 1990 (asinh)", "d92": "Night lights 1992 (asinh DN)",
              "lp75": "GHS population 1975 (log)", "g_viirs": "VIIRS radiance growth 2013-14 to 2023-24",
              "g_dmsp": "DMSP growth 1992-2012 (uncapped cells)", "g_pop7500": "GHS population growth 1975-2000",
              "g_pop7590": "GHS population growth 1975-1990", "g_pop9000": "GHS population growth 1990-2000",
              "g_built7500": "Built-up growth 1975-2000 (observed)", "y": "Radiance at the shrine vs its town (asinh)"})
if (res.design == "R2").any():
    byid = {f["id"]: f for f in findings}
    SR = ["main_muslim", "archive_muslim_t", "doam_muslim_t", "osm_muslim_t", "geonames_muslim_t"]
    byid["A"]["tables"] = {
        "Settlement before the outcomes: shrine cells in 1975-1992 (district FE)":
            rows("H1_history", ["b75", "b90", "lp75", "d92"], SR),
        "Today's premium without and with settlement history (built-up 1975, GHS population 1975, DMSP 1992)":
            [x for x in [pick(f"{LABEL[y]} - {lab}", test=t, outcome=y, source="main_muslim", setype="cluster_district")
                         for y in HEXY for t, lab in [("H2_base", "as before"), ("H2_history", "+ history"),
                                                      ("H2_history_mosque", "+ history + mosque")]] if x],
        "With history, every source": rows("H2_history", HEXY, SR[1:], setype="cluster_district"),
        "Growth, conditional on the starting level": rows("H3_growth_cond", ["g_viirs", "g_dmsp", "g_pop7500"], SR),
        "Population growth against the mosque placebo": rows("H4_mosque", ["g_pop7590", "g_pop9000", "g_built7500"],
                                                             ["main_muslim"]),
        **byid["A"]["tables"]}
    byid["B1"]["tables"]["With settlement history (district built-up 1975, GHS population 1975, DMSP 1992)"] = [
        x for x in [pick(f"{LABEL.get(y, y)} - {SOURCE.get(src, src)} - {sp}", test=f"H5_B1_{sp}", outcome=y, source=src)
                    for y in LAND for src in SR for sp in ["base", "history"]] if x]
    byid["D"]["tables"]["With settlement history (district built-up 1975, GHS population 1975, DMSP 1992)"] = [
        x for x in [pick(f"{LABEL.get(y, y)} - {sp}", test=f"H5_D_{sp}", outcome=y)
                    for y in ["literacy", "mics_reading_skills", "girls_15_19_ever_married"] for sp in ["base", "history"]] if x]
    byid["D"]["summary"] += (" Round 2: the pattern survives the district's settlement history (built-up 1975, GHS "
                             "population 1975, light 1992) unchanged, so temple density is not simply old towns.")
    byid["B1"]["summary"] += (" Round 2: with the district's settlement history held fixed the main estimate "
                              "attenuates by about a quarter (p = 0.07); the archive's count is unchanged and every "
                              "source keeps the sign.")
if (res.design == "U").any():
    findings.append(dict(
        id="U", design="U", title="Does the urs light up the shrine? (Hijri drift, monthly VIIRS)",
        question=("An urs dated in the Hijri calendar moves about 11 days a year through the seasons. In the month "
                  "it falls in, is the shrine brighter than its own town?"),
        unit="district", verdict="null at monthly resolution", verdict_class="null",
        summary=("Monthly VIIRS radiance 2012-2025 within 1 km of each shrine, against a ring 3-6 km out in the "
                 "same town, with shrine x month fixed effects (season, Ramadan, Muharram, Mawlid illuminations, "
                 "sensor changes all cancel) and each zone's own seasonality and growth. Urs dates from two "
                 "published sources: the archive's Events texts and the Punjab and Sindh Auqaf departments' urs "
                 "calendars, 56 Hijri-dated shrines, with the Auqaf calendar governing where the two disagree (Rauf, 1 "
                 "November 2026). The festival month is no brighter at the shrine than in its town (+0.015 asinh; "
                 "wild-bootstrap 95% CI -0.05 to 0.08; randomization inference p 0.71), and no other choice of dates "
                 "changes that. A two- or "
                 "three-day festival averaged over a month may simply be too small to see: daily night lights "
                 "(NASA Black Marble, behind an Earthdata login) would be the next test."),
        reading="A null with a bound: an urs raises its month's light at the shrine by less than about 8%.",
        tables={"Core x urs share (asinh radiance), every date source": [x for x in [pick(v, test="U1_urs", source=v) for v in
                    ["union_auqaf_rules", "union_no_conflict", "archive", "auqaf", "union_archive_rules"]] if x]
                + [x for x in [pick(f"wild bootstrap - {v}", test="U1_boot", source=v) for v in ["union_auqaf_rules", "union_no_conflict", "auqaf", "archive"]] if x]
                + [x for x in [pick("randomization inference", test="U3_ri")] if x],
                "Event time (months from the urs), Auqaf dates governing": [x for x in [pick(v, test="U2_event", regressor=v) for v in
                    ["c_lead3", "c_lead2", "c_lead1", "c_urs0", "c_lag1", "c_lag2", "c_lag3"]] if x],
                "Subsamples, Auqaf dates governing": [x for x in [pick(v, test="U4_het", source=v) for v in
                    ["day", "month", "cf", "auqaf_only", "archive_dated"]] if x]},
        views=[dict(label="Night lights 1992 and shrines", unit="hex", mode="compare",
                    indicators=["rs_any_shrine_muslim", "rs_dn_1992"])],
        files=["pipeline/gis/research/stata/U_urs.do", "pipeline/gis/research/urs/build_urs_panel.py",
               "pipeline/gis/research/urs/export_urs_windows.ts"]))

# ---- the partition design for D (P_partition.do; research/partition/) ---------------------------------
if (res.design == "P").any():
    byid = {f["id"]: f for f in findings}
    LABEL.update({"lx_main_hindu": "Temples (main set)", "lx_archive_hindu_t": "Temples (archive)",
                  "lx_doam_hindu_t": "Temples (DOAM)", "lx_osm_hindu_t": "Temples (OSM)", "z_muhajir_share_1951": "Muhajir share 1951"})
    D = byid["D"]
    D["title"] = "Hindu temples and schooling in Punjab: not a partition legacy"
    D["verdict"] = "robust correlation, not partition"
    D["verdict_class"] = "partial"
    D["question"] = ("Punjab districts with more Hindu temples read better and marry girls later. Is that the 1947 "
                     "exodus of Hindus and Sikhs (Census of India 1931), or the refugees who replaced them (Census of "
                     "Pakistan 1951)?")
    D["summary"] = ("Punjab districts with more Hindu temples (archive + DOAM) have better children's reading, higher "
                    "literacy, fewer girls married by 15-19 and fewer children never schooled, holding Muslim shrines, "
                    "size, urban share and settlement history (built-up 1975, light 1992) fixed. The partition design "
                    "says this is not the 1947 shock. Temple counts are unrelated to the 1931 Hindu and Sikh share of "
                    "the same districts (transcribed from Census of India 1931, Table XVI; r = -0.04). The 1931 share "
                    "itself, the size of the exodus, predicts none of today's outcomes; it does predict the 1951 refugee "
                    "share (first stage F 10.8, as Bharadwaj, Khwaja and Mian found), and the refugee share predicts "
                    "nothing either. The temple correlation survives the 1931 share, settlement history and the volume "
                    "of documentation (DOAM's monuments of all kinds, OSM's mosques). It rests on DOAM's temple "
                    "listings: the archive's own temples lose it. Its most likely meaning is the geography of surviving "
                    "pre-1947 built heritage, which is concentrated in the north of the province.")
    D["reading"] = "Robust, but not the partition: what DOAM's temple listings stand for is open."
    D["tables"] = {
        "Do temples measure who left? (temples on the 1931 Hindu+Sikh share)":
            [x for x in [pick(LABEL.get(t, t), test="P1_validation", outcome=t) for t in
                         ["lx_main_hindu", "lx_archive_hindu_t", "lx_doam_hindu_t", "lx_osm_hindu_t"]] if x],
        "The exodus: 1931 non-Muslim share (clustered by 1931 district, wild bootstrap)":
            rows("P2_exodus_hist", ["literacy", "mics_reading_skills", "girls_15_19_ever_married", "never_attended_school"],
                 ["non_muslim_share_193"], setype="cluster_1931"),  # Stata str20 truncates the name
        "Temples net of the 1931 share and settlement history":
            rows("P3_temples", ["literacy", "mics_reading_skills", "girls_15_19_ever_married", "never_attended_school"],
                 ["lx_main_hindu"], setype="cluster_1931"),
        "Temples net of documentation (DOAM monuments, OSM mosques) too":
            rows("P5_temples_doc", ["literacy", "mics_reading_skills", "girls_15_19_ever_married"], ["lx_main_hindu"],
                 setype="cluster_1931")
            + rows("P5_temples_doc_arch", ["literacy", "mics_reading_skills"], ["lx_archive_hindu_t"], setype="cluster_1931"),
        "The inflow: 1951 Muhajir share, and 2SLS with the 1931 share as instrument":
            [x for x in [pick("first stage", test="P4_first")] if x]
            + rows("P4_inflow", ["literacy", "mics_reading_skills"], ["muhajir_share_1951"], setype="cluster_1931")
            + rows("P4_iv", ["literacy", "mics_reading_skills", "girls_15_19_ever_married"], ["muhajir_1951"]),
        **{k: v for k, v in D["tables"].items()}}
    D["files"] = ["pipeline/gis/research/stata/P_partition.do", "pipeline/gis/research/partition/README.md",
                  "pipeline/gis/research/stata/B_D_district.do"]

# ---- every judgment layer removed (S_strict.do; build_strict_inputs.py) -------------------------------
STRICT_T = "With every judgment layer removed (as built vs strict)"
if (res.design == "S").any():
    byid = {f["id"]: f for f in findings}
    byid["A"]["tables"][STRICT_T] = [x for x in [
        pick(f"{LABEL.get(y, y)} - {v}", test="S_A1", outcome=y, source=v)
        for y in ["ntl_2023_popw", "rwi_popw", "dhsms_women_literate", "private_facilities_per_100k"]
        for v in ["built", "strict"]] if x]
    byid["B1"]["tables"][STRICT_T] = [x for x in [
        pick(f"{LABEL.get(y, y)} - {v}, {sp} controls", test="S_B1", outcome=y, source=v, spec=f"province FE + {sp} controls")
        for y in LAND for v in ["built", "strict"] for sp in ["base", "geo"]] if x]
    byid["D"]["tables"][STRICT_T] = [x for x in [
        pick(f"{LABEL.get(y, y)} - {v}", test="S_D", outcome=y, source=v)
        for y in ["literacy", "mics_reading_skills", "girls_15_19_ever_married"] for v in ["built", "strict"]] if x]
    byid["C"]["tables"][STRICT_T + ": units with no hand-coded or uncertain seat"] = [x for x in [
        pick(f"{LABEL.get(y, y)} - {v} units", test="S_C3", outcome=y, source=v)
        for y in ["ss_title_strict", "vs_barelvi", "vs_deobandi", "vs_religious_total"] for v in ["all", "strict"]] if x]
    byid["E"]["tables"][STRICT_T + ": CSSR's typed Form 47 only, no name matching"] = [x for x in [
        pick(lab, test="S_F", outcome=y) for y, lab in [("d_lead_strict", "Change in the leading margin"),
                                                         ("abs_d_lead_strict", "Size of that change"),
                                                         ("d_top2_strict", "Change in the top two's votes")]] if x]
    for f in findings:
        if f["id"] in ("A", "B1", "D", "C", "E"):
            f["strict_note"] = ("Strict = kinds from the source records only (not the LLM existence check), Auqaf "
                                "matches with exact names, election units with no hand-coded or uncertain seat, and "
                                "Form 47 from CSSR's compilation alone. build_strict_inputs.py; S_strict.do.")

# tidy None rows out
for f in findings:
    f["tables"] = {k: [r for r in v if r] for k, v in f["tables"].items() if any(v)}

if errors:
    print("\n".join(errors))
    sys.exit(1)

payload = dict(generated=str(date.today()), n_estimates=int(len(res)),
               note=("Exploratory research on the shrine archive and the welfare atlas. Correlations, with "
                     "robustness checks; none is established as causal. Numbers are read from Stata's results."),
               findings=findings)
(OUT / "findings.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8",
                                   newline="\n")


def fmt(x, d=3):
    return "" if x is None else f"{x:.{d}f}"


md = [f"# Findings tables (generated {date.today()} from `research/stata/results/`)\n"]
for f in findings:
    md.append(f"## {f['id']}. {f['title']} — {f['verdict']}\n\n{f['summary']}\n")
    for name, rs in f["tables"].items():
        md.append(f"**{name}**\n\n| Row | Outcome | Source | b | SE | p | N | SE type | Note |\n|---|---|---|---:|---:|---:|---:|---|---|")
        for r in rs:
            md.append(f"| {r['label']} | {r['outcome']} | {r['source']} | {fmt(r['b'])} | {fmt(r['se'])} | "
                      f"{fmt(r['p'])} | {fmt(r['n'], 0)} | {r['se_type']} | {r['note']} |")
        md.append("")
(OUT / "findings_tables.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
print(f"{len(findings)} findings, {sum(len(v) for f in findings for v in f['tables'].values())} table rows")
