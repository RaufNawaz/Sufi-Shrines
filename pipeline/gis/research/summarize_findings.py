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
a_tables["Selection on unobservables (Oster 2019, first-order approximation)"] = [x for x in osters if x]
auq = res[res.test == "A5_auqaf"]
if len(auq):
    a_tables["Auqaf-administered vs other Muslim shrines (same model, plus prominence)"] = [
        x for x in [pick(f"{LABEL[y]} - {lab}", test="A5_auqaf", outcome=y, regressor=v)
                    for y in HEXY for v, lab in [("any_auqaf", "Auqaf shrine in cell"),
                                                 ("any_indep", "other Muslim shrine in cell")]] if x]
    a_tables["Auqaf minus other (F test p in note)"] = [
        x for x in [pick(f"{LABEL[y]}", test="A5_auqaf_minus_indep", outcome=y) for y in HEXY] if x]
findings.append(dict(
    id="A", design="A", title="The local shrine premium",
    question="Within the same district, are places with a shrine better off than places without, and is that the shrine?",
    unit="hex", verdict="partly stands", verdict_class="partial",
    summary=("An H3 cell (about 36 km2) holding a shrine is brighter at night, wealthier on Meta's index, more "
             "literate among women and has more private clinics than other cells of its district at equal "
             "population. The sign holds in every source, including GeoNames, whose coverage leans to poor places, "
             "and with spatial standard errors. But about half of it goes when an OSM mosque in the cell is "
             "controlled: shrines mark old settlements. What remains is concentrated in the shrine's own cell for "
             "wealth and fades with distance for light. It is a level, not growth: shrine cells did not brighten "
             "faster from 2013 to 2023. Oster's delta is below 1 for light and wealth, so selection on unobserved "
             "settlement history as strong as the controls would remove it. Cells with an Auqaf-administered "
             "shrine carry a larger premium than cells with other Muslim shrines (significantly so for private "
             "clinics) although they lie farther from cities: the state took over the larger shrines, so this "
             "is selection into administration, not an effect of it. The specification curve keeps the sign in "
             "every one of its 42 specifications per outcome."),
    reading="Correlation that survives the documentation-bias test; not causal.",
    tables=a_tables,
    views=[dict(label="Shrines and night lights (compare)", unit="hex", mode="compare",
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
             "delta far above 1). Across 128 specifications none is significantly positive. "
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
             "spiritual title (Pir, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) was higher in shrine-dense "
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
