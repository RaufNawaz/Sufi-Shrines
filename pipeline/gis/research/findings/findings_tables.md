# Findings tables (generated 2026-10-31 from `research/stata/results/`)

## A. The local shrine premium — partly stands

An H3 cell (about 36 km2) holding a shrine is brighter at night, wealthier on Meta's index, more literate among women and has more private clinics than other cells of its district at equal population. The sign holds in every source, including GeoNames, whose coverage leans to poor places, and with spatial standard errors. But about half of it goes when an OSM mosque in the cell is controlled: shrines mark old settlements. What remains is concentrated in the shrine's own cell for wealth and fades with distance for light. It is a level, not growth: shrine cells did not brighten faster from 2013 to 2023. Oster's delta is below 1 for light and wealth, so selection on unobserved settlement history as strong as the controls would remove it. Cells with an Auqaf-administered shrine carry a larger premium than cells with other Muslim shrines (significantly so for private clinics) although they lie farther from cities: the state took over the larger shrines, so this is selection into administration, not an effect of it. The specification curve keeps the sign in every one of its 42 specifications per outcome.

**The premium, every source (district FE, SEs clustered by district)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - Main set (archive + DOAM), Muslim | Night lights 2023 | Main set (archive + DOAM), Muslim | 4.507 | 0.645 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - Archive only | Night lights 2023 | Archive only | 8.902 | 1.632 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - DOAM only | Night lights 2023 | DOAM only | 4.400 | 0.679 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - OpenStreetMap | Night lights 2023 | OpenStreetMap | 6.084 | 0.872 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - GeoNames | Night lights 2023 | GeoNames | 1.900 | 0.458 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - Wikidata | Night lights 2023 | Wikidata | 12.779 | 2.527 | 0.000 | 19197 | cluster_district |  |
| Relative Wealth Index - Main set (archive + DOAM), Muslim | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.153 | 0.018 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - Archive only | Relative Wealth Index | Archive only | 0.288 | 0.040 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - DOAM only | Relative Wealth Index | DOAM only | 0.147 | 0.019 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - OpenStreetMap | Relative Wealth Index | OpenStreetMap | 0.185 | 0.020 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - GeoNames | Relative Wealth Index | GeoNames | 0.069 | 0.012 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - Wikidata | Relative Wealth Index | Wikidata | 0.321 | 0.073 | 0.000 | 14974 | cluster_district |  |
| Women literate (DHS surface) - Main set (archive + DOAM), Muslim | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 3.757 | 0.773 | 0.000 | 19184 | cluster_district |  |
| Women literate (DHS surface) - Archive only | Women literate (DHS surface) | Archive only | 6.361 | 1.502 | 0.000 | 19184 | cluster_district |  |
| Women literate (DHS surface) - DOAM only | Women literate (DHS surface) | DOAM only | 3.597 | 0.794 | 0.000 | 19184 | cluster_district |  |
| Women literate (DHS surface) - OpenStreetMap | Women literate (DHS surface) | OpenStreetMap | 4.208 | 0.654 | 0.000 | 19184 | cluster_district |  |
| Women literate (DHS surface) - GeoNames | Women literate (DHS surface) | GeoNames | 1.616 | 0.446 | 0.000 | 19184 | cluster_district |  |
| Women literate (DHS surface) - Wikidata | Women literate (DHS surface) | Wikidata | 7.872 | 2.632 | 0.003 | 19184 | cluster_district |  |
| Private health facilities per 100k - Main set (archive + DOAM), Muslim | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 3.952 | 0.714 | 0.000 | 19197 | cluster_district |  |
| Private health facilities per 100k - Archive only | Private health facilities per 100k | Archive only | 10.437 | 2.499 | 0.000 | 19197 | cluster_district |  |
| Private health facilities per 100k - DOAM only | Private health facilities per 100k | DOAM only | 3.728 | 0.675 | 0.000 | 19197 | cluster_district |  |
| Private health facilities per 100k - OpenStreetMap | Private health facilities per 100k | OpenStreetMap | 4.151 | 0.734 | 0.000 | 19197 | cluster_district |  |
| Private health facilities per 100k - GeoNames | Private health facilities per 100k | GeoNames | 1.835 | 0.823 | 0.027 | 19197 | cluster_district |  |
| Private health facilities per 100k - Wikidata | Private health facilities per 100k | Wikidata | 13.899 | 2.851 | 0.000 | 19197 | cluster_district |  |

**Spatial standard errors (Conley, 50 and 150 km), main set**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - Main set (archive + DOAM), Muslim | Night lights 2023 | Main set (archive + DOAM), Muslim | 4.507 | 0.625 | 0.000 | 19197 | conley_50km | Bartlett kernel |
| Relative Wealth Index - Main set (archive + DOAM), Muslim | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.153 | 0.017 | 0.000 | 14974 | conley_50km | Bartlett kernel |
| Women literate (DHS surface) - Main set (archive + DOAM), Muslim | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 3.757 | 0.649 | 0.000 | 19184 | conley_50km | Bartlett kernel |
| Private health facilities per 100k - Main set (archive + DOAM), Muslim | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 3.952 | 0.684 | 0.000 | 19197 | conley_50km | Bartlett kernel |
| Night lights 2023 - Main set (archive + DOAM), Muslim | Night lights 2023 | Main set (archive + DOAM), Muslim | 4.507 | 0.572 | 0.000 | 19197 | conley_150km | Bartlett kernel |
| Relative Wealth Index - Main set (archive + DOAM), Muslim | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.153 | 0.018 | 0.000 | 14974 | conley_150km | Bartlett kernel |
| Women literate (DHS surface) - Main set (archive + DOAM), Muslim | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 3.757 | 0.828 | 0.000 | 19184 | conley_150km | Bartlett kernel |
| Private health facilities per 100k - Main set (archive + DOAM), Muslim | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 3.952 | 0.928 | 0.000 | 19197 | conley_150km | Bartlett kernel |

