# The Urs Shock, Phase 1: the Sehwan pilot tested

7 November 2026. Every number below was computed from scratch by the scripts in this folder
(`s01_reproduce.py` to `s06_growth.py`, shared code in `common.py`); each table is copied from
`results/s0N.md`, which the scripts write. Nothing here is carried over from the cloud session
except the claims being tested.

Night lights are read throughout as a measure of illumination, not of income or activity. No non
light outcome has yet been examined.

## Verdict: GO WITH CAVEATS

The Sehwan result is real as a statement about light. The core of the town (within 1 km)
is about 2.9 times as bright on Urs nights as in the weeks before, relative to four control towns
(mean log ratio 1.07 over 12 held years). That reproduces exactly. It survives every robustness
change asked for: the mean is between 0.94 and 1.11 in every specification except the gap filled
band (0.64, which dilutes a short event by construction), and at least 11 of 12 years are positive in
all of them. And the Urs nights sit
far outside every placebo distribution tried: season restricted randomisation inference p 5e−06,
wild cluster bootstrap p 5e−05, 12 of 12 years above their own season's placebo median. The
brightening is at Sehwan itself, not a dimming of the controls. The 3 to 8 km dip is moonlight,
and Shab e Barat does not brighten the controls.

The caveats are what Phase 2 must design around:

1. **One treated unit.** All inference compares Urs windows at Sehwan with other windows at Sehwan.
   It says the Urs is unusual for Sehwan; it says nothing yet about Urs festivals in general (see
   "What one treated unit allows" below).
2. **Day 0 is a day early in 13 of 14 years.** The press start date is one day after the Umm al
   Qura 18 Sha'ban in every year but 2025. The result holds on press dates (core 1.04), but
   Phase 2 needs a sourced day 0 rule per shrine and year.
3. **Moonlight is collinear with event time** for any fixed Hijri day, and it strongly darkens dim
   zones. The core is unaffected; the outer ring is not interpretable until lunar adjusted. In Phase
   2 shrines fall on different Hijri days, and so at different moon phases, so lunar adjustment is
   a requirement there, not an option.
4. **Festival light is flagged "ephemeral"** (quality flag 1) by the NASA algorithm. Flag 0 only is
   a lower bound, and the gap filled band is unusable for events.
   **Corrected 7 November 2026 (Phase 2):** for the data used here this reading is wrong. The asset is Collection 2, where NASA defines flag 1 as "Poor-quality, Main Algorithm (Outlier, Potential cloud contamination or other issues)" and flag 0 as the only high quality value (Collection 2.0 user guide, Table 9). "Ephemeral" is the Collection 1 table, which the Earth Engine catalogue still prints. Phase 2 makes flag 0 the main measure and uses the cloud mask to test whether flag 1 on urs nights is light or cloud (`PHASE2_PLAN.md`, decision 4; documents in `pipeline/gis/sources/ntl/blackmarble_docs/`).
5. **Few valid nights**: one to three per year in the event window; 2012 has none.
6. **The growth from 2013 to 2025 cannot be interpreted.** Year and season correlate at −1.000,
   reported attendance is mostly official forecasts that barely vary, and the electricity company
   was instructed to spare Sehwan from load shedding in at least six of the years. Light cannot tell
   lamps from crowds.

## Check 1: reproduction of the headline numbers

Data: `data/sehwan_viirs_daily.csv`. Statistic per year: log(mean radiance on days 0 to 2 / median
on days −28 to −8) in the zone, minus the same for the daily mean of the four control towns; day 0 is
18 Sha'ban by the Umm al Qura calendar; at least one valid night after day 0 and five before.

| quantity                     | claimed  | reproduced                                         |
| ---------------------------- | -------- | -------------------------------------------------- |
| core mean, 12 held years     | 1.07     | 1.070                                              |
| held years with a value      | 12       | 12                                                 |
| positive                     | 12 of 12 | 12 of 12                                           |
| placebo dates                | 4,048    | 3,996 (rule: day 0 more than 30 days from any Urs) |
| years above placebo p97.5    | 11 of 12 | 11 of 12 (p97.5 = 0.687)                           |
| 2020 (cancelled)             | 0.34     | 0.34                                               |
| 2021 (cancelled)             | 0.15     | 0.15                                               |
| same moon phase placebo mean | −0.02    | −0.039 (n = 147)                                   |

