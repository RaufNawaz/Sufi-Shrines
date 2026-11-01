# Shrines and welfare, round 2: the new data, scanned, tested and modelled

_1 November 2026, branch `research/shrines-econometrics`. Rauf's brief, as in round 1: explore the data, find
correlations, test them, and build econometric models for those that stand. Round 2 adds the data verified since
round 1 (`docs/research/DATA_PROVENANCE_2026-10-31.md`):_
- _satellite history: night lights 1992-2024, VIIRS monthly 2012-2025, GHSL built-up 1975-2000;_
- _2024 Form 47 against the revised count, and adaad.org's TLP seat file;_
- _the Auqaf register counted as a source;_
- _Pirzada counted as a title;_
- _the census corrected against PBS._

## 1. The scan

`pipeline/gis/research/explore_round2.py` uses round 1's model and filters at district, tehsil and hexagon level.
Its outputs are `round2/scan_*.csv`, `concordance_*.csv` and `candidates.csv`. A candidate needs:
- Benjamini-Hochberg q < 0.10 for the main set; and
- the same sign in the archive, DOAM, OSM and GeoNames, at least two of them significant.

Eight candidates came through, all at the hexagon or tehsil level, all about settlement history and growth:
- shrine cells were more built-up in 1975 and 2000 and brighter in 1992;
- they grew less in light, in both sensor eras;
- their built-up area grew more from 1975 to 2000.

No election outcome qualified: TLP's share and pivotal seats, the Form-47 revision, and titled candidates in the
top two.

## 2. What the tests found

`pipeline/gis/research/stata/R2_settlement.do`; the data is `build_hex_history.py`.

| #   | Candidate                                                     | Test                                                                                                                                                                                                                        | Verdict                                                                                                                                                                                                                  |
| --- | ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| H1  | Shrine cells were settled before the outcomes                 | built-up 1975 and 1990, GHS population 1975, DMSP 1992 on any shrine, district FE                                                                                                                                           | **Stands**: t 3-9 in every source                                                                                                                                                                                        |
| H2  | Finding A (the local premium) survives settlement history?    | 2023 outcomes with built-up 1975, population 1975, light 1992 as controls (all pre-date the outcomes); OSM-mosque placebo; Conley; psacalc                                                                                  | **No.** Light +4.5 → +0.45 (n.s.), women's literacy +3.8 → +0.4 (n.s.), clinics +4.0 → +0.9 (n.s.). A small wealth-index residual (+0.03, p 0.02; 0.07 with the mosque). **A is old settlement, not the shrine.** |
| H3  | Shrine cells grow less                                        | on uncapped VIIRS radiance (2013-14 → 2023-24), DMSP growth on cells far below the cap, conditional on the start                                                                                                           | **No.** The scan's slowdown came from the harmonized series' cap at DN 63: on uncapped radiance there is none, and DMSP's goes once the start is controlled                                                             |
| H4  | Shrine cells' population grew faster, 1975-2000               | GHS population growth conditional on 1975, against the OSM-mosque placebo, tehsil FE, Conley, sub-periods; and the observed built-up change                                                                                | **No**: +4% (p 0.04), smaller than a mosque cell's +9%, only in 1975-90, and absent in the observed built-up change. Old settlement nodes grew                                                                          |
| H5  | Are B1 and D settlement history too?                          | district built-up 1975, GHS population 1975, DMSP 1992 added                                                                                                                                                                | **D: no, it survives unchanged** (reading +0.66 SD, literacy +0.43, early marriage −0.38). **B1: mostly** (main −0.15 → −0.11, p 0.07; archive −0.15, p < 0.001; every source negative)                                |

## 3. The causal design: does the urs light up the shrine?

`pipeline/gis/research/urs/` and `stata/U_urs.do`.

- **Design.** An urs dated in the Hijri calendar drifts about 11 days a year against the seasons. Monthly VIIRS
  radiance within 1 km of the shrine is compared with a ring 3-6 km out in the same town. Shrine × month fixed
  effects remove everything the town shares: season, Ramadan, Muharram, Mawlid illuminations, sensor changes. Each
  zone has its own seasonality and growth.
- **Dates.** From the archive's Events texts, read by the site's own parser (`src/lib/data/ursDates.ts`) and
  projected with the Umm al-Qura calendar (`hijriCalendar.ts`).
- **Dates, two published sources.**
  - The archive's Events texts: 18 Hijri-dated shrines.
  - The Punjab and Sindh Auqaf departments' published urs calendars: 48 Hijri-dated entries matched to a place with
    a point (`urs/README_auqaf_urs.md`; 25 of 25 spot-checked).
  - Where both date the same shrine they disagree on the month for 8 places. The main estimate sets those aside;
    every other combination is estimated too.
- **Result: null at monthly resolution.**
  - On the main sample of 50 shrines, the urs month is no brighter at the shrine than in its town: +0.02 asinh
    radiance, wild-bootstrap 95% CI −0.05 to +0.11, randomization inference p 0.48.
  - Auqaf dates alone give +0.007. The archive-only +0.155 rests on few shrines and does not replicate.
  - The event-time profile is flat. The answer does not depend on which source governs the conflicting dates.
- **What the null means.** A two- or three-day festival averaged over a month's composite raises that month's light
  at the shrine by less than about 11%. Daily night lights (NASA Black Marble VNP46A2, behind an Earthdata login)
  would be the next test.

## 4. What round 2 changes in the overall picture

- **A** was the most visible correlation. It is now explained: shrines mark places that were already settled,
  built-up and lit before any outcome we measure.
- **D**, the partition legacy (Punjab districts with more Hindu temples read better), is not old towns. It is the
  strongest candidate for a causal design: the 1947 exodus, with 1931 census religious shares.
- **B1**, landlessness, holds in direction and mostly in size. Its causal direction is still unknown.
- **The festival economy (U)** is the one design here that is causal by construction. At monthly resolution it finds nothing, with a bound of about 11%; daily data would be needed to see a festival.
