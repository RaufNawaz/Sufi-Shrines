# The Urs Shock, Phase 2: ten shrine towns

7 November 2026. Specified in [PHASE2_PLAN.md](PHASE2_PLAN.md) before any Phase 2 estimate (three recorded
deviations at its end). Every number below is in `results/p2_results.md`, written by `p2_estimate.py`; day 0 is
built by `p2_day0.py` (`results/p2_day0.md`). Night lights measure illumination, not income or welfare.
[PHASE3_REPORT.md](PHASE3_REPORT.md) (8 November 2026) looks for this urs light in two other places. It finds no
trace in daytime NO₂, which is too coarse to see a town, and none in long-run growth.

## Verdict

**The urs brightens its shrine town, and not only at Sehwan.** Across ten shrine towns chosen by a fixed rule
from the Auqaf urs calendars, the shrine's 1 km core is about **0.40 log points brighter** on urs nights than in
the weeks before, relative to four control towns each (about 1.5 times as bright). The pooled mean of shrine
means is 0.402 (joint randomisation inference p = 1e−05); the stacked daily panel gives 0.407 (CR1 se 0.183;
wild cluster restricted bootstrap p = 0.033, t(9) p = 0.054). The light builds over the week before, peaks on the
urs nights, and is gone a week later (`results/p2_eventstudy.png`). It stays within about a kilometre: the 1 to
3 km ring moves by 0.12 (p 0.31), the 3 to 8 km ring by nothing.

**The effect is concentrated, and the shrines where it is absent are mostly the shrines whose dates are in
doubt.** Five shrines are bright and individually significant against both placebo sets (Bhit Shah 1.26,
Sharaqpur 0.99, Sehwan 0.80, Kot Mithan 0.67, Bulri 0.45), Sialkot is modest (0.26, p 0.008). Of the four that
show nothing, three are shrines where the press contradicts the calendar or finds no urs at all (Jam Datar, Daira
Din Panah, Mir Masum Shah). With those three left out, the pooled estimate is 0.61 and the panel 0.70.

**Sachal Sarmast (Daraza) is darker than its controls** on urs nights (−0.31; season p 0.998 for brighter). Its
urs falls on 13 to 15 Ramadan, when every town lights up for sehri and the comparison is with nights straddling
Sha'ban and Ramadan. This is reported, not explained.

**The welfare link shows nothing, as ten shrines must.** The four characteristics fixed in advance (Meta
relative wealth, grid electricity, literacy, poverty rate) have rank correlations between −0.30 and 0.10 with the
shrine estimates, every permutation p above 0.4. This is no evidence for or against a relation: ten points
cannot detect a moderate one. It says the brightest festivals are not simply the richest or the poorest places.

## What changed from Phase 1

1. **The quality flag.** NASA's Collection 2 guide defines flag 1 as "poor quality: outlier, potential cloud
   contamination". Phase 1 had used the Collection 1 meaning ("ephemeral lights"), still printed by the Earth
   Engine catalogue. The main measure is now flag 0 only, NASA's high quality value (decision 4). Flags 0 and 1
   together give 0.511 / 0.491, a little larger.
2. **The cloud mask cannot adjudicate flag 1.** In every shrine and window, 100% of flag 1 pixels are marked
   clear by `QF_Cloud_Mask`; the retrieval runs only on pixels the mask calls clear, so flag 1 always means "an
   outlier on a cloud free night". On urs nights the flag 1 share rises at Bhit Shah (8% → 24%), Sehwan (7% →
   18%) and Daraza (5% → 14%) and falls elsewhere. So `ntl_q0c1` equals `ntl_q01`, and whether the outliers are
   festival light or undetected cloud stays open; flag 0 only is the conservative choice either way.
3. **Day 0 from Pakistani sources** (decision 3), never Umm al-Qura. 148 urs are dated: by the press (48) or by
   the Auqaf Hijri day counted from Pakistan's announced month start (100; Ruet-e-Hilal, 108 month starts
   sourced in 149 rows). Where both exist they agree exactly in 31 of 35 urs and within a day in the other 4, so the calendar
   route stands in for the press almost perfectly. Day 0 falls 0 to 2 days after Umm al-Qura (1 day in 122 of 148, 2 in 17, 0 in 9).
4. **Lunar adjustment** fitted outside every festival window. Without it the panel estimate keeps its size
   (0.391) but its standard error nearly doubles (0.317).

