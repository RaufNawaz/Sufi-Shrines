# Study guide 2: the correlations, what stood, and what to build the thesis on

_1 November 2026, branch `research/shrines-econometrics`. Written for Rauf's thesis. It follows each correlation
from first sighting to final verdict: which stood out in the scan, which survived verification, which were then
modelled and tested, and which are safe to work with. The data behind it is in
`STUDY_GUIDE_1_DATA_2026-11-01.md`. Every number is from `pipeline/gis/research/stata/results/` and
`findings/findings_tables.md` as run on 1 November 2026: re-run rather than quote._

---

## Part 1. How correlations were found and filtered

Each correlation went through four gates. Most stopped at the first or second.

| Gate                  | What happened                                                                                                                                                                                             | Code                                     |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| **1. Scan**           | Every shrine measure against every welfare indicator: 3,540 district tests and 1,521 tehsil tests in round 1, plus the satellite and election variables in round 2. Benjamini-Hochberg q within each family. | `explore_round1.py`, `explore_round2.py` |
| **2. Concordance**    | Kept only if the sign holds in sources whose biases run opposite ways: OSM (more shrines mapped in richer places) **and** GeoNames (more in poorer places), plus the archive and DOAM.                       | same                                     |
| **3. Design**         | A Stata model built for the question: fixed effects, placebo, spatial SEs, Oster's δ, wild bootstrap, spec curve.                                                                                         | `stata/*.do`                             |
| **4. Stress**         | Strict data (no judgment layers or substitutions), settlement history (round 2), historical census (partition), package cross-checks.                                                                     | `S_strict.do`, `R2_settlement.do`, `P_partition.do`, `V_packages.do` |

**The model in the scan.** z(outcome) on z(log(1 + shrine count)), with log population and log area.
- Districts: province fixed effects.
- Tehsils: district fixed effects, so a tehsil is compared only with others in its own district.
- Hexagons: district fixed effects, SEs clustered by district.

**Why gate 2 matters.** OSM alone produced **166** district-level "discoveries" at q < 0.10. The main measure
produced **1**. Most of what one biased source finds is its bias.

---

## Part 2. The whole funnel at a glance

| #   | Correlation                                                      | Stood out (scan)?             | Survived concordance? | Modelled as | Final verdict                                          | Work with it? |
| --- | ---------------------------------------------------------------- | ----------------------------- | --------------------- | ----------- | ------------------------------------------------------ | ------------- |
| 1   | Shrine cells are brighter, wealthier, more literate              | Yes, strongly                 | Yes, every source     | A           | **Explained: old settlement, not the shrine**          | **Yes**, reframed |
| 2   | More shrines, fewer households owning farmland                   | Yes                           | Yes                   | B1          | **Stands** (correlation)                               | **Yes, the main one** |
| 3   | More shrines, lower literacy (Malik-Mirza direction)             | Yes, in curated lists         | **No**: OSM reverses  | B2          | Null within districts; sign depends on the source      | As a methods point |
| 4   | Hindu temples and schooling, Punjab                              | Yes                           | Partly (DOAM-led)     | D, P        | **Robust correlation, not a partition legacy**         | **Yes, as an open puzzle** |
| 5   | Shrines and housing poverty, birth registration                  | Yes                           | No: OSM reverses      | none        | Fragile                                                | No            |
| 6   | Shrines in floodplains (religion as insurance)                   | At district level             | n/a                   | hexagon test | Null locally: flood-prone regions, drier ground       | As a null     |
| 7   | Pooled shrine density and better welfare                         | Yes                           | Only without urban control | none   | Fragile: composition and urbanity                      | No            |
| 8   | Colonial gazetteer shrines and today's outcomes                  | No                            | n/a                   | B2          | Null (±0.1 SD)                                         | As a null     |
| 9   | Shrines and conflict deaths (UCDP)                               | No                            | n/a                   | none        | Null                                                   | No            |
| 10  | Shrines and Barelvi / Deobandi votes                             | No                            | n/a                   | C1          | Null                                                   | As a null     |
| 11  | Spiritual-title winners and the 2002-08 BA rule                  | Weak                          | n/a                   | C2, C3      | Null; the pre-trend fails                              | As a null     |
| 12  | Auqaf-administered vs other shrines                              | Yes                           | n/a                   | A5          | Larger premium = selection (the state took big shrines) | Descriptively |
| 13  | Shrine cells were settled earlier (1975, 1992)                   | Yes (round 2)                 | Yes, t 3-9 every source | H1        | **Stands**                                             | **Yes**       |
| 14  | Shrine cells grow less (lights)                                  | Yes (round 2)                 | Yes, but…             | H3          | **Artefact** of the DN-63 cap                          | No            |
| 15  | Shrine cells' population grew faster 1975-2000                   | Yes (round 2)                 | Yes                   | H4          | Fails the mosque placebo                               | No            |
| 16  | 2024: the Form 47 → revised-count change and shrines             | No                            | n/a                   | E (F1-F4)   | Null                                                   | As a null     |
| 17  | Does the urs light up the shrine?                                | Causal design                 | n/a                   | U           | Null at monthly resolution; bound ≈ 8%                 | **Yes, as a design** |

