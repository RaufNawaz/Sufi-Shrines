"""Evidence for the colonial -> modern mapping of the Malik & Mirza (2015) gazetteer shrines.

Reads (never writes) the hand mapping's output, the modern boundaries and the verified DB, and writes
colonial_mapping_evidence.csv: one row per hand-made element of the mapping in build_exposure.py
(the matching rules, the COLONIAL_TO_MODERN and MANUAL entries, and every colonial district/tehsil pair
the 142 rows use), with

  * spatial evidence: the colonial headquarters town's coordinates (GeoNames cities1000, OSM Nominatim
    where GeoNames has no or a wrong record, the Imperial Gazetteer's own coordinates where neither has
    the town), point-in-polygon into admin_tehsil/admin_district of shrines_foundation.gpkg, and the
    point-in-polygon of every verified-DB place matched to one of the unit's gazetteer rows;
  * historical evidence: hand-entered below, each from a source that was opened (see the README).

Method and results: colonial_mapping_README.md. Run from anywhere:
    python pipeline/gis/research/exposure/colonial_mapping_evidence.py
Exits non-zero if a unit in gazetteer_tehsil_map.csv has no evidence entry, or the rows do not sum to 142.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
GPKG = GIS / "shrines_foundation.gpkg"

# ---- sources (every one was opened on 31 October 2026) --------------------------------------------
IGI = ("Imperial Gazetteer of India, Provincial Series: Punjab, vol. II (Calcutta, 1908), "
       "https://archive.org/details/in.ernet.dli.2015.105552")
WP = "https://en.wikipedia.org/wiki/"

# ---- headquarters towns -------------------------------------------------------------------------------
# (lat, lon, source). GeoNames ids are cities1000 records; Nominatim ids are OSM objects.
GN = {"Gujranwala": "1177662", "Wazirabad": "1162456", "Jhang": "1330335", "Attock": "1184249",
      "Pindigheb": "1168015", "Rawalpindi": "1166993", "Gujar Khan": "1177682", "Kahuta": "1175436",
      "Sialkot": "1164909", "Pasrur": "1168307", "Gujrat": "1177654", "Kharian": "1174042",
      "Mianwali": "1170425", "Bhakkar": "1182815", "Layyah": "1172035", "Montgomery": "1166548",
      "Okara": "1168718", "Dipalpur": "1179760", "Pakpattan": "1168555", "Multan": "1169825",
      "Shujabad": "1164970", "Lodhran": "1171965", "Mailsi": "1171502", "Kabirwala": "1175560",
      "Muzaffargarh": "1169605", "Kot Addu": "1173378", "Alipur": "1184655", "Bahawalpur": "1183880",
      "Minchinabad": "1170398", "Khaipur": "1174355", "Ahmadpur": "1184845", "Khanpur": "1174167",
      "Sadiqabad": "1166652", "Rahim Yar Khan": "1167460", "Bhera": "1182665", "Sahiwal": "1166547",
      "Bhalwal": "1182787", "Sargodha": "1166000", "Khushab": "1173687", "Jhelum": "1175864",
      "Chakwal": "1181636", "Pind Dadan Khan": "1168036", "Tallagang": "1164069", "Shahpur": "1165518",
      "Lyallpur": "1179400", "Dera Ghazi Khan": "1180289"}
OTHER = {
    # GeoNames cities1000 'Shorkot' (1164987, 31.91 N 70.88 E) is a different place, outside Punjab
    "Shorkot": (30.8349067, 72.0764093, "OSM Nominatim node 2500907322 (Shorkot, Tehsil Shorkot, Jhang)"),
    "Esa Khel": (32.6750144, 71.2761153, "OSM Nominatim node 872345994 (Isa Khel, Tehsil Isa Khel)"),
    # neither cities1000 nor Nominatim has Allahabad (Rahim Yar Khan); the IGI gives its coordinates
    "Allahbad": (28.95, 70.8833, "IGI 1908 vol. II p. 351, Allahabad Town: 28 deg 57' N, 70 deg 53' E"),
}

# ---- historical evidence per colonial unit ---------------------------------------------------------
# key: (colonial_district, tehsil_as_written) -> (sources, quote/page, historical_verdict,
#                                                overall_verdict, proposed_correction, note)
V, C, A = "verified", "corrected", "ambiguous"
H = {
 ("Attock", "Attock"): (IGI + " p. 176",
    "'The District was constituted in 1904, the tahsils of Attock, Pindi Gheb, and Fatahjang being transferred from "
    "Rawalpindi District, and that of Talagang from Jhelum.' ... 'the head-quarters of the Attock tahsil will shortly "
    "be transferred to Campbellpore.'", "agrees", V, "", ""),
 ("Attock", "Pindigheb"): (IGI + " pp. 176, 182-83 (Pindi Gheb Tahsil)",
    "'Pindi Gheb Tahsil.-Tahsil of Attock District, Punjab, lying between 33 0' and 33 47' N. and 71 42' and 72 40' E.'",
    "agrees", V, "", ""),
 ("Bahawalpur", "Ahmadpur"): (IGI + " p. 348 (Ahmadpur Tahsil); p. 354 (Uch); " + WP + "Bahawalpur_(princely_state)",
    "'Ahmadpur Tahsil (or Ahmadpur East).-Tahsil in the Bahawalpur nizamat ... It contains the towns of Ahmadpur East "
    "(population, 9,928), the head-quarters, and Uch (7,583)'. Wikipedia: 'Bahawalpur remained an autonomous entity "
    "until 14 October 1955, when it was merged with the province of West Pakistan' (no citation on that sentence).",
    "agrees; the State also had an Ahmadpur Lamma (West) tahsil, but the rows' Uch shrines fix it as Ahmadpur East",
    V, "refinement: tehsil Ahmadpur East (PK60301); the mapping now gives district only",
    "fuzzy score 0.80 to 'Ahmadpur East' fell under the 0.85 threshold, so only the district was assigned"),
 ("Bahawalpur", "Allahbad"): (IGI + " p. 349 (Allahabad Tahsil), p. 351 (Allahabad Town); " + WP + "Liaquatpur",
    "'Allahabad Tahsil.-Tahsil in the Bahawalpur nizamat and State, Punjab, lying south of the Panjnad, between "
    "27 42' and 29 1' N. and 70 38' and 71 5' E.' ... 'Allahabad Town.-Head-quarters of the tahsil ... situated in "
    "28 57' N. and 70 53' E., 56 miles south-west of Bahawalpur town.' Wikipedia: Liaquatpur is 'a city and capital "
    "of Liaquatpur Tehsil in Rahim Yar Khan District' (unreferenced).",
    "agrees", V, "refinement: tehsil Liaqatpur (PK62802); the mapping now gives district only",
    "MANUAL entry; 'Allahbad' is M&M's spelling"),
 ("Bahawalpur", "Bahawalpur"): (IGI + " p. 348 (Bahawalpur Tahsil)",
    "'Bahawalpur Tahsil.-Head-quarters tahsil of the nizamat and State of Bahawalpur ... between 27 52' and 29 33' N. "
    "and 71 19' and 72 36' E., with an area of 3,617 square miles ... traversed by the Hakra depression, south of which "
    "lies the desert.'",
    "agrees at district; the 1908 tahsil reaches deep into Cholistan, now Yazman tehsil", C,
    "row 92 (Channar Pir, matched point) -> Yazman (PK60305), same district. Rows 88 and 91 have only 'possible' "
    "matches (Khairpur Tamewali, Yazman): leave until confirmed",
    "colonial tahsil split across modern Bahawalpur and Yazman tehsils"),
 ("Bahawalpur", "Khaipur"): (IGI + " p. 345 (nine tahsils), pp. 349-50 (Khairpur Tahsil), p. 352 (Khairpur Town); "
    + WP + "Khairpur_Tamewali",
    "'The nine tahsils are Minchinabad, Nahr Sadikiyah, Khairpur, Bahawalpur, Ahmadpur, Allahabad, Khanpur, Naushahra, "
    "and Ahmadpur Lamma.' 'Khairpur Tahsil.-Tahsil in the Minchinabad nizamat, Bahawalpur State, Punjab, lying on the "
    "left bank of the Sutlej, between 28 40' and 30 N. and 72 7' and 73 18' E. ... It contains the towns of Khairpur "
    "(population, 5,013), the head-quarters, and Hasilpur'. 'Khairpur Town ... situated in 29 35' N. and 72 18' E., "
    "38 miles north-east of Bahawalpur town.' Wikipedia: 'the capital of Khairpur Tamiwali Tehsil, Bahawalpur "
    "District' (cites Govt of Pakistan, 'Tehsils & Unions in the District of Bahawalpur').",
    "disagrees: 'Khaipur' is the State's Khairpur tahsil (Khanpur is a separate tahsil, and M&M list it separately), "
    "~200 km north-east of Khanpur", C,
    "Khanpur tehsil/Rahim Yar Khan -> Khairpur Tamewali tehsil (PK60304), Bahawalpur district (PK603), all 11 rows "
    "(76-86). Judgment remains: the 1908 tahsil also covered Hasilpur (Bahawalpur) and reached east to 73 18' E, "
    "into today's Chishtian (Bahawalnagar); row 85's 'possible' point is there",
    "fuzzy match scored 'Khaipur' 0.857 against 'Khanpur', above threshold"),
 ("Bahawalpur", "Khanpur"): (IGI + " p. 350 (Khanpur Tahsil), p. 353 (Khanpur Town)",
    "'Khanpur Tahsil.-Head-quarters tahsil of the Khanpur nizamat ... between 27 43' and 29 4' N. and 70 27' and "
    "70 53' E.' 'Khanpur Town ... situated in 28 39' N. and 70 41' E.'", "agrees", V, "", ""),
 ("Bahawalpur", "Minchinabad"): (IGI + " p. 349 (Minchinabad Tahsil); " + WP + "Bahawalnagar_District",
    "'Minchinabad Tahsil.-Head-quarters tahsil of the nizamat of the same name ... on the left bank of the Sutlej, "
    "between 29 53' and 30 25' N.' Wikipedia lists Minchinabad among Bahawalnagar's five tehsils (cites National "
    "Reconstruction Bureau, 'Tehsils & Unions in the District of Bahawalnagar').", "agrees", V, "", ""),
 ("Bahawalpur", "Rahim Yar Khan"): (IGI + " p. 350 (Naushahra Tahsil), p. 353 (Naushahra Town; Pattan Munara); "
    + WP + "Rahim_Yar_Khan_District",
    "'Naushahra Town.-Head-quarters of the tahsil of the same name ... situated in 28 25' N. and 70 19' E.' 'Pattan "
    "Munara.-Ancient ruin in the Naushahra tahsil ... 5 miles east of Rahimyar Khan.' Wikipedia: the town was 'known "
    "as Naushehra until 1881' (unreferenced).",
    "agrees: the IGI's Naushahra tahsil headquarters sits on modern Rahim Yar Khan city", V, "", ""),
 ("Bahawalpur", "Sadiqabad"): (IGI + " p. 350 (Naushahra Tahsil 'or Sadikabad'; Ahmadpur Lamma Tahsil), p. 351 "
    "(Ahmadpur West Town)",
    "'Naushahra Tahsil (or Sadikabad).-Tahsil in the Khanpur nizamat ... between 27 56' and 28 54' N. and 70 7' and "
    "70 36' E.' 'Ahmadpur Lamma Tahsil ... between 27 53' and 28 45' N. and 69 31' and 70 20' E.' 'Ahmadpur West Town "
    "... 4 miles north-west of Sadikabad'.",
    "district agrees; tehsil unsettled: the IGI's 'Sadikabad' tahsil had its headquarters at Naushahra (modern Rahim "
    "Yar Khan), while Sadiqabad town sat by the Ahmadpur Lamma headquarters", A,
    "keep Rahim Yar Khan district; treat the tehsil as Sadiqabad-or-Rahim-Yar-Khan. Row 113's matched point is in "
    "Sadiqabad tehsil, which supports the current assignment for that row",
    "the 1904 State Gazetteer M&M used could settle it; its archive.org OCR is in Urdu script and unreadable"),
 ("Gujranwala", "Gujranwala"): (IGI + " p. 100 (Gujranwala Tahsil)",
    "'Gujranwala Tahsil.-Tahsil of Gujranwala District, Punjab, lying between 31 49' and 32 20' N. and 73 48' and "
    "74 24' E.' ... 'contains the towns of Gujranwala ..., the head-quarters, Eminabad ... and Kila Didar Singh'.",
    "agrees at district; the 1908 tahsil covers today's Nowshera Virkan (31.96 N 73.97 E lies inside its bounds)", C,
    "row 1 (Shah Rehman, matched point) -> Nowshera Virkan (PK60903), same district", ""),
 ("Gujranwala", "Wazirabad"): (IGI + " p. 100 (Wazirabad Tahsil)",
    "'Wazirabad Tahsil.-Tahsil of Gujranwala District, Punjab, lying on the south-eastern bank of the Chenab, between "
    "32 8' and 32 31' N.' ... 'the towns of Wazirabad (population, 18,069), the head-quarters'.", "agrees", V, "",
    "OSM now places Wazirabad in a 'Wazirabad district'; the gpkg boundaries are older and still put it in Gujranwala"),
 ("Gujrat", "Gujrat"): (IGI + " pp. 116-17 (three tahsils), p. 120 (Gujrat Tahsil)",
    "'The District is divided into the three tahsils of Gujrat, Kharian, and Phalia'. 'Gujrat Tahsil ... between "
    "32 24' and 32 53' N. and 73 47' and 74 29' E.'", "agrees", V, "", ""),
 ("Gujrat", "Kharian"): (IGI + " pp. 116-17, 120-21 (Kharian)",
    "'The District is divided into the three tahsils of Gujrat, Kharian, and Phalia, the head-quarters of each being "
    "at the place from which it is named.'", "agrees", V, "", ""),
 ("Jhang", "Jhang"): (IGI + " p. 213, p. 215 (Jhang Tahsil)",
    "'The District, as now constituted, is divided into three tahsils' (Jhang, Chiniot, Shorkot; Jhang Tahsil p. 215).",
    "agrees at district; the 1908 tahsil now includes Athara Hazari", C,
    "row 6 (Pir Taj-ud-din, matched point) -> Athara Hazari (PK61204), same district", ""),
 ("Jhang", "Shorkot"): (IGI + " pp. 215-16 (Shorkot Tahsil), p. 217 (Ahmadpur)",
    "'Shorkot Tahsil.-Tahsil of Jhang District, Punjab, lying between 30 35' and 31 17' N. and 71 37' and 72 31' E. "
    "... on both banks of the Chenab.' 'Ahmadpur.-Town in the Shorkot tahsil of Jhang District, Punjab, situated in "
    "30 41' N. and 71 47' E.'", "agrees at district; the 1908 tahsil included today's Ahmadpur Sial", C,
    "row 10 (Pir Abdul Rehman, matched point) -> Ahmadpur Sial (PK61201), same district", ""),
 ("Jhelum", "Chakwal"): (IGI + " p. 144, p. 151 (Chakwal Tahsil); " + WP + "Chakwal_District",
    "'The District is divided into the three tahsils of Jhelum, Pind Dadan Khan, and Chakwal'. Wikipedia: Chakwal "
    "District 'was created out of parts of Jhelum and Attock districts in 1985' (cites Punjab Portal, "
    "web.archive.org/web/20161220192520/https://www.punjab.gov.pk/chakwal).", "agrees", V, "", ""),
 ("Jhelum", "Jhelum"): (IGI + " p. 144, p. 151 (Jhelum Tahsil)",
    "'Jhelum Tahsil (Jehlam).-Eastern tahsil of Jhelum District, Punjab, lying between 32 39' and 33 15' N.'",
    "agrees", V, "", ""),
 ("Jhelum", "Pind Dadan Khan"): (IGI + " p. 152 (Pind Dadan Khan Tahsil)",
    "'Pind Dadan Khan Tahsil.-Southern tahsil and subdivision of Jhelum District, Punjab, lying between 32 27' and "
    "32 50' N. and 72 32' and 73 29' E.'", "agrees", V, "", ""),
 ("Jhelum", "Tallagang"): (IGI + " p. 176; pp. 182-83 (Talagang Tahsil); " + WP + "Chakwal_District",
    "'that of Talagang [was transferred] from Jhelum' to Attock in 1904. 'Talagang Tahsil.-Tahsil of Attock District, "
    "Punjab, lying between 32 34' and 33 12' N. and 71 48' and 72 32' E.' Wikipedia: Chakwal formed 1985 from Jhelum "
    "and Attock; a Talagang district is described as recognised but 'still non-functional' (weak source).",
    "agrees: Talagang left Jhelum in 1904, so M&M's 'Jhelum' reflects a pre-1904 Jhelum gazetteer", V, "",
    "if a Talagang district is adopted in a later boundary vintage this row moves with it"),
 ("Mianwali", "Bhakkar"): (IGI + " p. 192, p. 200 (Bhakkar Tahsil); " + WP + "Bhakkar_District",
    "'The District is divided into the four tahsils of Mianwali, Isa Khel, Bhakkar, and Leiah'. Wikipedia: 'The "
    "district was created out of parts of Mianwali District in 1982' (cites Punjab Portal, "
    "web.archive.org/web/20220806185056/https://www.punjab.gov.pk/bhakkar).", "agrees", V, "", ""),
 ("Mianwali", "Esa Khel"): (IGI + " p. 200 (Isa Khel Tahsil)",
    "'Isa Khel Tahsil.-Trans-Indus tahsil of Mianwali District, Punjab, lying between 32 30' and 33 14' N. and 71 7' "
    "and 71 44' E. ... the municipalities of Isa Khel (population, 7,630), the head-quarters, and Kalabagh'.",
    "agrees", V, "", ""),
 ("Mianwali", "Layyah"): (IGI + " p. 192, pp. 200-01 (Leiah Tahsil); " + WP + "Layyah_District",
    "'Leiah Tahsil.-Southernmost cis-Indus tahsil of Mianwali District, Punjab, lying between 30 36' and 31 24' N. "
    "... contains the towns of Leiah (7,546), the head-quarters, and Karor Lal Isa (3,243)'. Wikipedia: 'In 1901, "
    "Layyah was transferred to the new District of Mianwali. Later on, it was made part of the Muzaffargarh District' "
    "and 'In 1982, Layyah Tehsil was upgraded to District headquarters comprising three Tehsils: Layyah, Karor and "
    "Chaubara' (cites layyahonline.net, archived).", "agrees", V,
    "refinement: row 40 (Lal Esan, matched point) -> Karor Lal Esan (PK61802); the mapping gives district only",
    "MANUAL entry Layyah -> 'Leiah', the atlas spelling"),
 ("Mianwali", "Mianwali"): (IGI + " p. 192, p. 199 (Mianwali Tahsil)",
    "'In 1901 the present District of Mianwali was constituted' ... 'Mianwali Tahsil.-Head-quarters tahsil of "
    "Mianwali District'.", "agrees", V, "", ""),
 ("Montgomery", "Dipalpur"): (IGI + " p. 13 (Dipalpur Tahsil); https://okara.punjab.gov.pk/our-history",
    "'Dipalpur Tahsil.-Tahsil of Montgomery District' ... 'Dipalpur (population, 3,811), the head-quarters'. District "
    "portal: 'Okara district started functioning as a district with effect from July 1, 1982.'", "agrees", V, "", ""),
 ("Montgomery", "Montgomery"): (IGI + " p. 12 (Montgomery Tahsil), p. 16 (Montgomery Town); " + WP
    + "Montgomery_District",
    "'Montgomery Tahsil ... between 30 16' and 31 2' N. and 72 27' and 73 26' E., on both sides of the Ravi ... the "
    "towns of Montgomery (population, 6,602), the head-quarters, and Kamalia (6,976)'. 'In 1865 the village of "
    "Sahiwal was selected as the head-quarters of the District and renamed after Sir Robert Montgomery'. Wikipedia: "
    "'In 1967, the name of Montgomery District was changed to Sahiwal District' (cites Dawn, 2016); its own table "
    "note says 1978.",
    "agrees at district; the rename year is contested (1967 vs 1978), which does not affect the mapping", V,
    "refinement: row 43 (Jatti Shah, matched point) -> Chichawatni (PK63101), same district",
    "district-only is right: the 1908 tahsil spans Sahiwal and Chichawatni tehsils and, in 1908, Kamalia"),
 ("Montgomery", "Okara"): (WP + "Montgomery_District; https://okara.punjab.gov.pk/our-history",
    "Wikipedia: in 1908 the district had 4 tehsils (Montgomery, Gogera, Depalpur, Pakpattan; cites IGI v. 17 p. 412); "
    "its census tables carry an 'Okara Tehsil' in 1921 and 1941. Portal: Okara district 'started functioning ... July "
    "1, 1982.'", "agrees: Okara tahsil post-dates 1908, so M&M's Montgomery gazetteer is a 1921-or-later edition", V,
    "", ""),
 ("Montgomery", "Pakpattan"): (IGI + " p. 14 (Pakpattan Tahsil); https://pakpattan.punjab.gov.pk/node/65",
    "'Pakpattan Tahsil.-Tahsil of Montgomery District ... It contains one town, Pakpattan (population, 6,192), the "
    "head-quarters'. Portal: 'On July 1, 1990, Pakpattan was again declared district headquarters' and 'Till 1991, "
    "Pakpattan remained Tehsil Headquarters of Sahiwal District formerly Montgomery District' (the page gives both "
    "years).", "agrees", V, "", ""),
 ("Multan", "Kabirwala"): (IGI + " p. 229, pp. 237-38 (Kabirwala); " + WP + "Khanewal_District",
    "'Kabirwala.-Northernmost tahsil of Multan District, Punjab, lying between 30 5' and 30 45' N. and 71 35' and "
    "72 36' E.' Wikipedia: '1941 census data is for Khanewal and Kabirwala tehsils of Multan District' (cites Census "
    "of India 1941 vol. VI, Punjab) and lists Kabirwala as a Khanewal tehsil (unreferenced). No source opened dates "
    "Khanewal's creation.", "agrees", V, "", ""),
 ("Multan", "Lodhran"): (IGI + " pp. 237-38 (Lodhran); " + WP + "Lodhran_District",
    "'Lodhran.-Southernmost tahsil of Multan District, Punjab, lying between 29 22' and 29 56' N. and 71 22' and "
    "72 9' E.' Wikipedia: 'Lodhran was split off as a separate district from Multan in 1991' (cites Dawn, 18 January "
    "2021) and has three tehsils, Lodhran, Kahror Pacca, Dunyapur (cites National Reconstruction Bureau).",
    "agrees at district; the 1908 tahsil spans today's Lodhran, Dunyapur and Kahror Pacca", C,
    "row 56 (Pir Ayub Kattal, matched point) -> Dunyapur (PK61901), same district", ""),
 ("Multan", "Mailsi"): (IGI + " pp. 237-38 (Mailsi); " + WP + "Vehari_District",
    "'Mailsi.-Tahsil of Multan District ... It contains 332 villages, including Mailsi, the head-quarters.' "
    "Wikipedia: Vehari 'was created on 1 July 1976 out of the four tehsils of Multan District' (unreferenced); Mailsi "
    "listed as a Vehari tehsil (cites National Reconstruction Bureau).", "agrees", V, "", ""),
 ("Multan", "Multan"): (IGI + " p. 229, p. 237 (Multan Tahsil)",
    "'The District is divided into five tahsils, Multan, Shujabad, Lodhran, Mailsi, and Kabirwala'. 'Multan Tahsil "
    "... The tahsil head-quarters are at Multan City'.",
    "agrees: the colonial tahsil is today's Multan City plus Multan Saddar", V,
    "refinement possible only per shrine: row 52 -> Multan Saddar (PK62203), row 53 -> Multan City (PK62202)",
    "district-only is the right unit-level treatment"),
 ("Multan", "Shujabad"): (IGI + " p. 238 (Shujabad Tahsil)",
    "'Shujabad Tahsil ... lying between 29 22' and 30 N. and 71 2' and 71 31' E. ... It contains the towns of "
    "Shujabad (population, 5,880), the head-quarters, and Jalalpur (5,149)'.",
    "agrees; the 1908 tahsil includes today's Jalalpur Pirwala", V,
    "if row 54's 'possible' match (Sultan Ahmad Qattal) is confirmed: -> Jalalpur Pirwala (PK62201)", ""),
 ("Muzaffargarh", "Alipur"): (IGI + " p. 248, pp. 253-54 (Alipur Tahsil)",
    "'The District is divided into three tahsils, Muzaffargarh, Alipur, and Sanawan'.", "agrees", V, "", ""),
 ("Muzaffargarh", "Kot Addu"): (IGI + " p. 192; p. 253 (Sanawan Tahsil)",
    "'the Sanawan (or Kot Adu) tahsil of Muzaffargarh'. 'Sanawan Tahsil.-Northernmost tahsil of Muzaffargarh District "
    "... Its western border rests on the Indus ... Daira Din Panah is a place of some religious interest'.",
    "agrees", V, "row 70 has two 'possible' points, both outside Kot Addu (Muzaffargarh, Jatoi): resolve the match "
    "before moving it", "Kot Addu has been reported as a separate district since 2022; the gpkg keeps it in "
    "Muzaffargarh (no source opened on that)"),
 ("Muzaffargarh", "Muzaffargarh"): (IGI + " p. 253 (Muzaffargarh Tahsil)",
    "'Muzaffargarh Tahsil.-Central tahsil of Muzaffargarh District, Punjab, lying between 29 54' and 30 15' N. and "
    "70 51' and 71 21' E.'", "agrees", V, "", ""),
 ("Rawalpindi", "Gujar Khan"): (IGI + " p. 170 (Gujar Khan)",
    "'Gujar Khan.-Southern tahsil of Rawalpindi District'.", "agrees", V, "", ""),
 ("Rawalpindi", "Kahuta"): (IGI + " pp. 169-70 (Kahuta)",
    "'Kahuta.-Eastern tahsil of Rawalpindi District, Punjab, lying in the Lower Himalayas ... Its eastern border rests "
    "upon the Jhelum river.'", "agrees", V, "", ""),
 ("Rawalpindi", "Rawalpindi"): (IGI + " p. 169 (Rawalpindi Tahsil); " + WP + "Islamabad_Capital_Territory",
    "'Rawalpindi Tahsil.-North-western tahsil of Rawalpindi District, Punjab, lying between 33 19' and 33 50' N. and "
    "72 34' and 73 23' E.' Wikipedia: 'The area was separated from Rawalpindi District in 1967 to form a separate "
    "territory administered by the federal government' (unreferenced) and land 'was transferred from the Rawalpindi "
    "District' (cites Bharne, The Emerging Asian City, Routledge 2013, p. 131).",
    "agrees at HQ; part of the 1908 tahsil is now Islamabad Capital Territory, outside Punjab", C,
    "row 20 (Barri Shah Latif / Bari Imam; two independent matched points) -> Islamabad (PK40101 / PK401). The "
    "matcher only searches Punjab tehsils, so it cannot produce this", ""),
 ("Shahpur", ""): (IGI + " p. 129, p. 137 (Sargodha Tahsil); " + WP + "Sargodha_District; " + WP + "Khushab_District",
    "'The District is divided into three tahsils, Shahpur, Bhera, and Khushab'; Sargodha tahsil formed in 1906. "
    "Wikipedia: 'The Shahpur district was renamed when its headquarters were shifted to Sargodha in 1960' "
    "(unreferenced); Khushab 'got the status of district in 1982' (infobox: 2 July 1982, cites District Courts "
    "Khushab).", "the colonial district's successors are Sargodha and Khushab; no tehsil was given", A,
    "row 128 (Muhammad Jamali) has no tehsil and no matched point: Sargodha is a guess between two successor "
    "districts. Locate the shrine, or drop it from district counts", "COLONIAL_TO_MODERN Shahpur -> Sargodha"),
 ("Shahpur", "Bhalwal"): (IGI + " pp. 136-37 (Bhera Tahsil)",
    "'Bhera Tahsil.-Tahsil of Shahpur District, Punjab, lying between 31 55' and 32 37' N. and 72 43' and 73 23' E.' "
    "(Bhalwal, 32.27 N 72.90 E, lies inside; Bhalwal was not yet a tahsil in 1908).", "agrees", V, "", ""),
 ("Shahpur", "Bhera"): (IGI + " pp. 136-37 (Bhera Tahsil)", "as for Bhalwal: Bhera Tahsil of Shahpur District.",
    "agrees", V, "", ""),
 ("Shahpur", "Khushab"): (IGI + " p. 137 (Khushab Tahsil); " + WP + "Khushab_District",
    "'Khushab Tahsil.-Tahsil of Shahpur District, Punjab, lying between 31 32' and 32 42' N. and 71 37' and 72 38' E. "
    "... The head-quarters are at the town of Khushab'. Wikipedia: district from 1982 (also says 1960; cites District "
    "Courts Khushab for 2 July 1982).", "agrees", V, "", ""),
 ("Shahpur", "Sahiwal"): (IGI + " p. 139 (Sahiwal), p. 136 (Shahpur Tahsil)",
    "'Sahiwal.-Town in the District and tahsil of Shahpur, Punjab, situated in 31 59' N. and 72 20' E., on the left "
    "bank of the Jhelum, 22 miles south of Shahpur town on the road from Bhera to Jhang.'",
    "agrees: this is Sahiwal in Sargodha, not Sahiwal (Montgomery)", V, "",
    "the matcher's choice between the two tehsils both named 'Sahiwal' is a sort tie; it is right but should be pinned"),
 ("Shahpur", "Sargodha"): (IGI + " p. 137 (Sargodha Tahsil)",
    "'The formation of the tahsil in 1906 out of portions of the Shahpur and Bhera tahsils of Shahpur District and the "
    "Chiniot tahsil of Jhang'.", "agrees", V, "", ""),
 ("Sialkot", "Pasrur"): (IGI + " p. 77, p. 84 (Pasrur Tahsil)",
    "'Pasrur Tahsil.-Central tahsil of Sialkot District, Punjab, lying between 31 56' and 32 20' N. and 74 32' and "
    "74 57' E. ... The head-quarters are at the town of Pasrur'.", "agrees", V,
    "row 22's 'possible' point (Gulla Shah) is in Daska: resolve the match first", ""),
 ("Sialkot", "Sialkot"): (IGI + " p. 77, p. 84 (Sialkot Tahsil)",
    "'Sialkot Tahsil.-Northern tahsil of Sialkot District, Punjab, lying between 32 19' and 32 51' N.' ... 'The "
    "head-quarters are at the town of Sialkot'.", "agrees", V, "",
    "row 23 has two matched DB points that disagree (OSM in Sialkot city; archive pin in Daska): a DB pin problem"),
}
RULES = [
 ("rule", "fuzzy name match", "tehsil_as_written vs modern Punjab tehsil names, SequenceMatcher >= 0.85, best score "
  "wins", "", C, "replace with an explicit, reviewed table (this CSV). It mapped 'Khaipur' to Khanpur (0.857) and "
  "resolves the two 'Sahiwal' tehsils by an unstable sort tie; it cannot reach Islamabad",
  "41 of 47 units used it; its headquarters town confirms 40 of them"),
 ("rule", "tehsil name = modern district name", "norm(tehsil_as_written) equals a district name -> that district",
  "", V, "", "used only by Multan/Multan"),
 ("rule", "fallback to colonial district", "COLONIAL_TO_MODERN.get(colonial_district, colonial_district) -> district",
  "", V, "", "used by Bahawalpur/Ahmadpur, Montgomery/Montgomery, Shahpur/(blank)"),
]
RENAMES = [  # COLONIAL_TO_MODERN entries
 ("Montgomery", "Sahiwal", "Montgomery", IGI + " p. 16; " + WP + "Montgomery_District",
  "'In 1865 the village of Sahiwal was selected as the head-quarters of the District and renamed after Sir Robert "
  "Montgomery'; Wikipedia: renamed Sahiwal 1967 (cites Dawn 2016; table note says 1978).",
  "agrees; but Okara (1982) and Pakpattan (1990/91) were also cut from it, so the rename is only safe for the old "
  "Montgomery tahsil", V, "", "used by 3 rows (Montgomery/Montgomery)"),
 ("Lyallpur", "Faisalabad", "Lyallpur", IGI + " p. 219",
  "'Lyallpur District.-A new District ... constituted on December 1, 1904, mainly of villages transferred from "
  "Jhang'. No source for the rename to Faisalabad was opened.", "location agrees; rename not sourced here", V, "",
  "not used by any of the 142 rows"),
 ("Shahpur", "Sargodha", "Shahpur", IGI + " p. 129; " + WP + "Sargodha_District; " + WP + "Khushab_District",
  "'Shahpur, the administrative head-quarters of the District'; Wikipedia: renamed on moving HQ to Sargodha, 1960 "
  "(unreferenced); Khushab district 1982.",
  "the district has two successors, Sargodha and Khushab", A, "use only where a tehsil places the row; otherwise "
  "flag", "used by 1 row (128)"),
 ("Campbellpur", "Attock", "Attock", IGI + " p. 176",
  "'the cantonment of Campbellpore, the head-quarters of the District'. No source for the rename was opened.",
  "location agrees; rename not sourced here", V, "", "not used; M&M write 'Attock'"),
 ("Dera Ghazi Khan", "Dera Ghazi Khan", "Dera Ghazi Khan", IGI + " pp. 258-59",
  "'The District is divided into four tahsils, Dera Ghazi Khan, Sangarh, Rajanpur, and Jampur'.",
  "identity; Rajanpur and Jampur are now Rajanpur district, so district-only use would be wrong for them", V, "",
  "not used by any row"),
 ("D.G. Khan", "Dera Ghazi Khan", "Dera Ghazi Khan", IGI + " pp. 258-59", "as above", "as above", V, "",
  "not used by any row"),
]
MANUALS = [
 ("Allahbad", "Rahim Yar Khan", "Allahbad", "see unit Bahawalpur/Allahbad", V, "refinement: Liaqatpur (PK62802)"),
 ("Layyah", "Leiah", "Layyah", "see unit Mianwali/Layyah", V, ""),
]


def main() -> int:
    teh = gpd.read_file(GPKG, layer="admin_tehsil")[["tehsil_code", "tehsil_name", "district_code", "geometry"]]
    dis = gpd.read_file(GPKG, layer="admin_district")[["district_code", "district_name", "geometry"]]
    dname = dict(zip(dis.district_code, dis.district_name))
    tname = dict(zip(teh.tehsil_code, teh.tehsil_name))

    cols = "geonameid name asciiname alt lat lon fclass fcode cc cc2 a1 a2 a3 a4 pop elev dem tz mod".split()
    with zipfile.ZipFile(GIS / "sources/geonames_cities/cities1000.zip") as z:
        g = pd.read_csv(z.open("cities1000.txt"), sep="\t", header=None, names=cols, dtype=str, quoting=3)
    g = g.set_index("geonameid")
    town = {k: (float(g.at[i, "lat"]), float(g.at[i, "lon"]), f"GeoNames {i} ({g.at[i, 'name']})")
            for k, i in GN.items()}
    town.update(OTHER)

    def pip(lat: float, lon: float) -> tuple[str, str]:
        p = Point(lon, lat)
        t, d = teh[teh.contains(p)], dis[dis.contains(p)]
        return (t.tehsil_code.iloc[0] if len(t) else "", d.district_code.iloc[0] if len(d) else "")

    gm = pd.read_csv(HERE / "gazetteer_tehsil_map.csv", dtype=str).fillna("")
    gz = pd.read_csv(GIS / "shrine_sources/registers/gazetteer_shrines_malik_mirza.csv", dtype=str).fillna("")
    gm = gm.merge(gz[["row", "name_as_written"]], on="row")
    v = pd.read_csv(GIS / "shrine_sources/verified_db/shrines_verified.csv", dtype=str)
    v = v[v.colonial_gazetteer.fillna("") != ""].copy()
    v["row"] = v.colonial_gazetteer.str.extract(r"row (\d+)")[0]
    v["conf"] = v.colonial_gazetteer.str.extract(r"^(\w+):")[0]
    v = v[v.lat.notna()]

    out = []
    fail = []
    units = gm.groupby(["colonial_district", "tehsil_as_written"], sort=True)
    if units["row"].size().sum() != 142:
        fail.append(f"rows sum to {units['row'].size().sum()}, not 142")
    for (cd, tw), grp in units:
        key = (cd, tw)
        if key not in H:
            fail.append(f"no evidence entry for {key}")
            continue
        src, quote, hv, ov, corr, note = H[key]
        tc, dc = grp.tehsil_code.iloc[0], grp.district_code.iloc[0]
        tk = tw or cd
        la, lo, tsrc = town[tk]
        ptc, pdc = pip(la, lo)
        hq_ok = (pdc == dc) and (not tc or ptc == tc)
        pts = []
        for r in v[v.row.isin(grp.row)].itertuples():
            rtc, rdc = pip(float(r.lat), float(r.lon))
            ok = (rdc == dc) and (not tc or rtc == tc)
            pts.append(f"row {r.row} {r.name} [{r.conf}, {r.coord_source}] -> {tname.get(rtc, '?')}/"
                       f"{dname.get(rdc, '?')}: {'agrees' if ok else 'DISAGREES'}")
        n_dis = sum("DISAGREES" in p for p in pts)
        sv = ("agrees" if hq_ok and not n_dis else
              "HQ disagrees" if not hq_ok else f"HQ agrees; {n_dis} of {len(pts)} shrine points disagree")
        out.append(dict(
            element_type="unit_assignment", colonial_district=cd, colonial_tehsil_as_written=tw,
            gazetteer_rows=" ".join(grp.row), n_rows=len(grp), method=grp.method.iloc[0],
            fuzzy_score=grp.best_tehsil_score.iloc[0], assigned_district=dname.get(dc, ""), assigned_district_code=dc,
            assigned_tehsil=tname.get(tc, ""), assigned_tehsil_code=tc, hq_town=tk, hq_lat=round(la, 5),
            hq_lon=round(lo, 5), hq_coord_source=tsrc, hq_pip_tehsil=tname.get(ptc, ""), hq_pip_district=dname.get(pdc, ""),
            shrine_points=" | ".join(pts), spatial_verdict=sv, historical_sources=src, historical_quote=quote,
            historical_verdict=hv, overall_verdict=ov, proposed_correction=corr, note=note))
    for kind, rule, desc, _, ov, corr, note in RULES:
        out.append(dict(element_type=kind, colonial_district="", colonial_tehsil_as_written=rule, method=desc,
                        spatial_verdict="see unit rows", historical_verdict="n/a", overall_verdict=ov,
                        proposed_correction=corr, note=note))
    for col, mod, tk, src, quote, hv, ov, corr, note in RENAMES:
        la, lo, tsrc = town[tk]
        ptc, pdc = pip(la, lo)
        out.append(dict(element_type="COLONIAL_TO_MODERN", colonial_district=col, assigned_district=mod,
                        hq_town=tk, hq_lat=round(la, 5), hq_lon=round(lo, 5), hq_coord_source=tsrc,
                        hq_pip_tehsil=tname.get(ptc, ""), hq_pip_district=dname.get(pdc, ""),
                        spatial_verdict="agrees" if dname.get(pdc, "") == mod else "disagrees",
                        historical_sources=src, historical_quote=quote, historical_verdict=hv, overall_verdict=ov,
                        proposed_correction=corr, note=note))
    for tw, mod, tk, src, ov, corr in MANUALS:
        la, lo, tsrc = town[tk]
        ptc, pdc = pip(la, lo)
        out.append(dict(element_type="MANUAL", colonial_tehsil_as_written=tw, assigned_district=mod, hq_town=tk,
                        hq_lat=round(la, 5), hq_lon=round(lo, 5), hq_coord_source=tsrc,
                        hq_pip_tehsil=tname.get(ptc, ""), hq_pip_district=dname.get(pdc, ""),
                        spatial_verdict="agrees" if dname.get(pdc, "") == mod else "disagrees",
                        historical_sources=src, historical_verdict="agrees", overall_verdict=ov,
                        proposed_correction=corr))
    if fail:
        print("FAIL:", *fail, sep="\n  ")
        return 1
    df = pd.DataFrame(out)
    df["n_rows"] = df["n_rows"].astype("Int64")
    df.to_csv(HERE / "colonial_mapping_evidence.csv", index=False, lineterminator="\n")
    u = df[df.element_type == "unit_assignment"]
    print(f"{len(df)} elements; units: {len(u)} ({u.n_rows.sum()} rows)")
    print(u.groupby("overall_verdict").agg(units=("n_rows", "size"), rows=("n_rows", "sum")).to_string())
    print(df.groupby(["element_type", "overall_verdict"]).size().to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
