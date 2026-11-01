# Study guide 1: the data, how it was collected, and how it was verified

_1 November 2026, branch `research/shrines-econometrics`. Written for Rauf's thesis. It explains what data the
shrines × welfare research uses, where each piece came from, how it was collected, what was checked, and what went
into the research database. Its companion is `STUDY_GUIDE_2_CORRELATIONS_2026-11-01.md` (what was tested and what
stood). The full technical record is `DATA_PROVENANCE_2026-10-31.md`; every number here comes from a file named in
it, as built on 1 November 2026._

**The standard throughout is Rauf's (31 October 2026).** Every input must be published data that exists out there,
taken as it is, verifiable and replicable. Nothing is generated to fit. Where a value is not taken as it is (a
human or model judgment, a substitution), it is disclosed, and every headline result is re-run without it.

---

## Part 1. The shape of the database

The research joins three kinds of data on the same map units:

| Layer                     | Question it answers                                 | Main sources                                                           |
| ------------------------- | --------------------------------------------------- | ---------------------------------------------------------------------- |
| **Exposure** (shrines)    | Where are the shrines, temples and gurdwaras?       | The archive, DOAM, Auqaf registers; OSM, GeoNames, Wikidata as checks  |
| **Outcomes** (welfare)    | How well off, educated and healthy is each place?   | Census 2023, PSLM, MICS, DHS, NNS, UNDP, World Bank, Meta              |
| **History and politics**  | What was there before, and how do people vote?      | Satellite archives, Census 1931 and 1951, ECP election results, Form 47 |

**The map units.** Every variable is computed for:
- 160 districts (Census 2023 boundaries, plus Azad Kashmir and Gilgit-Baltistan);
- 577 tehsils;
- 19,197 populated H3 hexagons at resolution 6 (about 36 km² each).

The Stata inputs at all three levels are committed as CSVs in `pipeline/gis/research/stata/data/`, so the
do-files run from a fresh clone.

**Three rules applied to every dataset:**
1. **Recorded.** URL, access date, byte count and SHA-256 for every downloaded file
   (`research/provenance/inputs.csv`; 79 inputs).
2. **Re-checked.** `check_provenance.py` re-hashes every file on disk against the record. It passes with 0 hard
   failures.
3. **Builders that stop.** Each builder runs its own checks and exits with an error if one fails, rather than writing
   a file with a known problem.

---

## Part 2. Shrines: the exposure data

### 2.1 What was found

| Source                                        | What it is                                                                     | Places with a point | Role                     |
| --------------------------------------------- | ------------------------------------------------------------------------------ | ------------------: | ------------------------ |
| **The archive** (Adil Ahsan and Rauf Nawaz)   | The project's own entries, field-surveyed and source-documented                 |                 166 | Main set                 |
| **DOAM national heritage inventory**          | Government list of protected and listed monuments, every tradition              |                 806 | Main set                 |
| **Auqaf registers** (Punjab zones, Sindh circles) | The shrines the state administers, 560 rows                                 |  (matched to places) | Source; own variable     |
| OpenStreetMap                                 | Volunteer-mapped places of worship tagged shrine, temple, gurdwara              |               1,011 | Robustness               |
| GeoNames                                      | Gazetteer, largely from old topographic maps                                    |               1,834 | Robustness               |
| Wikidata                                      | Items with coordinates and a shrine, temple or tomb type                        |                  87 | Robustness               |
| Colonial Punjab District Gazetteers           | 142 shrines listed in Malik and Mirza (2015), Appendix 1, most with fair attendance |       (mapped to units) | Robustness, design B2 |
| Malik and Mirza (2022), online appendix       | Shrines whose families entered the assemblies (Table A.1, Figure A.2)           |   9 matched, 5 added without a point | Source        |
| OSM mosques                                   | 9,103 mosques, mapped with the same effort as OSM's shrines                      |               9,103 | **Placebo**              |

**The main set** is the archive + DOAM, every tradition: **923 places with a point** (Rauf, 31 October).
The other sources are used one at a time to see whether a result depends on who counted the shrines.