**Discrepancies.** Two, neither material. (1) The placebo count: no symmetric exclusion rule gives
4,048, and the cloud session did not record its rule. With an explicit rule (no placebo day 0 within
30 days of any Urs) the pool is 3,996 and its 97.5th percentile, and hence the 11 of 12, are
unchanged. (2) The same moon phase placebo averages −0.039, not −0.02; the set of months used was
not recorded. Both numbers are near zero against a Urs mean of 1.07.

Per year, with valid nights in the core:

| year | day 0      | held | valid nights 0..2 | core 0 to 1 km | ring 1 to 3 km | ring 3 to 8 km |
| ---- | ---------- | ---- | ----------------- | -------------- | -------------- | -------------- |
| 2012 | 2012-07-08 | yes  | 0                 |                | 0.46           | 0.49           |
| 2013 | 2013-06-27 | yes  | 2                 | 0.36           | 0.51           | 0.44           |
| 2014 | 2014-06-16 | yes  | 3                 | 0.70           | 1.03           | 0.93           |
| 2015 | 2015-06-05 | yes  | 2                 | 1.10           | 1.00           | −0.06          |
| 2016 | 2016-05-25 | yes  | 3                 | 1.25           | 1.08           | 0.22           |
| 2017 | 2017-05-14 | yes  | 3                 | 0.88           | 0.58           | −0.39          |
| 2018 | 2018-05-04 | yes  | 3                 | 0.90           | 0.47           | 0.05           |
| 2019 | 2019-04-23 | yes  | 3                 | 1.21           | 0.98           | 0.40           |
| 2020 | 2020-04-11 | no   | 1                 | 0.34           | 0.33           | −0.01          |
| 2021 | 2021-03-31 | no   | 3                 | 0.15           | −0.05          | −0.58          |
| 2022 | 2022-03-21 | yes  | 3                 | 0.92           | 0.74           | 0.04           |
| 2023 | 2023-03-10 | yes  | 1                 | 1.34           | 1.33           | −0.09          |
| 2024 | 2024-02-28 | yes  | 2                 | 1.64           | 1.30           | 0.44           |
| 2025 | 2025-02-17 | yes  | 3                 | 1.56           | 2.15           | 0.79           |
| 2026 | 2026-02-06 | yes  | 2                 | 0.99           | 1.63           | 0.83           |

By zone: ring 1 to 3 km mean 1.065 over the same 12 years, 9 above its p97.5; ring 3 to 8 km mean
0.300, none above its p97.5 (1.21). The same moon phase placebo means are −0.04 (core), −0.10 (1 to 3
km) and −0.43 (3 to 8 km): the outer ring is dark at this moon phase in every month, which check 5
explains.

## Check 2: the inputs

**(a) Shrine coordinate.** The cloud export's "shrine" point (26.4247, 67.8611) is the GeoNames
centroid of Sehwan town (32 m away), not the shrine. The archive pin for Lal Shahbaz Qalandar in
`data/shrines.csv` is 26.428390, 67.862471, 431 m away. The core zone (1 km) still contains the
shrine. Recentring every ring on the archive pin (fresh extraction, `ee_extract.py`):

| centre      | core 0 to 1 km | ring 1 to 3 km | ring 3 to 8 km |
| ----------- | -------------- | -------------- | -------------- |
| cloud point | 1.072          | 1.020          | 0.316          |
| archive pin | 1.020          | 1.000          | 0.374          |

The fresh extraction reproduces the cloud export's three Sehwan series on 100% of valid nights
(4,198, 4,355 and 4,561 nights, identical to 1e−6), which also fixes the method: a weighted mean at
500 m scale. At the native 463.83 m, sparse nights differ by up to 15%.

**(b) Control centres.** The cloud session did not record its control centres. Three sources agree
on each town to within 169 to 477 m (`inputs/town_centres.csv`; Mehar has no OpenStreetMap town node,
so Wikidata Q6809222 stands in). Two kilometre buffers at the GeoNames centres reproduce the cloud
export's control series almost exactly:

| town   | GeoNames centre    | max m to other sources | correlation with cloud series | median abs log difference |
| ------ | ------------------ | ---------------------- | ----------------------------- | ------------------------- |
| Dadu   | 26.73033, 67.77690 | 477                    | 0.9990                        | 0.0105                    |
| Moro   | 26.66317, 68.00016 | 388                    | 0.9998                        | 0.0067                    |
| Mehar  | 27.18027, 67.82051 | 375                    | 1.0000                        | 0.0021                    |
| Thatta | 24.74745, 67.92353 | 169                    | 0.9999                        | 0.0018                    |

**(c) Urs in the control towns within ±30 days of 18 Sha'ban.** From the Sindh Auqaf urs calendar
(`pipeline/gis/research/urs/auqaf_urs_calendar.csv`), checked against the press:

| shrine                                      | place                                 | Hijri date                     | days from 18 Sha'ban | finding                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------- | ------------------------------------- | ------------------------------ | -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Abdullah Shah Ashabi (SD-32)                | Makli, Thatta                         | 13 and 14 Sha'ban              | −5, −4               | Press confirms the dates (12 Feb 2025, 386th; about 17 Mar 2022; 11 May 2017). The Department of Archaeology gives 24.760472, 67.904867 for the tomb; that is 2.38 km from the Thatta GeoNames centre, so outside the 2 km buffer by about 400 m. The source coordinate and the reach of the festival's lighting are UNVERIFIED. |
| Shah Kamal (SD-25)                          | near the Government Bus Stand, Thatta | 27 Rajab                       | −21                  | No press report and no coordinate found. 27 Rajab is also Shab e Meraj. UNVERIFIED.                                                                                                                                                                                                                                              |
| Saeedi Moosani (SD-07), Shah Yakeek (SD-18) | Mehar taluka; Sujawal                 | Rabi al Awwal; Jumada al Thani | −166; −70 to −68     | outside the window                                                                                                                                                                                                                                                                                                               |

Neither Thatta entry falls in the post window (days 0 to 2). Shah Kamal falls in the reference window
(days −28 to −8) and would raise Thatta's baseline if it lit the buffer. Dropping Thatta leaves the
core at 1.061 (check 3). The press search found no urs or mela in Dadu, Moro or Mehar inside the
window. The Auqaf calendar covers only shrines Auqaf administers, so private urs in the four towns
cannot be excluded.

**(d) Day 0 against the press.** `inputs/press_sehwan_urs.csv` (176 rows, each with URL and quote;
160 quotes machine checked against the fetched page, the rest marked in the notes) dates the start
of every Urs from 2012 to 2026:

| year | Umm al Qura 18 Sha'ban | press start | difference (days) |
| ---- | ---------------------- | ----------- | ----------------- |
| 2012 | 2012-07-08             | 2012-07-09  | 1                 |
| 2013 | 2013-06-27             | 2013-06-28  | 1                 |
| 2014 | 2014-06-16             | 2014-06-17  | 1                 |
| 2015 | 2015-06-05             | 2015-06-06  | 1                 |
| 2016 | 2016-05-25             | 2016-05-26  | 1                 |
| 2017 | 2017-05-14             | 2017-05-15  | 1                 |
| 2018 | 2018-05-04             | 2018-05-05  | 1                 |
| 2019 | 2019-04-23             | 2019-04-24  | 1                 |
| 2020 | 2020-04-11             | 2020-04-12  | 1                 |
| 2021 | 2021-03-31             | 2021-04-01  | 1                 |
| 2022 | 2022-03-21             | 2022-03-22  | 1                 |
| 2023 | 2023-03-10             | 2023-03-11  | 1                 |
| 2024 | 2024-02-28             | 2024-02-29  | 1                 |
| 2025 | 2025-02-17             | 2025-02-17  | 0                 |
| 2026 | 2026-02-06             | 2026-02-07  | 1                 |

This fits Pakistan's moon sighting usually running a day behind Saudi Arabia's calculated calendar
(UNVERIFIED as a general rule; true here in 13 of 14 years). It matters less than it looks. The
satellite passes at about 01:30 local time, so the image dated D shows the night that begins on the
evening of D (UNVERIFIED from the product documentation; inferred from the overpass time). A Hijri
day begins at sunset, so the Umm al Qura image date is the night on which 18 Sha'ban begins in
Pakistan. Either way the window covers the festival's nights, and both versions are in check 3.

