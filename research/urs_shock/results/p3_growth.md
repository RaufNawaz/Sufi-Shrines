# Phase 3, Study G: long-run growth of urs places

Coefficient on T (the hexagon holds a matched Auqaf urs place; for G5, the number of urs places in the tehsil). District FE, CR1 by district, p from t(G-1). Outcomes are log changes (G1-G4) or %/yr (G5). `mean_treated` / `mean_other` are raw means of the outcome in the estimation sample.

Outcomes: G1 dlog(1+VIIRS radiance) 2013-14 to 2023-24; G2 dlog(1+DMSP DN) 1992 to 2012; G3 dlog(1+built-up ha) 1975 to 2020; G4 dlog(1+GHSL population) 1975 to 2020; G5 census population growth 2017-23 (%/yr, tehsil).

| row | sample | treatment | cities | controls | outcome | b | se | p | n | n_treated | clusters | mean_treated | mean_other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | G-main | match | out | plan | G1 | -0.015 | 0.035 | 0.666 | 261 | 38 | 44 | 0.164 | 0.034 |
| main | G-main | match | out | plan | G2 | -0.046 | 0.047 | 0.329 | 261 | 38 | 44 | 0.377 | 0.407 |
| main | G-main | match | out | plan | G3 | -0.016 | 0.066 | 0.815 | 261 | 38 | 44 | 1.328 | 1.322 |
| main | G-main | match | out | plan | G4 | 0.031 | 0.094 | 0.747 | 261 | 38 | 44 | 1.107 | 1.216 |
| all hexagons | G-all | match | out | plan | G1 | 0.031 | 0.024 | 0.202 | 7887 | 40 | 63 | 0.164 | 0.090 |
| all hexagons | G-all | match | out | plan | G2 | -0.077 | 0.043 | 0.078 | 7887 | 40 | 63 | 0.383 | 0.450 |
| all hexagons | G-all | match | out | plan | G3 | -0.096 | 0.057 | 0.095 | 7887 | 40 | 63 | 1.334 | 1.178 |
| all hexagons | G-all | match | out | plan | G4 | -0.082 | 0.062 | 0.192 | 7887 | 40 | 63 | 1.125 | 1.215 |
| Auqaf-administered only | G-auqaf | match | out | plan | G1 | -0.048 | 0.126 | 0.711 | 45 | 29 | 18 | 0.211 | 0.217 |
| Auqaf-administered only | G-auqaf | match | out | plan | G2 | 0.049 | 0.043 | 0.273 | 45 | 29 | 18 | 0.397 | 0.464 |
| Auqaf-administered only | G-auqaf | match | out | plan | G3 | 0.108 | 0.080 | 0.194 | 45 | 29 | 18 | 1.328 | 1.605 |
| Auqaf-administered only | G-auqaf | match | out | plan | G4 | 0.172 | 0.102 | 0.110 | 45 | 29 | 18 | 1.072 | 1.222 |
| match or possible | G-main | match+possible | out | plan | G1 | 0.003 | 0.028 | 0.924 | 279 | 63 | 47 | 0.167 | 0.027 |
| match or possible | G-main | match+possible | out | plan | G2 | -0.037 | 0.039 | 0.347 | 279 | 63 | 47 | 0.373 | 0.409 |
| match or possible | G-main | match+possible | out | plan | G3 | -0.005 | 0.055 | 0.926 | 279 | 63 | 47 | 1.401 | 1.312 |
| match or possible | G-main | match+possible | out | plan | G4 | 0.029 | 0.075 | 0.705 | 279 | 63 | 47 | 1.187 | 1.213 |
| cities included | G-main | match | in | plan | G1 | -0.025 | 0.032 | 0.443 | 280 | 51 | 47 | 0.187 | 0.041 |
| cities included | G-main | match | in | plan | G2 | -0.042 | 0.045 | 0.350 | 280 | 51 | 47 | 0.296 | 0.399 |
| cities included | G-main | match | in | plan | G3 | -0.020 | 0.062 | 0.750 | 280 | 51 | 47 | 1.093 | 1.310 |
| cities included | G-main | match | in | plan | G4 | -0.026 | 0.093 | 0.780 | 280 | 51 | 47 | 1.065 | 1.210 |
| FE only, no controls | G-main | match | out | FE only | G1 | 0.003 | 0.028 | 0.926 | 261 | 38 | 44 | 0.164 | 0.034 |
| FE only, no controls | G-main | match | out | FE only | G2 | -0.057 | 0.063 | 0.371 | 261 | 38 | 44 | 0.377 | 0.407 |
| FE only, no controls | G-main | match | out | FE only | G3 | -0.159 | 0.082 | 0.060 | 262 | 38 | 44 | 1.328 | 1.317 |
| FE only, no controls | G-main | match | out | FE only | G4 | -0.168 | 0.094 | 0.082 | 262 | 38 | 44 | 1.107 | 1.215 |
| main | tehsils | n urs places | out | plan | G5 | 0.097 | 0.085 | 0.263 | 181 | 26 | 45 | 2.485 | 2.100 |
| cities included | tehsils | n urs places | in | plan | G5 | 0.062 | 0.053 | 0.247 | 189 | 29 | 46 | 2.419 | 2.102 |

## Dose (exploratory)

Among treated hexagons in G-main (cities out), Spearman of urs days in the calendar against G1's residual: rho 0.029, p 0.875, n 32

The ten Phase 2 shrines, Phase 2 light estimate against G1's residual (n = 9): rho -0.100, p 0.798

| shrine_id | h3_id | mean | G1_resid |
|---|---|---|---|
| PB-DGK-02 | 864242107ffffff | 0.671 | 0.094 |
| PB-DGK-14 | 864245687ffffff | -0.132 | -0.105 |
| PB-GUJ-14 | 863d363b7ffffff | 0.264 | 0.109 |
| PB-LHR-49 | 86424d027ffffff | 0.994 | 0.053 |
| SD-03 | 8642e505fffffff | 1.255 | 0.052 |
| SD-21 | 8642e5b4fffffff | 0.138 | 0.011 |
| SD-27 | 86420b247ffffff | 0.801 | -0.206 |
| SD-28 | 864250937ffffff | -0.114 | 0.041 |
| SD-34 | 864256b4fffffff | -0.312 | 0.200 |
| SD-37 | 8642e0147ffffff | 0.454 |  |

PASS every matched urs point in Punjab or Sindh falls in a panel hexagon
PASS treatment count is the plan's 55
PASS tehsil growth rows exist
