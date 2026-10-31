# Shrines × welfare: round 1, the exploratory list

_31 October 2026. Exploratory, not causal. Code: `pipeline/gis/research/build_exposure.py`,
`explore_round1.py`, `explore_round1b.py`; outputs in `pipeline/gis/research/round1/`. Every number below
is from those files as run on this date; re-run rather than quote._

## How the scan was done

- **Exposure** (Rauf, 31 Oct): **main = the archive's pinned sites + DOAM's inventory, every tradition**
  (923 places with a point). Robustness: each source on its own (archive 166, DOAM 806, OSM 1,010,
  GeoNames 1,834, Wikidata, the final verified set), plus the 142 colonial Punjab gazetteer shrines
  (Malik & Mirza 2015, App. 1) mapped to modern tehsils (115) or districts (27,
  `round1/../exposure/gazetteer_tehsil_map.csv`).
- **Model**: z(outcome) on z(log(1+count)), with log population and log area, HC1. District level:
  province FE (160 districts). Tehsil level: **district FE**, so tehsils are compared only with others in
  the same district (577; 299 where census outcomes exist). Hexagon (H3 r6, 19,197 populated): district
  FE, SEs clustered by district.
- **Scale**: 3,540 district and 1,521 tehsil tests, all logged. Benjamini–Hochberg q within each
  exposure's family.
- **The filter that matters: source concordance.** OSM's shrine mapping rises with wealth and GeoNames'
  falls with it (`shrine_sources/district_counts/README.md`: +0.50 and −0.38 log points per SD of
  RWI). **A correlation is called "standing" only if it keeps its sign across sources with opposite
  biases**, above all OSM *and* GeoNames.

A number to keep in mind: OSM alone produced **166** district-level "discoveries" at q < 0.10, against
1 for the main measure. Most of what a single wealth-biased source finds is the bias.

## The list

Verdicts: **Stands** (concordant and survives the obvious control) · **Fragile** (one source, or
gone within districts) · **Null** · **Pending** (data being built).