## The dating conflicts

The press contradicts the Auqaf calendar at four shrines (`inputs/p2_date_conflicts.csv`):

| shrine                      | Auqaf calendar         | press                                                                        | satellite on Auqaf dates | satellite on press dates |
| --------------------------- | ---------------------- | ---------------------------------------------------------------------------- | ------------------------ | ------------------------ |
| Jam Datar (SD-21)           | 2 to 5 Rajab           | mid November to early December, six years, a different Hijri month each year | 0.14, p 0.80             | 0.13, p 0.49 (6 urs)     |
| Bulri Shah Karim (SD-37)    | 14 to 16 Dhu al-Qa'dah | 5 to 7 Dhu al-Qa'dah (The Nation 2024)                                       | **0.45, p 0.010**        | 0.04, p 0.59             |
| Daira Din Panah (PB-DGK-14) | 3 to 4 Sha'ban         | 31 August 2016; "August 21-22 every year" (snippets)                         | −0.13, p 0.90            | 0.20 (1 urs)             |
| Mir Masum Shah (SD-28)      | 14 Sha'ban             | no urs report in 15 years                                                    | −0.11, p 0.87            | —                        |

The satellite does not settle Jam Datar, which is dark on both sets of dates. At Bulri it favours the calendar.
Which rule governs is Rauf's decision (asked 7 November 2026); every estimate is computed under all three:

| rule                                   | shrines | pooled A | panel B | panel p (t, G−1) |
| -------------------------------------- | ------- | -------- | ------- | ---------------- |
| Auqaf calendar governs (pre specified) | 10      | 0.402    | 0.407   | 0.054            |
| press governs                          | 9       | 0.450    | 0.490   | 0.057            |
| conflicting shrines dropped            | 6       | 0.612    | 0.695   | 0.035            |

## Robustness

From `results/p2_results.md` D. The pooled mean is between 0.31 and 0.61 in every row and its randomisation p
is below 1e−4 in every row. The panel estimate's t(G−1) p ranges from 0.017 to 0.25; it crosses 0.10 without
the lunar adjustment (0.249), without Sehwan (0.109) and without Kot Mithan (0.107). Dropping any single shrine leaves the pooled mean
between 0.31 (without Bhit Shah) and 0.48 (without Daraza). Day 0 shifted a day either way lowers it to 0.33 to
0.34, as a misdated three night event should. Sehwan with Phase 1's controls: unchanged (0.413).

## What ten shrines allow, and what they do not

- Inference across shrines now exists: ten clusters, a wild cluster bootstrap, and randomisation that redraws
  every shrine's placebo jointly. Ten clusters is still few; the bootstrap and t(9) p values are the honest ones,
  and they straddle 0.05.
- The sample is every Hijri dated, day precise Auqaf entry outside the cities, which is a rule, not a random
  draw. The 36 city entries are not analysed.
- Shared controls: some control towns serve two shrines (Daur, Sakrand, Sinjhoro, Naudero, Kurkali).
- Light is not activity. The light rises a week ahead, which fits decoration and preparation as well as crowds.
  A non light outcome (Sentinel-5P NO₂, daily since 2018) is the next test, and the welfare question needs either
  many more shrines (the city stratum, other provinces) or an outcome that moves with the festival.

## Files

| file                           | what                                                                                         |
| ------------------------------ | -------------------------------------------------------------------------------------------- |
| `p2_sample.py`                 | sample and control rule; `inputs/p2_sample.csv`, `inputs/p2_controls.csv`                    |
| `p2_extract.py`                | Earth Engine extraction; `data/urs_shock/viirs_daily_p2.csv` (358,249 zone-nights, 67 zones) |
| `p2_day0.py`                   | day 0 under the three conflict rules; `inputs/p2_events.csv`, `inputs/p2_press_clusters.csv` |
| `p2_estimate.py`               | A to D, Q, W and the conflicts table; `results/p2_*`                                         |
| `inputs/press_phase2_*.csv`    | press start dates, each with URL and verbatim quote (sindh_a, sindh_b, punjab, punjab_b)     |
| `inputs/pk_month_starts_*.csv` | Pakistan's announced month starts, each with URL and quote (a, b, c)                         |
| `inputs/p2_date_conflicts.csv` | the four conflicts and their evidence                                                        |