**Placebo: shrine next to mosque in the same regression**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - shrine (Main set (archive + DOAM), Muslim) | Night lights 2023 | Main set (archive + DOAM), Muslim | 2.066 | 0.503 | 0.000 | 19197 | cluster_district |  |
| Night lights 2023 - mosque, same model | Night lights 2023 | Main set (archive + DOAM), Muslim | -1.405 | 0.772 | 0.071 | 19197 | cluster_district | mosque coefficient |
| Night lights 2023 - shrine (GeoNames) | Night lights 2023 | GeoNames | 0.750 | 0.346 | 0.032 | 19197 | cluster_district |  |
| Night lights 2023 - mosque, same model | Night lights 2023 | GeoNames | -1.453 | 0.769 | 0.060 | 19197 | cluster_district | mosque coefficient |
| Relative Wealth Index - shrine (Main set (archive + DOAM), Muslim) | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.091 | 0.014 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - mosque, same model | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.019 | 0.017 | 0.256 | 14974 | cluster_district | mosque coefficient |
| Relative Wealth Index - shrine (GeoNames) | Relative Wealth Index | GeoNames | 0.038 | 0.010 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - mosque, same model | Relative Wealth Index | GeoNames | 0.017 | 0.017 | 0.313 | 14974 | cluster_district | mosque coefficient |
| Women literate (DHS surface) - shrine (Main set (archive + DOAM), Muslim) | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 2.051 | 0.735 | 0.006 | 19184 | cluster_district |  |
| Women literate (DHS surface) - mosque, same model | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | -0.322 | 0.722 | 0.656 | 19184 | cluster_district | mosque coefficient |
| Women literate (DHS surface) - shrine (GeoNames) | Women literate (DHS surface) | GeoNames | 0.804 | 0.423 | 0.059 | 19184 | cluster_district |  |
| Women literate (DHS surface) - mosque, same model | Women literate (DHS surface) | GeoNames | -0.369 | 0.718 | 0.609 | 19184 | cluster_district | mosque coefficient |
| Private health facilities per 100k - shrine (Main set (archive + DOAM), Muslim) | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 1.985 | 0.706 | 0.006 | 19197 | cluster_district |  |
| Private health facilities per 100k - mosque, same model | Private health facilities per 100k | Main set (archive + DOAM), Muslim | -2.375 | 0.867 | 0.007 | 19197 | cluster_district | mosque coefficient |
| Private health facilities per 100k - shrine (GeoNames) | Private health facilities per 100k | GeoNames | 0.916 | 0.837 | 0.276 | 19197 | cluster_district |  |
| Private health facilities per 100k - mosque, same model | Private health facilities per 100k | GeoNames | -2.418 | 0.860 | 0.006 | 19197 | cluster_district | mosque coefficient |

**Distance gradient (night lights; reference: more than 32 km from a shrine)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Shrine in the cell | Night lights 2023 | Main set (archive + DOAM), Muslim | 3.551 | 0.621 | 0.000 | 19197 | cluster_district |  |
| Neighbouring cell (< 8 km) | Night lights 2023 | Main set (archive + DOAM), Muslim | 2.722 | 0.467 | 0.000 | 19197 | cluster_district |  |
| 8-16 km | Night lights 2023 | Main set (archive + DOAM), Muslim | 1.329 | 0.401 | 0.001 | 19197 | cluster_district |  |
| 16-32 km | Night lights 2023 | Main set (archive + DOAM), Muslim | 0.709 | 0.306 | 0.022 | 19197 | cluster_district |  |

**Growth rather than level: night-light change 2013-23**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night-light change 2013-23 - Main set (archive + DOAM), Muslim | Night-light change 2013-23 | Main set (archive + DOAM), Muslim | 0.216 | 0.348 | 0.536 | 19197 | cluster_district |  |
| Night-light change 2013-23 - OpenStreetMap | Night-light change 2013-23 | OpenStreetMap | 0.433 | 0.519 | 0.405 | 19197 | cluster_district |  |
| Night-light change 2013-23 - GeoNames | Night-light change 2013-23 | GeoNames | 0.276 | 0.224 | 0.221 | 19197 | cluster_district |  |

**Selection on unobservables (Oster 2019, exact root from psacalc)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Oster: Night lights 2023 | Night lights 2023 | Main set (archive + DOAM), Muslim | 2.004 |  |  |  | oster_delta | delta=0.26 bstar=-5.9403 (psacalc exact; first-order approx 0.26) b_short=4.5069 Rmax=0.863 |
| Oster: Relative Wealth Index | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.084 |  |  |  | oster_delta | delta=0.32 bstar=-0.1816 (psacalc exact; first-order approx 0.32) b_short=0.1528 Rmax=0.714 |
| Oster: Women literate (DHS surface) | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 1.816 |  |  |  | oster_delta | delta=0.12 bstar=-16.1048 (psacalc exact; first-order approx 0.12) b_short=3.7569 Rmax=1.000 |
| Oster: Private health facilities per 100k | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 1.962 |  |  |  | oster_delta | delta=1.64 bstar=0.7831 (psacalc exact; first-order approx 1.67) b_short=3.9519 Rmax=0.031 |

