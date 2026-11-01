# Colonial gazetteer shrines → modern tehsils: evidence for the mapping

Checked 31 October 2026. Covers the hand-made mapping in `pipeline/gis/research/build_exposure.py`
(section "colonial gazetteer"). That mapping places the 142 shrines of Malik and Mirza (2015), IFPRI PSSP
Working Paper 30, Appendix 1, in modern Pakistani tehsils and districts. Its output is
`gazetteer_tehsil_map.csv`, and Design B2 uses it.

The standard applied is Rauf's: "spatially verifiable, and a historian would agree." Every mapping element
therefore carries two kinds of evidence:

- **Spatial:** where the colonial unit's headquarters town actually is, and which modern polygon contains it.
- **Historical:** what a 1908 source says the unit was and where it lay, plus what became of it after 1947.

The evidence is in `colonial_mapping_evidence.csv`, and `colonial_mapping_evidence.py` regenerates it. The script
only reads its inputs and never writes to the GeoPackage or to `build_exposure.py`. No mapping has been changed:
the corrections below are proposals for Rauf to apply.

## What counts as a mapping element

The CSV has 58 rows:

| Type                 | Rows | What it is                                                                                                                                                                                                                       |
| -------------------- | ---: | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rule`               |    3 | Three matching rules: a fuzzy tehsil-name match (score ≥ 0.85, best score wins); "tehsil as written equals a modern district name"; and a fallback to the colonial district, through `COLONIAL_TO_MODERN` where an entry exists. |
| `COLONIAL_TO_MODERN` |    6 | The six district renames the script hard-codes. Only Montgomery and Shahpur are used by any of the 142 rows.                                                                                                                     |
| `MANUAL`             |    2 | `Allahbad → Rahim Yar Khan` and `Layyah → Leiah`.                                                                                                                                                                                |
| `unit_assignment`    |   47 | Every distinct pair of colonial district and tehsil-as-written that the 142 rows use, with the modern tehsil and district the rules produced.                                                                                    |

## Method

### Spatial check

1. **Headquarters town.** Each town is taken from GeoNames `cities1000`
   (`pipeline/gis/sources/geonames_cities/`). GeoNames is not used in two cases:
   - Its "Shorkot" record (1164987, 31.91 N 70.88 E) is a different place outside Punjab. For Shorkot and Isa
     Khel, the towns come from OSM Nominatim instead: one request a second, with a user-agent naming the project.
   - Neither GeoNames nor Nominatim has Allahabad (Rahim Yar Khan). Its point is the Imperial Gazetteer's own
     coordinate, 28°57′ N 70°53′ E.

   Each row of the CSV records which source supplied its point.

2. **Point-in-polygon.** Each point is placed in `admin_tehsil` and `admin_district` of
   `pipeline/gis/shrines_foundation.gpkg`, opened read-only. The result is compared with the assigned tehsil
   (or with the district, where only a district was assigned).
3. **Shrine points.** Some gazetteer rows are linked to a pinned place in the verified DB (column
   `colonial_gazetteer`): 42 pinned links to 39 rows. Each of those points is placed in a polygon and compared
   with its row's assignment. The `shrine_points` column lists each one, together with whether the DB calls the
   link a `match` or only `possible`.

### Historical check

The main source for each unit is the **Imperial Gazetteer of India, Provincial Series: Punjab, vol. II (Calcutta, 1908)**, read in the archive.org scan `in.ernet.dli.2015.105552`. That volume covers every colonial district in the
142 rows, and Bahawalpur State at pp. 338–55. For each tahsil it gives the bounding latitudes and longitudes, the
headquarters town and the tahsil's parent district. The CSV quotes the passage and gives the page.

- **Page numbers.** These come from the volume's contents list and its running page numbers. Where the OCR lost
  a page number, the CSV gives a range.
- **Post-1947 changes.** These are cited from the Punjab government district portals (Okara, Pakpattan) where
  they say it, and otherwise from Wikipedia. For a Wikipedia sentence, the CSV names the reference that sentence
  cites, or marks it "unreferenced".

## Results

Counts for the 47 unit assignments (142 rows):

| Overall verdict | Units | Rows |
| --------------- | ----: | ---: |
| verified        |    38 |  104 |
| corrected       |     7 |   30 |
| ambiguous       |     2 |    8 |

Every headquarters town falls inside its assigned polygon except one: **"Khaipur"**. All the historical sources
agree with the unit-level assignments except on Khaipur and on the tehsil for Sadiqabad. Six of the seven
"corrected" units are corrections to single rows, found because a matched shrine point lies in a different modern
tehsil from the colonial headquarters.

Of the remaining 11 elements:

- **Rules.** The fuzzy-match rule is marked corrected (see below); the other two rules are verified.
- **Renames and manual entries.** Seven are verified. Shahpur → Sargodha is ambiguous, because Khushab is a
  second successor district.
- **Not exercised.** Four entries are never used by the 142 rows: Lyallpur, Campbellpur and both Dera Ghazi Khan
  spellings. They are verified only spatially, and no source was opened for the Lyallpur → Faisalabad or
  Campbellpur → Attock renames.

### Proposed corrections

1. **Bahawalpur / "Khaipur" (rows 76–86, 11 shrines): Khanpur, Rahim Yar Khan → Khairpur Tamewali (PK60304),
   Bahawalpur.**
   - _Spatial:_ Khairpur Tamewali (GeoNames 1174355) falls in Khairpur Tamewali tehsil, Bahawalpur district.
   - _Historical:_ the Imperial Gazetteer (p. 345) lists the State's nine tahsils, and Khairpur is one of them.
     "Khairpur Tahsil" (pp. 349–50) is in the Minchinabad nizamat, "on the left bank of the Sutlej, between 28°40′
     and 30° N. and 72°7′ and 73°18′ E.", with headquarters at Khairpur. Khairpur Town (p. 352) is at 29°35′ N
     72°18′ E. Khanpur was a separate tahsil, and Malik and Mirza list five Khanpur shrines separately.
   - _Cause:_ the fuzzy matcher scored "Khaipur" 0.857 against "Khanpur", which cleared the 0.85 threshold.
2. **Rawalpindi / Rawalpindi, row 20 (Barri Shah Latif): Rawalpindi → Islamabad (PK40101, district PK401).**
   - _Spatial:_ two independent DB points (archive, GeoNames) both fall in Islamabad Capital Territory.
   - _Historical:_ the 1908 Rawalpindi tahsil (33°19′–33°50′ N, 72°34′–73°23′ E) contained the site. Islamabad
     was separated from Rawalpindi District in the 1960s (Wikipedia, see CSV).
   - _Cause:_ the matcher only searches Punjab tehsils, so it cannot produce Islamabad.
3. **Row-level tehsil corrections, each within the same district and each from a matched point:**
   - row 1 → Nowshera Virkan (PK60903)
   - row 6 → Athara Hazari (PK61204)
   - row 10 → Ahmadpur Sial (PK61201). The Imperial Gazetteer, p. 217, puts "Ahmadpur ... in the Shorkot tahsil".
   - row 56 → Dunyapur (PK61901)
   - row 92 → Yazman (PK60305)
4. **Refinements**, where the mapping gave a district only and the evidence supports a tehsil:
   - Ahmadpur (14 rows) → Ahmadpur East (PK60301). The Imperial Gazetteer says this tahsil contains Uch, and all
     four matched Uch points agree.
   - Allahbad (5 rows) → Liaqatpur (PK62802).
   - Row 40 → Karor Lal Esan (PK61802).
   - Row 43 → Chichawatni (PK63101).
   - Rows 52 and 53 → Multan Saddar and Multan City.
5. **Pin the Sahiwal match.** "Sahiwal" under Shahpur correctly reaches Sahiwal, Sargodha (PK63203). But two
   modern tehsils are named Sahiwal, and the matcher settles the tie with an unstable sort.

### Units where the tehsil is unavoidably a judgment

Almost every colonial tahsil is now split across two or more modern tehsils. In 1908 the Imperial Gazetteer
counts 55 tahsils across the 13 colonial units in the list. The boundary layer has 139 tehsils in Punjab alone. A tehsil assigned from the headquarters town is
therefore a proxy for the colonial tahsil, and the 1908 bounds in the CSV show how far each tahsil reached. The
units where this changes an answer:

- **Sadiqabad (7 rows), ambiguous at tehsil level.** The Imperial Gazetteer's "Naushahra Tahsil (or Sadikabad)"
  had its headquarters at Naushahra, 28°25′ N 70°19′ E, which is modern Rahim Yar Khan city. Sadiqabad town sat
  near the headquarters of a different tahsil, Ahmadpur Lamma. The district is not in doubt. The one matched point
  (row 113) is in Sadiqabad tehsil.
- **Shahpur, no tehsil given (row 128), ambiguous at district level.** The successors are Sargodha and Khushab,
  and there is no matched point.
- **Khaipur.** Even after correction, the 1908 tahsil also covered Hasilpur and ran east into today's Chishtian
  (Bahawalnagar). Row 85's possible match lies there.
- **Montgomery and Multan tahsils.** These were left at district level, which is the right treatment. Montgomery
  tahsil in 1908 also contained Kamalia.

**How the mapping should treat these cases.** Where a row has a matched point, use the point's polygon. Otherwise,
use the headquarters tehsil and mark it `tehsil_basis = hq_proxy`. Run the tehsil-level B2 results with and without
the proxy rows, and treat the district-level results as the primary ones.

Matches marked only `possible` (rows 22, 54, 70, 85, 88, 91) were not used to correct anything. Row 23 has two DB
points that disagree with each other: Sialkot city and a Daska pin. That is a problem with the DB pins, not with
the mapping.

## Not checked, and why

- **The Bahawalpur State gazetteer.** Malik and Mirza drew their Bahawalpur rows from the Punjab States Gazetteer,
  Bahawalpur State (1904). It is on archive.org (`deobandi_book_quest_history_geography_1837_punjab_states_gaz`),
  but its OCR was run in Urdu script and is unreadable. The tahsil names in the Bahawalpur rows were therefore
  checked against the Imperial Gazetteer, not against Malik and Mirza's own source. OCR of that scan is the next
  step for Sadiqabad.
- **The Census of India 1931, Punjab.** Not consulted.
- **Splits that none of the 142 rows touch.** Gujranwala/Hafizabad, Sialkot/Narowal,
  Lahore/Kasur/Sheikhupura/Nankana, Dera Ghazi Khan/Rajanpur and Jhang/Chiniot.
- **Units now in India.** None of the 142 rows is in one.
- **Boundary vintage.** The GeoPackage's modern units predate the districts reported since 2022: OSM already shows
  a Wazirabad district, and Talagang and Kot Addu are said to be districts too. The mapping is consistent with the
  GeoPackage. No notification for those new districts was opened.

## Reproduce

```bash
~/.venvs/gis312/Scripts/python pipeline/gis/research/exposure/colonial_mapping_evidence.py
```

The script exits non-zero if any unit in `gazetteer_tehsil_map.csv` lacks an evidence entry, or if the rows do
not sum to 142. If `build_exposure.py` changes the mapping, rerun the script before using B2.
