# Phase 3, Study N: tropospheric NO2 around the urs

Sentinel-5P TROPOMI L3 (Earth Engine), cloud_fraction <= 0.3, 5 km zones round the Phase 2 shrines and controls, umol/m2, mode `auqaf` (the pre specified day 0 rule). Urs from 2018 on.

## NA. Per shrine

| shrine_id | years | mean | pct_of_ref | positive | ref_mean | p_season |
|---|---|---|---|---|---|---|
| PB-DGK-02 | 8 | 0.923 | 3.076 | 4 | 30.011 | 0.423 |
| PB-DGK-14 | 8 | 0.950 | 2.707 | 5 | 35.107 | 0.786 |
| PB-GUJ-14 | 9 | 1.667 | 3.575 | 5 | 46.620 | 0.202 |
| PB-LHR-49 | 5 | -33.894 | -56.764 | 1 | 59.710 | 0.978 |
| SD-03 | 7 | 1.731 | 5.903 | 7 | 29.328 | 0.266 |
| SD-21 | 8 | 2.332 | 9.423 | 5 | 24.750 | 0.067 |
| SD-27 | 6 | -1.501 | -5.916 | 1 | 25.364 | 0.750 |
| SD-28 | 7 | -2.467 | -6.382 | 1 | 38.661 | 0.802 |
| SD-34 | 8 | -2.091 | -6.221 | 2 | 33.602 | 0.752 |
| SD-37 | 8 | -1.665 | -7.017 | 2 | 23.728 | 0.936 |

## NB. Pooled

Equal weighted mean of shrine means: **-3.401 umol/m2** (joint season RI p = 0.988; the null's standard deviation, the scale this design can see, is 1.698).

Stacked panel, shrine x urs: **-1.138** (CR1 se 1.198; t(G-1) p 0.367; wild cluster restricted bootstrap p 0.346; G = 10).

Scale: the shrine town against its controls on all days (the urban-rural NO2 gap), and how often a day has a valid retrieval:

| shrine_id | shrine_mean | control_mean | valid_days_share | gap |
|---|---|---|---|---|
| PB-DGK-02 | 29.951 | 31.819 | 0.925 | -1.868 |
| PB-DGK-14 | 41.938 | 36.954 | 0.899 | 4.985 |
| PB-GUJ-14 | 46.200 | 41.435 | 0.769 | 4.765 |
| PB-LHR-49 | 65.558 | 80.277 | 0.808 | -14.719 |
| SD-03 | 32.274 | 31.385 | 0.933 | 0.889 |
| SD-21 | 29.461 | 30.803 | 0.930 | -1.342 |
| SD-27 | 27.529 | 29.564 | 0.942 | -2.036 |
| SD-28 | 38.687 | 29.557 | 0.940 | 9.130 |
| SD-34 | 33.319 | 30.059 | 0.939 | 3.259 |
| SD-37 | 28.276 | 33.357 | 0.898 | -5.082 |

Median gap -0.227 umol/m2; median shrine mean 32.796.

Event study (reference days -35 to -21) in `p3_no2_eventstudy.csv` and `.png`.

## ND. Robustness

| row | shrines | urs | pooled_A | p_RI | RI_null_sd | panel_b | panel_se | panel_p_t | panel_p_boot | clusters |
|---|---|---|---|---|---|---|---|---|---|---|
| main | 10 | 74 | -3.401 | 0.988 | 1.698 | -1.138 | 1.198 | 0.367 | 0.346 | 10 |
| no cloud filter | 10 | 74 | -3.414 | 0.987 | 1.702 | -1.141 | 1.189 | 0.362 |  | 10 |
| 10 km zones | 10 | 74 | -1.820 | 0.922 | 1.389 | -0.951 | 0.782 | 0.255 |  | 10 |
| day 0 - 1 | 10 | 76 | 0.093 | 0.622 | 1.594 | -0.061 | 0.697 | 0.932 |  | 10 |
| day 0 + 1 | 10 | 75 | 1.007 | 0.357 | 1.515 | 0.191 | 0.994 | 0.852 |  | 10 |
| urs week (-3..n+1) | 10 | 79 | 0.536 | 0.575 | 0.747 | -0.648 | 0.480 | 0.210 |  | 10 |
| conflicts: press governs | 8 | 56 | -3.858 | 0.965 | 1.803 | -0.931 | 1.237 | 0.476 | 0.474 | 8 |
| conflicts: dropped | 6 | 43 | -5.527 | 0.971 | 2.370 | -1.151 | 1.750 | 0.540 | 0.528 | 6 |
| without PB-DGK-02 | 9 | 66 | -3.882 | 0.988 | 1.872 | -1.330 | 1.383 | 0.365 |  | 9 |
| without PB-DGK-14 | 9 | 66 | -3.885 | 0.981 | 1.638 | -0.832 | 1.247 | 0.523 |  | 9 |
| without PB-GUJ-14 | 9 | 65 | -3.964 | 0.992 | 1.869 | -1.653 | 1.318 | 0.245 |  | 9 |
| without PB-LHR-49 | 9 | 69 | -0.013 | 0.830 | 1.109 | -0.455 | 0.902 | 0.628 |  | 9 |
| without SD-03 | 9 | 67 | -3.972 | 0.990 | 1.868 | -1.534 | 1.313 | 0.276 |  | 9 |
| without SD-21 | 9 | 66 | -4.038 | 0.992 | 1.878 | -1.788 | 1.315 | 0.211 |  | 9 |
| without SD-27 | 9 | 68 | -3.613 | 0.985 | 1.891 | -1.013 | 1.301 | 0.459 |  | 9 |
| without SD-28 | 9 | 67 | -3.505 | 0.984 | 1.841 | -0.922 | 1.223 | 0.472 |  | 9 |
| without SD-34 | 9 | 66 | -3.547 | 0.986 | 1.890 | -0.919 | 1.351 | 0.516 |  | 9 |
| without SD-37 | 9 | 66 | -3.594 | 0.982 | 1.872 | -1.077 | 1.341 | 0.445 |  | 9 |

## NL. Light against NO2, across shrines (descriptive)

| shrine_id | no2 | pct_of_ref | light_p2 |
|---|---|---|---|
| PB-DGK-02 | 0.923 | 3.076 | 0.671 |
| PB-DGK-14 | 0.950 | 2.707 | -0.132 |
| PB-GUJ-14 | 1.667 | 3.575 | 0.264 |
| PB-LHR-49 | -33.894 | -56.764 | 0.994 |
| SD-03 | 1.731 | 5.903 | 1.255 |
| SD-21 | 2.332 | 9.423 | 0.138 |
| SD-27 | -1.501 | -5.916 | 0.801 |
| SD-28 | -2.467 | -6.382 | -0.114 |
| SD-34 | -2.091 | -6.221 | -0.312 |
| SD-37 | -1.665 | -7.017 | 0.454 |

Spearman rho 0.067, p 0.855, n 10

PASS every shrine has NO2 urs