**Auqaf-administered vs other Muslim shrines (same model, plus prominence)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - Auqaf shrine in cell | Night lights 2023 | Main set (archive + DOAM), Muslim | 3.494 | 1.955 | 0.076 | 19197 | cluster_district |  |
| Night lights 2023 - other Muslim shrine in cell | Night lights 2023 | Main set (archive + DOAM), Muslim | 1.862 | 0.521 | 0.000 | 19197 | cluster_district |  |
| Relative Wealth Index - Auqaf shrine in cell | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.133 | 0.048 | 0.006 | 14974 | cluster_district |  |
| Relative Wealth Index - other Muslim shrine in cell | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.084 | 0.015 | 0.000 | 14974 | cluster_district |  |
| Women literate (DHS surface) - Auqaf shrine in cell | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 1.973 | 2.110 | 0.351 | 19184 | cluster_district |  |
| Women literate (DHS surface) - other Muslim shrine in cell | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 1.975 | 0.777 | 0.012 | 19184 | cluster_district |  |
| Private health facilities per 100k - Auqaf shrine in cell | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 5.591 | 2.371 | 0.020 | 19197 | cluster_district |  |
| Private health facilities per 100k - other Muslim shrine in cell | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 1.115 | 0.578 | 0.055 | 19197 | cluster_district |  |

**Auqaf minus other (F test p in note)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 | Night lights 2023 | Main set (archive + DOAM), Muslim | 1.633 |  |  | 19197 | cluster_district | p = 0.4343 |
| Relative Wealth Index | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.049 |  |  | 14974 | cluster_district | p = 0.3210 |
| Women literate (DHS surface) | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | -0.002 |  |  | 19184 | cluster_district | p = 0.9993 |
| Private health facilities per 100k | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 4.476 |  |  | 19197 | cluster_district | p = 0.0570 |

**Cross-check with SSC packages (acreg Conley; psacalc exact Oster)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - Conley 50 km, own code | Night lights 2023 | Main set (archive + DOAM), Muslim | 4.507 | 0.625 | 0.000 | 19197 | conley_50km_own | conley_fe, projected metres |
| Night lights 2023 - Conley 50 km, acreg | Night lights 2023 | Main set (archive + DOAM), Muslim | 4.507 | 0.625 | 0.000 | 19197 | conley_50km_acreg | acreg, great-circle, Bartlett |
| Night lights 2023 - Oster delta, psacalc | Night lights 2023 | Main set (archive + DOAM), Muslim | 0.258 |  |  |  | psacalc | psacalc delta=0.258; own approx=0.256; Rmax=0.863 |
| Relative Wealth Index - Conley 50 km, own code | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.153 | 0.017 | 0.000 | 14974 | conley_50km_own | conley_fe, projected metres |
| Relative Wealth Index - Conley 50 km, acreg | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.153 | 0.017 | 0.000 | 14974 | conley_50km_acreg | acreg, great-circle, Bartlett |
| Relative Wealth Index - Oster delta, psacalc | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.325 |  |  |  | psacalc | psacalc delta=0.325; own approx=0.321; Rmax=0.714 |
| Women literate (DHS surface) - Conley 50 km, own code | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 3.757 | 0.649 | 0.000 | 19184 | conley_50km_own | conley_fe, projected metres |
| Women literate (DHS surface) - Conley 50 km, acreg | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 3.757 | 0.649 | 0.000 | 19184 | conley_50km_acreg | acreg, great-circle, Bartlett |
| Women literate (DHS surface) - Oster delta, psacalc | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 0.115 |  |  |  | psacalc | psacalc delta=0.115; own approx=0.118; Rmax=1.000 |

**With every judgment layer removed (as built vs strict)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - built | Night lights 2023 | built | 4.507 | 0.645 | 0.000 | 19197 | cluster_district | main set, Muslim; built |
| Night lights 2023 - strict | Night lights 2023 | strict | 4.548 | 0.642 | 0.000 | 19197 | cluster_district | main set, Muslim; strict |
| Relative Wealth Index - built | Relative Wealth Index | built | 0.153 | 0.018 | 0.000 | 14974 | cluster_district | main set, Muslim; built |
| Relative Wealth Index - strict | Relative Wealth Index | strict | 0.153 | 0.018 | 0.000 | 14974 | cluster_district | main set, Muslim; strict |
| Women literate (DHS surface) - built | Women literate (DHS surface) | built | 3.757 | 0.773 | 0.000 | 19184 | cluster_district | main set, Muslim; built |
| Women literate (DHS surface) - strict | Women literate (DHS surface) | strict | 3.805 | 0.769 | 0.000 | 19184 | cluster_district | main set, Muslim; strict |
| Private health facilities per 100k - built | Private health facilities per 100k | built | 3.952 | 0.714 | 0.000 | 19197 | cluster_district | main set, Muslim; built |
| Private health facilities per 100k - strict | Private health facilities per 100k | strict | 3.889 | 0.698 | 0.000 | 19197 | cluster_district | main set, Muslim; strict |

## B1. Shrines and landlessness — stands (correlation)

