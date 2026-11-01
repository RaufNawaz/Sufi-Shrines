# Provenance of the shrines x welfare research inputs

_Traced and checked 31 October 2026, for the thesis use of `docs/research/SHRINES_ECONOMETRICS_2026-10-31.md`.
The standard is Rauf's: every number must come from published data that exists outside this repository, taken as
it is, with nothing synthetic. This folder is the inventory and the mechanical check of that standard. The
judgment layers (hand and LLM matches) are listed here so the inventory is complete; their sensitivity analyses
are separate work._

## Files

| File                                                                 | What it is                                                                                                                                                                   |
| -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `check_provenance.py`                                                | The check. Exits 1 if a research input has no source record or a recorded hash does not match.                                                                               |
| `inputs.csv`                                                         | One row per input: dataset, local path, URL, publisher or citation, licence, access date, hash recorded, hash ok, used by, nature, record status, and where meta comes from. |
| `file_issues.csv`                                                    | Every file whose hash does not match, or that a record names and is not on disk.                                                                                             |
| `unrecorded_on_disk.csv`                                             | Raw files under `pipeline/gis/sources/` that no record and no input names, by directory (informational).                                                                     |
| `refetch_2026_11_01.py`, `refetch_2026-11-01.csv`                    | The 1 November re-downloads and their comparison with the held files.                                                                                                        |
| `compare_external_sites_2026_11_01.py`, `external_sites_drift_*.csv` | Today's OSM and GeoNames pulls against the committed `external_sites.csv`.                                                                                                   |
| `checks.csv`                                                         | Every check and its result.                                                                                                                                                  |

Run (about two minutes; it hashes about 15 GB):

```
PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/provenance/check_provenance.py
```

**Result.** On 31 October 2026 the check failed on 12 research inputs that had no source record. On 1 November
11 of them were closed by re-downloading each from its publisher and recording it (below). **It still exits 1**,
on one input that cannot be recovered: the OSM and GeoNames files behind `external_sites.csv`. Every recorded hash
matches its bytes. No record was written for bytes that were not fetched and compared (RULE 2).

## Method

1. **Trace.** Starting from the research scripts (`build_exposure.py`, `build_analysis_panels.py`,
   `build_election_units.py`, `build_form47_panel.py`, `explore_round1.py`, `explore_round1b.py`) and the
   do-files in `stata/` (which read only `stata/data/*.csv`), every file read was followed back through its
   builder to a raw download: `shrine_sources/**` (verified DB, district counts, registers, existence checks),
   `welfare/*`, `outcomes/*`, the newer waves the atlas takes in (`outcomes_by_category/newer_waves.tsv`),
   `atlas/build_atlas.py`, `research/geography/`, `research/elections/`, `research/auqaf/` and
   `build_foundation.py`. The atlas is the hub: `explore_round1.py` scans every numeric atlas column, so every
   source behind `atlas_district.csv` and `atlas_tehsil.csv` is a research input.