## Check 3: robustness

Each row changes one thing against the baseline. Each row recomputes its placebo pool under the same
specification. Core 0 to 1 km:

| specification                           | years | mean  | min    | positive | above p97.5 | placebo p97.5 |
| --------------------------------------- | ----- | ----- | ------ | -------- | ----------- | ------------- |
| baseline (cloud export)                 | 12    | 1.070 | 0.362  | 12       | 11          | 0.687         |
| day 0 shifted −1                        | 12    | 1.063 | 0.622  | 12       | 11          | 0.687         |
| day 0 shifted +1                        | 12    | 1.009 | 0.103  | 12       | 11          | 0.687         |
| day 0 = press start date                | 12    | 1.044 | 0.103  | 12       | 11          | 0.687         |
| day 0 = press start date, flag 0 only   | 12    | 0.974 | −0.067 | 11       | 10          | 0.657         |
| fresh extraction, flags 0 and 1         | 12    | 1.072 | 0.365  | 12       | 11          | 0.685         |
| fresh extraction, flag 0 only           | 12    | 0.996 | 0.182  | 12       | 9           | 0.658         |
| gap filled ntl_gf                       | 13    | 0.636 | −0.079 | 12       | 7           | 0.519         |
| median of days 0..2                     | 12    | 1.080 | 0.362  | 12       | 10          | 0.775         |
| years with at least 2 valid nights      | 11    | 1.046 | 0.362  | 11       | 10          | 0.650         |
| rings on archive pin                    | 12    | 1.020 | 0.249  | 12       | 10          | 0.688         |
| rings on archive pin, flag 0 only       | 12    | 0.935 | 0.094  | 12       | 8           | 0.678         |
| drop Dadu                               | 12    | 1.008 | 0.222  | 12       | 10          | 0.739         |
| drop Moro                               | 12    | 1.022 | 0.603  | 12       | 10          | 0.701         |
| drop Mehar                              | 12    | 1.108 | 0.360  | 12       | 11          | 0.676         |
| drop Thatta                             | 12    | 1.061 | 0.192  | 12       | 10          | 0.784         |
| control = mean of each town's log ratio | 12    | 0.987 | 0.516  | 12       | 9           | 0.754         |

The core is robust: every specification but the gap filled band gives 0.94 to 1.11. Ring 1 to 3 km
is robust under flags 0 and 1 (0.93 to 1.09 across the same rows), but falls to 0.663 under flag 0
only (4 years above p97.5). The reason is in the quality flags:

| zone           | share flagged ephemeral (flag 1), days −28 to −8 | on Urs nights, days 0 to 2 | share with no retrieval, Urs nights |
| -------------- | ------------------------------------------------ | -------------------------- | ----------------------------------- |
| core 0 to 1 km | 0.061                                            | 0.171                      | 0.310                               |
| ring 1 to 3 km | 0.034                                            | 0.227                      | 0.362                               |
| ring 3 to 8 km | 0.008                                            | 0.045                      | 0.405                               |
| control towns  | 0.04 to 0.11                                     | 0.08 to 0.10               | 0.27 to 0.51                        |

> **Corrected 7 November 2026 (Phase 2):** for the data used here this reading is wrong. The asset is Collection 2, where NASA defines flag 1 as "Poor-quality, Main Algorithm (Outlier, Potential cloud contamination or other issues)" and flag 0 as the only high quality value (Collection 2.0 user guide, Table 9). "Ephemeral" is the Collection 1 table, which the Earth Engine catalogue still prints. Phase 2 makes flag 0 the main measure and uses the cloud mask to test whether flag 1 on urs nights is light or cloud (`PHASE2_PLAN.md`, decision 4; documents in `pipeline/gis/sources/ntl/blackmarble_docs/`). The shares in this table are measured; what flag 1 means is not as stated in the next
> paragraph. On flag 0 alone the core is 0.996 (fresh extraction), 12 of 12 years positive.

The algorithm calls light that appears suddenly "ephemeral", and festival lighting is exactly that.
Excluding flag 1 removes part of the event itself, which is why flag 0 only is a lower bound rather
than a cleaner measure. The gap filled band replaces missing nights with earlier values, which on
Urs nights are pre festival values, so it dilutes a three night event by construction.

