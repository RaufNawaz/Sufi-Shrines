# Auqaf registers matched to the verified shrine database

_31 October 2026. A research layer for the comparison of Auqaf-administered and independent shrines.
Nothing here edits the registers (`shrine_sources/registers/auqaf_registers.csv`) or the verified
database (`shrine_sources/verified_db/shrines_verified.csv`)._

For each of the 560 register rows (Punjab 480, by Auqaf zone; Sindh 80, by Auqaf circle) this says
which place of the verified database it is, if any, and which current district it is in.

## Files

| File                        | What it is                                                                                                                                                                                                          |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `match_auqaf.py`            | The whole pipeline. Rebuilds every file below. `python -I pipeline/gis/research/auqaf/match_auqaf.py`                                                                                                               |
| `auqaf_candidates.tsv`      | The mechanical pass: up to 9 scored candidate places per row, plus locality hints                                                                                                                                   |
| `auqaf_judgments.tsv`       | **The hand judgments** (input, not output): one line per row, or one per candidate where a row has more than one. Columns `row, place_id, verdict, district_code, district_method, locality, locality_source, note` |
| `auqaf_match_verdicts.tsv`  | The result: judgments joined to the register and the database, districts resolved. 583 lines for 560 rows                                                                                                           |
| `auqaf_district_counts.csv` | Per current district: register rows with a district, of which matched to a place, of which matched to an `in_final` place, and by which method                                                                      |
| `checks.csv`                | Counts and invariants; the script exits non-zero if one fails                                                                                                                                                       |

`register_row` is the 0-based index of the row in `auqaf_registers.csv` (data rows, header excluded):
Punjab 0–479 (479 is Data Darbar), Sindh 480–559.

## Method

**1. Candidate pass (mechanical, reproducible).** Names are folded to ASCII and stripped of place-type
words and honorifics (Darbar, Dargah, Masjid, Jamia, Hazrat, Sharif, Sahib, RA, Mauza, Chak, Road,
`-ud-`/`-ul-` connectives…). Shah, Pir, Syed, Baba, Bukhari, Muhammad, Ali and similar are **kept but
down-weighted**, since in "Masoom Shah" they are half the name. Each token becomes a
transliteration-tolerant key (first letter + consonants, h-digraphs and doubled letters collapsed,
q→k, j→g: Muali/Muaali → `ml`, Qadri/Qadiri → `kdr`, Jilani/Gilani → `gln`). The score is
0.7 × recall + 0.3 × precision of IDF-weighted shared keys, or 0.85 × a string ratio when that is
≥ 0.8. Every place of the same province (and every place with no district) is scored against
the name and all `other_names`. Places in districts consistent with the row's zone or circle are ranked
first (up to 6); up to 3 outside it are kept only if they score ≥ 0.6. Locality hints are n-grams of
the entry that equal a district or tehsil of `boundaries/pk_dictionary.csv`, or a Pakistani GeoNames
populated place (`sources/geonames_cities/cities1000.zip`, put in a district by point in polygon
against `boundaries/pk_districts.gpkg`).

**2. Judgment (by hand, every row).** Each candidate list was read and judged:

- `match`: the same place. The name agrees (allowing transliteration), the place lies in the zone's
  districts, and nothing else in the zone fits as well; or a common name is pinned by a locality the
  entry gives (e.g. row 106, Matu Shah **Chunian** → the GeoNames Matta Shah point at Chunian).
- `possible`: plausible but unverified: a common name (Karam Shah, Masoom Shah, Lal Shah) with one
  candidate, a spelling that may be a different word (Beri/Bari), or a nisba that differs
  (Bukhari vs Gilani).
- `no_match`: no candidate, or several equally good ones with nothing to choose between them
  (recorded in the note), or a candidate that is demonstrably elsewhere.

Where a row matches two places, both are recorded: these are **duplicates the verified database did
not join** (Data Darbar U00917/U00024, Mian Mir U00138/U03313, Shah Daula U00130/U01042, Imam
Ali-ul-Haq U01063/U00131 with pins 30 km apart, Shah Chiragh U00120/U03322 1.4 km apart, and nine more
including archive rows without a pin; see `checks.csv`).

