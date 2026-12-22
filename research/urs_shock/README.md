# The Urs Shock

What do major Sufi Urs festivals do to short run local activity in Pakistani shrine towns? The estimand is the
reduced form effect of the festival as a bundle (pilgrims, state spending, lighting), measured in night lights.
Night lights measure illumination, not income, until a non light outcome corroborates them.

Phase 1 (7 November 2026) tests the single shrine pilot at Sehwan (Lal Shahbaz Qalandar). The verdict and every
table are in [PHASE1_REPORT.md](PHASE1_REPORT.md). Phase 2 (7 November 2026, ten shrine towns, stacked event
study) was specified in [PHASE2_PLAN.md](PHASE2_PLAN.md) before estimation and is reported in
[PHASE2_REPORT.md](PHASE2_REPORT.md): the urs core is about 0.40 log points brighter on urs nights, concentrated in
five shrines; one decision (press against Auqaf dates at four shrines) is open with Rauf. Phase 3 (8 November
2026, [PHASE3_PLAN.md](PHASE3_PLAN.md), [PHASE3_REPORT.md](PHASE3_REPORT.md)) looked for the urs in daytime NO₂
and in decades of growth and found it in neither: NO₂ at 5 km is too coarse to tell a shrine town from its
controls, and urs places grew like other shrine places of the same 1975 size.

## Data

| File                                | What                                                                                                                                                                                                                                          |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `data/sehwan_viirs_daily.csv`       | The cloud session's export (v1), 7 Nov 2026. VNP46A2, QF <= 1, rings around 26.4247 N 67.8611 E, controls at unrecorded centres.                                                                                                              |
| `data/urs_shock/viirs_daily_v2.csv` | Re-extraction (v2) by `ee_extract.py`: the v1 rings (reproduced exactly), rings on the archive shrine pin, controls at GeoNames centres; flag 0 only, flags 0 and 1, gap filled, lunar irradiance, and the share of pixels per quality flag.  |
| `inputs/town_centres.csv`           | Shrine and town coordinates from the archive, GeoNames, OpenStreetMap and Wikidata.                                                                                                                                                           |
| `inputs/press_sehwan_urs.csv`       | Press dates, attendance, lighting and security reports per Urs year, each with its URL and quote.                                                                                                                                             |
| `data/urs_shock/viirs_daily_p2.csv` | Phase 2 (`p2_extract.py`): daily VNP46A2 zone means for the ten shrine towns and their controls. 54 MB, above GitHub's 50 MB warning.                                                                                                         |
| `inputs/p2_*.csv`                   | Phase 2 sample, controls, zones, events (day 0 under the `auqaf`, `press` and `drop` rules), press reports, press clusters and the four press-against-Auqaf date conflicts. `pk_month_starts_*.csv`: Pakistan's announced Hijri month starts. |
| `data/urs_shock/s5p_no2_daily.csv`  | Phase 3 (`p3_no2_extract.py`): daily Sentinel-5P tropospheric NO₂, 5 and 10 km zones round the Phase 2 shrines and controls (`inputs/p3_no2_zones.csv`), July 2018 to November 2026. 26 MB.                                                   |

## Rebuild

```
PY=~/.venvs/gis312/Scripts/python
$PY -I research/urs_shock/ee_extract.py      # needs `earthengine authenticate`; project shrines-project; about 3 minutes
cd research/urs_shock
for s in s01_reproduce s02_inputs s03_robustness s04_inference s05_ring_dip s06_growth; do $PY -I -W ignore $s.py; done

# Phase 2
$PY -I -W ignore p2_sample.py     # sample and controls (exits 1 on a failed check)
$PY -I -W ignore p2_extract.py    # Earth Engine, about 20 minutes; data/urs_shock/viirs_daily_p2.csv (54 MB)
$PY -I -W ignore p2_day0.py       # day 0 from inputs/press_phase2_*.csv and inputs/pk_month_starts_*.csv
$PY -I -W ignore p2_estimate.py   # about 2 minutes; results/p2_results.md
```

Phase 2 also needs `geopandas h3 scipy` (in the gis312 venv).