The ring 3 to 8 km rows (`results/s03.md`) never exceed their p97.5 and swing with the day 0 shift
(−0.02 to 0.55). Check 5 shows why.

## Check 4: inference

| test                                                                | core 0 to 1 km    | ring 1 to 3 km    | ring 3 to 8 km |
| ------------------------------------------------------------------- | ----------------- | ----------------- | -------------- |
| years                                                               | 12                | 13                | 13             |
| mean statistic                                                      | 1.070             | 1.019             | 0.314          |
| A. season restricted RI, pooled mean, p                             | 5e−06             | 5e−06             | 0.073          |
| A. years with own season p < 0.05 (floor 1/61 = 0.016)              | 9                 | 10                | 2              |
| B. same moon phase RI, p                                            | 2e−05             | 2e−05             | 2e−05          |
| C. years above own season placebo median; exact sign test p         | 12 of 12; 0.00024 | 13 of 13; 0.00012 | 8 of 13; 0.29  |
| D. daily panel, year fixed effects: b (log points), CR1 se          | 1.054, 0.112      | 0.990, 0.142      | 0.203, 0.129   |
| D. p, t with G−1 = 11 df                                            | 1.4e−06           | 1.5e−05           | 0.14           |
| D. p, wild cluster restricted bootstrap, Webb weights, 99,999 draws | 5e−05             | 0.00012           | 0.146          |

A draws each year's placebo from days 31 to 60 either side of its own Urs (outside the windows),
so the null shares the Urs's season, and averages across years (200,000 draws). B draws from the 18th
of the other eleven Hijri months, which share the moon phase. D clusters on Urs year; with 12
clusters the bootstrap and the t(G−1) reference are the honest small sample versions.

**Where the brightening comes from.** Each series on its own, against its own season null:

| series                | own log ratio, mean | season null mean | excess | p brighter | p darker |
| --------------------- | ------------------- | ---------------- | ------ | ---------- | -------- |
| Sehwan core           | 0.929               | −0.134           | 1.063  | 0.000      | 1.000    |
| Sehwan ring 1 to 3 km | 0.843               | −0.084           | 0.927  | 0.000      | 1.000    |
| control mean          | −0.175              | −0.082           | −0.093 | 0.855      | 0.146    |
| Dadu                  | −0.176              | −0.076           | −0.100 | 0.785      | 0.215    |
| Moro                  | −0.232              | −0.030           | −0.203 | 0.935      | 0.065    |
| Mehar                 | 0.182               | −0.062           | 0.244  | 0.084      | 0.916    |
| Thatta                | −0.111              | −0.023           | −0.087 | 0.750      | 0.250    |

Nearly all of the 1.07 is Sehwan getting brighter; the controls dim by a statistically
insignificant 0.09.

### What one treated unit allows

Every test above is a comparison across time within one town. It establishes that the Urs nights
are extreme for Sehwan: more extreme than any other window in Sehwan's own season, at its own moon
phase, against its own year. It cannot establish that Urs festivals in general brighten their towns,
or by how much. Two limits follow from having one treated unit, as in Conley and Taber's
treatment of few treated groups. First, the clusters in D are years, not places, so the standard
error describes year to year variation at Sehwan, not variation across shrines. Second, anything that
happens every Sha'ban at Sehwan and nowhere else would be attributed to the Urs. The moon phase
placebo removes the lunar cycle and the season placebo removes the solar season, but neither can
remove a Sehwan specific religious calendar. That is acceptable for this estimand, because the
festival is defined as the bundle, but it means the Sehwan number is a case, not an estimate of a
population effect. Only Phase 2 can supply variation across places.

## Check 5: the 3 to 8 km dip before the Urs

**It is moonlight.** The dip is the same in Sha'ban as on the 18th of every other Hijri month:

| series         | Sha'ban, days −8 to −3 | other months, days −8 to −3 | difference |
| -------------- | ---------------------- | --------------------------- | ---------- |
| core 0 to 1 km | 0.064                  | −0.088                      | 0.152      |
| ring 1 to 3 km | −0.183                 | −0.220                      | 0.037      |
| ring 3 to 8 km | −0.896                 | −0.871                      | −0.026     |
| control mean   | −0.087                 | −0.007                      | −0.080     |