Three rows also use the department's 2025-26 auction schedules
(`sources/shrine_dbs/registers/punjab_auqaf_auctions/`) as corroboration of a match (rows 9, 239, 241).
The schedules were not used to assign districts.

**3. District, one per row, by one of three methods** (`district_method`):

| Method               | Rule                                                                                                                                                                                                                                                                             | Rows |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---: |
| `stated_in_register` | The register itself states the district (12 Sindh, 1 Punjab), as already coded in the registers CSV. Wins over the other two                                                                                                                                                     |   13 |
| `matched_place`      | A `match`'s place has a `district_code` (point in polygon). Never taken from a `possible`                                                                                                                                                                                        |  116 |
| `locality_in_name`   | The entry names a town or locality, quoted in `locality_quoted`, with `locality_source`: `dictionary` (a district or tehsil of the dictionary, including obvious variant spellings such as Pasroor/Pasrur, Bherra/Bhera, Lyah/Leiah, Gujra/Gojra), `geonames:<id>`, or `analyst` |   76 |

`analyst` means the locality is not in the dictionary or GeoNames cities1000 and the district comes from
the analyst's knowledge (Hall Road in Lahore; Head Marala; Mohri Sharif;
Dhamial, Pirwadhai, Chaklala and Lal Kurti in Rawalpindi; Rokhri; Tulamba). **11 rows rest on this**;
Rauf let them stand on 31 October 2026. Drop them (`checks.csv` lists them) for a strict version. Where a match and a quoted locality both
exist, the script checks they agree; they all do.

Road names are not localities: "Vehari Road", "Chakwal Road", "Sajawal Road", "Khipro Road" assign
nothing.

## Results

|           |    Rows |   match | possible | no_match | with district |
| --------- | ------: | ------: | -------: | -------: | ------------: |
| Punjab    |     480 |     101 |       89 |      290 |           142 |
| Sindh     |      80 |      25 |       13 |       42 |            63 |
| **Total** | **560** | **126** |  **102** |  **332** |       **205** |

(A row's verdict is its best line.) By zone, matched / with district: Lahore 37/38 of 108, Gujranwala
9/13 of 73, Rawalpindi 9/18 of 71, Faisalabad 8/14 of 56, Sargodha 2/7 of 25, Pakpattan 8/10 of 52,
Multan 13/20 of 32, Dera Ghazi Khan 7/10 of 27, Bahawalpur 7/11 of 35, Data Darbar 1/1.

**140 distinct places are matched, 93 of them `in_final == yes`**; 87 register rows match at least
one `in_final` place. By tier: verified 67, unconfirmed 46, DOAM-documented 13, web-confirmed 10,
archive-documented 3, plausible 1. The 46 unconfirmed matches (mostly single-source GeoNames and OSM
points) are places the register now independently names. **A register match counts as a source**
(`auqaf_register`) in the verified database since 31 October 2026 (Rauf's ruling, after the 25-of-25
spot check): those 46, and 27 more one-source places, are now `verified`. The tiers above are the ones
the matching saw (`candidate_tier`); `shrine_sources/verified_db/` holds the current ones. Do not re-run
`match_auqaf.py` expecting identical `candidate_tier` values: it reads the database it now feeds.

Five matched rows have no district: four archive rows without a pin (rows 21, 25, 54, 68) and Yusuf
Shah Ghazi at Manora (row 555), whose point lies outside every district polygon.

## Zone / circle → districts used to rank candidates

**No source states these.** The Punjab register gives zones only; the department's offices page
(`punjab_auqaf_web/our-offices.html`) gives one office per zone and no list; `/zones` is a 404. The
table is the analyst's grouping, built from the district-named circles in the auction schedules (whose
files are named by zone: `Lhr_Gu_Fsd_Sarg_Pak`, `Mu_Bhw_DGK_KGF`, `RWP`, `Zone_Multan_DG_Khan`) and
from place names inside each zone's entries. It is deliberately generous and is used **only to rank
candidates**; no district is ever assigned from the zone. `checks.csv` reports 0 assigned districts
outside their zone's list.

