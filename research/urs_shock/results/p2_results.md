# Phase 2 results

Computed by `p2_estimate.py` as specified in `PHASE2_PLAN.md`. Outcome: log zone mean radiance, flag 0 only (NASA's high quality), lunar adjusted, unless a row says otherwise.

## A. Per shrine (core 0 to 1 km minus control mean)

| shrine_id | name | years | mean | min | positive | season_null_mean | p_season | moon_null_mean | p_moon |
|---|---|---|---|---|---|---|---|---|---|
| PB-DGK-02 | Darbar Hazrat Khawaja Ghulam Fareed | 13 | 0.671 | -0.083 | 12 | 0.046 | 0.000 | 0.170 | 0.000 |
| PB-DGK-14 | Darbar Hazrat Abd-ul- Wahab Bukhari | 10 | -0.132 | -0.623 | 3 | 0.031 | 0.900 | 0.021 | 0.900 |
| PB-GUJ-14 | Darbar Hazrat Imam Ali-al-Haq | 12 | 0.264 | -0.029 | 10 | -0.020 | 0.008 | 0.020 | 0.023 |
| PB-LHR-49 | Darbar Hazrat Mian Sher Muhammad | 12 | 0.994 | -0.119 | 11 | -0.063 | 0.000 | -0.026 | 0.000 |
| SD-03 | Dargah Hazrat Shah Abdul Latif Bhitai | 11 | 1.255 | 0.449 | 11 | -0.046 | 0.000 | -0.093 | 0.000 |
| SD-21 | Dargah Hazrat Asghar Ali Shah Jam Datar | 15 | 0.138 | -0.633 | 9 | 0.266 | 0.796 | 0.113 | 0.419 |
| SD-27 | Dargah Hazrat Lal Shahbaz Qalander | 13 | 0.801 | -0.106 | 12 | -0.077 | 0.000 | -0.011 | 0.000 |
| SD-28 | Dargah Hazrat Masoom Shah Minaro | 9 | -0.114 | -1.288 | 5 | 0.041 | 0.870 | -0.108 | 0.389 |
| SD-34 | Dargah Sachal Sarmast | 12 | -0.312 | -1.653 | 5 | 0.016 | 0.998 | -0.060 | 0.925 |
| SD-37 | Dargah Hazrat Shah Abdul Karim Bulri | 14 | 0.454 | -1.004 | 9 | -0.040 | 0.009 | -0.049 | 0.011 |

**B(i) pooled, equal weight per shrine:** 0.402 over 10 shrines; joint season restricted RI p = 1e-05 (one sided, brighter; 100,000 draws).

Per urs, by Hijri year (two urs can fall in one Gregorian year):

| ah | PB-DGK-02 | PB-DGK-14 | PB-GUJ-14 | PB-LHR-49 | SD-03 | SD-21 | SD-27 | SD-28 | SD-34 | SD-37 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1433 | 1.082 |  |  |  |  | 0.284 | 0.548 | -0.603 | 0.203 | 0.862 |
| 1434 | 0.280 |  | 0.331 | 1.692 | 1.518 | -0.468 | -0.106 | 0.445 |  | -0.498 |
| 1435 | 0.391 | -0.623 | 0.292 | 1.281 | 0.924 | 0.818 | 0.118 | 0.416 | -0.563 | 1.111 |
| 1436 | 1.133 |  | 0.304 |  | 1.136 | -0.130 | 1.432 |  | -1.087 | 0.805 |
| 1437 | 1.645 |  | -0.029 | 1.484 | 1.121 | -0.001 | 1.313 |  | -1.653 | 1.025 |
| 1438 |  | -0.180 | 0.614 | 1.763 | 2.547 | 0.234 | 0.661 | -0.656 | -0.684 |  |
| 1439 |  | -0.491 | 0.506 | 0.823 | 0.597 | 0.398 | 1.240 |  |  | 2.711 |
| 1440 |  |  | 0.475 | -0.119 | 0.634 | 0.384 | 0.376 |  | -0.744 | 0.020 |
| 1441 | 0.975 | 0.009 | 0.139 | 1.074 | 1.667 | 0.558 |  | -1.288 | -0.154 | -0.725 |
| 1442 | 0.208 | -0.195 | 0.048 | 2.130 |  | 0.480 |  | 0.224 | -0.414 | -0.670 |
| 1443 | 0.841 | -0.111 | 0.202 | 0.768 |  | 0.626 | 0.471 | 0.387 | 0.116 | 1.002 |
| 1444 | -0.083 | -0.138 |  | 0.346 |  | 0.091 | 1.092 | -0.133 | 0.638 | 0.873 |
| 1445 | 0.676 | 0.153 |  |  | 1.933 | -0.177 | 1.260 |  |  | -1.004 |
| 1446 | 0.655 | -0.034 |  | 0.569 | 1.274 | -0.399 | 1.435 |  | 0.292 | -0.107 |
| 1447 | 0.378 | 0.287 | -0.003 | 0.110 | 0.449 | -0.633 | 0.574 | 0.186 | 0.309 | 0.945 |
| 1448 | 0.539 |  | 0.293 |  |  |  |  |  |  |  |

## The dating conflicts, seen from the satellite

Each shrine in `inputs/p2_date_conflicts.csv`, estimated on the Auqaf calendar's dates and on the press dates (A, main measure). Mir Masum Shah has no press dates, so it appears once.

| shrine_id | dates | rule | urs | mean | positive | p_season | p_moon |
|---|---|---|---|---|---|---|---|
| PB-DGK-14 | Auqaf calendar | 3 of month 8 | 10 | -0.132 | 3 | 0.901 | 0.900 |
| SD-21 | Auqaf calendar | 2 of month 7 | 15 | 0.138 | 9 | 0.797 | 0.419 |
| SD-28 | Auqaf calendar | 14 of month 8 | 9 | -0.114 | 5 | 0.870 | 0.390 |
| SD-37 | Auqaf calendar | 14 of month 11 | 14 | 0.454 | 9 | 0.010 | 0.011 |
| PB-DGK-14 | press | press start dates | 1 | 0.202 | 1 | 0.370 |  |
| SD-21 | press | press start dates | 6 | 0.128 | 4 | 0.490 | 0.806 |
| SD-37 | press | 5 of month 11 | 13 | 0.044 | 7 | 0.588 | 0.647 |

## B(ii). Stacked daily panel

24,610 zone-nights, 10 shrine clusters. Core × urs: **0.407** (CR1 se 0.183); p, t(G−1) = 0.054; p, wild cluster restricted bootstrap (Webb, 9,999) = 0.033.

| term | b | se_CR1 |
|---|---|---|
| pre | 0.104 | 0.064 |
| urs | 0.407 | 0.183 |
| after | 0.105 | 0.046 |

## C. Footprint (B(ii) by zone)

| zone | b_urs | se | p_t(G-1) |
|---|---|---|---|
| core_0_1km | 0.407 | 0.183 | 0.054 |
| ring_1_3km | 0.117 | 0.107 | 0.305 |
| ring_3_8km | -0.008 | 0.073 | 0.912 |

## D. Robustness (one change per row; RI 20,000 draws)

| specification | shrines | shrine-years | A pooled | A RI p | B urs | B se | B p t(G-1) | shrines positive |
|---|---|---|---|---|---|---|---|---|
| main | 10 | 121 | 0.402 | 0.000 | 0.407 | 0.183 | 0.054 | 7 |
| conflicts: press governs | 9 | 93 | 0.450 | 0.000 | 0.490 | 0.220 | 0.057 | 8 |
| conflicts: shrines dropped | 6 | 73 | 0.612 | 0.000 | 0.695 | 0.242 | 0.035 | 5 |
| day 0 −1 | 10 | 123 | 0.330 | 0.000 | 0.342 | 0.169 | 0.074 | 7 |
| day 0 +1 | 10 | 118 | 0.342 | 0.000 | 0.350 | 0.143 | 0.037 | 7 |
| press dates only | 4 | 39 | 0.591 | 0.000 | 0.935 | 0.264 | 0.024 | 3 |
| Auqaf on Pakistan's calendar only | 10 | 110 | 0.400 | 0.000 | 0.323 | 0.152 | 0.062 | 7 |
| flag 0 + clear-sky flag 1 | 10 | 122 | 0.511 | 0.000 | 0.491 | 0.169 | 0.017 | 8 |
| flags 0 and 1 (Phase 1 measure) | 10 | 122 | 0.511 | 0.000 | 0.491 | 0.169 | 0.017 | 8 |
| no lunar adjustment | 10 | 121 | 0.319 | 0.000 | 0.391 | 0.317 | 0.249 | 8 |
| median of urs nights | 10 | 121 | 0.376 | 0.000 | 0.407 | 0.183 | 0.054 | 7 |
| Sehwan with Phase 1 controls | 10 | 120 | 0.413 | 0.000 | 0.403 | 0.183 | 0.055 | 7 |
| drop PB-DGK-02 | 9 | 108 | 0.372 | 0.000 | 0.367 | 0.202 | 0.107 | 6 |
| drop PB-DGK-14 | 9 | 111 | 0.461 | 0.000 | 0.445 | 0.194 | 0.051 | 7 |
| drop PB-GUJ-14 | 9 | 109 | 0.417 | 0.000 | 0.426 | 0.208 | 0.075 | 6 |
| drop PB-LHR-49 | 9 | 109 | 0.336 | 0.000 | 0.378 | 0.191 | 0.083 | 6 |
| drop SD-03 | 9 | 110 | 0.307 | 0.000 | 0.270 | 0.133 | 0.077 | 6 |
| drop SD-21 | 9 | 106 | 0.431 | 0.000 | 0.484 | 0.208 | 0.048 | 6 |
| drop SD-27 | 9 | 108 | 0.357 | 0.000 | 0.352 | 0.196 | 0.109 | 6 |
| drop SD-28 | 9 | 112 | 0.459 | 0.000 | 0.428 | 0.192 | 0.056 | 7 |
| drop SD-34 | 9 | 109 | 0.481 | 0.000 | 0.459 | 0.198 | 0.049 | 7 |
| drop SD-37 | 9 | 107 | 0.396 | 0.000 | 0.467 | 0.200 | 0.048 | 6 |

## Q. What flag 1 is on urs nights (core, mean share of pixels)

| shrine_id | window | flag 1 share | flag 1 and clear | flag 1 and cloudy | no retrieval |
|---|---|---|---|---|---|
| PB-DGK-02 | reference −28..−8 | 0.065 | 0.065 | 0.000 | 0.203 |
| PB-DGK-02 | urs nights | 0.013 | 0.013 | 0.000 | 0.287 |
| PB-DGK-14 | reference −28..−8 | 0.019 | 0.019 | 0.000 | 0.392 |
| PB-DGK-14 | urs nights | 0.000 | 0.000 | 0.000 | 0.463 |
| PB-GUJ-14 | reference −28..−8 | 0.048 | 0.048 | 0.000 | 0.388 |
| PB-GUJ-14 | urs nights | 0.003 | 0.003 | 0.000 | 0.357 |
| PB-LHR-49 | reference −28..−8 | 0.050 | 0.050 | 0.000 | 0.309 |
| PB-LHR-49 | urs nights | 0.020 | 0.020 | 0.000 | 0.231 |
| SD-03 | reference −28..−8 | 0.076 | 0.076 | 0.000 | 0.378 |
| SD-03 | urs nights | 0.238 | 0.238 | 0.000 | 0.266 |
| SD-21 | reference −28..−8 | 0.007 | 0.007 | 0.000 | 0.216 |
| SD-21 | urs nights | 0.000 | 0.000 | 0.000 | 0.135 |
| SD-27 | reference −28..−8 | 0.072 | 0.072 | 0.000 | 0.246 |
| SD-27 | urs nights | 0.180 | 0.180 | 0.000 | 0.268 |
| SD-28 | reference −28..−8 | 0.131 | 0.131 | 0.000 | 0.262 |
| SD-28 | urs nights | 0.039 | 0.039 | 0.000 | 0.296 |
| SD-34 | reference −28..−8 | 0.051 | 0.051 | 0.000 | 0.430 |
| SD-34 | urs nights | 0.144 | 0.144 | 0.000 | 0.441 |
| SD-37 | reference −28..−8 | 0.004 | 0.004 | 0.000 | 0.379 |
| SD-37 | urs nights | 0.026 | 0.026 | 0.000 | 0.228 |

## W. Welfare characteristics against the per shrine estimate (descriptive, pre specified)

| characteristic | unit | n | spearman rho | permutation p |
|---|---|---|---|---|
| rwi_popw | hex | 10 | 0.103 | 0.783 |
| electricity | tehsil | 10 | 0.012 | 0.980 |
| literacy | tehsil | 10 | -0.297 | 0.405 |
| wb_poverty_rate | district | 10 | 0.079 | 0.838 |

| shrine_id | mean | rwi_popw | electricity | literacy | wb_poverty_rate |
|---|---|---|---|---|---|
| PB-DGK-02 | 0.671 | 0.453 | 63.160 | 40.060 | 45.870 |
| PB-DGK-14 | -0.132 | -0.116 | 91.090 | 47.990 | 34.770 |
| PB-GUJ-14 | 0.264 | 1.341 | 98.440 | 79.420 | 18.170 |
| PB-LHR-49 | 0.994 | 0.589 | 98.590 | 65.050 | 10.350 |
| SD-03 | 1.255 | -0.050 | 63.160 | 39.640 | 37.110 |
| SD-21 | 0.138 | -0.387 | 67.600 | 50.860 | 41.400 |
| SD-27 | 0.801 | 0.604 | 65.670 | 41.910 | 29.110 |
| SD-28 | -0.114 | 0.750 | 68.650 | 58.260 | 22.400 |
| SD-34 | -0.312 | 0.183 | 52.610 | 50.140 | 26.240 |
| SD-37 | 0.454 | -0.549 | 34.630 | 32.010 | 49.220 |