Days −8 to −3 before the 18th are the nights around full moon: mean lunar irradiance rises from 0.5
on days −20 to −12 to 116.6 on day −4, and the moon is up on every night from day −6 to day +2 in
every year. A regression of log radiance on lunar irradiance bins, with year by month fixed effects,
shows that moonlight darkens the dim outer ring (median radiance about 0.5 nW) and barely touches the
bright zones:

| lunar irradiance | core   | ring 1 to 3 km | ring 3 to 8 km | controls (range) |
| ---------------- | ------ | -------------- | -------------- | ---------------- |
| 30 to 60         | 0.064  | −0.026         | −0.643         | −0.05 to 0.04    |
| 60 to 100        | −0.022 | −0.188         | −0.991         | −0.08 to 0.01    |
| above 100        | −0.051 | −0.330         | −1.166         | −0.15 to −0.03   |

The direction, darker under a bright moon, is the opposite of residual moonlight left in the
radiance; it fits the BRDF and lunar correction subtracting too much on dim pixels (UNVERIFIED as a
mechanism; the size of the effect is measured). On lunar adjusted radiance the dip disappears (ring
3 to 8 km minus control, days −8 to −3: −0.809 raw, +0.084 adjusted), and the outer ring's Urs
statistic becomes 0.546 against a moon placebo of −0.164 (season RI p 0.021, against 0.34 raw). The
core moves from 1.070 to 1.035. So the Urs may well reach the outer ring, but only modestly, and
only after a correction this pilot had to estimate.

A moon down sample cannot replace the adjustment: no Urs year has a valid moon down night anywhere
from day −6 to day +2, because the 18th of a Hijri month always falls three to four nights after full
moon (lunar irradiance peaks on day −4).

**Shab e Barat does not brighten the controls.** On 15 Sha'ban (day −3) the control mean is 0.094
log points darker than on the 15th of other months (Welch p 0.60). Dadu, Moro and Mehar are
slightly brighter (0.19 to 0.29, p 0.24 to 0.33), and Thatta is darker (−0.27, p 0.21). None is
distinguishable from zero, and the reference window (days −28 to −8) does not include day −3 in any
case. The press reports mosque illumination for Shab e Barat in Hyderabad in 2025 and 2026; at 500 m
and on these nights it does not register.

## Check 6: growth in the effect, 2013 to 2025

| series (held years 2013 to 2026, n = 12)       | slope per year | OLS p | Spearman rho |
| ---------------------------------------------- | -------------- | ----- | ------------ |
| core statistic                                 | 0.052          | 0.019 | 0.65         |
| core excess over its own season placebo median | 0.032          | 0.280 | 0.29         |
| Urs level, core (nW)                           | 3.29           | 0.011 | 0.72         |
| increment over baseline (nW)                   | 2.69           | 0.022 | 0.59         |
| baseline, core (nW)                            | 0.60           | 0.135 | 0.39         |
| ring 1 to 3 km minus core (footprint)          | 0.023          | 0.354 | 0.09         |
| ephemeral share, core, Urs nights              | −0.008         | 0.522 | −0.17        |

The statistic grows, mostly because Urs nights got brighter while the baseline did not. But:

1. **Year and season are one variable here.** The Urs moved from 27 June (2013) to 6 February
   (2026), and the correlation of year with Urs day of year is −1.000. Subtracting each year's own
   season placebo median removes the trend's significance (p 0.28). One shrine cannot separate a
   growing festival from a festival moving into the clearer, longer nights of winter; the Urs takes
   about 33 years to cycle the solar year.
2. **Reported attendance cannot discriminate.** The press figures (`results/s06_attendance.csv`)
   are almost all official forecasts or official claims, and they barely vary: 1.5 million (2013),
   2.5 million (2019, 2022, 2023, 2025), 3 million (2024, 2026). Spearman with the core statistic
   over these 7 years: rho 0.54, p 0.21. The same year draws incompatible figures: in 2024 the
   Deputy Commissioner expected 3 million while Dawn estimated half a million on day two; in 2026
   Dawn's preview said "several hundred thousand" and the Chief Minister afterwards claimed over 3
   million; the 2025 figure was 2.5 million at the time and 2.8 million a year later. Before 2017
   there are only forecasts, no official totals after the event. These numbers measure what officials say, not crowds.