| Zone / circle   | Districts                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Lahore          | Lahore, Kasur, Sheikhupura, Nankana Sahib                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Gujranwala      | Gujranwala, Hafizabad, Sialkot, Narowal, Gujrat, Mandi Bahauddin                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Rawalpindi      | Rawalpindi, Attock, Jhelum, Chakwal, Islamabad                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Faisalabad      | Faisalabad, Toba Tek Singh, Jhang, Chiniot, Nankana Sahib                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Sargodha        | Sargodha, Khushab, Mianwali, Bhakkar, Chiniot                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| Pakpattan       | Pakpattan, Sahiwal, Okara, Vehari                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Multan          | Multan, Khanewal, Lodhran, Vehari                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Dera Ghazi Khan | Dera Ghazi Khan, Rajanpur, Muzaffargarh, Leiah, Bhakkar                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| Bahawalpur      | Bahawalpur, Rahim Yar Khan, Bahawalnagar                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Sindh circles   | Hyderabad I/II: Hyderabad, Jamshoro, Matiari, Tando Allahyar · Bhitshah: Matiari, Hyderabad · District Mirpurkhas: Mirpur Khas, Badin, Hyderabad, Umerkot, Sanghar · Thatta, Shah Yaqeek: Thatta, Sujawal · District Tando Muhammad Khan: TMK, Badin · Sehwan: Jamshoro, Dadu · Mehar: Dadu, Kambar Shahdad Kot · Sukkur: Sukkur, Khairpur · Larkana: Larkana, Kambar Shahdad Kot, Shikarpur, Jacobabad, Kashmore · Nawab Shah: Shaheed Benazirabad · Daraza: Khairpur, Naushahro Feroze, Sukkur · all Karachi circles: the six Karachi districts |

## Limitations and contradictions, reported rather than resolved

- **The district counts are not district totals.** 205 of 560 rows have a district, and coverage is
  uneven: 31 of Lahore's rows, 14 of Hyderabad's, but 7 of Sargodha zone's 25. A district with few rows
  here may simply have entries whose names carry no locality and match no point. The register itself
  is ~88% of the department's stated 548 for Punjab (`shrine_sources/registers/README_auqaf.md`).
- **The verified database misses most Auqaf shrines.** 332 rows have no plausible candidate. Many are
  urban shrines (Lahore, Karachi, Hyderabad, Rawalpindi) that OSM and GeoNames do not name.
- **Common names.** "Masoom Shah", "Lal Shah", "Karam Shah", "Hussain Shah", "Zinda Pir",
  "Sikandar Shah" each appear in several zones and match several points. These are `possible` or
  `no_match`, never `match` on name alone.
- **Kot Mithan** (row 438, Khawaja Ghulam Farid): the register's "Major Shrines" list says Dera Ghazi
  Khan; the offices page says District Rajanpur; the matched DOAM point lies in Rajanpur, which is
  recorded, with the conflict in the note.
- **Boundary file vs dictionary.** Raiwind (row 101) is a town of Lahore district, but its GeoNames
  point falls in the Kasur polygon: no district assigned. Kotri (row 488) is a dictionary tehsil of
  Jamshoro but its GeoNames point falls in the Hyderabad polygon: Jamshoro assigned, conflict noted.
  The Shah Abdul Karim Bulri point (row 508) falls in Sujawal while the register says Tando Muhammad
  Khan: the register's district is used.
- **Districts split since the document was written.** "District Thatta" at Chohar Jamali (rows 505, 506) is recorded as Sujawal (split 2013); "Kandhkot District Jacobabad" (row 524) as Kashmore
  (split 2004). The dictionary predates Punjab's 2022-23 districts (Talagang, Murree, Kot Addu, Taunsa,
  Wazirabad) and Karachi's Keamari (2020), so those cannot be coded.
- **Islamabad.** Abdullah Shah Biabani (row 198) is listed in Punjab's Rawalpindi Zone but its point is
  in Islamabad Capital Territory; it is counted under Islamabad (PK401).
- **The document disagrees with itself** for row 499 ("Detha Station Hyderabad" under "DISTRICT
  MIRPURKHAS") and row 538 (Azizabad, which is Central Karachi, under "DISTRICT WEST KARACHI"): no
  district assigned.
- **The auction schedules are the obvious next step.** They list shrines by circle, most circles are
  district-named, and in three rows they confirmed a match. Reading them (Urdu, reversed by the
  extractor) against these 560 names would give districts to many of the 355 rows that have none.
