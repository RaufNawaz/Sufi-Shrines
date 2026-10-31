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

**Selection on unobservables (Oster 2019, first-order approximation)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Oster: Night lights 2023 | Night lights 2023 | Main set (archive + DOAM), Muslim | 2.004 |  |  |  | oster_delta | delta=0.26 bstar=-5.8217 b_short=4.5069 Rmax=0.863 |
| Oster: Relative Wealth Index | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.084 |  |  |  | oster_delta | delta=0.32 bstar=-0.1781 b_short=0.1528 Rmax=0.714 |
| Oster: Women literate (DHS surface) | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 1.816 |  |  |  | oster_delta | delta=0.12 bstar=-13.5528 b_short=3.7569 Rmax=1.000 |
| Oster: Private health facilities per 100k | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 1.962 |  |  |  | oster_delta | delta=1.67 bstar=0.7881 b_short=3.9519 Rmax=0.031 |

**Auqaf-administered vs other Muslim shrines (same model, plus prominence)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 - Auqaf shrine in cell | Night lights 2023 | Main set (archive + DOAM), Muslim | 3.722 | 1.602 | 0.021 | 19197 | cluster_district |  |
| Night lights 2023 - other Muslim shrine in cell | Night lights 2023 | Main set (archive + DOAM), Muslim | 1.880 | 0.518 | 0.000 | 19197 | cluster_district |  |
| Relative Wealth Index - Auqaf shrine in cell | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.144 | 0.040 | 0.000 | 14974 | cluster_district |  |
| Relative Wealth Index - other Muslim shrine in cell | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.085 | 0.014 | 0.000 | 14974 | cluster_district |  |
| Women literate (DHS surface) - Auqaf shrine in cell | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 2.687 | 1.946 | 0.169 | 19184 | cluster_district |  |
| Women literate (DHS surface) - other Muslim shrine in cell | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 2.029 | 0.781 | 0.010 | 19184 | cluster_district |  |
| Private health facilities per 100k - Auqaf shrine in cell | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 6.854 | 2.417 | 0.005 | 19197 | cluster_district |  |
| Private health facilities per 100k - other Muslim shrine in cell | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 1.180 | 0.584 | 0.045 | 19197 | cluster_district |  |

**Auqaf minus other (F test p in note)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Night lights 2023 | Night lights 2023 | Main set (archive + DOAM), Muslim | 1.842 |  |  | 19197 | cluster_district | p = 0.2965 |
| Relative Wealth Index | Relative Wealth Index | Main set (archive + DOAM), Muslim | 0.060 |  |  | 14974 | cluster_district | p = 0.1659 |
| Women literate (DHS surface) | Women literate (DHS surface) | Main set (archive + DOAM), Muslim | 0.659 |  |  | 19184 | cluster_district | p = 0.7229 |
| Private health facilities per 100k | Private health facilities per 100k | Main set (archive + DOAM), Muslim | 5.674 |  |  | 19197 | cluster_district | p = 0.0160 |

## B1. Shrines and landlessness — stands (correlation)

