# The Urs Shock, Phase 3: activity (NO₂) and long-run growth — pre-specification

_Written 8 November 2026, after Rauf asked for options 3 and 4 ("okay do 4 and 3", in the chat) and before any NO₂
was extracted or any growth regression run. Only sample sizes had been counted (55 hexagons with an Auqaf urs
place; 374 Muslim-shrine hexagons in Punjab and Sindh). Anything changed after the first estimate is listed as a
deviation at the end, with its reason._

Phase 2 found the urs core about 0.40 log points brighter on urs nights at ten shrine towns, and nothing in the
four welfare characteristics at n = 10. Light cannot tell crowds from decoration, and ten shrines cannot test a
welfare link. Phase 3 asks the two questions that can be answered with data in hand:

- **Study N (option 3).** Does a non-light measure of activity, tropospheric NO₂ from traffic, generators and
  cooking, rise at the shrine during the urs? If it does, the light is activity; if it does not, the light may be
  lamps, or NO₂ may be too coarse to see a crowd (the power statement below says which).
- **Study G (option 4).** Over decades, have places with an Auqaf urs grown faster than comparable places,
  above all than other shrine places of the same size in 1975? This is a cross-section of long-run growth, not an
  effect of the festival week, and it is not causal (see "What G cannot say").

Neither study converts light into rupees: a light-to-GDP elasticity is estimated on annual regional totals and
does not apply to three nights.

## Study N: NO₂ around the urs

**Data.** `COPERNICUS/S5P/OFFL/L3_NO2` on Earth Engine (TROPOMI, from 10 July 2018), band
`tropospheric_NO2_column_number_density`, mol/m², reported in µmol/m². Overpass about 13:30 local time, so this is
daytime activity. Earth Engine's L3 keeps L2 pixels with `qa_value` > 0.5 (its harpconvert call:
`tropospheric_NO2_column_number_density_validity>50`, read from the asset description on 8 November 2026), not
the > 0.75 that KNMI recommends for tropospheric NO₂, so cloudy scenes are inside it.

