# The Urs Shock, Phase 3: does the urs light show up in activity, or in growth?

8 November 2026. Specified in [PHASE3_PLAN.md](PHASE3_PLAN.md) before any Phase 3 estimate (one deviation, in the
extraction, recorded there). Every number is in `results/p3_no2.md` (`p3_no2_estimate.py`) or
`results/p3_growth.md` (`p3_growth.py`).

## Verdict

**Neither study links the urs light to an economic measure.** Daytime NO₂ does not rise at the ten shrines
during the urs. That null does not show the light is decoration rather than crowds: at 5 km, NO₂ cannot even
tell the shrine towns from their control towns on an ordinary day. Over decades, hexagons with an Auqaf urs
place have not grown faster than other shrine hexagons of the same 1975 size. That holds for light, built-up
area and population, and for census population growth at the tehsil. Both nulls are fairly precise. They are
not "no power" nulls.

## Study N: NO₂ around the urs

Sentinel-5P TROPOMI tropospheric NO₂ (Earth Engine L3, cloud fraction ≤ 0.3). It uses 5 km zones round the ten
Phase 2 shrines and their controls, 74 urs from 2018 to 2026, and Phase 2's `auqaf` dating rule.

|                                       | estimate        | inference                                        |
| ------------------------------------- | --------------- | ------------------------------------------------ |
| Pooled mean of shrine means (µmol/m²) | −3.40           | joint season RI p = 0.99 (one sided, for a rise) |
| Stacked panel, shrine × urs           | −1.14 (se 1.20) | t(9) p 0.37; wild cluster bootstrap p 0.35       |
| Without Sharaqpur                     | −0.01 / −0.46   | RI p 0.83 / t(8) p 0.63                          |
| Urs week (days −3 to n+1)             | +0.54 / −0.65   | RI p 0.58 / t(9) p 0.21                          |

- **Power.** The randomisation null has a standard deviation of 1.7 µmol/m², about 5% of a typical shrine
  town's 33 µmol/m². A rise of roughly 10% on urs days would have shown.
- **Sharaqpur.** Its −34 comes from two of its five urs (2021, 2022). Its control towns are Lahore suburbs and
  Sheikhupura, inside Lahore's autumn NO₂ plume, so single days swing by 100 µmol/m². No trimming was
  pre-specified, so it stays in the main estimate.
- **Event study** (`results/p3_no2_eventstudy.png`): flat from day −20 to +10. There is no ramp in the week
  before, which is where the light rises.
- **Robustness.** No cloud filter, 10 km zones, day 0 ±1, each conflict rule, and dropping any single shrine
  all give nulls: every panel p ≥ 0.21.
- **Light against NO₂, across shrines:** Spearman 0.07 (p 0.86, n 10).

**What the null means, by the reading fixed in advance.** The plan said a null counts against a combustion
signature only if the design's power scale is smaller than the ordinary NO₂ gap between a shrine town and its
controls. That gap has a median of −0.2 µmol/m², with towns on both sides, against a power scale of 1.7. At
TROPOMI's 3.5 × 5.5 km pixels, a town of tens of thousands does not stand out from its neighbours. **So this
null is no evidence either way.** It does not show the light is decoration. NO₂ from space is too coarse to see a
town's crowd. Two things that might be fine enough: a higher resolution NO₂ product (none is public for
Pakistan), or a ground measure.

## Study G: long-run growth of urs places

The units are H3 hexagons (about 36 km²) in Punjab and Sindh, with cities excluded. The treated hexagons hold a
matched Auqaf urs calendar place. The main comparison is with other hexagons that hold a Muslim shrine (261
hexagons, 38 treated, 44 districts). Every model has district fixed effects and the plan's history controls
(1975 built-up, 1975 population, 1992 light), shrine count and geography, with errors clustered by district.

| outcome                                                           | coefficient on urs place | se    | p    |
| ----------------------------------------------------------------- | ------------------------ | ----- | ---- |
| G1 light growth 2013–14 → 2023–24, VIIRS (main)                   | −0.015                   | 0.035 | 0.67 |
| G2 light growth 1992 → 2012, DMSP                                 | −0.046                   | 0.047 | 0.33 |
| G3 built-up growth 1975 → 2020, GHSL                              | −0.016                   | 0.066 | 0.82 |
| G4 population growth 1975 → 2020, GHSL                            | +0.031                   | 0.094 | 0.75 |
| G5 census population growth 2017–23, tehsil, per urs place (%/yr) | +0.097                   | 0.085 | 0.26 |

- **Raw gap versus within district.** In raw terms the urs hexagons' light grew more: 0.16 against 0.03 log
  points. With district fixed effects alone, the gap is 0.003. Urs places sit in districts whose light grew
  faster, and within a district they grew like any other shrine place.
- **Power.** G1's standard error of 0.035 means growth about 0.07 log points faster over the decade (under 1% a
  year) would have shown.
- **Against all hexagons** (7,887): urs places grew a little less in DMSP light (−0.08, p 0.08) and in built-up
  area (−0.10, p 0.10). With twelve hexagon tests across the three samples, this is not a finding. It does fit
  design A4, where old, prominent shrine places grew less: they started bigger.
- **Auqaf-administered only** (45 hexagons, 18 districts), listed in the urs calendar against administered but
  unlisted: nothing (G1 −0.05, p 0.71).
- **Other robustness:** adding the "possible" matches, including the cities, or dropping controls changes no
  conclusion. With FE only, built-up and population growth turn negative at p 0.06 and 0.08, and the history
  controls remove both.
- **Dose:** urs length in the calendar against residual light growth, ρ 0.03 (n 32). The Phase 2 urs light
  against the same residual, ρ −0.10 (n 9; Bulri's hexagon is a singleton in its district and drops out).

**What G cannot say.** A null here does not mean the festival brings no money. Its money is spent in a few days a
year and may not build anything a satellite sees over a decade. Auqaf took over larger shrines (A5), and the urs
calendar is close to Auqaf's list, so even a positive result would not have been causal.

## Where this leaves the welfare question

Phase 2 showed the urs brightens the shrine core on urs nights. Phase 3 finds no trace of that festival in
daytime NO₂ (too coarse to see a town) or in decades of growth (urs places grew like other shrine places). The
remaining route to money is direct: the Auqaf auction results for urs-period contracts (temporary shops, the
mela ground), and each shrine's cash-box income. These are not in the repository (HANDOVER §9.472).

## Files

| file                 | what                                                                                                                 |
| -------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `p3_no2_extract.py`  | Earth Engine extraction; `data/urs_shock/s5p_no2_daily.csv` (269,771 zone-days, 90 zones, 2018-07 to 2026-11, 26 MB) |
| `p3_no2_estimate.py` | NA, NB, ND, NL; `results/p3_no2*.{md,csv,png}`                                                                       |
| `p3_growth.py`       | G1 to G5, robustness, dose; `results/p3_growth*.{md,csv}`                                                            |