```
# Phase 3 (PHASE3_PLAN.md): NO2 around the urs, and long-run growth of urs places
$PY -I -W ignore p3_no2_extract.py    # Earth Engine, a few minutes; data/urs_shock/s5p_no2_daily.csv
$PY -I -W ignore p3_no2_estimate.py   # results/p3_no2.md (needs Phase 2's inputs and results/p2_A_shrines.csv)
$PY -I -W ignore p3_growth.py         # results/p3_growth.md (reads pipeline/gis/research panels)
```

Each script writes `results/<script>.md` (the tables pasted into the report) and CSVs beside it. Packages beyond the
venv's base: `hijridate statsmodels matplotlib earthengine-api`.

## Gotchas found on 7 November 2026

- **Scale.** The v1 export used a weighted mean at 500 m. At the native 463.83 m, sparse nights move by up to 15%.
  `ee_extract.py` uses 500 m so the two extractions compare like for like.
- **The lunar band has a fill value** (6552.6). `common.load_long` sets anything above 1000 to missing.
- ~~**`Mandatory_Quality_Flag` 1 means "ephemeral" lights**, and the algorithm flags festival light as ephemeral (6% of
  core pixels before the Urs, 17% on Urs nights). Flag 0 only is a conservative bound, not a cleaner measure.~~
  **Wrong for this asset (found 7 Nov 2026).** `NASA/VIIRS/002/VNP46A2` is Collection 2: flag 0 is NASA's only high
  quality value and flag 1 is "poor quality: outlier, potential cloud contamination or other issues". "Ephemeral" is
  the Collection 1 table, still printed on the Earth Engine catalogue page. The asset carries flag 5 (glint), which only
  Collection 2 defines. Phase 2 uses flag 0 as the main measure (`PHASE2_PLAN.md`).
- **The gap filled band fills Urs nights with pre festival values** and dilutes a three night event by construction.
- **Moonlight darkens dim pixels.** Days −8 to −3 from the 18th of any Hijri month are the nights round full moon;
  the 3 to 8 km ring (about 0.5 nW) loses up to 1.2 log points when the moon is high. The 18th always falls at the same
  moon phase, so moonlight and event time are collinear and a moon down sample is empty on days −6 to +2.
- **Day 0.** hijridate's Umm al Qura 18 Sha'ban is one day before the press start date in 13 of 14 years
  (2012 to 2026; only 2025 agrees). `s02_inputs.py` (d) computes the difference; `common.press_day0()` gives the press
  dates, and check 3 runs both.
- **Year is season.** Over 2013..2026 the Urs day of year and the year correlate at -1.000.

## Gotchas found in Phases 2 and 3 (7 and 8 November 2026)

The full entries are HANDOVER §9.472 and §9.473.

- **The Auqaf calendar date is not always the urs date.** At Jam Datar, Bulri, Daira Din Panah and Mir Masum Shah the
  press contradicts the calendar (`inputs/p2_date_conflicts.csv`). Every Phase 2 and 3 estimate is computed under
  three rules (`auqaf`, the pre-specified base; `press`; `drop`) until Rauf rules which governs.
- **Two urs can fall in one Gregorian year** (Jam Datar, January and December 2025). Key urs by Hijri year.
- **Earth Engine refuses a daily mosaic built inside a mapped function** ("Too many concurrent aggregations", even
  at three threads). Reduce each orbit image, then aggregate per day locally. Filter all-null rows out of
  `reduceRegions` over orbit tiles, or a month passes the 5,000-element limit.
- **Earth Engine's S5P L3 NO₂ keeps qa_value > 0.5**, not KNMI's 0.75. `p3_no2_extract.py` adds
  `cloud_fraction` ≤ 0.3.
- **Controls next to Lahore carry its autumn smog plume.** Sharaqpur's control NO₂ swings by 100 µmol/m² a day.
- **TROPOMI cannot tell a shrine town from its controls at 5 km.** The median gap on ordinary days is −0.2 µmol/m²,
  against a power scale of 1.7. An NO₂ null at this scale is no evidence either way.
- **A background command ending in `tail` reports exit 0 even when the script failed.** Append `echo "exit $?"`.
