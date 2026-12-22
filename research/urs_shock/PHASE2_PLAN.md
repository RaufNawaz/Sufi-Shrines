# The Urs Shock, Phase 2: pre-specification

_Written 7 November 2026, after Rauf approved Phase 2 and before any Phase 2 radiance was estimated. The
sample, controls, day 0 rule, measure, windows, estimators and the welfare comparison are fixed here. Anything
decided after the first estimate is listed as a deviation in the report, with its reason._

## Decisions (Rauf, 7 November 2026, in the chat)

| #   | Question (PHASE1_REPORT.md)         | Answer                                                                                                                                                                |
| --- | ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Approve Phase 2                     | Approved.                                                                                                                                                             |
| 2   | Where the control town datasets are | `pipeline/gis` (GeoNames `sources/shrine_dbs/refetch_2026-11-01/PK.txt`, `boundaries/pk_provinces.gpkg`, the Auqaf points in `research/urs/`, the atlas for welfare). |
| 3   | Day 0 rule                          | The date announced by the press or by Auqaf, not Umm al-Qura.                                                                                                         |
| 4   | Main measure                        | "Whatever is more credible and makes more sense for the project … ideally I would recommend using NASA."                                                              |

**How decision 4 was applied.** NASA's Collection 2.0 Black Marble user guide (Table 9) defines
`Mandatory_Quality_Flag` 0 as the only high quality value, and 1 as "Poor-quality, Main Algorithm (Outlier,
Potential cloud contamination or other issues)". Phase 1 had read flag 1 as "ephemeral lights", which is the
**Collection 1** definition (v1.3 guide, Table 7) and the one the Earth Engine catalogue page still prints. The
Earth Engine asset `NASA/VIIRS/002/VNP46A2` is Collection 2: it carries flag value 5 (glint), which exists only
in the Collection 2 coding (flag histograms over Pakistan, four dates 2013 to 2025, 7 November 2026). So:

- **Main measure: flag 0 only** (`ntl_q0`), NASA's high quality retrievals.
- Sensitivity: flag 0 plus flag 1 pixels the cloud mask (`QF_Cloud_Mask` bits 6 and 7) calls clear (`ntl_q0c1`).
- Upper bound: flags 0 and 1 (`ntl_q01`, Phase 1's main measure).
- Diagnostic: on festival nights, the share of flag 1 pixels that the cloud mask calls clear against cloudy.
  If flag 1 on urs nights is clear sky, the algorithm is flagging the festival's light as an outlier and flag 0
  only understates the event; if it is cloudy, flag 0 only is right and Phase 1's main measure was contaminated.
- Never the gap filled band for events.

The guides, the v2.0 file specification and their text extractions are in
`pipeline/gis/sources/ntl/blackmarble_docs/` (downloaded 7 November 2026; hashes in its README).

## Sample (`p2_sample.py`, written before extraction)

Every Auqaf urs calendar entry that is matched to a place with a point, dated in the Hijri calendar, dated to
the day, and not within 15 km of a GeoNames place of a million or more. Ten shrines:

| id        | shrine                  | town                 | Hijri date (Auqaf)     |
| --------- | ----------------------- | -------------------- | ---------------------- |
| SD-27     | Lal Shahbaz Qalandar    | Sehwan               | 18 to 20 Sha'ban       |
| SD-03     | Shah Abdul Latif Bhitai | Bhit Shah            | 14 to 16 Safar         |
| SD-34     | Sachal Sarmast          | Daraza               | 13 to 15 Ramadan       |
| SD-21     | Jam Datar               | Jam Sahib, Nawabshah | 2 to 5 Rajab           |
| SD-37     | Shah Abdul Karim Bulri  | Bulri Shah Karim     | 14 to 16 Dhu al-Qa'dah |
| SD-28     | Mir Masum Shah          | Sukkur               | 14 Sha'ban             |
| PB-DGK-02 | Khawaja Ghulam Farid    | Kot Mithan           | 5 to 7 Rabi al-Thani   |
| PB-DGK-14 | Abdul Wahab Bukhari     | Daira Din Panah      | 3 to 4 Sha'ban         |
| PB-LHR-49 | Mian Sher Muhammad      | Sharaqpur            | 1 Rabi al-Awwal        |
| PB-GUJ-14 | Imam Ali-ul-Haq         | Sialkot              | 5 to 8 Muharram        |

The 36 city entries (Lahore 19, Karachi 11, Multan 6, Hyderabad 2, by the 15 km rule) are not analysed: a 1 km
core cannot be separated from a megacity's light or from neighbouring shrines' urs. Baba Farid (Pakpattan) is
not in the sample because the Auqaf calendar dates it in the desi solar calendar ("29 - 30 Haar") and publishes
no conversion; under the 1 November ruling the Auqaf calendar governs.

## Controls (`p2_sample.py`)

Four per shrine: the nearest GeoNames populated places in the same province, 25 to 150 km away, population
10,000 to under a million (a floor only: some 2026 GeoNames rows carry tehsil census totals), not a destroyed
place or a section of a place, with no Auqaf calendar place and no archive site within 5 km, at least 25 km from
every sample shrine, and at least 5 km from each other. A 2 km buffer round each centre. Phase 1's four Sehwan
controls are also extracted so the pilot can be rerun.

## Day 0

Per shrine and urs year, in this order:

1. **Press**: the start date in press reports (`inputs/press_phase2_*.csv`, Sehwan `inputs/press_sehwan_urs.csv`),
   each row with URL and verbatim quote. Where sources disagree, the date most sources give; a tie goes to the
   earlier date, and the year is flagged.
2. **Auqaf date on Pakistan's calendar**: the Auqaf Hijri day counted from the first of the month as announced
   in Pakistan (Ruet-e-Hilal, via the press: `inputs/pk_month_starts_*.csv`).
3. Neither: the shrine-year is left out of the main estimate. Umm al-Qura is used only to match a press report
   to its Hijri year and to build placebo dates, never to date an event.

Agreement between 1 and 2 is reported for every shrine-year that has both. Years the press reports as cancelled
are left out of the main estimate and shown separately.

## Outcome and windows

- `y` = log zone mean radiance (`ntl_q0`), nights with no valid pixel missing.
- **Lunar adjustment**, every zone separately: log radiance on lunar irradiance bins (moon down ≤ 1, 1–10,
  10–30, 30–60, 60–100, > 100) with year by calendar month fixed effects, fitted on nights **outside** every
  sample urs window of that zone (days −3 to end + 7), then subtracted. Phase 1 fitted on all nights; at a
  shrine whose urs always falls at one moon phase, the festival would leak into that phase's coefficient.
- Event window: days 0 to n − 1, with n the number of days the Auqaf calendar gives (1 to 4).
- Reference window: days −28 to −8 (Phase 1).
- Pre arrival: days −7 to −1. After: days n to n + 7.

## Estimators

**A. Per shrine, Phase 1's statistic** on lunar adjusted radiance: log(mean urs nights / median reference
nights) at the core, minus the same for the daily mean of the four controls. Per shrine mean over years.
Season restricted randomisation inference (placebo day 0 drawn 31 to 60 days either side of each year's urs,
outside every window), and a moon phase placebo (the same Hijri day of the other eleven months, dated with the
shrine-year's own offset from Umm al-Qura).

**B. Pooled.** (i) The equal weighted mean of the ten per shrine means, with joint randomisation inference
(each shrine-year draws its own season restricted placebo in every replicate). (ii) A stacked daily panel:
one stack per shrine-year with the core and its four controls on days −35 to +n+7; unit by stack and day by
stack fixed effects; dummies for core × {pre arrival, urs, after}, reference days −35 to −8. Main coefficient:
core × urs. Inference: wild cluster restricted bootstrap by shrine (10 clusters, Webb weights, 9,999 draws) and
CR1 with t(G − 1). Daily event study coefficients for the figure.

**C. Footprint.** B(ii) with the 1–3 km and 3–8 km rings in place of the core.

**D. Robustness rows** (each one change): day 0 ±1; press only; Auqaf-on-Pakistan's-calendar only; `ntl_q0c1`;
`ntl_q01`; no lunar adjustment; drop each shrine; Sehwan with Phase 1's controls; median of urs nights.

## The welfare link (pre specified, descriptive)

Rank correlation of each shrine's estimate from A with four place characteristics, chosen now and no others:
Meta relative wealth index (`rwi_popw`), households on grid electricity (Census 2023), literacy 10+ (Census
2023), and the World Bank poverty rate (2019–20, district), all from `pipeline/gis/atlas` at the finest unit
available for the shrine's point. Ten shrines give no power: these are reported as descriptions with
permutation p values, not as findings, and nothing is added to the list after the estimates are seen.
Night lights measure illumination; these correlations say where festivals are brighter, not where they raise
welfare.

## Not in Phase 2

The city stratum; a non light outcome (Sentinel-5P NO₂ is the natural candidate: daily, from 2018, sensitive
to traffic and generators); Baba Farid and other solar dated urs; urs outside Punjab and Sindh (no published
calendar in hand).

## Deviations (recorded as they were made)

1. **Matching window for press dates, 15 days → 3 days** (7 November 2026, before any estimate). The 15 days were
   meant to assign a press report to its Hijri year. The first press returns showed reports 9 days (Bulri 2024) and
   months (Jam Datar, every year) away from the Auqaf date: these are a different date, not a moon sighting
   difference, and under a 15 day window an Auqaf-governs rule would have silently used a press date that contradicts
   the Auqaf calendar. Pakistan's sighting differs from Umm al-Qura by 0 to 2 days, so 3 days keeps every sighting
   difference and nothing else. Reports further away are listed as conflicts (`inputs/p2_press_clusters.csv`).
2. **Press against Auqaf conflicts** (`inputs/p2_date_conflicts.csv`): Jam Datar's press dates fall in November or
   December every year, never in Rajab; Bulri's press gives 5 to 7 Dhu al-Qa'dah against the calendar's 14 to 16; no
   urs report exists for Mir Masum Shah. Put to Rauf in the chat on 7 November 2026. Until he rules, every estimate is
   computed three ways: `auqaf` (the calendar governs; the base rule), `press` (the press governs), `drop` (the three
   shrines left out).
3. **A fourth conflict, Daira Din Panah** (PB-DGK-14), added after the last press search: one 2016 report (31 August)
   and a gazetteer snippet ("August 21-22 every year") against the calendar's 3 to 4 Sha'ban. Both are search snippets,
   so it is the weakest of the four; it joins the conflicts file and is handled the same three ways.
