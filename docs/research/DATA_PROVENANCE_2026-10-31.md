# Data provenance for the shrines × welfare research

_31 October 2026, branch `research/shrines-econometrics`. Written for Rauf's thesis. His standard: every input should
be published data that exists out there, taken as it is, verifiable and replicable. It should rest on census
results, the work of international data-collection programmes, voting results and welfare indices. Anything that
is not taken as it is must be disclosed, sourced or removed._

**Read with:**
- `pipeline/gis/research/provenance/README.md` and `inputs.csv`, the inventory of every input and its check
- `docs/research/SHRINES_ECONOMETRICS_2026-10-31.md`, the findings

## 1. What the research rests on

Every dataset below is recorded with its URL, access date and sha256. `research/provenance/check_provenance.py`
re-verifies each hash against the bytes on disk.

| Kind                     | Data                                                                                         | Publisher                                                            |
| ------------------------ | -------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Census                   | 2023 Population and Housing Census tables                                                    | Pakistan Bureau of Statistics                                        |
| Official surveys         | PSLM 2019-20 and 2014-15 microdata and reports                                               | Pakistan Bureau of Statistics                                        |
|                          | MICS 6 Punjab 2017-18, Sindh 2018-19                                                         | Provincial bureaux of statistics with UNICEF                         |
|                          | DHS 2017-18 (API values, modelled surfaces)                                                  | The DHS Program                                                      |
|                          | National Nutrition Survey 2018                                                               | Government of Pakistan and UNICEF                                    |
| Welfare indices          | District HDI (NHDR 2017)                                                                     | UNDP Pakistan                                                        |
|                          | District MPI 2014-15 and 2019-20                                                             | Planning Ministry, UNDP, OPHI                                        |
|                          | Poverty map 2019-20                                                                          | World Bank                                                           |
|                          | Relative Wealth Index                                                                        | Meta Data for Good (Chi et al. 2022, PNAS)                           |
| Satellite and modelled   | Night lights 1992-2024 (Li et al. 2020); VIIRS monthly                                       | Scientific Data / figshare; Earth Observation Group via World Bank   |
|                          | Built-up surface and population 1975-2000 (observed epochs only)                             | European Commission JRC, GHSL R2023A                                 |
|                          | GDP per capita (Kummu et al. 2025); travel time (Weiss et al.); PM2.5 (LGHAP)                | Scientific Data; Malaria Atlas Project; ESSD                         |
| Geography                | Elevation, ruggedness, rivers, climate, crop suitability                                     | NOAA, Nunn and Puga, HydroSHEDS, WorldClim, FAO/IIASA                |
| Conflict and disasters   | UCDP GED; UNOSAT flood extents; IPC                                                          | Uppsala; UNITAR; IPC working group                                   |
| Historical census        | Census of India 1931, Table XVI (religion); Census of Pakistan 1951, Table 19-A (Muhajirs), transcribed from the scans with page references (`research/partition/`, 209 checks) | archive.org (DLI), censusindia.gov.in |
| Votes                    | National Assembly 1970-2024, Provincial Assemblies 2008-18                                   | ECP results, through Gallup Pakistan, Cookman, aiwan-e-jamhoor, CSSR |
|                          | 2024 Form 47: 254 scanned ECP forms; CSSR's typed compilation                                | ECP results portal; Collective for Social Science Research           |
| Shrines                  | DOAM heritage inventory; Auqaf registers; OSM; GeoNames; Wikidata; colonial gazetteer list   | Government departments; open data; Malik and Mirza (2015)            |
| Shrines, project's own   | The archive (Google Sheet snapshot `data/shrines.csv`)                                       | Adil Ahsan and Rauf Nawaz                                            |

## 2. Verified against the publisher

- **Form 47, 2024.** The ECP results portal (`elections.gov.pk/national-assembly`) links each seat to its Form 47:
  - 254 PDFs downloaded, hashed and indexed in `research/elections/form47/form47_pdf_index.csv`. They are the files aiwan-e-jamhoor read; adaad's published hashes match three of them.
  - Every 2024 Form-47 number in the research names its document: `form47_values_tagged.csv`, and `f47_doc` and `f47_sha256` in `form47_seats.csv`.
  - CSSR's PDF on its own site equals the spreadsheet in all 3,192 cells.
  - A reading of 37 seats' scans, including the five reversals, found aiwan right in 206 of 208 fields. NA-5's runner-up was wrong, and the build now takes the scan's value.
  - NA-204's runner-up is ambiguous on the form itself. It is flagged and excluded from the clean sample.
  - 12 seats have no form anywhere: NA-1, 2, 4, 7, 8, 12, 14, 16, 19, 20, 21, 22.