3. **More lighting is at least as consistent.** The electricity company (HESCO) was instructed to
   exempt Sehwan from load shedding during the Urs in 2013, 2017, 2018, 2022, 2024 and 2025, and
   outages were reported in 2012, 2014 and 2018. Shrine illumination is reported in 2015, 2019,
   2022, 2024 and 2026. Supply and decoration move light without any change in crowds. No rupee
   figure for Urs running costs was found.
4. **The cancelled years are a weak dose check, not a clean one.** 2020 (cancelled, about a hundred
   devotees dispersed) scores 0.34 on one valid night; 2021 (cancelled, but a local journalist put
   the crowd at "around 30 per cent to 40 per cent" of normal) scores 0.15, p 0.49. Both are low, as a
   festival effect predicts, but 2021's partial crowd producing almost no light is equally
   consistent with the official lighting and organisation being what the satellite sees.

Verdict on check 6: the growth is equally consistent with more lighting, with more people, and with
the season. It should not be reported as growth in the festival.

## Implications for Phase 2

- **Day 0.** Use a sourced Pakistani date per shrine and year, not Umm al Qura, and keep ±1 day as a
  robustness row. A decision is needed on the rule (asked in the chat; see below).
- **Main measure.** Flags 0 and 1 as the main specification, flag 0 only as the lower bound, never the
  gap filled band. Extract at 500 m with a weighted mean, or record the scale.
- **Moonlight.** Shrines whose urs fall on different Hijri days sit at different moon phases, so
  date by stack fixed effects do not absorb moonlight. Lunar adjust every zone, or include lunar
  irradiance bins with zone specific coefficients, and keep the same moon phase placebo per shrine.
- **Reference window.** Days −28 to −8 already sits mostly under a dark moon for an urs on the 18th;
  for other Hijri days the reference window must be chosen on lunar grounds as well as before
  arrivals begin.
- **Inference.** With five or six shrines, clusters by shrine are few. Wild cluster bootstrap with
  Webb weights, randomisation inference across shrines and placebo dates, and per shrine results
  shown beside the pooled one.
- **Context.** `pipeline/gis/research/stata/U_urs.do` (HANDOVER §9.469) found no urs effect
  (+0.015 asinh, p 0.71) across 56 shrines using monthly composites. A three night event averaged
  into a month is diluted about tenfold, and most of those shrines are small; the two results do not
  conflict, but Phase 2 should say why it uses daily data.
- **A non light outcome** is still needed before any of this is read as economic activity.

## Decisions asked in the chat (7 November 2026)

Recorded here; asked in the chat, where the answers belong.

1. Approve Phase 2.
2. The folder path of the collected ArcGIS datasets, for control towns.
3. Day 0 rule: the Pakistani (press or Auqaf announced) Gregorian date, or Umm al Qura.
4. Main measure: flags 0 and 1 as main with flag 0 only as the bound.

Answers (Rauf, in the chat, 7 November 2026): 1. approved; 2. the datasets are in `pipeline/gis`; 3. the date announced by the press or Auqaf; 4. "whatever is more credible and makes more sense for the
project … ideally I would recommend using NASA". Applied as flag 0 (NASA's only high quality value) for the
main measure, after it turned out that flag 1 is "poor quality" in Collection 2 (see caveat 4). Phase 2 is
specified in `PHASE2_PLAN.md`.

## Files

| file                                  | what                                                                                 |
| ------------------------------------- | ------------------------------------------------------------------------------------ |
| `common.py`                           | loading, the statistic (loop and vectorised, asserted equal), Urs dates, press dates |
| `ee_extract.py`                       | fresh VNP46A2 extraction to `data/urs_shock/viirs_daily_v2.csv`                      |
| `s01_reproduce.py` to `s06_growth.py` | one script per check; tables in `results/`                                           |
| `inputs/town_centres.csv`             | shrine and town coordinates from four sources                                        |
| `inputs/press_sehwan_urs.csv`         | 176 press items with URL and quote; read its notes column for unverified rows        |
| `README.md`                           | rebuild commands and gotchas                                                         |