### 2.2 How it was collected

1. **Each source was downloaded as published.** OSM through Overpass queries kept in the repository
   (`shrine_sources/overpass_counts.ql`); GeoNames, Wikidata and DOAM as their publishers serve them
   (`shrine_sources/district_counts/README.md` records each pull). Counts are the exposure file's (`research/exposure/exposure_district.csv`).
2. **One place, several records.** A measured matcher joins records of the same place across sources by distance
   and name. The result is `shrine_sources/district_counts/sites.csv`: 3,689 places. With the 320 archive rows that
   have no pin, the verified database has 4,009 rows.
3. **Existence check for single-source places.** A script gathered evidence from free structured APIs: Wikipedia
   search and geosearch, Wikimedia Commons, Wikidata, at most 12 results per place.
   - A mechanical pass settled 1,676 places whose results share no distinctive word with the name as `no_evidence`.
   - Claude Sonnet 5.5 subagents judged the other 1,700 under fixed written rules, quoting word for word.
   - Every quote is machine-checked against the gathered evidence, with type and name checks.
   - Hand checks: pilot 54 places, 0 changes; spot check 1 of 30 confirmations demoted. About 97% right on that
     sample.
   - Every evidence page is pinned to its exact revision (`evidence_permalinks.csv`). In 107 of 112 places every
     quoted part is still on the pinned revision.
4. **Auqaf register → places.** All 560 register rows were judged one by one (`research/auqaf/`). 126 rows match
   140 places, and 205 rows carry a district. A spot check of 25 random matches found 25 of 25 the same place. Rauf
   ruled a match counts as a source, and the 11 districts the matcher placed from a locality stand (31 October).
5. **Colonial gazetteer → modern units.** Each colonial district and tahsil is cited to the Imperial Gazetteer of
   India, Punjab (1908), and each headquarters town is placed by point-in-polygon
   (`exposure/colonial_mapping_evidence.csv`).
   - 26 rows take a matched shrine's own point.
   - 112 take the cited headquarters tehsil, as a proxy.
   - 3 are placed at district level only, and 1 (Shahpur, no tahsil) cannot be placed.
   - The fuzzy matcher this replaced had sent "Khaipur" (11 shrines) to Khanpur.

### 2.3 What entered the database

`shrine_sources/verified_db/` holds one row per place, with a **tier** (how well its existence is documented) and
a **kind** (what it is). No point is moved or averaged: each place keeps the most precise source's own point, and
`coord_source` names it.

| Tier                    | Rule                                                                  | Places |
| ----------------------- | --------------------------------------------------------------------- | -----: |
| `verified`              | Two or more independent sources (an Auqaf or gazetteer match counts)  |    308 |
| `archive_documented`    | Archive only, Field-verified or Source-documented                     |     56 |
| `doam_documented`       | DOAM only                                                             |    638 |
| `literature_documented` | Only Malik and Mirza's political-shrines table names it               |      4 |
| `web_confirmed`         | One source plus a verbatim quote from an outside page                 |    112 |
| `plausible`             | One source; the name found, not the locality                          |     42 |
| `unconfirmed`           | One source, no outside evidence                                       |  2,851 |
| `contradicted`          | Found demolished, moved or recorded elsewhere                         |      3 |

**The final set (`in_final = yes`) is 1,091 places:** 767 Muslim, 195 Hindu, 76 Sikh, 4 Jain, 49 unknown.
**`unconfirmed` does not mean absent.** Most rural shrines have no presence on Wikipedia, so the tier measures how
far existence is documented, not whether the place exists.

**What to watch in DOAM.** 452 of the 636 DOAM-only places in the final set are recorded only as "muslim". DOAM
lists monuments, so these include nobles' and clan tombs in old graveyards. They are kept: telling a saint's shrine
from a noble's tomb needs a source, not a name pattern.

**The Auqaf register is not independent of prominence.** The state took over the larger, endowed shrines, so the
research treats `n_auqaf` as its own variable, not as part of the shrine count.