- **aiwan-e-jamhoor files.** Byte-identical to the public copies at `aiwan.adaad.org`.
- **Constituency → district.** `research/elections/verify_crosswalk.py` checks the mapping two ways:
  - Spatially, for 2024, against aiwan's 2023-delimitation outlines: 254 of 266 seats match, 11 are nested, 1 differs (NA-243, Karachi, where district boundaries were redrawn in 2020).
  - By name, for every election, against Gallup's independent district column: 2,455 of 2,499 seat-elections agree. The rest are spellings, plus Gallup errors visible in the ECP seat name. One seat is open: NA-228 "Mirpurkhas-3" (2002-13), which Gallup places in Umerkot.
- **Colonial gazetteer shrines → modern units.** `research/exposure/colonial_mapping_evidence.csv` and its README:
  - Every colonial district and tahsil is cited to the Imperial Gazetteer of India, Punjab, 1908.
  - Every headquarters town is placed by point-in-polygon. The fuzzy matcher this replaced had sent "Khaipur" (11 shrines) to Khanpur.
  - 26 rows now take a matched shrine's own point, 112 a cited headquarters tehsil (a proxy), and 3 the district only.
  - 1 row (Shahpur, no tahsil) cannot be placed and is not counted.
- **Web confirmations of single-source shrines.** Each rests on a verbatim quote from a named page, checked against the stored evidence. Every page is now pinned to its exact revision (`existence_checks/results/evidence_permalinks.csv`).
  - In 107 of 112 places every quoted part is still on the pinned revision.
  - Of the other five, three are in the final set: Gurdwara Dera Sahib, the Akhund of Swat's tomb, and Faqir Watayo's tomb.
