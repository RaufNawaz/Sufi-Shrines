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
- **Ruling.** Where the archive and the Auqaf calendar disagree (8 shrines), the Auqaf calendar governs (Rauf,
  1 November 2026).
- **Result: null at monthly resolution.**
  - On 56 Hijri-dated shrines, the urs month is no brighter at the shrine than in its town: +0.015 asinh
    radiance, wild-bootstrap 95% CI −0.05 to +0.08, randomization inference p 0.71.
  - Auqaf dates alone give +0.007; with the conflicting shrines dropped, +0.02. The archive-only +0.155 rests on
    few shrines and does not replicate.
  - The event-time profile is flat.
- **What the null means.** A two- or three-day festival averaged over a month's composite raises that month's light
  at the shrine by less than about 8%. Daily night lights (NASA Black Marble VNP46A2, behind an Earthdata login)
  would be the next test.
- **The daily test was run (7 and 8 November 2026, `research/urs_shock/`).** The daily VIIRS data came through
  Earth Engine, with no Earthdata login. Ten shrine towns were tested against four control towns each. The 1 km
  core is about 0.40 log points brighter on urs nights (wild cluster bootstrap p 0.033), concentrated in five
  shrines (`PHASE2_REPORT.md`). Phase 3 found no trace of the festival in daytime NO₂, which is too coarse to see a
  town. Urs places also grew no faster than other shrine places of the same 1975 size (`PHASE3_REPORT.md`). So the
  monthly null was a resolution limit, not an absence.

## 3b. The partition design for D

`research/partition/` and `stata/P_partition.do`.

- **Data.** Census of India 1931, Table XVI (religion), for every district of today's Pakistan; Census of Pakistan
  1951, Table 19-A (Muhajirs), for Punjab. Both were transcribed from the scans with page references (209 checks)
  and mapped to modern districts through tahsil headquarters.
- **Design.** After Bharadwaj, Khwaja and Mian (2008): the 1931 non-Muslim share measures the 1947 exodus, the 1951
  Muhajir share the inflow. 36 Punjab districts, clustered by 1931 district (17 clusters), with a wild bootstrap.
- **Findings.**
  - Temple counts are unrelated to the 1931 Hindu and Sikh share (r = −0.04).
  - The 1931 share predicts none of today's outcomes.
  - The 1931 share does predict the 1951 refugee share (F 10.8), but the refugee share predicts nothing.
  - The temple correlation survives the 1931 share, settlement history and documentation volume (reading +0.81 SD,
    literacy +0.55, wild-bootstrap p < 0.01). It rests on DOAM's temple listings; the archive's own temples lose it.
- **Verdict.** **D is not a partition legacy.** It is a robust correlation between where DOAM lists Hindu temples
  and schooling today. Its likely meaning, the geography of surviving pre-1947 built heritage, is open.

## 4. What round 2 changes in the overall picture

- **A** was the most visible correlation. It is now explained: shrines mark places that were already settled,
  built-up and lit before any outcome we measure.
- **D** (Punjab districts with more Hindu temples read better) is not old towns, and the partition design shows it
  is not the 1947 exodus either. Temples do not track who left, and who left does not predict schooling. A robust
  correlation whose meaning is open.
- **B1**, landlessness, holds in direction and mostly in size. Its causal direction is still unknown.
- **The festival economy (U)** is the one design here that is causal by construction. At monthly resolution it finds nothing, with a bound of about 8%; daily data would be needed to see a festival.
