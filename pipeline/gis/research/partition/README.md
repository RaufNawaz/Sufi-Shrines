# Partition exposure: the 1931 religious composition and the 1951 Muhajir inflow, by modern district

Built 31 October to 1 November 2026 for Finding D of the shrines and welfare research
(`docs/research/SHRINE_CORRELATIONS_ROUND2.md`). Finding D: Punjab districts with more Hindu temples have better
reading and literacy today. A causal design needs the pre-partition religious composition by district. It also
needs, as in Bharadwaj, Khwaja and Mian, the 1951 refugee inflow. Both are here, transcribed from the census
volumes themselves. `build_partition.py` rebuilds every output from the transcriptions, runs the checks and exits 1
if any fails.

## Sources

Every source is listed in `sources.csv`, with its URL, local file, sha256, byte count, access date, and the tables
and pages used. The scans are downloaded into `pipeline/gis/sources/census_1931/` and
`pipeline/gis/sources/census_1951/`. Both folders are gitignored, as is the rest of `sources/`. The build checks
each hash when the file is present.

| Id    | Volume                                                                                     | Tables used                                                                                    |
| ----- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- |
| P31   | Census of India 1931, Vol. XVII Punjab, Part II Tables (archive.org DLI 2015.56042)        | Imperial Table XVI Religion, pp. 278-79; Provincial Table I (tahsils), pp. 319, 320, 322       |
| P31b  | The same volume, a second scan (archive.org IGNCA 31124)                                   | Table XVI. Used to settle three digits the first scan leaves ambiguous                         |
| N31   | Census of India 1931, Vol. XV NWFP, Parts I and II (DLI 2015.56040)                        | Table XVI, pp. cxxxii-cxxxiii; Provincial Table I, p. cl                                       |
| B31   | Census of India 1931, Vol. IV Baluchistan, Parts I and II (DLI 2015.56021)                 | Table XVI, pp. 103-105; Provincial Table I, p. 126                                             |
| S31   | Census of India 1931, Vol. VIII Bombay Presidency, Part II (DLI 2015.56029)                | Table XVI, pp. 403-410 (Sind's seven districts and Khairpur State); Provincial Table I, p. 463 |
| P51   | Census of Pakistan 1951, Vol. 5 Punjab and Bahawalpur State (Census Digital Library, ORGI) | Table 19-A Muhajirs' Origin, p. 19-2; Table 6 Religion, pp. 6-2 to 6-10                        |
| IGI08 | Imperial Gazetteer of India, Punjab vol. II (1908), OCR text                               | Five tahsil headquarters the 1931 volume does not name                                         |

No replication dataset was used. Bharadwaj, Khwaja and Mian's data is not used here. No Wikipedia table was used as a
source. The only Wikipedia sentence cited is the one in `exposure/colonial_mapping_evidence.csv` for Islamabad's
separation from Rawalpindi.

## 1. The 1931 counts (`census_1931_table16_transcription.csv`, `census_1931_religion.csv`)

**Coverage: all four provinces.** There are **54 units**, plus 9 aggregate rows kept for the checks:

- **Punjab:** 17 British districts, the Biloch trans-frontier tract, and Bahawalpur State. Gurdaspur is included because
  its Shakargarh tahsil is now in Narowal. Amritsar, Ferozepore and the other districts that went to India are left
  out.
- **NWFP:** 5 districts and 6 agency or tribal rows.
- **Baluchistan:** 6 districts and 2 States. Sibi's two subdivisions and Kalat's six subdivisions are also given.
- **Sind:** 7 districts and Khairpur State.

**What was transcribed.** Every count is the number printed on the page, read from page images rendered with
pypdfium2 at 3-5x. The OCR text layers were used only to find the pages. For each unit the file gives persons for
every religion column the province prints. It also gives males and females for the total, Hindus, Sikhs, Muslims and
Christians.

Where a column holds `..` (nil), the file records 0. Where a column is empty, the province does not print that
religion:

- **Ad-Dharmi** is a separate column in the Punjab only. The volume's note to Table XVI says that persons who
  returned themselves as "Hindu Ad-Dharmi" (7,287) are counted under Hindu.
- **NWFP** prints Muslim, Hindu (Brahmanic plus Arya), Sikh, Christian and Others. Its footnotes break Others down
  into Parsis, Jews and Buddhists.
- **Sind and Baluchistan** print Tribal and Others columns.

**Checks** (all in `checks.csv`, 209 in total, none failing):

1. **The religions sum exactly to the printed total in every one of the 63 rows.** No printed total had to be
   reconciled.
2. **Males plus females equal persons** in every row, for every column where both are recorded. There is one
   exception. **Multan Division prints 183,058 Sikh females**, on both scans, where its persons and males
   (each equal to the sum of its districts) imply 183,053. The district female figures also sum to 183,053. The
   printed number is kept, and the discrepancy is recorded in `PRINTED_DISCREPANCIES` in the build.
3. **Every aggregate equals the sum of its parts, column by column.** The aggregates checked are the Rawalpindi and
   Multan Divisions; the NWFP districts, agencies and province; the Baluchistan district, State and province totals,
   Sibi and Kalat; and Sind.

**Digits the scans leave ambiguous.** Three were settled from the second Punjab scan, and in each case the sum checks
agree:

- Gujranwala Christians are 49,364, not 49,264.
- Jhelum's total is 541,076, not 511,076.
- Jhang's total is 664,833, not 661,833.

In Sind, pp. 407 and 409 print no row labels. Khairpur State's row on those pages was placed by position, and its row
sum confirms the placement.

**Shares.** `census_1931_religion.csv` gives four shares:

- `non_muslim_share` is 1 − Muslim / total.
- `hindu_sikh_share` is Hindu plus Ad-Dharmi plus Sikh, over the total.
- `hindu_share` and `sikh_share`.

The NWFP agencies are counts of the **population of posts only**, as the table says. They are kept but marked
`share_usable = no`. Chitral, Dir, Swat and the tribal areas therefore have no usable 1931 share.

## 2. Mapping 1931 units to modern districts (`district_1931_to_modern.csv`)

**Method.**

1. **Tahsil lists.** Each volume's Provincial Table I lists the tahsils of every 1931 district. These are transcribed
   in `tahsils_1931.csv`: 177 tahsils in the four provinces.
2. **Headquarters points.** Each tahsil's headquarters town is pinned in `tahsil_hq_pins.csv`:
   - Most pins are GeoNames `cities1000` ids.
   - Fourteen are OpenStreetMap Nominatim objects, used where cities1000 lacks the town (or, for Shorkot, has the wrong one). Two of them are coordinates
     already used in `exposure/colonial_mapping_evidence.py`.
   - Two are the Imperial Gazetteer's own coordinates: Allahabad, and Ahmadpur Lamma, whose headquarters was
     Ahmadpur West.
   - For Sangarh, the tahsil carries a different name from its headquarters town. The Imperial Gazetteer (1908, p. 267)
     puts the headquarters at Taunsa, and the pin is Taunsa.
3. **District assignment.** Each point is placed in a modern district by point-in-polygon against `admin_district` of
   `shrines_foundation.gpkg`, which is opened read-only.
4. **Rows.** Each (1931 unit, modern district) pair is one row. Its evidence is the list of tahsil headquarters that
   fall inside the modern district.

Seven units have no tahsil in the volume, or are mapped otherwise. They are listed with their evidence in
`extra_mappings.csv`:

- **Islamabad.** It comes from Rawalpindi District, on the evidence already reviewed in
  `exposure/colonial_mapping_evidence.csv`. The build checks that Islamabad's representative point lies inside the
  1908 Rawalpindi tahsil's latitude and longitude bounds.
- **By name only, and flagged `name_only`:** Khairpur State and Las-Bela State, and the four agencies Khyber, Kurram
  and North and South Waziristan.

**Nothing is apportioned.**

- **One 1931 unit, several modern districts.** The unit's share applies to every successor, and the row is flagged
  `one_to_many`.
- **One modern district, several 1931 units.** All the predecessors are listed, and the row is flagged
  `many_to_one`. Examples are Lahore (Lahore, and Sheikhupura's Shahdara tahsil), Narowal (Sialkot, and Gurdaspur's
  Shakargarh), Chakwal (Jhelum, and Attock's Talagang), and in Sind Hyderabad, Jamshoro, Kambar Shahdad Kot and
  Sanghar.
- **Gurdaspur's other three tahsils are in India.** Its rows carry `unit_partly_in_india`.

**The primary predecessor.** `modern_district_partition.csv` gives each modern district one _primary_ predecessor,
whose shares stand for the district. The rules, in order:

1. the only predecessor;
2. the predecessor with a tahsil, or a district, of the modern district's own name;
3. the predecessor with the most tahsil headquarters inside the district.

If no rule decides, the primary is left empty. That happens once, for Jamshoro (one headquarters from Karachi, one
from Larkana).

**Results.**

- **Every one of the 36 modern Punjab districts, and Islamabad, has a 1931 share.** This is a build check.
- **88 of the 160 modern districts have a usable 1931 share:** Punjab 36, Islamabad 1, Sindh 22, KP 14 and Balochistan 15.
- **No 1931 unit is mapped to these districts:**
  - AJK and Gilgit-Baltistan. These were in the Jammu and Kashmir census, which was not transcribed.
  - Five of Karachi's seven districts, Tando Muhammad Khan and Jamshoro.
  - The KP districts that were agencies or States in 1931. Marwat tahsil has no located headquarters, so Lakki
    Marwat has none either.
  - Twenty Balochistan districts. Their 1931 units are Kalat's subdivisions, the Mari and Bugti countries and several
    tahsils, none with a headquarters town the volume names.

**18 tahsils are unlocated**, each with a note in the pins file: 12 in Baluchistan, 4 in Sind and 2 in NWFP (Amb and
Marwat). Every Punjab tahsil is located.

## 3. The 1951 Muhajir inflow (`census_1951_transcription.csv`, `census_1951_muhajirs.csv`)

**Coverage: Punjab and Bahawalpur State only.**

**The counts.** Table 19-A ("Muhajirs' Origin") gives, for each 1951 district, the number of persons who reported
themselves as Muhajirs, by zone of origin. The table defines a Muhajir as a person "who had moved into Pakistan as a
result of partition or for fear of disturbances connected therewith". The denominator is the 1951 district total
from Table 6. Its note says Table 6 excludes 14,438 persons claiming other nationalities. The Muslim count is taken
from the same table.

**How the numbers were read.** The volume has a text layer. Every district number used was nonetheless checked
against the page image.

**Checks.** Every one passes:

- The zones sum to each district's total.
- The districts sum to the division totals, the divisions to the Punjab total, and Bahawalpur State and Punjab to the
  grand total of 5,281,194 Muhajirs.

**Linking 1951 to 1931.** The 1951 districts are the 1931 districts under the same names, with two exceptions:

- Campbellpur is Attock. The Imperial Gazetteer (p. 176) records the move of Attock tahsil's headquarters to
  Campbellpore.
- Bahawalpur State had become two districts by 1951, Bahawalpur and Rahimyarkhan. Their tehsils, listed in Table 6,
  cut across the modern districts. The modern Bahawalpur, Bahawalnagar and Rahim Yar Khan districts therefore carry
  the **State-level** 1951 share, and a note says so.

**Result.** Every modern Punjab district has a 1951 Muhajir share. This is a build check.

**Other 1951 volumes.** These exist on the same library (censusindia.gov.in NADA) but were **not** transcribed:

- North-West Frontier Province (catalog 31337);
- a religion tables volume (31311);
- a labour-force and Muhajirs abstract (30009).

The Sind and Baluchistan volumes were not looked for.

## Caveats

- **Headquarters are a proxy for territory.** A tahsil whose headquarters falls in one modern district may also have
  covered land now in another. The `many_to_one` flags therefore understate the true overlap.
  - Sialkot, Lahore and Gurdaspur are the cases where the 1947 line itself ran through a district. Only Gurdaspur's
    split is recorded, at the level of its tahsils.
  - Whether Lahore District, or Kasur tahsil in particular, lost territory to India was not checked.
- **The pins come from 1908, from towns, and from name matches:**
  - The Sangarh and Ahmadpur Lamma headquarters are the Imperial Gazetteer's 1908 ones. The 1931 volume does not name
    headquarters.
  - Most pins assume the tahsil's headquarters is the town of its name. Kakar (Sind) is pinned to a village of that
    name that is not confirmed as the headquarters.
  - Four Sind pins are spelling variants: Mirakhan is Miro Khan, Shahadadpur is Shahdadpur, Ghariyasin is Garhiyasin,
    and Shahadadkot is Shahdad Kot.
- **The Biloch trans-frontier tract is not mapped.** It has no tahsil list.
- **In the 1931 Punjab, Hindu Jains and Hindu Ad-Dharmis are inside the Hindu count,** as the table's note says.
- **The Baluchistan Table XVI prints some rows in italics** (Sibi's subdivisions and all of Kalat's) without
  explaining them on these pages. Table II of the same volume says the whole 1931 population was enumerated, none
  estimated.
- **1941 was not transcribed.** archive.org has only the 1941 Punjab age tables.

## Rebuild

```bash
PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/partition/build_partition.py
```

It needs `shrines_foundation.gpkg` and `sources/geonames_cities/cities1000.zip`. If the census scans are absent, the
hash checks are recorded as not verified, not failed.