- **Main:** L3 pixels with `cloud_fraction` ≤ 0.3 (the usual stand-in for qa > 0.75 on the L3 product).
- Sensitivity: no extra cloud filter (Earth Engine's > 0.5 only).

**Zones.** A 5 km radius round each Phase 2 shrine point (TROPOMI's pixel is 3.5 × 5.5 km since August 2019,
5.5 × 7 km before; a 1 km core is sub-pixel), and a 5 km radius round each Phase 2 control town (same controls,
`inputs/p2_controls.csv`). Sensitivity: 10 km for both. Daily mean over all orbits of the UTC day, at 1113.2 m
(the L3 grid). Days with no valid pixel are missing; nothing is filled.

**Events.** `inputs/p2_events.csv` exactly as Phase 2 (mode `auqaf`, the pre-specified rule, as main; `press` and
`drop` reported beside it until Rauf rules on the conflicts), restricted to urs whose day −35 is on or after
10 July 2018. Cancelled years out.

**Outcome and estimators.** NO₂ columns can be zero or negative (retrieval noise), so no logs: levels in
µmol/m², also expressed as a percentage of the shrine's own reference mean.

- **NA, per shrine:** mean NO₂ on urs days 0..n−1 minus the median of days −28..−8, at the shrine, minus the
  same for the daily mean of its controls. Mean over years. Season-restricted randomisation inference (placebo
  day 0 drawn 31 to 60 days either side, outside every window), as Phase 2.
- **NB, pooled:** (i) equal-weighted mean of shrine means with joint RI; (ii) the Phase 2 stacked daily panel in
  levels: one stack per shrine-year, the shrine zone and its controls on days −35..n+7, unit × stack and day ×
  stack fixed effects, shrine × {pre −7..−1, urs, after n..n+7}; CR1 by shrine with t(G−1) and the wild cluster
  restricted bootstrap (Webb, 9,999). Main coefficient: shrine × urs. A daily event study for the figure.
- **No lunar adjustment** (a daytime measurement).
- **Power.** The standard deviation of the pooled RI null distribution is reported as the scale of effect the
  design can see. "NO₂ shows nothing" is only stated together with that number.
- **Light against NO₂.** Rank correlation, across shrines, of the Phase 2 light estimate and the NA estimate
  (descriptive, n ≤ 10).

**Robustness (one change each):** no cloud filter; 10 km zones; day 0 ±1; drop each shrine; the urs week
(days −3..n+1) in place of urs days, because NO₂ is missing on cloudy days and a 1-day urs often has no valid
retrieval.

**Reading fixed in advance.** A positive shrine × urs coefficient in the panel at the bootstrap p < 0.10 means the
festival raises daytime combustion at the shrine: the light is at least partly activity. A null with a power scale
smaller than the typical urban–rural NO₂ gap between a shrine town and its controls (also reported) is evidence
against a combustion signature; a null with a larger power scale is no evidence either way.

## Study G: long-run growth of urs places

**Units.** H3 resolution 6 hexagons (about 36 km²) of the research panels (`pipeline/gis/research/stata/data/hex.csv`,
`hex_history.csv`; `research/satellite/ghsl_hex.csv.gz`) in Punjab (PK6) and Sindh (PK7), the provinces whose
Auqaf urs calendars are in hand.

**Treatment.** `T` = 1 if the hexagon holds an Auqaf urs calendar entry with verdict `match` and a point
(`pipeline/gis/research/urs/auqaf_urs_matches.csv`; any calendar, Hijri or solar: the question is having a
state-run urs, not dating it). 55 hexagons. Robustness: `match` or `possible` (84).

**Samples.**

- **G-main, shrine hexagons:** hexagons with at least one Muslim shrine in the main exposure set
  (`n_main_muslim` ≥ 1) or `T` = 1. The contrast is a shrine with an Auqaf urs against a shrine without one, which
  holds "a shrine is here" fixed — the confounder that dissolved design A's premium (old settlement).
- **G-all:** every hexagon in the two provinces.
- **G-auqaf:** hexagons with an Auqaf-administered place (`n_auqaf_any` ≥ 1) or `T` = 1: listed in the urs calendar
  against administered but not listed.
- All three exclude hexagons whose centre lies within 15 km of a GeoNames place of 1,000,000 or more (Phase 2's
  rule; city light saturates the DMSP scale and swamps one shrine). Robustness: cities included.

**Outcomes (these and no others).**

|     | outcome                                                                                                      | source                                   |
| --- | ------------------------------------------------------------------------------------------------------------ | ---------------------------------------- |
| G1  | Δ log(1 + VIIRS radiance), 2013–14 → 2023–24 (`rad_1314`, `rad_2324`)                                        | EOG VIIRS, `hex_history.csv`             |
| G2  | Δ log(1 + DMSP DN), 1992 → 2012 (`dn_1992`, `dn_2012`)                                                       | Li et al. 2020, `hex_history.csv`        |
| G3  | Δ log(1 + built-up hectares), 1975 → 2020                                                                    | GHSL, `ghsl_hex.csv.gz`                  |
| G4  | Δ log(1 + population), 1975 → 2020                                                                           | GHSL (modelled from built-up and census) |
| G5  | Census population growth 2017 → 2023, tehsil (`pop_growth_17_23`), on the number of urs places in the tehsil | PBS, `tehsil.csv`                        |

G1 is the main outcome: VIIRS does not saturate and its period is the one Phase 2's urs nights come from.

**Specification.** OLS of the outcome on `T`, district fixed effects, and: the outcome's own base-year level,
log(1 + built-up ha 1975), log(1 + GHSL population 1975), log(1 + DN 1992), the number of Muslim shrines in the
main set, and geography (mean elevation, ruggedness, distance to a river, annual precipitation, mean
temperature; `hex.csv`). Standard errors clustered by district, p from t(G−1). For G5, the tehsil analogue:
growth on the count of urs places, district FE, log population 2017 (from `pop2023` and the growth rate) and the
tehsil's shrine count, clustered by district.

**Dose (exploratory, labelled as such):** among treated hexagons, G1 against the number of urs days in the
calendar; and for the ten Phase 2 shrines, G1's residual against the Phase 2 light estimate (Spearman, n = 10).

**What G cannot say.** The urs calendar is close to the list of Auqaf-administered shrines (54 of 55 treated
hexagons hold one), and the department took over the larger shrines (design A5). A positive `T` means urs places
grew faster than shrine places of the same 1975 size, not that the urs caused it. Design A4 already found no
light growth for shrine presence in general; G asks the narrower question of the state-run urs.

## Files to be written

`p3_no2_extract.py` → `data/urs_shock/s5p_no2_daily.csv`; `p3_no2_estimate.py` → `results/p3_no2*.{md,csv,png}`;
`p3_growth.py` → `results/p3_growth*.{md,csv}`; `PHASE3_REPORT.md`.

## Deviations (recorded as they are made)

1. **How the daily NO₂ value is formed** (8 November 2026, before any NO₂ estimate). The plan's "daily mean over
   all orbits" was first built as a daily mosaic inside Earth Engine; Earth Engine refused it ("Too many
   concurrent aggregations") at six and three threads. `p3_no2_extract.py` now takes the zone mean per orbit
   image, as `p2_extract.py` does, and averages the orbit means of a UTC day locally (`n_orbits` records how
   many; usually one over Pakistan). On a test week the two constructions agree to the fourth significant digit.