- **Census 2023 against PBS's own tables** (`research/provenance/official/`, `verify_official.py`):
  - The PakPC2023 package agrees with PBS Tables 1, 6 and 12 for all 136 districts, to PBS's rounding.
  - Our builder lost whole tehsils in its name matching, in Tando Muhammad Khan (population 453,692 against
    PBS's 726,119), Muzaffargarh and Batagram, and in two tables PBS prints separately (Quetta's religion shares;
    Islamabad's youth literacy). All are fixed at the root, with explicit aliases cited to the PBS table, and values
    the package lacks taken cell by cell from PBS's PDFs (`outcomes/census_pbs_supplement.csv`).
  - The builder now stops if any unit is lost, or if any district's tehsils fail to sum to PBS's district total.
    It currently passes for all 135 districts and all 241,499,431 people.
  - 1,620 of 1,620 compared values now agree.
- **MICS against the bureaux' releases:**
  - Sindh 2018-19 and Punjab 2017-18 Vol. II are byte-identical to the Bureaus of Statistics' files.
  - Punjab Vol. III's district values agree with the official Vol. II in all 108 compared values. One missing zero
    (Jhelum, married before 15) is now read.
- **Satellite** (`research/satellite/`, 128 checks):
  - Every annual night-light file's MD5 matches figshare's.
  - The 2013, 2023 and 2024 values reproduce the atlas exactly.
  - GHSL is used at observed epochs only. GHS-POP 2020 against Kontur gives log r = 0.999.
- **OSM and GeoNames.** The raw pulls of 16 October are lost, but the snapshot of record (`external_sites.csv`) was
  checked against a re-pull of the same queries on 1 November. The difference is one added shrine per source, and
  nothing was removed or changed (`research/provenance/external_sites_drift_2026-11-01.csv`).
- **Every other record.** 11 inputs that had no source record were re-downloaded and compared by sha256; each is
  identical, or differs only in a timestamp or a request token. `check_provenance.py` passes with 0 hard failures
  over 79 inputs.

## 3. Judgment layers, and what happens without them

Five layers are judgments rather than data, a person's or an LLM agent's. Rauf ruled each acceptable if recorded and
verifiable (31 October 2026). `build_strict_inputs.py` and `S_strict.do` re-estimate every headline result without
them.

| Layer                                                        | Recorded in                                                     | Strict alternative                                                          |
| ------------------------------------------------------------ | --------------------------------------------------------------- | --------------------------------------------------------------------------- |
| A shrine's kind from the web existence check (61 main-set places) | `existence_results.csv`, permalinks                        | kind from the source record only                                            |
| Auqaf register row → place                                   | `auqaf_match_verdicts.tsv` (25 of 25 spot-checked)              | exact-name matches only (48 places)                                         |
| Hand lineage and uncertain constituency mappings (81 seats, 1993-2024) | `constituency_district_crosswalk.tsv`                 | the 40 of 58 election units with none                                       |
| Form-47 roles by name                                        | `form47_match` in `elections_candidates.csv`                    | CSSR's typed figures against the revised top two, no names                  |
| Colonial gazetteer placement                                 | `gazetteer_mapping_reviewed.csv`                                | matched points and the district level only                                  |

**Every headline result is unchanged without them** (`stata/results/S_strict.csv`):

| Finding                      | As built                           | Strict                              |
| ---------------------------- | ---------------------------------- | ----------------------------------- |
| A, night lights in the shrine's cell | +4.51 DN                   | +4.55 DN                            |
| B1, landlessness             | −0.15 SD (−0.17 with geography)    | −0.17 SD (−0.18)                    |
| D, reading skills, Punjab    | +0.66 SD                           | +0.66 SD                            |
| C, BA rule                   | null (bootstrap p 0.10)            | null (p 0.11, on 40 units)          |
| E, Form 47 revision          | null                               | null                                |

The provenance audit also found layers further upstream, recorded in its README. Examples: the matcher that decides
whether an archive site and a DOAM record are one place; the party-to-sect grouping; the title tokens.

## 4. Substitutions that change values, and what happens without them

No value in the chain is randomly generated or statistically imputed. Some are substituted, and each is disclosed:

- **Population.** Where the 2023 census gives none, Kontur's modelled population stands in: 25 of 160 districts
  (Azad Kashmir and Gilgit-Baltistan, which the census does not cover, and Lehri) and 278 of 577 tehsils (names the
  census tables did not match).
  - The tehsil outcome models are untouched, since their census outcomes exist only where the census population does.
  - B1 restricted to census districts is unchanged.
- **Child districts.** Surveys predating a district split give the new district its parent's value: PSLM 2019-20,
  5 districts; NNS, 5; PSLM 2014-15, MPI 2014-15 and UNDP HDI, 11 each; World Bank poverty, 5.
  - B1 without the 5 PSLM child districts and with census population only: **−0.19 SD, p = 0.007**.
- **Form-47 valid votes.** In 12 seats, CSSR's polled minus rejected.
- **Others** (the audit's list): GDP per capita is a division-level value; annual PM2.5 is the mean of at least ten
  months; a few zero-fills of missing flags.

## 5. Gaps still open

- **Publisher sites that could not be reached directly:**
  - `bos.punjab.gov.pk` times out, so Punjab MICS was taken from the Wayback Machine.
  - `mics.unicef.org` refuses scripts.
  - `pc.gov.pk` serves the 2014-15 MPI report with HTTP 500.
  - The ECP's scanned-forms page blocks fetchers; its results portal served the Form 47s.
- **Form 47:** 12 seats have no form anywhere.
- **Historical cities:** Reba, Reitsma and Seto (2016) needs a NASA Earthdata login, so it is not used.
- **Night lights:** the 2013 file the atlas uses predates figshare's 2025 re-issue of the later VIIRS-based years,
  so `ntl_change_13_23` spans two conversion vintages. Changes are now taken within one sensor and one vintage.
- **Checked by landing page only:** the HDX postings (Meta RWI, OPHI MPI, DHS quickstats) are the publishers' own
  HDX accounts. They were confirmed by landing page; their values were not compared.

## 6. Reproduce

```bash
bash pipeline/gis/research/run_all.sh                                   # builds, verifications, Stata, findings, viewer
python pipeline/gis/research/provenance/check_provenance.py            # every recorded hash and record
python pipeline/gis/research/elections/form47/check_form47.py          # Form-47 PDFs, tags, CSSR PDF = xlsx
python pipeline/gis/research/elections/verify_crosswalk.py             # constituency mapping vs two sources
```