---

## Part 3. Welfare: the outcome data

### 3.1 What was found

About 240 indicators in the welfare atlas, at all three units:

| Kind             | Data                                                         | Publisher                                        |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------ |
| Census           | 2023 Population and Housing Census tables                    | Pakistan Bureau of Statistics (PBS)              |
| Household surveys| PSLM 2019-20 and 2014-15                                     | PBS                                              |
|                  | MICS 6 Punjab 2017-18, Sindh 2018-19                         | Provincial bureaux of statistics with UNICEF     |
|                  | DHS 2017-18 (API values, modelled surfaces)                  | The DHS Program                                  |
|                  | National Nutrition Survey 2018                               | Government of Pakistan and UNICEF                |
| Welfare indices  | District HDI (NHDR 2017)                                     | UNDP Pakistan                                    |
|                  | District MPI 2014-15 and 2019-20                             | Planning Ministry, UNDP, OPHI                    |
|                  | Poverty map 2019-20                                          | World Bank                                       |
|                  | Relative Wealth Index                                        | Meta Data for Good (Chi et al. 2022, PNAS)       |
| Modelled         | GDP per capita (Kummu et al. 2025); travel time (Weiss et al.); PM2.5 (LGHAP) | Scientific Data; Malaria Atlas Project; ESSD |
| Geography        | Elevation, ruggedness, rivers, climate, crop suitability     | NOAA, Nunn and Puga, HydroSHEDS, WorldClim, FAO-GAEZ |
| Conflict, disaster | UCDP GED; UNOSAT flood extents                             | Uppsala; UNITAR                                  |

### 3.2 How it was verified

- **Census 2023 against PBS's own tables.** The package used agrees with PBS Tables 1, 6 and 12 for all 136 districts.
  - Our builder had lost whole tehsils in name matching: Tando Muhammad Khan, Muzaffargarh, Batagram, and two
    tables PBS prints separately.
  - All are fixed at the root, with aliases cited to the PBS table and missing values taken cell by cell from PBS's
    PDFs.
  - The builder now stops unless every district's tehsils sum to PBS's total. It passes for 135 districts and
    241,499,431 people.
  - **1,620 of 1,620 compared values agree.**
- **MICS against the bureaux' releases.** Sindh and Punjab Vol. II are byte-identical to the official files. Punjab
  Vol. III agrees with Vol. II in all 108 compared values.
- **HDX postings** (Meta RWI, OPHI MPI, DHS quickstats) are the publishers' own accounts, confirmed by landing page;
  their values were not compared.

### 3.3 What entered the database, and the substitutions

Values are taken as published. Two substitutions change values; both are disclosed and tested:
- **Population.** Where the 2023 census gives none, Kontur's modelled population stands in. That covers 25 of 160
  districts (AJK, Gilgit-Baltistan, Lehri) and 278 of 577 tehsils.
- **Child districts.** A survey that predates a district split gives the new district its parent's value
  (PSLM 2019-20: 5 districts; HDI and MPI 2014-15: 11).

**Without either substitution, the main land result (B1) is −0.19 SD, p = 0.007.**

---

## Part 4. History: satellites and the old censuses

### 4.1 Satellite archives (`research/satellite/`, 128 checks)

| Data                                     | Years                         | Publisher                                              |
| ---------------------------------------- | ----------------------------- | ------------------------------------------------------ |
| Harmonized night lights (Li et al. 2020) | 1992-2024, annual             | Scientific Data / figshare                             |
| VIIRS monthly radiance                   | 2012-2025                     | Earth Observation Group, via the World Bank            |
| GHSL built-up surface and population     | 1975, 1990, 2000 (observed epochs only) | European Commission JRC, R2023A              |

**How collected.** Each file was downloaded, clipped to Pakistan, hashed, and the global file deleted. None needs a
login.

**Verification:**
- Every annual file's MD5 matches figshare's.
- The 2013, 2023 and 2024 values reproduce the atlas exactly.
- GHS population 2020 against Kontur: log correlation 0.999.

