# Shrines and welfare in Pakistan: exploration, tests, robustness

_31 October 2026, branch `research/shrines-econometrics`. Rauf asked for an open, curiosity-first pass over the
shrine databases and the welfare atlas: find correlations, test the ones that hold, build econometric
designs (diff-in-diff, IV, elections, in the spirit of Malik and Mirza and of Mehmood and Seror), check them
against OSM, GeoNames and Wikidata, write the Stata code, and put the results on the map._

**Round 2** (`docs/research/SHRINE_CORRELATIONS_ROUND2.md`, 1 Nov 2026): the satellite history explains A; D survives it;
B1 mostly does; the urs × Hijri-drift design is built and needs more dated shrines.

**Data provenance:** `docs/research/DATA_PROVENANCE_2026-10-31.md` says where every input comes from, how each was
verified against its publisher, and what changes when every judgment layer and substitution is removed (nothing that
matters: §3 there).

**Read with:** `docs/research/SHRINE_CORRELATIONS_ROUND1.md` (the exploratory list),
`pipeline/gis/research/findings/findings_tables.md` (every number, generated from Stata's output), and the
viewer's **Research findings** drawer (`pipeline/gis/viewer/index.html`).

## 1. Bottom line

| | Finding | Verdict |
|---|---|---|
| A | **The local shrine premium.** Within a district, a hexagon holding a shrine has more light at night, a higher wealth index, more literate women and more private clinics. | **Old settlement, not the shrine** (round 2). It survives every source, but shrine cells were already more built-up in 1975 and brighter in 1992; with that history controlled, the premium in light, literacy and clinics falls 75-90% and is not significant. |
| B1 | **Shrines and landlessness.** Districts with more Muslim shrines have fewer households owning farmland. | **The most robust pattern:** archive, DOAM, OSM, saints-only all agree; GeoNames has the same sign; Conley SEs (own code and `acreg` agree); Oster's δ ≈ 10 (exact root, `psacalc`); 1 of 128 specifications significantly positive (Wikidata, no fixed effects), and the main set significantly negative in all 16 of its own; −0.19 SD with every judgment layer and substitution removed. Direction of causation unknown. |
| D | **Hindu temples and schooling in Punjab.** Districts with more Hindu temples read better and marry girls later. | **Robust correlation, not the partition** (round 2). It survives settlement history and documentation volume, but temples do not track the 1931 Hindu and Sikh share, and that share (the 1947 exodus) predicts nothing today (Census of India 1931 and Pakistan 1951, transcribed). What DOAM's temple listings stand for is open. |
| B2 | Malik–Mirza: colonial gazetteer shrines and literacy today. | **Null** with the public gazetteer list and today's outcomes (within-district interval ≈ ±0.1 SD). Not a refutation: their 598-shrine database and 1931 denominators are not public. |
| C | Shrines and votes: Barelvi/Deobandi shares, spiritual-title winners, the 2002–08 BA rule. | **Null.** The BA-rule diff-in-diff fails its pre-trend (1993 coefficient as large as 2002's); wild-bootstrap p ≈ 0.10. |
| E | 2024: Form 47 (the result of record) against the revised count. | **Null.** The revision is unrelated to shrine density in any source, to Auqaf shrines, to titled candidates within a seat, or to TLP's pivotal seats (adaad.org's file). Holds on CSSR's typed figures alone. |
| — | Shrines in floodplains (religion as insurance, Ager & Ciccone). | **Null locally**: shrines sit in flood-prone regions but on drier ground within them. |

**The methodological finding may matter most.** The sign of a shrine–welfare correlation at district level
depends on who counted the shrines. OSM's coverage rises with wealth and GeoNames' falls
(`shrine_sources/district_counts/README.md`). A single wealth-biased source produced 166 district-level
"discoveries" at q < 0.10, against 1 for the main measure. The Malik–Mirza literacy penalty appears in the
curated lists and reverses in OSM. Any paper using one online shrine list should run the concordance test
used here: keep a correlation only if it holds in sources whose biases run opposite ways.

## 2. Data

- **Exposure** (Rauf's choice, 31 Oct): **main = the archive's pinned sites + DOAM's inventory, every
  tradition** (923 places with a point). Robustness: each source alone (archive 166, DOAM 806, OSM 1,010,
  GeoNames 1,834, Wikidata, the verified final set) and the 142 colonial Punjab gazetteer shrines (Malik &
  Mirza 2015, App. 1). `research/build_exposure.py`.
- **Outcomes**: the welfare atlas (~240 indicators; census 2023, PSLM, MICS, DHS surfaces, night lights, RWI,
  poverty maps) at district (160), tehsil (577) and H3 r6 hexagon (19,197 populated).
- **New, built for this work:**
  - **Elections** (`research/elections/`): NA 1970–2024 and PA 2008–18, 49,296 candidate rows from Gallup
    Pakistan, Colin Cookman's ECP scrape, ElectionPakistani and CSSR's Form-47 compilation. Every
    constituency is mapped to districts, with 370 flagged uncertain. Spiritual-title flags come from names.
    `build_election_units.py` builds 58 units that stay stable over 1993–2024.
  - **Auqaf register → places** (`research/auqaf/`): 560 register rows were judged one by one. 126 match a
    place (140 places), and 205 rows have a district. A spot check of 25 random matches on 31 Oct found all
    25 to be the same place. (HANDOVER §9.460's 28-of-40 failure rate is for name-only matching; this is not that.)
  - **Geography** (`research/geography/`): elevation, ruggedness, distance to rivers (HydroRIVERS, Natural
    Earth), coast, temperature, precipitation (WorldClim), FAO-GAEZ suitability, at district, tehsil,
    hexagon and place.
  - **Placebo**: 9,103 OSM mosques.

## 3. Designs, and what each found

Every design is a do-file in `pipeline/gis/research/stata/`, writing `results/<design>.csv`, `.dta` and `.log`.
Shared programs (`_programs.do`): a Mata **Conley** SE (Bartlett kernel, projected metres, x-sorted window);
**Oster δ** (the exact root from `psacalc`, with the first-order approximation alongside; Rmax = 1.3 R²); a common results row.

**A. Local premium** (`A_local_premium.do`; hexagons, district FE, clustered by district)
- A1, source by source:
  - Night lights: main +4.5 (t = 7.0), OSM t = 7.0, GeoNames t = 4.1, archive t = 5.5.
  - Conley 50 km and 150 km SEs agree with the clustered ones.
- A2, mosque placebo: with an OSM mosque in the same model, the main-set premium roughly halves and stays
  significant (light +2.1, t = 4.1; RWI +0.09, t = 6.6; women literate +2.1 pp, t = 2.8). OSM's own shrine
  coefficient vanishes, because OSM maps shrines and mosques with the same effort.
- A3, distance gradient: light 3.6 in the shrine's own cell, 2.7 in neighbouring cells, then 1.3 and 0.7.
  Wealth is concentrated in the own cell.
- A4, no growth: light change 2013–23 shows nothing, and prominent shrines' cells grew less.
- A5, Auqaf: cells with an Auqaf-administered shrine carry a larger premium than cells with other shrines
  (private clinics: difference p = 0.016), although they lie farther from cities. This is selection: the state
  took the larger shrines.
- A6, Oster's δ: 0.26 for light and 0.32 for wealth.
- Spec curve: 42 specifications per outcome; 71–81% significantly positive, none negative.

**B. Land and literacy** (`B_D_district.do`)
- B1, every source, standardised:
  - Main −0.15 SD, −0.17 with mosques and geography (HC1 t = −2.9; Conley 100 km t = −3.2).
  - Archive −0.13, DOAM −0.12, OSM −0.19, saints −0.15. GeoNames −0.11 (not significant). Wikidata ≈ 0.
- B2: Punjab tehsils within district and Punjab districts both null.
- B3: GeoNames as an instrument for OSM is reported as a diagnostic only. Their errors are not independent of
  welfare, so it is not an estimate.

**C. Elections** (`C_elections.do`)
- C1: shrine density predicts neither Barelvi (TLP era) nor Deobandi vote shares, in any source.
- C2/C3: event study and diff-in-diff with unit and province×year FE, size×year controls, unit-clustered SEs
  and `boottest` (Webb, 9,999 reps). Null; the pre-trend fails.

**D. Partition legacy** (`B_D_district.do`): see the table in §1. Across districts nationally, temples go with
higher literacy, net of today's Hindu population share. Within districts the sign turns slightly negative.

**Spec curves** (`spec_curve.py` → `research/robustness/`): every combination of source, transform,
controls and fixed effects, after Simonsohn, Simmons and Nelson (2020).

**E. Form 47 against the revised count** (`F_form47.do`, `build_form47_panel.py`; added 31 Oct 2026, Rauf: Form 47
is the result of record)
- **Data.** 265 seats with Form-47 figures. The winner and runner-up's Form-47 votes come from the ECP's scanned
  forms (254 PDFs, each hashed; `research/elections/form47/`) and CSSR's compilation.
- **What changed.** The revised count changed the top two's votes in 227 seats. Five changed winner: NA-79, NA-81
  and NA-154 (PTI-backed to PML-N), NA-251 and NA-261 (to JUI-F).
- **Test.** Seat-level revision measures regressed on shrine density by source, with province FE, controls, SEs
  clustered by election unit and a wild bootstrap:
  - 1 of 100 tests significant at 5%; minimum BH q 0.87.
  - Within seat (seat FE), titled candidates gained no more than their rivals.
  - TLP's vote share and its pivotal seats (adaad.org, 14 Oct 2026) do not follow shrine density except in OSM.

**V. Package cross-checks** (`V_packages.do`; SSC packages allowed 31 Oct)
- `acreg` reproduces our Conley SEs to three decimals.
- `psacalc`'s exact Oster root matches our approximation for the hexagon designs. For B1 the approximation
  overstated δ (30 against 10), and every Oster row now reports the exact root.
- `ivreghdfe` gives a Kleibergen-Paap F of 3.3 for B3, confirming that design is a diagnostic only.

**S. Strict re-estimation** (`S_strict.do`): every headline result without the judgment layers and substitutions.
See the provenance document, §3-4.

## 4. What is causal here

Nothing yet, and the text says so wherever a number appears. The designs that could get there:

1. **Urs × the Hijri calendar** (best next step). Urs dates follow the lunar calendar and drift 11 days a year
   against the solar, agricultural calendar. Each shrine's festival therefore moves through the seasons. An
   event study of monthly VIIRS radiance in shrine cells around each urs would separate the festival economy
   from seasonality and from settlement. Needs EOG monthly composites (free registration) and the archive's
   urs dates.
2. **Partition as the shock for D.** Census of India 1931 religious shares by district (to validate temple
   density as a measure of pre-1947 minority presence). Then 1951 refugee shares, as in Bharadwaj, Khwaja
   and Mian (2008), to separate exodus from inflow.
3. **Auqaf takeover dates.** The department's auction schedules by circle (already downloaded, Urdu) and
   gazette notifications could date each takeover (1960 onward). Combined with the census 1998 → 2017 → 2023
   tehsil panel, staggered timing would allow a real diff-in-diff, with the estimators robust to staggered
   treatment (Callaway–Sant'Anna, Sun–Abraham).
4. **Election lineage.** Replace name-based title flags with the Malik and Malik (2017) list of shrine
   families, available through a library. That makes design C's treatment real and its power adequate.

## 5. Reproduce

```bash
bash pipeline/gis/research/run_all.sh     # Python builders -> Stata A, B_D, C -> findings -> spec curves -> viewer payload
python pipeline/gis/viewer/rebuild_from_embedded.py --research pipeline/gis/research/viewer/research_payload.json
```

- The Stata inputs are committed (`research/stata/data/*.csv`), so the do-files run from a clone without the
  GeoPackage.
- Stata from Git Bash needs `MSYS_NO_PATHCONV=1`.
- Packages: reghdfe, ftools, boottest, ppmlhdfe, coefplot, and since 31 Oct ivreg2, ivreghdfe, acreg, psacalc,
  estout (Rauf allowed them). `V_packages.do` checks our own Conley and Oster code against acreg and psacalc.