---

## Part 3. The ones that stood

### 3.1 B1: shrines and landlessness (the strongest substantive result)

_In depth, with the effect in percentage points and the spec-curve correction: `B1_LANDLESSNESS_2026-11-01.md`._

**The finding.** A standard deviation more Muslim shrines in a district goes with about 0.15 SD fewer households
owning agricultural land (PSLM 2019-20), with province FE and population, area and urban share held fixed.

| Check                                    | Result                                                                    |
| ---------------------------------------- | ------------------------------------------------------------------------- |
| Main set (archive + DOAM)                | −0.15 SD (p 0.02); Conley 100 km p 0.01                                   |
| Each source                              | Archive −0.12, DOAM −0.12, OSM −0.18, saints only −0.15, verified final set −0.16; GeoNames −0.11 (n.s.); Wikidata ≈ 0 (87 places) |
| Adding mosques and geography             | −0.17 SD, p 0.006                                                         |
| Oster's δ (exact, `psacalc`)             | ≈ 10: unobservables would need to be 10× as important as the controls    |
| Spec curve                               | 1 of 128 significantly positive (Wikidata, no FE); main set negative in 16 of 16 |
| Strict data, no substitutions            | −0.19 SD, p 0.007                                                         |
| Settlement history (round 2)             | Main −0.11 (p 0.07); archive −0.15 (p < 0.001); every source keeps the sign |

**Weak spots to know.**
- **Rural households only:** the main estimate falls to −0.11 (p 0.14). Saints' shrines (−0.15, p 0.008) and the
  archive (−0.13, p 0.007) hold.
- **Direction is unknown.** Shrines may sit in unequal places, or shrine families may have acquired land. The data
  cannot separate them.
- **n = 129 districts** with PSLM values.

**How to write it.** "Districts with more Muslim shrines have fewer landowning households, in every source and net
of settlement history; consistent with Malik and Mirza's account of shrine families as a landed elite." Not "shrines
cause landlessness".

**To strengthen it:**
1. Auqaf takeover dates (auction schedules by circle, gazette notifications) for a staggered diff-in-diff on the
   1998 → 2017 → 2023 census tehsil panel.
2. Malik and Malik (2017)'s list of shrine families, through a library, to replace name-based titles.
3. Land inequality, not just ownership, if the PSLM microdata carries landholding size (not yet checked).

### 3.2 A, reframed: shrines mark old settlement

**What was seen.** Within a district, a hexagon with a shrine is brighter at night (+4.5 DN, t 7.0), wealthier on
Meta's index (+0.15, t 8.4), has more literate women (+3.8 pp) and more private clinics (+4.0 per 100k). The pattern
holds in every source, even GeoNames (biased toward poor places).

