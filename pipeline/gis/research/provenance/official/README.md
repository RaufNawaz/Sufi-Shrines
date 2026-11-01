# Census 2023 and MICS 6 checked against the official releases

_Checked 31 October 2026. Two core inputs reach the shrines x welfare research through intermediaries
(see `../inputs.csv`): the 2023 census through the PakPC2023 0.2.0 R package, and Punjab MICS 2017-18
through an opendata.com.pk mirror. This folder compares both with the publisher's own release, and
lists the publisher's canonical page for the other core datasets._

## Files

| File                          | What it is                                                                                                                                                                        |
| ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `verify_official.py`          | Re-runs every comparison from the downloaded files. Exits 1 on a changed download, an undiagnosed mismatch beyond rounding, a value it could not compare, or a stale explanation. |
| `downloads.tsv`               | Every file fetched for this check: local path, URL, date, bytes, sha256.                                                                                                          |
| `census_pbs_vs_package.csv`   | One row per district and value: package value, PBS value, difference, tolerance, status, and the diagnosis where there is one.                                                    |
| `mics_official_vs_mirror.csv` | Hash checks of the MICS files, then one row per Punjab district and indicator.                                                                                                    |
| `canonical_sources.csv`       | For each core dataset: publisher, canonical URL, the URL we used, and how far identity was verified (hash, values, or landing page only).                                         |

The downloads sit in `pipeline/gis/sources/census_pbs_official/` and `pipeline/gis/sources/mics_official/`,
gitignored like the rest of `sources/`. Fetch them again from the URLs in `downloads.tsv`.

Run from the repo root (about 5 minutes the first time, seconds after that; parsed PDF text is cached next to the
downloads, keyed by sha256):

```bash
python pipeline/gis/research/provenance/official/verify_official.py
```

## Census 2023: PakPC2023 against PBS

**Source.** PBS publishes district-wise results of the 7th Population and Housing Census as PDFs linked
from <https://www.pbs.gov.pk/census/>. Tables 1 (population, urban), 6 (marital status by age) and 12
(literacy), for Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan and Islamabad: 15 files. No Excel version
is offered. The site served them directly; the Wayback Machine was not needed.

**Method.** The package is summed to districts the way the builders sum it: counts first, rates last. Two
comparisons are made:

1. **Package tables against PBS.** Every district in both (136 of 136): population, urban population, urban
   share; population 10+, literate 10+ and literacy rate, total, female and male; girls and boys 15-19 and
   women 20-24, total and ever married. Counts must agree exactly. Rates are compared with PBS's printed
   rate (2 decimals), so a difference up to 0.005 is rounding.
2. **As the research carries it.** The same counts taken through `outcomes/build_census_outcomes.py`'s own
   `build_counts()`, summed to its district names (`census_crosswalk.DISTRICT_FIX`, which merges Keamari into
   West Karachi), against PBS summed the same way: 135 districts.

**First run (31 October 2026).** 2,856 values in the first comparison: 2,329 agree exactly, 524 within
rounding (largest 0.004995), 3 differ. In the second, 1,590 of 1,620 agree exactly and 30 differ. Every
difference was in one of three districts, and in all three **PBS was right and the research value was wrong**:

| District (code)             | What was wrong                                                                                                                                                                                               | Research value before                                        | PBS (and research value now)              |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------ | ----------------------------------------- |
| Tando Muhammad Khan (PK725) | The package's `TABLE_01` has no row for the Tando Muhammad Khan taluka (272,427 people), so the district carried 2 of its 3 talukas in every census outcome.                                                 | pop 453,692; urban 10.52%; literacy 28.54 (f 19.07, m 37.29) | 726,119; 22.33%; 34.02 (f 25.02, m 42.34) |
| Muzaffargarh (PK623)        | The package's `TABLE_01` labels Chowk Sarwar Shaheed tehsil `ALIPUR` and `SHAHEED`. Its 294,216 people aged 10+ dropped out of every outcome but population and urban share.                                 | literacy 47.27 (f 39.16, m 55.08)                            | 47.99 (f 39.72, m 55.95)                  |
| Batagram (PK504)            | PBS's and the package's `TABLE_01` spell Allai tehsil `AI`, every other table `ALLAI`, and the difflib snap in `rd()` misses the pair (ratio 0.57, cutoff 0.6). Allai's 144,570 people aged 10+ dropped out. | literacy 41.20 (f 26.30, m 56.31)                            | 39.09 (f 23.34, m 54.69)                  |

**Fixed the same day** in `outcomes/build_census_outcomes.py` (`package_table()`; HANDOVER 9.465): an explicit
alias for Allai, a relabel of the Chowk Sarwar Shaheed rows identified by the values PBS prints for them, and
the missing taluka supplied from PBS Table 1 (`outcomes/census_pbs_supplement.csv`). Measuring every table the
builders read turned up two more: Quetta's four sub-divisions fall out of Table 9 (religion; Quetta's
share_muslim was 42.99, now 86.27), and the package's Table 13A has no Islamabad (youth literacy now supplied
from PBS Table 13(a)). The builder now refuses to run if any unit is lost in the matching, or if any census
district's tehsils do not sum to PBS Table 1. On the corrected build the second comparison agrees in 1,620 of
1,620 values. The first still shows Tando Muhammad Khan's 3 differences, because the package itself lacks the
taluka. They are listed in `EXPLAINED` as `package_error_corrected`.