| # | Correlation | Evidence | Verdict |
|---|---|---|---|
| 1 | **Local shrine premium.** Within the same district, a hexagon with a shrine is brighter, wealthier, more literate and has more private clinics than one without, at equal population. | Main (Muslim): nightlights +4.5 (t = 7.0), RWI +0.15 (t = 8.4), women literate +3.8 pp (t = 4.9), private facilities +4.0 per 100k (t = 5.5). **Same sign in OSM, GeoNames, archive, DOAM**; GeoNames, biased toward poor places, still +1.9 nightlights (t = 4.1). GDP per capita: no. Travel time to a city: no consistent sign. | **Stands** → design A |
| 2 | **Saints' shrines and landlessness.** Districts with more Muslim shrines have fewer households owning agricultural land. | PSLM share of households owning land: −0.15 SD (main), −0.14 archive, −0.11 DOAM, **−0.16 OSM, −0.11 GeoNames**, net of urban share and province FE. Only Wikidata disagrees (+0.02, few points). Saints' shrines alone: −0.18 SD, q = 0.08. Fits Malik & Mirza's mechanism (shrine families as landed elites). | **Stands, weakly** → design B |
| 3 | **Muslim shrines and lower literacy** (the Malik–Mirza direction). | District: archive −0.15 SD, Wikidata −0.13 (both p < 0.01), DOAM −0.07, but **OSM +0.11, GeoNames +0.05**. Within districts (tehsil, district FE): ≈ 0 in every source. | **Fragile.** The sign depends on who counted the shrines: itself a finding worth writing down. Tested properly in design B with the colonial gazetteer. |
| 4 | **Hindu temples and higher literacy, fewer child marriages** (a partition legacy: temple density as a trace of pre-1947 Hindu commercial towns). | District, net of Muslim and Sikh sites and urban share: literacy +0.20 SD, never attended school −0.19, girls 15–19 ever married −0.18, MICS reading skills +0.35 (all p < 0.01). Reading skills hold in archive, DOAM and OSM (+0.26, +0.36, +0.25); the rest is **DOAM only**; OSM and GeoNames ≈ 0. **Within districts the sign flips** (literacy −0.06). | **Fragile**: a regional pattern (which districts), not a local one. Kept as exploratory D. |
| 5 | Muslim shrines and housing poverty (one-room homes +0.31 SD), lower birth registration (−0.22). | Main, archive and DOAM agree; OSM reverses. | **Fragile** (single bias direction) |
| 6 | **Shrines in floodplains** (Ager & Ciccone 2018: agricultural risk → religious institutions). | District: DOAM Muslim sites +0.33 SD on 2022 flood exposure. **Hexagon, within district: shrines are slightly *less* likely in cells flooded in 2010** (−0.0006 per pp, t = −2.8), nothing for 2022. | **Null locally**: shrines are in flood-prone regions (the Indus plain) but on the drier ground within them. Recorded as tested. |
| 7 | Pooled shrine density and "better welfare" at district level (private facilities +0.26 SD, q = 0.008; fewer teen marriages; less cattle). | Concordant across 3–4 sources without the urban control; most of it is non-Muslim heritage sites and urbanity. | **Fragile** (composition + urbanity) |
| 8 | Colonial gazetteer shrines (Punjab) and today's outcomes, within districts. | Tehsil, district FE: nothing at p < 0.05 (best: housing kacha +0.08, p = 0.06). | **Null** in this spec; replication of Malik–Mirza's own spec is in design B |
| 9 | Shrines and conflict deaths (UCDP). | No source, no level. | **Null** |
| 10 | **Shrines and religious-party votes**: Barelvi (TLP) up, Deobandi (JUI) down where shrines are dense. | Election panel being built. | **Pending** → design C |
| 11 | **Shrines and spiritual-lineage politicians** (Pir/Makhdoom/Sahibzada winners), and the 2002–08 BA-degree requirement as a shock. | Election panel being built. | **Pending** → design C |
| 12 | **Auqaf-administered vs independent shrines**: does state takeover of shrine revenue change the local premium of #1? | Register → place matching being built. | **Pending** → design A heterogeneity |

## What this round says, in plain words

1. **Coarse shrine–welfare correlations are mostly geography and documentation.** At district level,
   whatever a source counts tends to track where that source looked. Within a district they shrink to
   under 0.1 SD.
2. **Two patterns survive the source test.** The local premium of #1 holds in every source at hexagon
   level, and the landlessness of #2 holds across the sources with opposite biases at district level.
   They pull in different directions: shrines sit in locally better-off places (#1) inside regions
   with more unequal land (#2). That is consistent with Malik and Mirza's picture of shrines as nodes of a
   landed, hierarchical order.
3. **The Malik–Mirza literacy penalty is real in curated lists and disappears in OSM.** Any shrine
   paper using a single online source should be read with that in mind.

## Designs that follow (round 2)

- **A. The local shrine premium.** Hexagon level, district FE; placebo with OSM mosques (a non-shrine
  place of worship, mapped with the same bias); distance gradient; colonial fair attendance as a
  pre-determined intensity; heterogeneity by Auqaf administration; Conley SEs; Oster's δ.
- **B. Land and literacy (Malik–Mirza).** Gazetteer shrines per capita (Punjab) and the main measure;
  errors-in-variables IV (instrument one source's count with an independently built one); Oster's δ;
  spec curve over sources.
- **C. Shrines and votes.** District × election panel: (i) TLP and JUI shares on shrine density;
  (ii) a continuous diff-in-diff and event study of spiritual-title winners around the 2002 BA rule.
- **D. Partition legacy (exploratory).** Hindu/Sikh heritage density and literacy, with the province-
  and district-level caveats above.
- **E. Proposed, not run: urs and monthly nightlights.** Urs dates follow the Hijri calendar, which
  drifts 11 days a year against the solar (and agricultural) calendar. That moves each shrine's
  festival through the seasons, which separates the festival from seasonality: an event study of
  monthly VIIRS radiance in shrine hexagons around the urs. Needs EOG monthly composites (registration
  required).