**What was tested.**
- **Mosque placebo:** the premium halves but stays.
- **Distance gradient:** concentrated in the shrine's own cell.
- **Oster's δ:** 0.26 for light and 0.32 for wealth, which is fragile.
- **Settlement history (round 2):** shrine cells were already more built up in 1975 and 1990, more populous in 1975,
  and brighter in 1992, at t 3-9 in every source (H1). With those three pre-existing measures held fixed, the premium
  falls 75-90% and is not significant:
  - light +4.5 → +0.45;
  - women's literacy +3.8 → +0.4;
  - clinics +4.0 → +0.9.
- A small wealth-index residual (+0.03, p 0.02) remains.

**What it means.** The shrine is a marker of an old town, not a cause of today's prosperity. That is a usable,
verified finding: shrines are reliable markers of historical settlement nodes, verifiable from satellite archives.

**Do not claim:** a "shrine premium" in welfare.

### 3.3 D: Hindu temples and schooling in Punjab (robust, meaning open)

**The finding.** In 36 Punjab districts, holding Muslim shrines, size, urban share and settlement history fixed,
districts with more Hindu temples (archive + DOAM) show:
- better children's reading (MICS) +0.66 SD;
- higher literacy +0.43;
- fewer girls aged 15-19 married −0.38;
- fewer children never schooled −0.45 (before the settlement-history controls).

**What it survives:** settlement history (H5); the strict data; the 1931 religious share, settlement history and
documentation volume together. With all three held fixed (P5): reading +0.81, literacy +0.55, girls married −0.64,
wild-bootstrap p < 0.01.

**What the partition design showed** (Census 1931 and 1951, transcribed):
- Temple counts do not track the 1931 Hindu+Sikh share (r = −0.04).
- The 1931 share, the size of the 1947 exodus, predicts no outcome today.
- It does predict the 1951 refugee share (first-stage F 10.8, as Bharadwaj, Khwaja and Mian found). The refugee
  share predicts nothing either.
- So **D is not a partition legacy.**

**Weak spots to know.**
- **It rests on DOAM's temple listings.** The archive's own temples give reading +0.52 (p 0.004) but literacy only
  +0.28 (n.s.), and with every P5 control the archive's temples lose it.
- **OSM's temples are positive but not significant,** and OSM's temple counts fall where the 1931 share was higher
  (−0.36, p 0.006).
- **Within districts the sign flips** (tehsil literacy −0.06, p 0.03). It is a pattern across districts, not within
  them.
- **Only 36 districts and 17 clusters of 1931 districts.**

**How to use it.** As a robust puzzle. Its likely meaning is the geography of surviving pre-1947 built heritage, or
where DOAM surveyed. Testing that would need DOAM's survey history or colonial-era school data, which this
project does not have.

### 3.4 The methodological finding: who counted the shrines decides the sign

This may be the most original contribution, and it is fully verified.
- OSM's shrine mapping rises with wealth (+0.50 log points per SD of the wealth index); GeoNames' falls (−0.38).
- The Malik-Mirza literacy penalty appears in the curated lists (archive −0.15, Wikidata −0.13) and **reverses in
  OSM** (+0.11).
- One wealth-biased source made 166 false "discoveries"; the main measure made 1.
- **The rule it suggests:** any paper on an online shrine list should keep only correlations that hold in sources
  whose biases run opposite ways.

---

## Part 4. Nulls worth writing up

A well-powered null with a stated bound is a result. Four are good enough for a thesis chapter.

| Design | Question | Result | Why it is informative |
| ------ | -------- | ------ | --------------------- |
| **U** urs × Hijri drift | Does the festival brighten the shrine relative to its own town? | +0.015 asinh, wild-bootstrap 95% CI −0.05 to +0.08, randomization inference p 0.71 (56 shrines, Auqaf dates governing) | Causal by construction. It bounds a month-averaged festival effect below about 8%. Daily Black Marble data (Earthdata login) is the natural next test. *Run 7 November 2026 through Earth Engine (`research/urs_shock/PHASE2_REPORT.md`): about +0.40 log points on urs nights at ten shrine towns, bootstrap p 0.033. Nothing in NO₂ or long-run growth (`PHASE3_REPORT.md`).* |
| **E** Form 47, 2024 | Did the post-poll revision move where shrines are dense, or for titled candidates? | 1 of 100 tests significant at 5%; minimum BH q 0.87; within-seat, titled candidates gained no more | Built on the ECP's own scans, hashed per value. A clean answer to a live question. |
| **P** partition | Is D the 1947 exodus or the refugee inflow? | Neither predicts today's schooling | Uses the original 1931 and 1951 census tables. Rules out the obvious story. |
| **C** BA rule, 2002-08 | Did degree requirements shift seats to spiritual-title families? | Pre-trend fails (1993 as large as 2002); wild-bootstrap p ≈ 0.10 | Shows why name-based lineage is too weak; motivates the Malik and Malik list. |