**Two traps, both handled:**
1. **The harmonized series is capped at DN 63.** Bright cells cannot grow on it. A "slowdown" round 2 first found was
   this cap; on uncapped VIIRS radiance it disappears.
2. **There is a seam at 2013/14** where the series switches sensor. Changes are taken within one sensor and one
   vintage.

GHSL's model years (1980, 1985, 1995 and later) are interpolations, so only the observed epochs are used.

### 4.2 Historical censuses (`research/partition/`, 209 checks)

- **Census of India 1931, Table XVI (religion),** for Punjab, NWFP, Baluchistan and Sind. Scanned volumes from
  archive.org's Digital Library of India; a second scan settled three ambiguous digits.
- **Census of Pakistan 1951, Table 19-A (Muhajirs' origin)** for Punjab and Bahawalpur, from the Census Digital
  Library.

**How collected.** Transcribed by hand from the scans. Every number carries its volume and page
(`census_1931_table16_transcription.csv`, `census_1951_transcription.csv`). Rows are checked against the tables' own
totals. Colonial districts are mapped to modern ones through tahsil headquarters, pinned and cited
(`tahsil_hq_pins.csv`, `district_1931_to_modern.csv`).

**What entered.** The 1931 Hindu+Sikh and non-Muslim shares, and the 1951 Muhajir share, for each modern district
(`modern_district_partition.csv`).

**Not used:** no replication dataset (not Bharadwaj, Khwaja and Mian's), and no Wikipedia table.

---

## Part 5. Votes

### 5.1 What was found (`research/elections/`)

National Assembly 1970-2024 and Provincial Assemblies 2008-18: **49,296 candidate rows**. One source per election,
with the others used only as cross-checks:

| Elections               | Primary source                                         |
| ----------------------- | ------------------------------------------------------ |
| 1970, 1977, 1988, 1990  | Gallup Pakistan database                               |
| 1985 (non-party)        | aiwan-e-jamhoor transcription of ElectionPakistani      |
| 1993-2018               | Colin Cookman's scrape of the ECP                       |
| 2024                    | aiwan-e-jamhoor / ElectionPakistani votes; CSSR's compilation of Form 47 |

**Cross-source agreement on the winner** is 201/202 (1993) through 243/270 (2018, provisional results).

### 5.2 How it was built and checked

- **Constituency → district,** every seat, every election (`constituency_district_crosswalk.tsv`). Checked two ways
  (`verify_crosswalk.py`):
  - Spatially against aiwan's 2023 outlines: 254 of 266 seats the same, 11 nested, 1 different (NA-243, Karachi,
    where district lines were redrawn).
  - By name against Gallup's independent district column: 2,455 of 2,499 seat-elections agree. The rest are
    spellings and Gallup errors.
- **58 election units** that stay stable over 1993-2024, so a panel compares like with like.
- **Party → group** (Barelvi, Deobandi, other religious, mainstream) by a rule per label (`party_map.tsv`).
- **Spiritual titles** from candidates' names: Pir, Pirzada (a title, Rauf), Makhdoom, Sahibzada, Diwan, Sajjada,
  Gaddi Nashin. **A name is the only evidence,** and "Pir" is also a first name.

### 5.3 The 2024 Form 47 (`research/elections/form47/`)

Rauf's ruling: **Form 47 is the result of record; the revised count is the post-change result.**

- **254 ECP Form-47 PDFs** were downloaded from the ECP results portal, hashed and indexed
  (`form47_pdf_index.csv`). adaad.org's published hashes match three of them.
- **Every 2024 Form-47 number names its document:** `form47_values_tagged.csv`, and `f47_doc`, `f47_sha256` and
  `f47_source_url` in `form47_seats.csv`.
- **CSSR's PDF on its own site equals the spreadsheet** in all 3,192 cells.
- **37 seats were read from the scans,** including all five reversals. aiwan was right in 206 of 208 fields. NA-5's
  runner-up was wrong, and the build takes the scan's value.
- **NA-204** has an ambiguous runner-up on the form itself. It is flagged and left out of the clean sample.
- **12 seats have no form anywhere.**
- **Five seats changed winner** between Form 47 and the revised count: NA-79, 81, 154 (to PML-N), 251 and 261 (to
  JUI-F). A hard check holds that list.
- **TLP's pivotal seats** come from adaad.org's seat file (14 October 2026).

---

## Part 6. Urs dates (for the festival design)

Two published sources:
1. **The archive's Events texts,** read by the site's own parser (`src/lib/data/ursDates.ts`) and projected with the
   Umm al-Qura calendar: 18 Hijri-dated shrines.
2. **The Punjab and Sindh Auqaf departments' urs calendars:** 48 Hijri-dated entries matched to a place with a
   point. 25 of 25 were spot-checked (`urs/README_auqaf_urs.md`).

They disagree on the month for 8 shrines. **Rauf's ruling (1 November 2026): the Auqaf calendar governs.** That
gives 56 shrines. The archive's own Events texts are unchanged; the ruling applies to the research.

---

## Part 7. Judgment layers and the strict re-run

Five steps rest on judgment, a person's or a model's. Rauf ruled each acceptable if recorded and reproducible (31
October). `build_strict_inputs.py` and `S_strict.do` remove each one and re-run every headline:

| Judgment                                   | Strict alternative                                      |
| ------------------------------------------ | ------------------------------------------------------- |
| A shrine's kind from the web check (61)    | Kind from the source record only                        |
| Auqaf register row → place                 | Exact-name matches only (48 places)                     |
| Hand lineage and uncertain seat mappings   | Only the 40 of 58 election units with none              |
| Form-47 roles by candidate name            | CSSR's typed figures against the revised top two        |
| Colonial gazetteer placement               | Matched points and district level only                  |

**No headline changes:**

| Finding                       | As built          | Strict           |
| ----------------------------- | ----------------- | ---------------- |
| A, night lights in shrine cell | +4.51 DN          | +4.55 DN         |
| B1, landlessness              | −0.15 SD          | −0.17 SD         |
| D, reading skills, Punjab     | +0.66 SD          | +0.66 SD         |
| C, BA rule                    | null (p 0.10)     | null (p 0.11)    |
| E, Form 47 revision           | null              | null             |

---

## Part 8. What is still open

- **Unreachable publisher sites.** `bos.punjab.gov.pk` times out, so Punjab MICS came from the Wayback Machine.
  `pc.gov.pk` serves the 2014-15 MPI report with an error.
- **OSM and GeoNames.** The raw pulls of 16 October are lost. The snapshot was checked against a re-pull on 1
  November: one shrine added per source, nothing removed or changed.
- **Behind a login (Earthdata):** daily night lights (Black Marble) and Reba et al.'s historical cities. Both need
  `EARTHDATA_TOKEN`, set in the environment only.
- **Form 47:** 12 seats have no form.

---

## Part 9. Self-check: questions a committee may ask

1. **"How do you know a shrine exists?"** Its tier. 308 places have two independent sources. A DOAM record, an
   archive field visit, an Auqaf register match, or a verbatim outside quote each count on their own, and every
   result is also run on each source separately.
2. **"Isn't OSM biased?"** Yes, toward wealth (+0.50 log points per SD of the wealth index); GeoNames is biased the
   other way (−0.38). That is why a result counts only if it holds in both.
3. **"Where do your 2024 numbers come from?"** From the ECP's own Form 47 scans, each hashed and named per value,
   checked against CSSR's compilation cell by cell and against the scans for 37 seats.
4. **"Did you impute anything?"** No value is randomly generated or statistically imputed. Two substitutions
   (Kontur population; parent values for child districts) are disclosed, and the results hold without them.
5. **"Could someone else rebuild this?"** Yes:
   ```bash
   bash pipeline/gis/research/run_all.sh
   python pipeline/gis/research/provenance/check_provenance.py
   python pipeline/gis/research/elections/form47/check_form47.py
   python pipeline/gis/research/elections/verify_crosswalk.py
   ```
