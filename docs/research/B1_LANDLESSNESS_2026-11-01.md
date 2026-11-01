# B1 in depth: shrines and landlessness

_1 November 2026, branch `research/shrines-econometrics`. A closer look at the headline correlation in
`STUDY_GUIDE_2_CORRELATIONS_2026-11-01.md` §3.1, written for Rauf's thesis. The numbers come from
`pipeline/gis/research/stata/results/` (`B_D_district.csv`, `R2_settlement.csv`, `S_strict.csv`, `V_packages.csv`),
`pipeline/gis/research/robustness/spec_curve_B1.csv` and `pipeline/gis/research/stata/data/district.csv`, as run
on 1 November 2026. Re-run them rather than quoting these numbers._

---

## 1. The finding

Districts with more Muslim shrines have a smaller share of households that own agricultural land.

- **Outcome:** share of households owning agricultural land, PSLM 2019-20. Across the 129 districts with a
  value, the mean is 26.5% (median 23.5, SD 16.8, range 0.1-75.7). The rural-household version has 124 districts,
  mean 31.4%, SD 17.1.
- **Exposure:** log(1 + Muslim shrine count) in the main set (the archive's pinned sites plus DOAM's inventory).
- **Controls:** province fixed effects, log population, log area and urban share. Outcome and exposure are
  standardised on the estimation sample.
- **Size:** one SD more shrines goes with 0.15 SD less landownership, about **2.5 percentage points** (0.154 ×
  16.8), from a mean of 26.5%. That conversion is computed here; the other research documents report SD units
  only.

## 2. Every source

The result holds across shrine lists whose biases run in opposite directions: OSM maps more shrines in wealthier
places, GeoNames in poorer ones. That is why it passed the concordance gate that most round-1 correlations failed.
Coefficients are in SD units with HC1 standard errors.

| Source                                 | All households  | Rural households |
| -------------------------------------- | --------------- | ---------------- |
| Main set (archive + DOAM)              | −0.15 (p 0.02)  | −0.11 (p 0.14)   |
| Saints' shrines only                   | −0.15 (p 0.006) | −0.15 (p 0.008)  |
| Archive only                           | −0.12 (p 0.009) | −0.13 (p 0.007)  |
| DOAM only                              | −0.12 (p 0.05)  | −0.08 (n.s.)     |
| OSM (biased toward wealthier places)   | −0.18 (p 0.02)  | −0.16 (p 0.10)   |
| GeoNames (biased toward poorer places) | −0.11 (n.s.)    | −0.07 (n.s.)     |
| Wikidata (87 places)                   | ≈ 0             | ≈ 0              |

## 3. Robustness

| Check                                                                       | Result                                                                       |
| --------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Conley spatial SEs, 100 km                                                  | p 0.01; own Mata code and `acreg` agree to three decimals                    |
| Adding mosques, elevation, ruggedness, rivers, climate and crop suitability | −0.17 SD, p 0.006 (the coefficient grows)                                    |
| Oster's δ, exact root from `psacalc`                                        | 10.1 (rural households 7.1); the first-order approximation overstated it at 30.7 |
| Strict data: every judgment layer removed                                   | −0.17 (base controls), −0.18 (geography controls, p 0.003)                   |
| Strict data plus no substitutions (no Kontur population, no parent-district values) | −0.19 SD, p 0.008, n 124                                             |
| Settlement history (built-up 1975, GHS population 1975, DMSP 1992)          | Main −0.15 → −0.11 (p 0.07); archive −0.12 → −0.15 (p < 0.001); every source keeps its sign |
| Specification curve, 128 specifications                                     | Median −0.14; 62% significantly negative; **1** significantly positive (Wikidata, no fixed effects, +0.09, p 0.046); the main set and the verified final set are significantly negative in 16 of 16 each |

**The settlement-history check is the one that matters.** The same three controls removed 75-90% of the local
"shrine welfare premium" (finding A), which turned out to be the age of the town. Landlessness survives them, and
the archive's estimate strengthens, so B1 is not only a proxy for old settlement.

**Correction, 1 November 2026.** Until today the research documents and the findings generator said "0 of 128
specifications significantly positive." `spec_curve_B1.csv` holds one: Wikidata's count, with no fixed effects.
The sentence is corrected in `summarize_findings.py`, its outputs (`findings.json`, `findings_tables.md`,
`viewer/research_payload.json`), `SHRINES_ECONOMETRICS_2026-10-31.md` and `STUDY_GUIDE_2_CORRELATIONS_2026-11-01.md`.
The count is still typed into the generator's prose rather than read from the spec-curve output, because
`run_all.sh` runs `spec_curve.py` after `summarize_findings.py`. A re-run can let it go stale again.

## 4. Weak spots a committee will press on

1. **Direction is unknown.** Shrines may sit where land was already concentrated, or shrine families may have
   accumulated land over time. Malik and Mirza's account of shrine families as a landed elite fits either story,
   and this data cannot separate them.
2. **Among rural households, the main estimate is not significant** (p 0.14; 0.21 with settlement history).
   Saints' shrines and the archive still hold there. This matters because farmland ownership is mostly a rural
   question.
3. **The exposure is skewed.** Across all 160 districts the main set's Muslim shrine count has a median of 1, a mean
   of 4.2 and a maximum of 69. The log transform tempers this, and the sign survives the other transforms in the
   spec curve, but a few shrine-dense districts carry much of the variation.
4. **It measures ownership, not inequality.** A lower share of owners is consistent with concentrated holdings,
   but does not show it.
5. **It is ecological.** It describes districts, not households or individual shrines. n is 129.

## 5. How to phrase it

"Districts with more Muslim shrines have fewer landowning households, in every source and net of settlement
history; this is consistent with Malik and Mirza's account of shrine families as a landed elite."

Not "shrines cause landlessness."

## 6. Ways to strengthen it

1. **Auqaf takeover dates.** Build these from the auction schedules by circle (already downloaded, in Urdu) and
   the gazette notifications. They would allow a staggered diff-in-diff on the 1998 → 2017 → 2023 census tehsil
   panel (Callaway-Sant'Anna or Sun-Abraham). That is the only route here to a causal estimate.
2. **Malik and Malik (2017)'s list of shrine families**, obtained through a library. It would replace name-based
   title flags and could be linked to constituencies or land records.
3. **Landholding size in the PSLM microdata**, if the microdata carries it (not yet checked). It would turn
   "share who own" into an actual measure of land inequality.