Two names differ without any value differing: PBS's own Table 1 prints `TANDO AHYAR` (the package copies it)
where Tables 6 and 12 say `TANDO ALLAHYAR`; Table 6 and 12 head Malakand `MALAKAND PROTECTED AREA`. The
package's `TABLE_12` also has 180 rows (12 census units) with no `PROVINCE`, and `TABLE_06` spells Khyber
Pakhtunkhwa `KP` where `TABLE_01` has `KPK`. The builders group by district name, so none of this changes a
number, but a reader of the package that groups by province would lose those units.

**Parsing note.** PBS's PDFs often set the first digit of a number as a separate glyph run (`1 ,890,704`).
`lines()` joins runs that touch (under 1 pt apart). Long district names wrap: the name, the numbers and the
word DISTRICT can sit on three lines. A Table 1 district is accepted only if its rural and urban rows sum to its
total, and the run stops if they do not.

## MICS 6

| File                                 | Official copy                                                                        | Result                                                                                                                                                                              |
| ------------------------------------ | ------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Punjab 2017-18 Vol. II (mirror)      | bos.punjab.gov.pk, via the Wayback capture of 2024-06-29 (whole)                     | **sha256 identical.**                                                                                                                                                               |
| Punjab 2017-18 Vol. III (mirror)     | bos.punjab.gov.pk, Wayback captures of 2023-08-19 and 2024-06-29, **both truncated** | Both are exact byte prefixes of the mirror (78% and 46% of it). The district sampling-error pages fall mostly in the unverified 22%, so their values were compared instead (below). |
| Punjab 2017-18 Vol. I (not an input) | UNICEF Pakistan report page                                                          | UNICEF's file has the Wayback SHA-1 digest of the Bureau's Vol. I: the two publish the same document. UNICEF Pakistan does not host Vols. II and III.                               |
| Sindh 2018-19 SFR                    | sbos.sindh.gov.pk (the Sindh Bureau of Statistics, publisher), fetched again         | **sha256 identical.** This input already came from the publisher.                                                                                                                   |

**Punjab district values.** The research reads Vol. III's sampling-error tables
(`outcomes/build_mics_district.py` -> `outcomes/mics_district_long.csv`). Those values were compared with
the official Vol. II district tables (D LN.4.1 reading, D PR.4.1W women's early marriage) for the MICS
indicators the research uses: `mics_reading_skills` (LN.22a, in `B_D_district.do` and `S_strict.do`),
`mics_married_before_15` (PR.4a) and `mics_married_before_18` (PR.4b). 108 district values. On the first
run, 107 agreed to Vol. II's one decimal (Vol. III prints two), with the largest difference 0.05. One was
missing: Vol. III prints Jhelum's PR.4a as 0.0000 with the design-effect columns blank, and the builder's row
pattern needed every column. `build_mics_district.py` now reads such rows (`short_row()`, accepted only when
the printed numbers prove which columns are blank). That added Jhelum PR.4a 0.0, Gujranwala and Hafizabad
numeracy 0.0 (Vol. II prints the same) and Sukkur's ECDI 61.77. All 108 now agree.

The research's girls 15-19 ever married (`girls_15_19_ever_married`) is from census Table 6, not MICS. It is
checked above and agrees exactly in all 136 districts.

## Could not be obtained from the publisher

- **bos.punjab.gov.pk** timed out from here (DNS resolves; no TCP connection in 20 s). Its files were taken
  from the Wayback Machine; Vol. III only in truncated captures.
- **mics.unicef.org** answers scripts with HTTP 403, as `build_mics_district.py` already records. Its Sindh
  report survives in the Wayback Machine only truncated at 1 MiB, and differs from the Sindh Bureau's file
  from byte 16, so UNICEF's global site serves a different build. The KP 2019 and Balochistan 2019-20 reports
  are still not in `sources/mics/`.
- **pc.gov.pk** now returns HTTP 500 for the District MPI 2014-15 PDF the research used. The research copy was
  fetched from that URL on 17 October 2026 and its hash is recorded, but it cannot be re-fetched today.
- **HDX** pages answer browsers' fetchers with a challenge (202/403). The HDX CKAN API (`package_show`)
  answered, and is what `canonical_sources.csv` cites for the RWI, OPHI and DHS datasets.

## The other core datasets

`canonical_sources.csv` covers them. In short: the World Bank poverty map, the UNDP district HDI report, the
NNS 2018, the PSLM files and both MPI reports were already fetched from the publisher's own host; their
landing pages exist, and where the live file's size could be read it equals our copy. The three HDX datasets
(Meta RWI, OPHI MPI, DHS quickstats) are each published on HDX by the publisher's own HDX organisation, so
HDX is the publisher's distribution channel, not a third-party copy. Their values were not compared with
another release.