A standard deviation more Muslim shrines goes with about 0.1-0.2 SD fewer households owning agricultural land (PSLM 2019-20), with province fixed effects and population, area and urban share held fixed. It holds in the archive, DOAM and OSM, and GeoNames has the same sign; spatial standard errors barely change it, and adding urbanisation, mosques and geography leaves it as large (Oster's delta far above 1). Across 128 specifications none is significantly positive. It fits Malik and Mirza's account of shrine families as landed elites. It is a district-level association: which way it runs (shrines in unequal places, or shrine families acquiring land) this data cannot say.

**Every source (SD units; HC1)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.155 | 0.065 | 0.019 | 129 | HC1 |  |
| Households owning farmland (%) - Saints' shrines | Households owning farmland (%) | Saints' shrines | -0.153 | 0.053 | 0.004 | 129 | HC1 |  |
| Households owning farmland (%) - Archive only | Households owning farmland (%) | Archive only | -0.130 | 0.047 | 0.007 | 129 | HC1 |  |
| Households owning farmland (%) - DOAM only | Households owning farmland (%) | DOAM only | -0.120 | 0.062 | 0.057 | 129 | HC1 |  |
| Households owning farmland (%) - OpenStreetMap | Households owning farmland (%) | OpenStreetMap | -0.187 | 0.076 | 0.016 | 129 | HC1 |  |
| Households owning farmland (%) - GeoNames | Households owning farmland (%) | GeoNames | -0.110 | 0.102 | 0.282 | 129 | HC1 |  |
| Households owning farmland (%) - Wikidata | Households owning farmland (%) | Wikidata | -0.012 | 0.038 | 0.755 | 129 | HC1 |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.076 | 0.142 | 124 | HC1 |  |
| Rural households owning farmland (%) - Saints' shrines | Rural households owning farmland (%) | Saints' shrines | -0.156 | 0.056 | 0.006 | 124 | HC1 |  |
| Rural households owning farmland (%) - Archive only | Rural households owning farmland (%) | Archive only | -0.139 | 0.049 | 0.006 | 124 | HC1 |  |
| Rural households owning farmland (%) - DOAM only | Rural households owning farmland (%) | DOAM only | -0.073 | 0.072 | 0.312 | 124 | HC1 |  |
| Rural households owning farmland (%) - OpenStreetMap | Rural households owning farmland (%) | OpenStreetMap | -0.160 | 0.094 | 0.091 | 124 | HC1 |  |
| Rural households owning farmland (%) - GeoNames | Rural households owning farmland (%) | GeoNames | -0.075 | 0.109 | 0.493 | 124 | HC1 |  |
| Rural households owning farmland (%) - Wikidata | Rural households owning farmland (%) | Wikidata | 0.035 | 0.044 | 0.425 | 124 | HC1 |  |

**Spatial SEs (Conley 100 km)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.155 | 0.060 | 0.009 | 128 | conley_100km |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.112 | 0.068 | 0.101 | 123 | conley_100km |  |

**With mosques and geography**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Households owning farmland (%) - Main set (archive + DOAM), Muslim | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.169 | 0.059 | 0.005 | 129 | HC1 |  |
| Rural households owning farmland (%) - Main set (archive + DOAM), Muslim | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -0.119 | 0.065 | 0.070 | 124 | HC1 |  |

**Oster delta**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Oster: Households owning farmland (%) | Households owning farmland (%) | Main set (archive + DOAM), Muslim | -2.627 |  |  |  | oster_delta | delta=68.15 bstar=-2.5881 b_short=-2.6564 |
| Oster: Rural households owning farmland (%) | Rural households owning farmland (%) | Main set (archive + DOAM), Muslim | -1.928 |  |  |  | oster_delta | delta=14.65 bstar=-1.7966 b_short=-2.0623 |

## B2. Malik and Mirza's literacy result, with today's data — null

Using the 142 gazetteer shrines Malik and Mirza published, per 100k people today, Punjab tehsils compared within their own district show no literacy gap, and the interval is narrow (about +/-0.1 SD). Across Punjab districts the sign is positive, not negative. This is not a refutation: they divide by 1931 population and use their full 598-shrine database, which is not public. The curated lists (archive, Wikidata) do show a literacy penalty at district level, but OSM reverses it.

**Punjab tehsils, district FE**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Colonial gazetteer shrines | Literacy | Colonial gazetteer shrines | -0.014 | 0.047 | 0.763 | 108 | cluster_district | SD units; M-M divide by 1931 pop |
| Female literacy - Colonial gazetteer shrines | Female literacy | Colonial gazetteer shrines | -0.024 | 0.047 | 0.617 | 108 | cluster_district | SD units; M-M divide by 1931 pop |
| Male literacy - Colonial gazetteer shrines | Male literacy | Colonial gazetteer shrines | 0.004 | 0.044 | 0.924 | 108 | cluster_district | SD units; M-M divide by 1931 pop |

**Punjab districts**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Colonial gazetteer shrines | Literacy | Colonial gazetteer shrines | 0.105 | 0.122 | 0.399 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |
| Female literacy - Colonial gazetteer shrines | Female literacy | Colonial gazetteer shrines | 0.027 | 0.112 | 0.812 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |
| Male literacy - Colonial gazetteer shrines | Male literacy | Colonial gazetteer shrines | 0.197 | 0.147 | 0.189 | 36 | HC1 | SD units; per 100k of 2023 pop (M-M use 1931) |

## D. The partition legacy: Hindu temples and literacy in Punjab — reading skills stand; literacy is fragile

Holding Muslim shrines, Sikh gurdwaras, population, area and urban share fixed, Punjab districts with more Hindu temples have higher literacy and children's reading skills and fewer early marriages, and the temple counts from the archive, DOAM and OSM agree in sign. Adding the district's location, Saraiki and Punjabi shares and geography (12 controls on 36 districts) takes literacy below significance; children's reading skills and early marriage hold. Temple density is a trace of the pre-1947 Hindu commercial towns. Within districts the sign turns slightly negative, so this is about which districts, not which tehsils. Testing it as the partition shock needs the 1931 census religious shares, which are not in the repository.

**Punjab districts, joint model (SD units)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | 0.443 | 0.106 | 0.000 | 36 | HC1 | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | -0.381 | 0.099 | 0.001 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples | Children's reading skills (MICS) | Hindu temples | 0.659 | 0.119 | 0.000 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Main set (archive + DOAM), Muslim | Children's reading skills (MICS) | Main set (archive + DOAM), Muslim | -0.264 | 0.115 | 0.029 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Hindu temples | Girls 15-19 ever married | Hindu temples | -0.401 | 0.110 | 0.001 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Main set (archive + DOAM), Muslim | Girls 15-19 ever married | Main set (archive + DOAM), Muslim | 0.484 | 0.111 | 0.000 | 36 | HC1 | SD units |
| Never attended school - Hindu temples | Never attended school | Hindu temples | -0.448 | 0.108 | 0.000 | 36 | HC1 | SD units |
| Never attended school - Main set (archive + DOAM), Muslim | Never attended school | Main set (archive + DOAM), Muslim | 0.390 | 0.104 | 0.001 | 36 | HC1 | SD units |

**Plus location, language and geography**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | 0.108 | 0.138 | 0.443 | 36 | HC1 | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | -0.048 | 0.097 | 0.629 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples | Children's reading skills (MICS) | Hindu temples | 0.548 | 0.212 | 0.018 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Main set (archive + DOAM), Muslim | Children's reading skills (MICS) | Main set (archive + DOAM), Muslim | -0.055 | 0.171 | 0.749 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Hindu temples | Girls 15-19 ever married | Hindu temples | -0.305 | 0.159 | 0.070 | 36 | HC1 | SD units |
| Girls 15-19 ever married - Main set (archive + DOAM), Muslim | Girls 15-19 ever married | Main set (archive + DOAM), Muslim | 0.179 | 0.128 | 0.177 | 36 | HC1 | SD units |
| Never attended school - Hindu temples | Never attended school | Hindu temples | -0.131 | 0.133 | 0.336 | 36 | HC1 | SD units |
| Never attended school - Main set (archive + DOAM), Muslim | Never attended school | Main set (archive + DOAM), Muslim | 0.042 | 0.093 | 0.658 | 36 | HC1 | SD units |

**Temples counted by one source at a time**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples, archive | Literacy | Hindu temples, archive | 0.275 | 0.176 | 0.129 | 36 | HC1 | SD units |
| Literacy - Hindu temples, DOAM | Literacy | Hindu temples, DOAM | 0.451 | 0.095 | 0.000 | 36 | HC1 | SD units |
| Literacy - Hindu temples, OSM | Literacy | Hindu temples, OSM | 0.292 | 0.283 | 0.310 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, archive | Children's reading skills (MICS) | Hindu temples, archive | 0.520 | 0.168 | 0.004 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, DOAM | Children's reading skills (MICS) | Hindu temples, DOAM | 0.594 | 0.124 | 0.000 | 36 | HC1 | SD units |
| Children's reading skills (MICS) - Hindu temples, OSM | Children's reading skills (MICS) | Hindu temples, OSM | 0.393 | 0.308 | 0.212 | 36 | HC1 | SD units |

**Within districts (tehsils)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Literacy - Hindu temples | Literacy | Hindu temples | -0.062 | 0.026 | 0.021 | 294 | cluster_district | SD units |
| Literacy - Main set (archive + DOAM), Muslim | Literacy | Main set (archive + DOAM), Muslim | 0.023 | 0.033 | 0.491 | 294 | cluster_district | SD units |
| Female literacy - Hindu temples | Female literacy | Hindu temples | -0.045 | 0.023 | 0.052 | 294 | cluster_district | SD units |
| Female literacy - Main set (archive + DOAM), Muslim | Female literacy | Main set (archive + DOAM), Muslim | 0.025 | 0.030 | 0.410 | 294 | cluster_district | SD units |

## C. Shrines and votes — null

National Assembly results 1993-2024 on 58 stable units. Shrine density predicts neither Barelvi (TLP era) nor Deobandi vote shares, in any source. The share of seats won by candidates with a spiritual title (Pir, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin) was higher in shrine-dense units in 2002 and 2008 relative to 1997, but just as high in 1993: the pre-trend fails, and the wild-bootstrap p is about 0.10. With 58 clusters and names as the only lineage evidence, this design cannot see an effect smaller than a few percentage points of seats.

**Diff-in-diff: shrine density x 2002/2008 (BA rule)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Seats won by Pir/Makhdoom/Sahibzada titles - Main set (archive + DOAM), Muslim | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.030 | 0.017 | 0.082 | 406 | cluster_unit | wild bootstrap p = 0.1064 |
| Seats won by Pir/Makhdoom/Sahibzada titles - OpenStreetMap | Seats won by Pir/Makhdoom/Sahibzada titles | OpenStreetMap | 0.020 | 0.015 | 0.179 | 406 | cluster_unit | wild bootstrap p = 0.1784 |
| Seats won by Pir/Makhdoom/Sahibzada titles - GeoNames | Seats won by Pir/Makhdoom/Sahibzada titles | GeoNames | 0.012 | 0.010 | 0.242 | 406 | cluster_unit | wild bootstrap p = 0.2164 |
| Religious parties' vote share - Main set (archive + DOAM), Muslim | Religious parties' vote share | Main set (archive + DOAM), Muslim | -0.007 | 0.007 | 0.336 | 406 | cluster_unit | wild bootstrap p = 0.3354 |
| Religious parties' vote share - OpenStreetMap | Religious parties' vote share | OpenStreetMap | -0.002 | 0.009 | 0.850 | 406 | cluster_unit | wild bootstrap p = 0.8544 |
| Religious parties' vote share - GeoNames | Religious parties' vote share | GeoNames | -0.010 | 0.007 | 0.148 | 406 | cluster_unit | wild bootstrap p = 0.1479 |
| Barelvi parties' vote share - Main set (archive + DOAM), Muslim | Barelvi parties' vote share | Main set (archive + DOAM), Muslim | -0.001 | 0.001 | 0.157 | 406 | cluster_unit | wild bootstrap p = 0.4325 |
| Barelvi parties' vote share - OpenStreetMap | Barelvi parties' vote share | OpenStreetMap | 0.000 | 0.000 | 0.908 | 406 | cluster_unit | wild bootstrap p = 0.8965 |
| Barelvi parties' vote share - GeoNames | Barelvi parties' vote share | GeoNames | -0.001 | 0.001 | 0.330 | 406 | cluster_unit | wild bootstrap p = 0.6505 |
| Deobandi parties' vote share - Main set (archive + DOAM), Muslim | Deobandi parties' vote share | Main set (archive + DOAM), Muslim | -0.002 | 0.004 | 0.609 | 406 | cluster_unit | wild bootstrap p = 0.6044 |
| Deobandi parties' vote share - OpenStreetMap | Deobandi parties' vote share | OpenStreetMap | 0.001 | 0.005 | 0.904 | 406 | cluster_unit | wild bootstrap p = 0.9047 |
| Deobandi parties' vote share - GeoNames | Deobandi parties' vote share | GeoNames | 0.010 | 0.006 | 0.119 | 406 | cluster_unit | wild bootstrap p = 0.1065 |
| Turnout - Main set (archive + DOAM), Muslim | Turnout | Main set (archive + DOAM), Muslim | -0.018 | 0.016 | 0.245 | 405 | cluster_unit | wild bootstrap p = 0.2729 |
| Turnout - OpenStreetMap | Turnout | OpenStreetMap | -0.025 | 0.022 | 0.254 | 405 | cluster_unit | wild bootstrap p = 0.3164 |
| Turnout - GeoNames | Turnout | GeoNames | -0.041 | 0.022 | 0.066 | 405 | cluster_unit | wild bootstrap p = 0.1073 |

**Event study, seats with spiritual titles (base 1997)**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| 1993 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.050 | 0.028 | 0.075 | 399 | cluster_unit |  |
| 2002 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.057 | 0.029 | 0.051 | 399 | cluster_unit |  |
| 2008 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.053 | 0.028 | 0.061 | 399 | cluster_unit |  |
| 2013 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.006 | 0.017 | 0.739 | 399 | cluster_unit |  |
| 2018 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.054 | 0.027 | 0.051 | 399 | cluster_unit |  |
| 2024 | Seats won by Pir/Makhdoom/Sahibzada titles | Main set (archive + DOAM), Muslim | 0.038 | 0.028 | 0.178 | 399 | cluster_unit |  |

**TLP era (2018, 2024), province x year FE**

| Row | Outcome | Source | b | SE | p | N | SE type | Note |
|---|---|---|---:|---:|---:|---:|---|---|
| Barelvi parties' vote share - Main set (archive + DOAM), Muslim | Barelvi parties' vote share | Main set (archive + DOAM), Muslim | 0.004 | 0.005 | 0.445 | 114 | cluster_unit |  |
| Barelvi parties' vote share - OpenStreetMap | Barelvi parties' vote share | OpenStreetMap | 0.006 | 0.005 | 0.229 | 114 | cluster_unit |  |
| Barelvi parties' vote share - GeoNames | Barelvi parties' vote share | GeoNames | -0.001 | 0.004 | 0.827 | 114 | cluster_unit |  |
| Deobandi parties' vote share - Main set (archive + DOAM), Muslim | Deobandi parties' vote share | Main set (archive + DOAM), Muslim | -0.001 | 0.005 | 0.795 | 114 | cluster_unit |  |
| Deobandi parties' vote share - OpenStreetMap | Deobandi parties' vote share | OpenStreetMap | 0.003 | 0.006 | 0.623 | 114 | cluster_unit |  |
| Deobandi parties' vote share - GeoNames | Deobandi parties' vote share | GeoNames | -0.005 | 0.005 | 0.318 | 114 | cluster_unit |  |