2. **Records.** The script parses every source record the pipeline keeps: `sources/fetched.tsv`,
   `welfare/fetched_extended.tsv` (fetch logs with sha256 and md5), `welfare/sources.tsv`,
   `welfare/sources_extended.tsv` (registries with URL, publisher, licence), `research/elections/sources.tsv`,
   `research/geography/sources.tsv`, `research/satellite/sources.tsv`, `sources/shrine_dbs/fetch_manifest.csv`
   and `sources/shrine_dbs/heritage/fetch_manifest.csv`. It also reads the few records that live in a builder
   (sha256 constants in `outcomes_by_category/shocks-and-security/build_newer_waves.py`, an md5 constant in
   `wealth-and-poverty/build_newer_waves_2024.py`, a byte count in `build_mpi_2019_20.py`'s docstring) and the
   sha256 prefixes in `shrine_sources/registers/README_academic.md`. These are read out of the file at run time.
   A hash constant with its URL counts as a record; a docstring or README alone does not ("doc only").
3. **Check.** For each input: the file exists; a record names it (a file unpacked from a recorded archive is
   covered by the archive's record, and the archive's hash is what is checked); every recorded sha256, md5,
   publisher md5, hash prefix and byte count matches the bytes on disk; the record carries a URL and a citation or
   licence. Publisher and licence that a record lacks are filled from a repository document only where one states
   them, and `meta_from` names it.
4. **Nature.** Each input is one of `published_as_is`, `published_modelled_estimate` (a published model output:
   DHS surfaces, RWI, Kontur, GHSL, harmonized night lights, WorldClim, GAEZ, MAP, flood extents, the World Bank
   small-area poverty map), `third_party_compilation` (someone other than the original publisher compiled or
   transcribed it: aiwan/ElectionPakistani, Gallup, CSSR, Cookman, PakPC2023's repackaging of the census, the
   Alhasan facility list, Malik and Mirza's tables), `project_own_data` (the archive sheet) or `judgment_layer`.

**Not traced.** `research/build_strict_inputs.py`, `stata/S_strict.do`, `stata/data/strict_*.csv` and
`stata/data/adaad_tlp_margin_seats_2024.csv` appeared while this trace ran (the separate sensitivity work), as
did `research/elections/verify_crosswalk.py`. They are outside this inventory.

**Limits.** The input list in `check_provenance.py` (`INPUTS`, `JUDGMENTS`) is hand-traced. A builder that gains
an input is not caught until the list is updated; `unrecorded_on_disk.csv` is the nearest guard (a new download
that nothing names shows up there).

## Counts

79 rows: 34 `published_as_is`, 22 `published_modelled_estimate`, 8 `third_party_compilation`, 1
`project_own_data`, 14 `judgment_layer`. Four of the modelled rows are the satellite datasets
(`research/satellite/`, another agent's work in progress), which no research script or do-file reads yet; they
are checked and reported but cannot fail the run.

## Datasets

Full URLs, access dates and hash status per row are in `inputs.csv`. "Used for" names the builder that reads the
raw file; every welfare and survey source reaches the research through `atlas/atlas_{district,tehsil}.csv` (and
the hexagon grid in the GeoPackage).

| Dataset                                                                                  | Publisher / citation                                  | URL (short)                                             | Licence                                                | Nature            | Used for                                           |
| ---------------------------------------------------------------------------------------- | ----------------------------------------------------- | ------------------------------------------------------- | ------------------------------------------------------ | ----------------- | -------------------------------------------------- |
| Archive sheet snapshot `data/shrines.csv`                                                | this project                                          | Google Sheets published CSV (`data/csv-source.json`)    | n/a                                                    | project_own_data  | sites, verified DB, exposure                       |
| Admin boundaries (OCHA COD-AB via pkmapr 1.4.0)                                          | Umer (2026), pkmapr                                   | github.com/abdullahumer1101/pkmapr                      | GPL-3                                                  | published_as_is   | every unit, point-in-polygon, H3 grid              |
| Census 2023 tables                                                                       | PBS, via PakPC2023 0.2.0                              | github.com/myaseen208/PakPC2023                         | PBS                                                    | third_party_comp. | population, literacy, urban share, census outcomes |
| Relative Wealth Index                                                                    | Meta Data for Good (Chi et al. 2022) via HDX          | data.humdata.org                                        | CC BY-NC 4.0                                           | modelled          | `rwi_popw`                                         |
| Kontur population 2023                                                                   | Kontur via HDX                                        | kontur S3                                               | CC BY 4.0                                              | modelled          | population carrier, weights, `pop_kontur_2023`     |
| Harmonized night lights 2013, 2023, 2024                                                 | Li, Zhou, Zhao and Zhao (2020), figshare 9828827 v10  | ndownloader.figshare.com                                | CC BY 4.0                                              | modelled          | `ntl_*`                                            |
| Travel time to cities 2015; to health care 2020                                          | Weiss et al. (2018, 2020), Malaria Atlas Project      | data.malariaatlas.org WCS                               | CC BY 4.0                                              | modelled          | `travel_*`                                         |
| DHS 2017-18 quickstats, API                                                              | The DHS Program                                       | data.humdata.org; api.dhsprogram.com                    | DHS terms (free, cite)                                 | published_as_is   | province DHS values, checks                        |
| DHS 2017-18 API, all subnational                                                         | The DHS Program                                       | api.dhsprogram.com (constant in `build_dhs_regions.py`) | (not in a record)                                      | published_as_is   | women's agency by region                           |
| OPHI global MPI                                                                          | OPHI via HDX                                          | data.humdata.org                                        | CC0                                                    | published_as_is   | province MPI                                       |
| HeiGIT risk indicators                                                                   | HeiGIT via HDX                                        | hot.storage.heigit.org                                  | CC BY-SA 4.0                                           | modelled          | district access indicators                         |
| DHS modelled surfaces (18)                                                               | DHS Spatial Data Repository                           | dhs-sites S3                                            | DHS terms (free, cite)                                 | modelled          | `dhsms_*`                                          |
| Malaria incidence 2024, 2025; walking time 2020                                          | Malaria Atlas Project                                 | data.malariaatlas.org WCS                               | CC BY 4.0                                              | modelled          | malaria, walking time                              |
| GDP per capita 1990-2024                                                                 | Kummu et al. (2025), Zenodo 18429133                  | zenodo.org                                              | CC BY 4.0                                              | modelled          | `gdp_pc_*` (32 divisions)                          |
| Ookla Speedtest tiles 2020, 2025, 2026                                                   | Ookla Open Data                                       | ookla-open-data S3                                      | CC BY-NC-SA 4.0                                        | published_as_is   | internet speed and use                             |
| UCDP GED 25.1, 26.1                                                                      | Uppsala Conflict Data Program                         | ucdp.uu.se                                              | CC BY 4.0                                              | published_as_is   | conflict events and deaths                         |
| UNOSAT flood extents 2022 (with MODIS 2010), 2025                                        | UNITAR-UNOSAT                                         | unosat-maps.web.cern.ch; unosat.org                     | CC BY-SA (HDX)                                         | modelled          | `share_pop_flooded_*`                              |
| IPC acute food insecurity                                                                | National IPC Technical Working Group via HDX          | data.humdata.org                                        | CC0                                                    | published_as_is   | `ipc_phase3plus`                                   |
| LGHAP v2 PM2.5 2011, 2021                                                                | Bai et al. (2024), Zenodo 14280025                    | zenodo.org                                              | CC BY 4.0                                              | modelled          | air quality                                        |
| Health facilities 2017                                                                   | Alhasan Systems compilation via HDX                   | data.humdata.org                                        | CC0                                                    | third_party_comp. | distance to facilities                             |
| GRIP4 road density                                                                       | Meijer et al. (2018), PBL                             | dataportaal.pbl.nl                                      | CC0 1.0                                                | published_as_is   | road density                                       |
| PSLM 2019-20, 2014-15 microdata; 2019-20 report                                          | Pakistan Bureau of Statistics                         | pbs.gov.pk                                              | PBS                                                    | published_as_is   | `pslm_*`, `pslm15_*`                               |
| District MPI 2014-15                                                                     | Planning Ministry, UNDP, OPHI (2016)                  | pc.gov.pk                                               | Government of Pakistan publication                     | published_as_is   | `mpi_*`                                            |
| Pakistan MPI 2019-20, district appendix                                                  | MoPDSI, OPHI, UNICEF (2024)                           | ophi.org.uk                                             | Government of Pakistan publication (no licence stated) | published_as_is   | `mpi_headcount_2020` etc.                          |
| National Nutrition Survey 2018, Vol. 2                                                   | Government of Pakistan and UNICEF                     | unicef.org                                              | Government of Pakistan / UNICEF publication            | published_as_is   | `nns_*`                                            |
| MICS 6 Punjab 2017-18, Sindh 2018-19                                                     | Provincial bureaus of statistics and UNICEF           | opendata.com.pk; sbos.sindh.gov.pk                      | provincial government / UNICEF publication             | published_as_is   | `mics_*`                                           |
| Pakistan Poverty Map 2019-20 (PRWP 11012)                                                | World Bank                                            | documents1.worldbank.org                                | World Bank (CC BY 3.0 IGO for working papers)          | modelled          | `wb_poverty_rate`                                  |
| NHDR 2017 district HDI                                                                   | UNDP Pakistan                                         | files.acquia.undp.org                                   | UNDP publication                                       | published_as_is   | `hdi_*`                                            |
| ETOPO 2022                                                                               | NOAA NCEI                                             | ngdc.noaa.gov WCS                                       | US Government work                                     | published_as_is   | elevation                                          |
| Terrain ruggedness                                                                       | Nunn and Puga (2012)                                  | diegopuga.org                                           | none stated; cite                                      | published_as_is   | `tri_*`                                            |
| WorldClim 2.1                                                                            | Fick and Hijmans (2017)                               | geodata.ucdavis.edu                                     | academic, non-commercial; no redistribution            | modelled          | precipitation, temperature                         |
| HydroRIVERS v1.0; Natural Earth rivers, coastline                                        | Lehner and Grill (2013); Natural Earth                | data.hydrosheds.org; naciscdn.org                       | HydroSHEDS licence; public domain                      | published_as_is   | distance to rivers and coast                       |
| GAEZ v4 crop suitability                                                                 | FAO and IIASA (2021)                                  | data.gaezdev.aws.fao.org                                | GAEZ portal terms                                      | modelled          | wheat and rice suitability                         |
| Gallup Pakistan Elections Database 1970-2024 (NA)                                        | Gallup Pakistan via opendata.com.pk                   | opendata.com.pk                                         | CC BY                                                  | third_party_comp. | NA 1970-1990, PTI backing 2024                     |
| Cookman ECP scrape                                                                       | Colin Cookman                                         | github (colincookman)                                   | GPL-3.0                                                | third_party_comp. | NA 1993-2018, PA 2008-2018                         |
| CSSR compilation of Form 47, 2024                                                        | CSSR                                                  | docs.google.com export                                  | none stated                                            | third_party_comp. | 2024 electorate, polled, rejected; Form-47 votes   |
| aiwan-e-jamhoor transcription of ElectionPakistani                                       | aiwan-e-jamhoor (hibasameen)                          | github (hibasameen)                                     | CC BY 4.0, subject to upstream                         | third_party_comp. | NA 1985, 2024, Form-47 names and votes, lineage    |
| OSM counts, effort, details                                                              | OpenStreetMap contributors                            | overpass-api.de                                         | ODbL 1.0                                               | published_as_is   | OSM shrine counts, mosque placebo                  |
| Wikidata items                                                                           | Wikidata                                              | query.wikidata.org                                      | CC0                                                    | published_as_is   | Wikidata shrine records                            |
| OSM features and GeoNames PK dump                                                        | OpenStreetMap contributors; GeoNames                  | overpass; download.geonames.org                         | ODbL 1.0; CC BY 4.0                                    | published_as_is   | `external_sites.csv` (GeoNames counts)             |
| DOAM heritage inventory pages                                                            | Department of Archaeology and Museums                 | doam.gov.pk                                             | (not stated in the repository)                         | published_as_is   | DOAM records, half of the main exposure set        |
| Auqaf register pages, Punjab and Sindh                                                   | Punjab Auqaf; Sindh Auqaf                             | auqaf.punjab.gov.pk; arazud.sindh.gov.pk                | (not stated in the repository)                         | published_as_is   | Auqaf register rows and stated totals              |
| GeoNames cities1000                                                                      | GeoNames                                              | download.geonames.org                                   | CC BY 4.0                                              | published_as_is   | locality hints for Auqaf matching                  |
| Malik and Mirza (2015) WP 30, Appendix 1                                                 | Malik and Mirza, IFPRI PSSP WP 30                     | (no URL recorded)                                       | (not stated)                                           | third_party_comp. | colonial gazetteer shrines                         |
| Malik and Mirza (2022) JEEA online appendix                                              | Malik and Mirza, JEEA 20(2), doi 10.1093/jeea/jvab050 | (no URL recorded)                                       | (not stated)                                           | third_party_comp. | political shrine families                          |
| Satellite: GHSL built-up and population, Li et al. night lights 1992-2018, VIIRS monthly | JRC; Li et al. (2020); Elvidge et al. (2017)          | jeodpp.jrc.ec.europa.eu; figshare; globalnightlight S3  | CC BY 4.0; World Bank open data                        | modelled / as_is  | `research/satellite/` only (not yet in the panels) |

## Inputs without a source record

### Still failing

`sources/shrine_dbs/osm_overpass.json` and `sources/shrine_dbs/PK.txt` (GeoNames), read by
`shrine_sources/build_external_sites.py` on 16 October 2026 (commit `f649acc6`) to make the committed
`external_sites.csv`, are not on disk, and the `fetched.sha256` that `fetch_shrine_sources.sh` writes beside them is
gone too. Those bytes cannot be recorded. What was done instead, on 1 November 2026:

- The same Overpass query (`shrine_sources/overpass.ql`, posted exactly as `fetch_shrine_sources.sh` posts it) and
  today's GeoNames dump were saved to `sources/shrine_dbs/refetch_2026-11-01/` and recorded
  (`osm_overpass_2026_11_01`, `geonames_pk_2026_11_01` in the welfare registry). The research still reads the
  committed `external_sites.csv`; nothing was overwritten.
- `compare_external_sites_2026_11_01.py` reads them with `build_external_sites.py`'s own loaders and compares them
  with the committed file (`external_sites_drift_2026-11-01.csv`, `external_sites_drift_ids_2026-11-01.csv`). The
  drift is one feature per source: OSM 773 to 774 (adds `way/1573542605`, Shrine of Hazrat Syed Abul Faiz Qalandar
  Ali Soharwardi, Muslim), GeoNames 1,856 to 1,857 (adds 13715597, Shrine of Lal Shah Bari, Muslim). None was
  removed, renamed or moved. So the committed file is reproducible from today's sources up to those two additions,
  but its own inputs are not on record.

### Closed on 1 November 2026

`refetch_2026_11_01.py` re-downloaded each from its publisher into a new `refetch_2026-11-01/` folder beside the
file the builders read, and compared sha256 (`refetch_2026-11-01.csv`). The records were then appended to
`welfare/sources_extended.tsv` (URL, publisher, licence, notes) and `welfare/fetched_extended.tsv` (bytes, sha256,
md5, date, URL), the general registry for `pipeline/gis/sources/`. A URL starting `manual:` is one
`fetch_extended_sources.py` must not fetch itself (a POST, a merged set of pages, a signed link, or a dated copy);
it hashes those files instead. `fetched_utc` for a held file is its mtime, as that script writes it; the
re-download time is in the notes.

| Input                                                                                            | Source found                                                                                                                                    | Result                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `boundaries/pk_*.gpkg`, `pk_dictionary.csv`                                                      | pkmapr 1.4.0, github.com/abdullahumer1101/pkmapr, `inst/extdata`; unchanged from commit `faad5d9e` (2026-05-04) to HEAD `691c4a04` (2026-08-01) | the four `.gpkg` byte-identical; `pk_dictionary.csv` identical except CRLF line endings (a Windows checkout). Recorded copies in `sources/pkmapr_691c4a04/`; `check_provenance.py` covers `boundaries/` through them (`same_as`) |
| `dhs/api_2017_all_subnational.json`                                                              | DHS Program API, every page merged as `build_dhs_regions.py` does                                                                               | byte-identical                                                                                                                                                                                                                   |
| Ookla 2026 Q2, Q3 (4 parquet)                                                                    | ookla-open-data S3                                                                                                                              | byte-identical                                                                                                                                                                                                                   |
| MAP malaria 2025 and fresh 2024 (4 tif)                                                          | the WCS constant of `build_newer_waves_2025.py`                                                                                                 | byte-identical                                                                                                                                                                                                                   |
| MPI 2019-20 PDF                                                                                  | ophi.org.uk (docstring URL)                                                                                                                     | byte-identical                                                                                                                                                                                                                   |
| `osm_counts.json`, `osm_effort.json`                                                             | Overpass, `overpass_counts.ql` / `overpass_effort.ql`                                                                                           | bytes differ only in the response's `timestamp_osm_base` and `timestamp_areas_base`; the same 2,794 and 9,103 elements with the same tags. Both recorded                                                                         |
| Punjab Auqaf `shrines.html`, `faqs.html`                                                         | auqaf.punjab.gov.pk                                                                                                                             | byte-identical                                                                                                                                                                                                                   |
| Sindh Auqaf `list-of-dargahs-mosques.html`, `about-auqaf.html`; DOAM index `heritage-sites.html` | arazud.sindh.gov.pk; doam.gov.pk                                                                                                                | bytes differ only in the per-request CSRF token (identical once it is masked); both copies recorded. The DOAM rows went into the heritage manifest                                                                               |
| `geonames_cities/cities1000.zip`                                                                 | download.geonames.org                                                                                                                           | byte-identical                                                                                                                                                                                                                   |
| Malik and Mirza WP 30                                                                            | CGSpace, hdl 10568/150088 (bitstream `129456.pdf`)                                                                                              | byte-identical, and CGSpace's own MD5 matches (recorded as `expected_md5`)                                                                                                                                                       |
| Malik and Mirza JEEA online appendix                                                             | academic.oup.com/jeea/article/20/2/907/6425745, Supplementary data, `jvab050_malik_mirza_online_appendix.pdf`                                   | byte-identical. OUP serves it only through an expiring signed link, so the URL is recorded as `manual:`                                                                                                                          |
| (also) the JEEA accepted manuscript                                                              | Kent Academic Repository, kar.kent.ac.uk/93306                                                                                                  | byte-identical                                                                                                                                                                                                                   |

### Short of a full record, without failing the check

- `research/elections/sources.tsv` has no licence or citation column. It was **not** added: `build_elections.py`
  rewrites that file from its own `src_rows` (line 1096), so a hand-added column would be lost on the next build, and
  adding a column is not an append. `research/elections/README.md` item 8 states the licences (Cookman GPL-3.0,
  Gallup CC BY, aiwan CC BY 4.0 subject to upstream, CSSR none stated); the fix belongs in the builder.
- The census clone has a registry row (URL, publisher, licence) but no file hash; the clone is at commit
  `a533559964ff998632005b2e550030d6d1b1338a` (16 May 2026), reported in `inputs.csv`.
- `sources/shrine_dbs/fetch_manifest.csv` (OSM details, Wikidata) has hashes but no URLs; the queries are in
  `shrine_sources/`. Its six Wikidata rows have status `kept_previous_after_failure`: a refetch failed and the
  previous files were kept. `fetch_merged_sources.sh` rewrites that file whole, so nothing was added to it.
- The NTL 2024 md5 constant has no URL (the docstring names figshare 9828827 v10, file 57065306); the UCDP 26.1 and
  UNOSAT 2025 hash constants have URLs but no licence beside them (`newer_waves.tsv` states the licences).
- The Ookla 2025 and 2020 registry rows name only the mobile file; the fixed-network files are fetched by
  substituting the word in the URL, so they have a hash but no registry row (2 entries).
- `welfare/sources_extended.tsv` lists the KP and Balochistan MICS reports with `manual:` URLs; neither file is on
  disk, and `build_mics_district.py` uses Punjab and Sindh only.
- The Punjab, Sindh and DOAM pages state no licence; the DOAM page says "All Rights Reserved".

## Substitutions and imputations

Searched: every `fillna` with a non-missing value, interpolation, imputation, random generation, hand-typed
values or mappings standing in for data, averaging that creates values, and fallbacks that substitute one
source's value for another's, in every builder above. No random generation and no statistical imputation was
found anywhere in the chain. The do-files only estimate (their only random element is the seeded wild bootstrap).
The existence check's method scripts (`existence_checks/results/method/`) use a seeded `random.Random` to order
and sample which places to check, not to make values.

### Needs disclosure (changes data values)

| Where                                                                                                                                                                                                                | What it does                                                                                                                                                                                                                                                                                                                                                                                                                              |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `research/build_exposure.py:173-174`                                                                                                                                                                                 | **`pop_used` = census 2023 population, else Kontur's modelled population.** Measured: Kontur in 25 of 160 districts and **278 of 577 tehsils** (the census publishes tehsil values only where its tehsils match the boundary file). Every per-capita measure (`pc_*`), the `log pop` control in round 1, and the unit aggregates of `build_election_units.py` and `build_form47_panel.py` use it. One variable mixes a count and a model. |
| `research/build_analysis_panels.py:100-110`                                                                                                                                                                          | Hexagon geography: tehsil values are joined first and the hexagon's own values overwrite them. 1 of 22,982 hexagons keeps its tehsil's values.                                                                                                                                                                                                                                                                                            |
| `research/geography/build_geography.py:529-534`                                                                                                                                                                      | A hexagon with no lattice sample inside Pakistan takes the raster value at its centroid (3 of 22,982, `n_samples = 0`).                                                                                                                                                                                                                                                                                                                   |
| `research/build_form47_panel.py:104-106`                                                                                                                                                                             | Form-47 valid votes: aiwan's reading of the form, else CSSR's polled minus rejected. **12 of 265 seats** use CSSR (`valid_source` says which). Two compilations of the same form.                                                                                                                                                                                                                                                         |
| `research/build_form47_panel.py:60-61, 123`                                                                                                                                                                          | A missing title or PTI flag becomes 0. Measured: no top-two candidate has either missing today, so no value changes; a future missing value would be coded "no".                                                                                                                                                                                                                                                                          |
| `research/elections/build_elections.py:13-15, 512-560`                                                                                                                                                               | 2024 combines two compilations inside a seat: candidate votes from aiwan (ElectionPakistani's revised count), electorate, votes polled and rejected from CSSR. Line 560 makes the Form-47 winner the 2024 winner (Rauf's ruling of 31 October); `won_revised` keeps the revised count's.                                                                                                                                                  |
| `research/elections/build_elections.py:877-879`                                                                                                                                                                      | Seat votes cast, where the source gives none, = valid votes (the candidate sum) + rejected.                                                                                                                                                                                                                                                                                                                                               |
| `research/elections/build_elections.py:858-861`                                                                                                                                                                      | Winner: the source's own flag where it has one (Cookman, aiwan), else the top vote-getter (Gallup years); a lone candidate with no vote count is recorded as the unopposed winner.                                                                                                                                                                                                                                                        |
| `research/elections/build_elections.py:847`                                                                                                                                                                          | `pti_backed` missing becomes 0 (a candidate Gallup does not label IND (PTI) is not PTI-backed).                                                                                                                                                                                                                                                                                                                                           |
| `research/elections/build_elections.py:883`                                                                                                                                                                          | Seats whose source turnout exceeds 1 are excluded from turnout (set missing, not corrected).                                                                                                                                                                                                                                                                                                                                              |
| `research/build_election_units.py:251`                                                                                                                                                                               | Merging district groups into stable units, `enp_votes` and `margin_mean` are **averaged** across the groups (a mean of indices, not recomputed from votes). Vote shares, seats and turnout are rebuilt exactly from counts (lines 245-258).                                                                                                                                                                                               |
| `research/build_election_units.py:264-269`, `research/build_form47_panel.py:142`                                                                                                                                     | Unit urban share and literacy are re-derived as population-weighted means of district values, weighted by `pop_used` (so the Kontur fallback above enters).                                                                                                                                                                                                                                                                               |
| `outcomes/build_pslm_district.py:19-20, 81`; `build_pslm_2015.py:17`; `build_nns_district.py:25, 208`; `build_undp_hdi_district.py:13, 119`; `build_wb_poverty_district.py:17, 114`; `build_mpi_district.py:12, 106` | **A district carved out after a survey carries its parent district's value**, the parent named in `*_parent`. In `atlas_district.csv`: PSLM 2019-20 5, PSLM 2014-15 11, NNS 5, UNDP HDI 11, World Bank poverty 5, MPI 2014-15 11 districts. PSLM's 2015-2020 change is left empty where either round is a parent's value.                                                                                                                 |
| `welfare/build_welfare_layers.py:120-139`                                                                                                                                                                            | RWI: each Kontur cell takes the nearest Meta tile within 2.5 km. Meta's file lists 173 locations twice (167 with different values): those are **averaged**; about 600 cells equidistant from two tiles take the **mean** of the two.                                                                                                                                                                                                      |
| `welfare/build_extended_layers.py:245-262`                                                                                                                                                                           | Kummu GDP per capita is a division value (32 divisions) given to every cell in the division; district and hexagon values are population-weighted mixes of division values. The source's resolution, not a project imputation, but `gdp_pc_2023_popw` does not vary within a division.                                                                                                                                                     |
| `welfare/build_air_quality.py:63-77`                                                                                                                                                                                 | Annual PM2.5 = mean of the months available, if at least 10 of 12 are.                                                                                                                                                                                                                                                                                                                                                                    |
| `welfare/build_roads.py:46-48`                                                                                                                                                                                       | Main-road density = sum of GRIP4 types 1-3 with a missing type counted as 0, wherever the total is present.                                                                                                                                                                                                                                                                                                                               |
| `outcomes/build_census_outcomes.py:137`                                                                                                                                                                              | Urban population missing in a census table is taken as 0 (urban share 0).                                                                                                                                                                                                                                                                                                                                                                 |
| `outcomes/build_pslm_district.py:232-233`                                                                                                                                                                            | A household with no answer to the remittance amount questions (`seaq23`, `seaq24`) is counted as receiving none.                                                                                                                                                                                                                                                                                                                          |

### Harmless deterministic transformations (joins, sums, logs, point-in-polygon)

- `research/build_exposure.py:72`: district from point-in-polygon, else the verified DB's recorded district
  (a join; the two agree for more than 98%, checked at line 70).
- Zero-filled counts after outer joins: `build_exposure.py:162, 172`; `build_analysis_panels.py:77, 81, 130,
132`; `welfare/build_extended_layers.py:437-439` (conflict events and Speedtest tests or devices);
  `welfare/build_health_facilities.py:95`. A unit with no record gets 0. Note what 0 means for shrines: no source
  records one, not that none exists.
- `build_foundation.py:111-143`: border and coastal pins and H3 cells whose point misses every tehsil polygon are
  given the nearest tehsil (`admin_assigned_by_nearest`).
- `welfare/build_welfare_layers.py:236`: FATA's province code filled from its name.
- `welfare/build_extended_layers.py` `sample_clean`: raster values outside the stated range are set missing.
- `shrine_sources/verified_db/build_verified_db.py`: a place's point is one source's point by precedence
  (archive, Wikidata, OSM, DOAM, GeoNames); no point is averaged or moved.
- Logs, z-scores, per-100k and per-1000-km2 rates, population-weighted aggregation from the Kontur carrier,
  vote shares from counts, H3 indexing, and `n_prominent` (a place named by three or more sources).
- `build_analysis_panels.py:115, 147-148`: column names are cut to 32 characters for Stata and a duplicate name
  then keeps the first column. No collision occurs today, but one would drop a column silently.

## Judgment layers

Listed in `inputs.csv` with nature `judgment_layer` and `on_judgment_list`.

On the list already under separate analysis: the Auqaf matches and the analyst-placed districts
(`research/auqaf/auqaf_judgments.tsv`, zone lists in `match_auqaf.py`); the election lineage links
(`build_elections.py` `LINEAGE`); the colonial-to-modern mapping (`build_exposure.py:115-123`); the
`web_confirmed` tier and kind labels; the aiwan Form-47 extraction.

**Not on that list, found in the trace:**

1. **Cross-source place deduplication.** `build_district_counts.py` joins source records into places with the
   fuzzy name matcher of `build_external_sites.py` and distance, overridden by `not_same_place.tsv`,
   `wikidata_duplicates.tsv`, `archive_match_verdicts.tsv` and `match_gold.tsv`. It decides
   `n_independent_sources` and the tier, and whether an archive site and a DOAM record count once or twice in
   `n_main`, the main exposure.
2. **Colonial gazetteer matches** (`registers/gazetteer_match_verdicts.tsv`): a hand `match` is an independent
   source, so it moves places into `verified` and `in_final` (`n_final*`, `n_gazetteer_db`). Separate from the
   colonial-to-modern mapping, which places the gazetteer rows themselves.
3. **Malik and Mirza political shrines**: `political_shrines_malik_mirza.csv` has no builder (typed by hand from
   the JEEA appendix); its matches count as the source `malik_mirza_politics`; `literature_places.csv` adds
   unpinned places with a hand-assigned district (no point, so they do not reach the counts).
4. **Party classification** (`build_elections.py` `EXACT`, regex rules, a default of `other`, the
   deobandi/barelvi/other_religious groups; `party_map.tsv`) behind every `vs_*` and `seats_*`.
5. **Spiritual-title tokens** (`build_elections.py` `TOKENS`, `STRICT`) defining `title_strict`.
6. **PTI backing 2024**: Gallup's `IND (PTI)` rows matched by name to aiwan independents within the seat.
7. **CSSR Form-47 role matching**: for seats without aiwan's reading, the Form-47 winner and runner-up are taken
   to be the revised-count candidates whose votes are nearest CSSR's figures (`build_elections.py:544-552`).
8. **Constituency-name aliases** (`ALIAS`, `MANUAL_ALIAS` mapping the 2022-23 districts to their parents) in the
   same crosswalk as the lineage links.
9. **Survey and report district crosswalks**: hand `ALIAS` and parent-to-child `SPLIT` maps in every
   `outcomes/build_*_district.py`, `census_crosswalk.py`'s `DISTRICT_FIX`, and `build_mpi_2019_20.py`.
10. **Tradition labels upstream of `kind`**: OSM tag rules (`classify_osm.py`), DOAM name keywords
    (`fetch_heritage_lists.classify`), and the `GEONAMES_TRAD`, `HERITAGE_TRAD` and `wd_trad` maps in
    `build_district_counts.py`. These split `n_main` into Muslim, Hindu and Sikh.
11. **Archive pin review** (`shrine_sources/pin_review/`): moved placeholder pins in the sheet; it reaches the
    research through `data/shrines.csv`.

One observation on a listed layer: `COLONIAL_TO_MODERN` maps Montgomery to Sahiwal and Shahpur to Sargodha only,
while `build_gazetteer_shrines.py`'s own docstring says Montgomery is today's Sahiwal, Okara and Pakpattan, and
Shahpur is Sargodha and Khushab.

## Not research inputs, for completeness

`unrecorded_on_disk.csv` lists the raw files that no record or input names. The count moves while other work
downloads (493 on 31 October, 766 on 1 November). On 1 November: 372 imagery tiles (the viewer), the hotosm
extracts (fetched, read by no builder), pdftotext caches beside their PDFs, the academic and register pages not
parsed (`registers/`, 63), and, new and outside this trace, `sources/census_pbs_official/`, `sources/mics_official/`,
`sources/elections/aiwan_public/` and `sources/elections/form47_pdfs/` (255 files), plus the two MICS 2024
downloads under `outcomes_by_category/`. The byte-identical re-downloads of 1 November in the `refetch_2026-11-01/`
folders also appear: they are evidence for the records of the files beside them (their hashes are in
`refetch_2026-11-01.csv`) and may be deleted.