**B2** (Malik-Mirza with today's data) is also null within districts (±0.1 SD). It is not a refutation: their
598-shrine database and 1931 denominators are not public. Say so.

---

## Part 5. What looked interesting and fell apart

Useful for a "what we checked" section and for a committee's "did you consider…".

- **Shrine cells grow less (H3).** The harmonized night-light series is capped at DN 63, so bright cells cannot
  grow. On uncapped VIIRS radiance the slowdown disappears.
- **Shrine cells' population grew faster (H4).** +4%, smaller than a mosque cell's +9%, only in 1975-90, and absent in
  the observed built-up change. Old settlement nodes grew; shrines are not special.
- **Auqaf shrines' larger premium (A5).** Real, but selection: the state took over the large, endowed shrines.
- **Housing poverty, birth registration, pooled welfare (round 1, 5 and 7).** Each holds in some sources and reverses
  in OSM.
- **GeoNames as an instrument for OSM (B3).** Kleibergen-Paap F 3.3, and their errors are not independent of
  welfare. A diagnostic only.
- **Muslim shrines and lower literacy in Punjab.** Inside the D regression the shrine count is negative (−0.38 SD).
  It holds in the archive and DOAM but reverses in OSM (+0.29): the same source split as finding 3.

---

## Part 6. What to go ahead with

In order of how much weight each can bear:

1. **B1, landlessness.** The headline empirical chapter. Correlational, robust across every test here. Strengthen it
   with Auqaf takeover dates or the Malik and Malik shrine-family list.
2. **The source-concordance method.** A short methods chapter or paper. Fully verified, easy to replicate, and
   relevant to anyone using OSM, GeoNames or Wikidata for religious sites.
3. **A reframed: shrines as markers of historical settlement.** A descriptive result with satellite evidence from
   1975. It also warns that cross-sectional shrine-welfare correlations mostly measure town age.
4. **The urs design (U).** The one causal design. The monthly null and its 8% bound are reportable now; daily
   data would make it a full chapter. That needs an Earthdata token (`EARTHDATA_TOKEN`, environment only).
5. **D, temples and schooling.** Present it as a robust correlation whose obvious explanation (partition) has been
   ruled out, with the DOAM dependence stated plainly.

**Do not build on:** C, E, B2, or the round-1 fragile items as positive claims. Report them as tested nulls.

**Caveats that apply to everything.**
- **Ecological:** results describe places, not people or individual shrines.
- **Small samples:** district models have about 129 units; the Punjab models have 36.
- **Nothing here is causal except U's design,** and U found nothing at monthly resolution.

---

## Where every number lives

| What                              | File                                                         |
| --------------------------------- | ------------------------------------------------------------ |
| Every result row                  | `pipeline/gis/research/stata/results/<design>.csv`           |
| Generated tables per finding      | `pipeline/gis/research/findings/findings_tables.md`          |
| Round 1 list                      | `docs/research/SHRINE_CORRELATIONS_ROUND1.md`                |
| Round 2 tests                     | `docs/research/SHRINE_CORRELATIONS_ROUND2.md`                |
| Designs and package cross-checks  | `docs/research/SHRINES_ECONOMETRICS_2026-10-31.md`           |
| On the map                        | the viewer's **Research findings** drawer (`pipeline/gis/viewer/index.html`) |

Rebuild everything: `bash pipeline/gis/research/run_all.sh`.