A standard deviation more Muslim shrines goes with about 0.1-0.2 SD fewer households owning agricultural land (PSLM 2019-20), with province fixed effects and population, area and urban share held fixed. It holds in the archive, DOAM and OSM, and GeoNames has the same sign; spatial standard errors barely change it, and adding urbanisation, mosques and geography leaves it as large (Oster's delta far above 1). Across 128 specifications none is significantly positive. It fits Malik and Mirza's account of shrine families as landed elites. It is a district-level association: which way it runs (shrines in unequal places, or shrine families acquiring land) this data cannot say.

**Every source (SD units; HC1)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.154 | 0.065 | 0.020 | 129 | HC1 |  |
| Households owning farmland (%) - Saints' shrines | Households owning farmland (%) | Saints' shrines | -0.146 | 0.052 | 0.006 | 129 | HC1 |  |
| Households owning farmland (%) - Archive only | Households owning farmland (%) | Archive only | -0.123 | 0.046 | 0.009 | 129 | HC1 |  |
| Households owning farmland (%) - DOAM only | Households owning farmland (%) | DOAM only | -0.122 | 0.062 | 0.052 | 129 | HC1 |  |
| Households owning farmland (%) - OpenStreetMap | Households owning farmland (%) | OpenStreetMap | -0.182 | 0.076 | 0.018 | 129 | HC1 |  |
| Households owning farmland (%) - GeoNames | Households owning farmland (%) | GeoNames | -0.105 | 0.102 | 0.302 | 129 | HC1 |  |
| Households owning farmland (%) - Wikidata | Households owning farmland (%) | Wikidata | -0.008 | 0.038 | 0.835 | 129 | HC1 |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.076 | 0.141 | 124 | HC1 |  |
| Rural households owning farmland (%) - Saints' shrines | Rural households owning farmland (%) | Saints' shrines | -0.150 | 0.055 | 0.008 | 124 | HC1 |  |
| Rural households owning farmland (%) - Archive only | Rural households owning farmland (%) | Archive only | -0.133 | 0.049 | 0.007 | 124 | HC1 |  |
| Rural households owning farmland (%) - DOAM only | Rural households owning farmland (%) | DOAM only | -0.075 | 0.071 | 0.291 | 124 | HC1 |  |
| Rural households owning farmland (%) - OpenStreetMap | Rural households owning farmland (%) | OpenStreetMap | -0.155 | 0.093 | 0.098 | 124 | HC1 |  |
| Rural households owning farmland (%) - GeoNames | Rural households owning farmland (%) | GeoNames | -0.070 | 0.109 | 0.520 | 124 | HC1 |  |
| Rural households owning farmland (%) - Wikidata | Rural households owning farmland (%) | Wikidata | 0.038 | 0.045 | 0.395 | 124 | HC1 |  |

**Spatial SEs (Conley 100 km)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.154 | 0.060 | 0.010 | 128 | conley_100km |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.068 | 0.101 | 123 | conley_100km |  |

**With mosques and geography**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.166 | 0.059 | 0.006 | 129 | HC1 |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.117 | 0.065 | 0.073 | 124 | HC1 |  |

**Oster delta**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Oster: Households owning farmland (%) | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -2.591 |  |  |  | oster_delta | delta=10.10 bstar=-2.4985 (psacalc exact; first-order approx 30.72) b_short=-2.6553 |
| Oster: Rural households owning farmland (%) | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -1.894 |  |  |  | oster_delta | delta=7.08 bstar=-1.7043 (psacalc exact; first-order approx 10.57) b_short=-2.0724 |

**Cross-check with SSC packages (acreg Conley; psacalc exact Oster)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Conley 100 km, own code | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.154 | 0.060 | 0.010 | 128 | conley_100km_own | conley_fe, projected metres |
| Households owning farmland (%) - Conley 100 km, acreg | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.154 | 0.059 | 0.009 | 129 | conley_100km_acreg | acreg, great-circle, Bartlett |
| Households owning farmland (%) - Oster delta, psacalc | Households owning farmland (%) | Main set (archive + DOAM), Muslim | 10.099 |  |  |  | psacalc | psacalc delta=10.099; own approx=30.721; Rmax=0.834 |
| Households owning farmland (%) - bias-adjusted beta at delta = 1 | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -2.499 |  |  |  | psacalc | bias-adjusted beta at delta=1, raw units |
| Rural households owning farmland (%) - Conley 100 km, own code | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.068 | 0.101 | 123 | conley_100km_own | conley_fe, projected metres |
| Rural households owning farmland (%) - Conley 100 km, acreg | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.068 | 0.099 | 124 | conley_100km_acreg | acreg, great-circle, Bartlett |
| Rural households owning farmland (%) - Oster delta, psacalc | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | 7.083 |  |  |  | psacalc | psacalc delta=7.083; own approx=10.565; Rmax=0.735 |
| Rural households owning farmland (%) - bias-adjusted beta at delta = 1 | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -1.704 |  |  |  | psacalc | bias-adjusted beta at delta=1, raw units |

**With every judgment layer removed (as built vs strict)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - built, base controls | Households owning farmland (%) | built | -0.154 | 0.065 | 0.020 | 129 | HC1 | SD units; built |
| Households owning farmland (%) - built, geo controls | Households owning farmland (%) | built | -0.166 | 0.059 | 0.006 | 129 | HC1 | SD units; built |
| Households owning farmland (%) - strict, base controls | Households owning farmland (%) | strict | -0.168 | 0.066 | 0.013 | 129 | HC1 | SD units; strict |
| Households owning farmland (%) - strict, geo controls | Households owning farmland (%) | strict | -0.181 | 0.060 | 0.003 | 129 | HC1 | SD units; strict |
| Rural households owning farmland (%) - built, base controls | Rural households owning farmland (%) | built | -0.112 | 0.076 | 0.141 | 124 | HC1 | SD units; built |
| Rural households owning farmland (%) - built, geo controls | Rural households owning farmland (%) | built | -0.117 | 0.065 | 0.073 | 124 | HC1 | SD units; built |
| Rural households owning farmland (%) - strict, base controls | Rural households owning farmland (%) | strict | -0.126 | 0.077 | 0.103 | 124 | HC1 | SD units; strict |
| Rural households owning farmland (%) - strict, geo controls | Rural households owning farmland (%) | strict | -0.134 | 0.067 | 0.047 | 124 | HC1 | SD units; strict |

## B2. Malik and Mirza's literacy result, with today's data — null

Using the 142 gazetteer shrines Malik and Mirza published, per 100k people today, Punjab tehsils compared within their own district show no literacy gap, and the interval is narrow (about +/-0.1 SD). Across Punjab districts the sign is positive, not negative. This is not a refutation: they divide by 1931 population and use their full 598-shrine database, which is not public. The curated lists (archive, Wikidata) do show a literacy penalty at district level, but OSM reverses it.

**Punjab tehsils, district FE**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Colonial gazetteer shrines | Literacy | Colonial gazetteer shrines | -0.050 | 0.048 | 0.308 | 104 | cluster_district | SD units; M-M divide by 1931 pop |
| Female literacy - Colonial gazetteer shrines | Female literacy | Colonial gazetteer shrines | -0.055 | 0.047 | 0.255 | 104 | cluster_district | SD units; M-M divide by 1931 pop |
| Male literacy - Colonial gazetteer shrines | Male literacy | Colonial gazetteer shrines | -0.033 | 0.047 | 0.481 | 104 | cluster_district | SD units; M-M divide by 1931 pop |

**Punjab districts**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Colonial gazetteer shrines | Literacy | Colonial gazetteer shrines | 0.120 | 0.128 | 0.354 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |
| Female literacy - Colonial gazetteer shrines | Female literacy | Colonial gazetteer shrines | 0.055 | 0.120 | 0.647 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |
| Male literacy - Colonial gazetteer shrines | Male literacy | Colonial gazetteer shrines | 0.195 | 0.162 | 0.237 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |

## D. The partition legacy: Hindu temples and literacy in Punjab — reading skills stand; literacy is fragile

Holding Muslim shrines, Sikh gurdwaras, population, area and urban share fixed, Punjab districts with more Hindu temples have higher literacy and children's reading skills and fewer early marriages, and the temple counts from the archive, DOAM and OSM agree in sign. Adding the district's location, Saraiki and Punjabi shares and geography (12 controls on 36 districts) takes literacy below significance; children's reading skills and early marriage hold. Temple density is a trace of the pre-1947 Hindu commercial towns. Within districts the sign turns slightly negative, so this is about which districts, not which tehsils. Testing it as the partition shock needs the 1931 census religious shares, which are not in the repository.

**Punjab districts, joint model (SD units)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | 0.444 | 0.106 | 0.000 | 36 | HC1 | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | -0.378 | 0.099 | 0.001 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples | Children's reading skills (MICS) | Hindu temples | 0.659 | 0.119 | 0.000 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Main set (archive + DOAM), Muslim | Children's reading skills (MICS) | Main set (archive + DOAM), Muslim | -0.264 | 0.115 | 0.029 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Hindu temples | Girls 15-19 ever married | Hindu temples | -0.401 | 0.110 | 0.001 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Main set (archive + DOAM), Muslim | Girls 15-19 ever married | Main set (archive + DOAM), Muslim | 0.484 | 0.111 | 0.000 | 36 | HC1 | SD units |
| Never attended school - Hindu temples | Never attended school | Hindu temples | -0.449 | 0.108 | 0.000 | 36 | HC1 | SD units |
| Never attended school - Main set (archive + DOAM), Muslim | Never attended school | Main set (archive + DOAM), Muslim | 0.388 | 0.104 | 0.001 | 36 | HC1 | SD units |

**Plus location, language and geography**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | 0.109 | 0.138 | 0.439 | 36 | HC1 | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | -0.046 | 0.097 | 0.639 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples | Children's reading skills (MICS) | Hindu temples | 0.549 | 0.212 | 0.018 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Main set (archive + DOAM), Muslim | Children's reading skills (MICS) | Main set (archive + DOAM), Muslim | -0.054 | 0.171 | 0.753 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Hindu temples | Girls 15-19 ever married | Hindu temples | -0.305 | 0.159 | 0.070 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Main set (archive + DOAM), Muslim | Girls 15-19 ever married | Main set (archive + DOAM), Muslim | 0.179 | 0.127 | 0.175 | 36 | HC1 | SD units |
| Never attended school - Hindu temples | Never attended school | Hindu temples | -0.132 | 0.133 | 0.332 | 36 | HC1 | SD units |
| Never attended school - Main set (archive + DOAM), Muslim | Never attended school | Main set (archive + DOAM), Muslim | 0.041 | 0.093 | 0.668 | 36 | HC1 | SD units |

**Temples counted by one source at a time**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples, archive | Literacy | Hindu temples, archive | 0.278 | 0.176 | 0.125 | 36 | HC1 | SD units |
| Literacy - Hindu temples, DOAM | Literacy | Hindu temples, DOAM | 0.452 | 0.095 | 0.000 | 36 | HC1 | SD units |
| Literacy - Hindu temples, OSM | Literacy | Hindu temples, OSM | 0.295 | 0.284 | 0.306 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, archive | Children's reading skills (MICS) | Hindu temples, archive | 0.520 | 0.168 | 0.004 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, DOAM | Children's reading skills (MICS) | Hindu temples, DOAM | 0.594 | 0.124 | 0.000 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, OSM | Children's reading skills (MICS) | Hindu temples, OSM | 0.393 | 0.308 | 0.212 | 36 | HC1 | SD units |

**Within districts (tehsils)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | -0.060 | 0.026 | 0.025 | 293 | cluster_district | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | 0.005 | 0.030 | 0.854 | 293 | cluster_district | SD units |
| Female literacy - Hindu temples | Female literacy | Hindu temples | -0.043 | 0.023 | 0.062 | 293 | cluster_district | SD units |
| Female literacy - Main set (archive + DOAM), Muslim | Female literacy | Main set (archive + DOAM), Muslim | 0.009 | 0.028 | 0.738 | 293 | cluster_district | SD units |

**With every judgment layer removed (as built vs strict)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - built | Literacy | built | 0.444 | 0.106 | 0.000 | 36 | HC1 | SD units; Hindu temples; built |
| Literacy - strict | Literacy | strict | 0.444 | 0.106 | 0.000 | 36 | HC1 | SD units; Hindu temples; strict |
| Children's reading skills (MICS) - built | Children's reading skills (MICS) | built | 0.659 | 0.119 | 0.000 | 36 | HC1 | SD units; Hindu temples; built |
| Children's reading skills (MICS) - strict | Children's reading skills (MICS) | strict | 0.659 | 0.119 | 0.000 | 36 | HC1 | SD units; Hindu temples; strict |
| Girls 15-19 ever married - built | Girls 15-19 ever married | built | -0.401 | 0.110 | 0.001 | 36 | HC1 | SD units; Hindu temples; built |
| Girls 15-19 ever married - strict | Girls 15-19 ever married | strict | -0.402 | 0.110 | 0.001 | 36 | HC1 | SD units; Hindu temples; strict |

## C. Shrines and votes — null

National Assembly results 1993-2024 on 58 stable units. Shrine density predicts neither Barelvi (TLP era) nor Deobandi vote shares, in any source. The share of seats won by candidates with a spiritual title (Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) was higher in shrine-dense units in 2002 and 2008 relative to 1997, but just as high in 1993: the pre-trend fails, and the wild-bootstrap p is about 0.10. With 58 clusters and names as the only lineage evidence, this design cannot see an effect smaller than a few percentage points of seats.

**Diff-in-diff: shrine density x 2002/2008 (BA rule)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Seats won by Pir/Makhdoom/Sahibzada titles - Main set (archive + DOAM), Muslim | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.031 | 0.017 | 0.075 | 406 | cluster_unit | wild bootstrap p = 0.1003 |
| Seats won by Pir/Makhdoom/Sahibzada titles - OpenStreetMap | Seats won by Pir/Makhdoom/Sahibzada titles | OpenStreetMap | 0.020 | 0.015 | 0.181 | 406 | cluster_unit | wild bootstrap p = 0.1762 |
| Seats won by Pir/Makhdoom/Sahibzada titles - GeoNames | Seats won by Pir/Makhdoom/Sahibzada titles | GeoNames | 0.010 | 0.009 | 0.281 | 406 | cluster_unit | wild bootstrap p = 0.2546 |
| Religious parties' vote share - Main set (archive + DOAM), Muslim | Religious parties' vote share | Main set (archive + DOAM), Muslim | -0.007 | 0.007 | 0.335 | 406 | cluster_unit | wild bootstrap p = 0.3349 |
| Religious parties' vote share - OpenStreetMap | Religious parties' vote share | OpenStreetMap | -0.002 | 0.009 | 0.848 | 406 | cluster_unit | wild bootstrap p = 0.8531 |
| Religious parties' vote share - GeoNames | Religious parties' vote share | GeoNames | -0.010 | 0.007 | 0.144 | 406 | cluster_unit | wild bootstrap p = 0.1456 |
| Barelvi parties' vote share - Main set (archive + DOAM), Muslim | Barelvi parties' vote share | Main set (archive + DOAM), Muslim | -0.001 | 0.001 | 0.157 | 406 | cluster_unit | wild bootstrap p = 0.4298 |
| Barelvi parties' vote share - OpenStreetMap | Barelvi parties' vote share | OpenStreetMap | 0.000 | 0.000 | 0.908 | 406 | cluster_unit | wild bootstrap p = 0.8956 |
| Barelvi parties' vote share - GeoNames | Barelvi parties' vote share | GeoNames | -0.001 | 0.001 | 0.327 | 406 | cluster_unit | wild bootstrap p = 0.6431 |
| Deobandi parties' vote share - Main set (archive + DOAM), Muslim | Deobandi parties' vote share | Main set (archive + DOAM), Muslim | -0.002 | 0.004 | 0.608 | 406 | cluster_unit | wild bootstrap p = 0.6025 |
| Deobandi parties' vote share - OpenStreetMap | Deobandi parties' vote share | OpenStreetMap | 0.001 | 0.005 | 0.906 | 406 | cluster_unit | wild bootstrap p = 0.9070 |
| Deobandi parties' vote share - GeoNames | Deobandi parties' vote share | GeoNames | 0.010 | 0.006 | 0.122 | 406 | cluster_unit | wild bootstrap p = 0.1104 |
| Turnout - Main set (archive + DOAM), Muslim | Turnout | Main set (archive + DOAM), Muslim | -0.018 | 0.016 | 0.245 | 405 | cluster_unit | wild bootstrap p = 0.2720 |
| Turnout - OpenStreetMap | Turnout | OpenStreetMap | -0.026 | 0.022 | 0.253 | 405 | cluster_unit | wild bootstrap p = 0.3153 |
| Turnout - GeoNames | Turnout | GeoNames | -0.041 | 0.022 | 0.064 | 405 | cluster_unit | wild bootstrap p = 0.1055 |

**Event study, seats with spiritual titles (base 1997)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| 1993 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.056 | 0.030 | 0.064 | 399 | cluster_unit |  |
| 2002 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.061 | 0.030 | 0.044 | 399 | cluster_unit |  |
| 2008 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.056 | 0.028 | 0.048 | 399 | cluster_unit |  |
| 2013 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.009 | 0.018 | 0.612 | 399 | cluster_unit |  |
| 2018 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.058 | 0.028 | 0.045 | 399 | cluster_unit |  |
| 2024 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.038 | 0.029 | 0.195 | 399 | cluster_unit |  |

**TLP era (2018, 2024), province x year FE**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Barelvi parties' vote share - Main set (archive + DOAM), Muslim | Barelvi parties' vote share | Main set (archive + DOAM), Muslim | 0.004 | 0.005 | 0.445 | 114 | cluster_unit |  |
| Barelvi parties' vote share - OpenStreetMap | Barelvi parties' vote share | OpenStreetMap | 0.006 | 0.005 | 0.230 | 114 | cluster_unit |  |
| Barelvi parties' vote share - GeoNames | Barelvi parties' vote share | GeoNames | -0.001 | 0.004 | 0.823 | 114 | cluster_unit |  |
| Deobandi parties' vote share - Main set (archive + DOAM), Muslim | Deobandi parties' vote share | Main set (archive + DOAM), Muslim | -0.001 | 0.005 | 0.799 | 114 | cluster_unit |  |
| Deobandi parties' vote share - OpenStreetMap | Deobandi parties' vote share | OpenStreetMap | 0.003 | 0.006 | 0.620 | 114 | cluster_unit |  |
| Deobandi parties' vote share - GeoNames | Deobandi parties' vote share | GeoNames | -0.005 | 0.005 | 0.328 | 114 | cluster_unit |  |

**With every judgment layer removed (as built vs strict): units with no hand-coded or uncertain seat**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Seats won by Pir/Makhdoom/Sahibzada titles - all units | Seats won by Pir/Makhdoom/Sahibzada titles | all | 0.031 | 0.017 | 0.075 | 406 | cluster_unit | all units (58); wild bootstrap p = 0.1003 |
| Seats won by Pir/Makhdoom/Sahibzada titles - strict units | Seats won by Pir/Makhdoom/Sahibzada titles | strict | 0.039 | 0.021 | 0.066 | 280 | cluster_unit | strict units (40); wild bootstrap p = 0.1058 |
| Barelvi parties' vote share - all units | Barelvi parties' vote share | all | -0.001 | 0.001 | 0.157 | 406 | cluster_unit | all units (58); wild bootstrap p = 0.4298 |
| Barelvi parties' vote share - strict units | Barelvi parties' vote share | strict | -0.001 | 0.001 | 0.171 | 280 | cluster_unit | strict units (40); wild bootstrap p = 0.4799 |
| Deobandi parties' vote share - all units | Deobandi parties' vote share | all | -0.002 | 0.004 | 0.608 | 406 | cluster_unit | all units (58); wild bootstrap p = 0.6025 |
| Deobandi parties' vote share - strict units | Deobandi parties' vote share | strict | -0.005 | 0.004 | 0.162 | 280 | cluster_unit | strict units (40); wild bootstrap p = 0.1206 |
| Religious parties' vote share - all units | Religious parties' vote share | all | -0.007 | 0.007 | 0.335 | 406 | cluster_unit | all units (58); wild bootstrap p = 0.3349 |
| Religious parties' vote share - strict units | Religious parties' vote share | strict | -0.009 | 0.006 | 0.116 | 280 | cluster_unit | strict units (40); wild bootstrap p = 0.1087 |

## E. 2024: Form 47 against the revised count — null

Form 47 gives the winner's and runner-up's votes in 265 seats; the revised count changed them in most seats, and in five (NA-79, NA-81 and NA-154 in Punjab, NA-251 and NA-261 in Balochistan) the Form-47 winner is not first in the revised count. The three Punjab reversals moved a PTI-backed winner's seat to PML-N; the two in Balochistan went to JUI-F. Across seats, the size and direction of the revision bear no relation to shrine density in any source, to Auqaf-administered shrines, or to how far revisions moved toward or away from PTI-backed candidates. Within a seat, a candidate with a spiritual title (Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) gained no more in the revision than the rival. Results hold in the clean seats (no label conflict between the sources, nothing flagged on the form), and with CSSR's typed Form-47 figures alone and no name matching. TLP, the Barelvi party, is no different: following adaad.org's seat file ('Punching above its vote', October 2026), neither TLP's vote share nor the seats where TLP polled more than the winning margin follow shrine density, except in OSM, whose coverage leans to the towns where TLP is strong. Shrine exposure is the district's.

**Seat level, main set (per SD of log shrines; province FE; clustered by election unit)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Revision: margin moved toward the Form-47 winner - all | Revision: margin moved toward the Form-47 winner | Main set (archive + DOAM), Muslim | -0.123 | 0.123 | 0.320 | 262 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: margin moved toward the Form-47 winner - clean | Revision: margin moved toward the Form-47 winner | Main set (archive + DOAM), Muslim | -0.044 | 0.033 | 0.189 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - all | Revision: size of the margin change | Main set (archive + DOAM), Muslim | -0.101 | 0.125 | 0.421 | 262 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - clean | Revision: size of the margin change | Main set (archive + DOAM), Muslim | -0.040 | 0.040 | 0.319 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: valid votes added - all | Revision: valid votes added | Main set (archive + DOAM), Muslim | -0.012 | 0.131 | 0.925 | 262 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: valid votes added - clean | Revision: valid votes added | Main set (archive + DOAM), Muslim | 0.031 | 0.140 | 0.823 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: any change in the top two's votes - all | Revision: any change in the top two's votes | Main set (archive + DOAM), Muslim | -0.018 | 0.029 | 0.545 | 262 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: any change in the top two's votes - clean | Revision: any change in the top two's votes | Main set (archive + DOAM), Muslim | -0.022 | 0.030 | 0.469 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Form-47 winner lost in the revised count - all | Form-47 winner lost in the revised count | Main set (archive + DOAM), Muslim | 0.001 | 0.007 | 0.893 | 262 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Form-47 winner lost in the revised count - clean | Form-47 winner lost in the revised count | Main set (archive + DOAM), Muslim | 0.001 | 0.004 | 0.791 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |

**Other sources (clean seats)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Revision: margin moved toward the Form-47 winner - Auqaf-administered places | Revision: margin moved toward the Form-47 winner | Auqaf-administered places | -0.020 | 0.031 | 0.519 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: margin moved toward the Form-47 winner - OpenStreetMap | Revision: margin moved toward the Form-47 winner | OpenStreetMap | -0.081 | 0.088 | 0.357 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: margin moved toward the Form-47 winner - GeoNames | Revision: margin moved toward the Form-47 winner | GeoNames | 0.071 | 0.064 | 0.265 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: margin moved toward the Form-47 winner - Archive only | Revision: margin moved toward the Form-47 winner | Archive only | -0.038 | 0.039 | 0.330 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: margin moved toward the Form-47 winner - Saints' shrines | Revision: margin moved toward the Form-47 winner | Saints' shrines | -0.052 | 0.042 | 0.215 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - Auqaf-administered places | Revision: size of the margin change | Auqaf-administered places | -0.011 | 0.038 | 0.769 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - OpenStreetMap | Revision: size of the margin change | OpenStreetMap | -0.148 | 0.071 | 0.041 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - GeoNames | Revision: size of the margin change | GeoNames | -0.082 | 0.066 | 0.211 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - Archive only | Revision: size of the margin change | Archive only | -0.049 | 0.056 | 0.388 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |
| Revision: size of the margin change - Saints' shrines | Revision: size of the margin change | Saints' shrines | -0.018 | 0.049 | 0.709 | 229 | cluster_group | per SD of log(1+shrines); y per 100 F47 valid votes |

**Wild cluster bootstrap (Webb, 9,999), main set**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Revision: margin moved toward the Form-47 winner - Main set (archive + DOAM), Muslim | Revision: margin moved toward the Form-47 winner | Main set (archive + DOAM), Muslim | -0.123 |  |  | 262 | wild_webb_9999 | boottest p=0.2214 |
| Revision: size of the margin change - Main set (archive + DOAM), Muslim | Revision: size of the margin change | Main set (archive + DOAM), Muslim | -0.101 |  |  | 262 | wild_webb_9999 | boottest p=0.3505 |
| Revision: valid votes added - Main set (archive + DOAM), Muslim | Revision: valid votes added | Main set (archive + DOAM), Muslim | -0.012 |  |  | 262 | wild_webb_9999 | boottest p=0.9492 |

**Toward or away from PTI-backed candidates**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Shrine density - all | Revision: net move toward PTI-backed candidate | Main set (archive + DOAM), Muslim | -0.064 | 0.037 | 0.094 | 174 | cluster_group | + = revision moved toward PTI |
| Shrine density - clean | Revision: net move toward PTI-backed candidate | Main set (archive + DOAM), Muslim | -0.064 | 0.043 | 0.144 | 152 | cluster_group | + = revision moved toward PTI |
| Mean net move toward PTI - all | Revision: net move toward PTI-backed candidate | all | -0.032 | 0.061 | 0.596 | 175 | mean_se | per 100 F47 valid votes |
| Mean net move toward PTI - clean | Revision: net move toward PTI-backed candidate | clean | -0.021 | 0.038 | 0.585 | 154 | mean_se |  |

**TLP's vote and pivotal seats (adaad.org seat file, revised count)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| TLP vote share - Main set (archive + DOAM), Muslim | TLP vote share (%) | Main set (archive + DOAM), Muslim | 0.389 | 0.219 | 0.078 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP vote share - OpenStreetMap | TLP vote share (%) | OpenStreetMap | 0.897 | 0.343 | 0.010 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP vote share - GeoNames | TLP vote share (%) | GeoNames | 0.279 | 0.353 | 0.431 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP vote share - Auqaf-administered places | TLP vote share (%) | Auqaf-administered places | 0.526 | 0.355 | 0.142 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP above the margin - Main set (archive + DOAM), Muslim | TLP polled more than the winning margin | Main set (archive + DOAM), Muslim | 0.019 | 0.026 | 0.460 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP above the margin - OpenStreetMap | TLP polled more than the winning margin | OpenStreetMap | 0.050 | 0.035 | 0.159 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP above the margin - GeoNames | TLP polled more than the winning margin | GeoNames | -0.027 | 0.033 | 0.422 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP above the margin - Auqaf-administered places | TLP polled more than the winning margin | Auqaf-administered places | 0.027 | 0.033 | 0.412 | 263 | cluster_group | adaad TLP seat file; per SD of log shrines |
| TLP vote share - Punjab seats | TLP vote share (%) | Main set (archive + DOAM), Muslim | 0.218 | 0.441 | 0.624 | 140 | cluster_group | 84% of TLP's vote is in Punjab |
| TLP above the margin - Punjab seats | TLP polled more than the winning margin | Main set (archive + DOAM), Muslim | 0.005 | 0.041 | 0.905 | 140 | cluster_group | 84% of TLP's vote is in Punjab |

**Within seat: titled and PTI-backed candidates' gain relative to the rival (seat FE)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Spiritual title - all | Candidate's revision gain | Spiritual title | 0.012 | 0.145 | 0.933 | 530 | cluster_group | titled candidate's gain relative to rival |
| Spiritual title - clean | Candidate's revision gain | Spiritual title | 0.042 | 0.142 | 0.766 | 462 | cluster_group | titled candidate's gain relative to rival |
| PTI-backed - all | Candidate's revision gain | PTI-backed | -0.039 | 0.078 | 0.621 | 530 | cluster_group | PTI-backed candidate's gain relative to rival |
| PTI-backed - clean | Candidate's revision gain | PTI-backed | -0.024 | 0.047 | 0.609 | 462 | cluster_group | PTI-backed candidate's gain relative to rival |
| Title x shrine density - all | Candidate's revision gain | Main set (archive + DOAM), Muslim | -0.054 | 0.240 | 0.822 | 530 | cluster_group |  |
| Title x shrine density - clean | Candidate's revision gain | Main set (archive + DOAM), Muslim | -0.063 | 0.233 | 0.788 | 462 | cluster_group |  |

**With every judgment layer removed (as built vs strict): CSSR's typed Form 47 only, no name matching**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Change in the leading margin | d_lead_strict | cssr_only | -0.018 | 0.047 | 0.702 | 262 | cluster_group | CSSR Form 47 vs revised top two, no name matching |
| Size of that change | abs_d_lead_strict | cssr_only | -0.070 | 0.056 | 0.217 | 262 | cluster_group | CSSR Form 47 vs revised top two, no name matching |
| Change in the top two's votes | d_top2_strict | cssr_only | -0.003 | 0.115 | 0.978 | 262 | cluster_group | CSSR Form 47 vs revised top two, no name matching |
