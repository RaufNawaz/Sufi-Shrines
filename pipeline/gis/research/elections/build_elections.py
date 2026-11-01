"""District-level panel of Pakistan's general election results, keyed to the atlas district codes.

Rebuilds everything in this directory from the raw downloads under pipeline/gis/sources/elections/
(gitignored; sources.tsv records URL, fetch date and sha256 of each). Exits non-zero if a hard
check fails. Run from anywhere:

    PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/elections/build_elections.py

Primary source per election x assembly (one source per cell, so nothing is spliced inside a seat):

  NA 1970, 1977, 1988, 1990   Gallup Pakistan Elections Database 1970-2024 (opendata.com.pk, CC BY)
  NA 1985 (non-party)         aiwan-e-jamhoor transcription of ElectionPakistani (no electorate)
  NA 1993-2018, PA 2008-2018  Colin Cookman's ECP scrape (pk_candidate_data_consolidated_090418)
  NA 2024                     candidate votes: aiwan-e-jamhoor transcription of ElectionPakistani;
                              electorate / votes polled / rejected: CSSR compilation of ECP Form 47;
                              PTI backing: Gallup's "IND (PTI)" label, matched by name within seat

The other sources are used only as cross-checks (checks.csv). Nothing is imputed: a value a
source does not carry is left empty.

District keys. Each constituency's name is scanned for district names (ALIAS below, restricted
to the constituency's province). A name that is a parent of districts carved out later is
expanded to the parent plus every descendant that the same election x assembly does not name
on its own (LINEAGE below). Within each election x assembly, constituencies whose district sets
overlap are merged (union-find), so the panel unit `district_group` is a partition of the
districts: one current district where possible, a '+'-joined set of codes where seats crossed
district lines or a parent district later split. Every mapping is in
constituency_district_crosswalk.tsv with its method and an `uncertain` flag.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import defaultdict
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
SRC = GIS / "sources" / "elections"
ATLAS = GIS / "atlas" / "atlas_district.csv"

F_GALLUP = SRC / "opendata_pk" / "gallup_pakistan_elections_1970_2024_NA.csv"
F_COOK = SRC / "cookman" / "pakistan_election_results_2018__data_pk_candidate_data_consolidated_090418.csv"
F_CSSR = SRC / "cssr_form47_2024" / "cssr_form47_2024.xlsx"
A = SRC / "aiwan"
F_A_CONST = {y: A / f"data__results_{y}__na_{y}_constituency.csv" for y in (1977, 1985, 1988, 1990, 1993, 1997, 2024)}
F_A_CAND = {y: A / f"data__results_{y}__na_{y}_candidates.csv" for y in (1977, 1985, 1988, 1990, 1993, 1997, 2024)}
F_A_2024D = A / "data__na_2024_districts.csv"
F_A_F47 = A / "data__results_2024__na_2024_form47_official.csv"
F_A_2018 = A / "data__na_2018delim_v2.geojson"
F_A_1990S = A / "data__districts_1990s_results.json"

CHECKS: list[dict] = []


def check(name, kind, measured, reference, ok, hard=True, note=""):
    res = "pass" if ok else ("FAIL" if hard else "warn")
    CHECKS.append({"check": name, "kind": kind, "measured": str(measured), "reference": str(reference),
                   "result": res, "note": note})
    print(f"  [{res}] {name}: {measured} (ref {reference})")


def words(s) -> str:
    s = str(s).lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def key(s) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


# ----------------------------------------------------------------------------------------------
# District vocabulary
# ----------------------------------------------------------------------------------------------
atlas = pd.read_csv(ATLAS, usecols=["district_code", "district_name", "province_code"])
CODE = dict(zip(atlas.district_name, atlas.district_code))
NAME = dict(zip(atlas.district_code, atlas.district_name))
PROV_OF = dict(zip(atlas.district_name, atlas.province_code))
NA_SCOPE = set(atlas.loc[~atlas.province_code.isin(["PK1", "PK3"]), "district_code"])  # AJK, GB elect no NA/PA seats

PROVINCE = {"punjab": "PK6", "sindh": "PK7", "kpk": "PK5", "khyber paktunkhwa": "PK5", "khyber pakhtunkhwa": "PK5",
            "khyber paktunkhwa nwfp": "PK5", "nwfp": "PK5", "fata": "PK5", "balochistan": "PK2", "ict": "PK4",
            "islamabad": "PK4", "federal capital": "PK4"}

# Historical units that are not current districts: name -> province. Their territory is given
# entirely by LINEAGE children.
HIST = {"Karachi": "PK7", "Hazara": "PK5", "Dir": "PK5", "Kohistan": "PK5", "Chitral": "PK5",
        "Tribal Area": "PK5", "Balochistan (whole province)": "PK2"}
UPROV = {**PROV_OF, **HIST}

# Spelling variants, older names and source typos -> canonical unit (a current district name or
# a HIST unit). A value may be a list where one phrase names two units. All manual; reviewed
# against the residue report in checks.csv.
ALIAS: dict[str, object] = {
    # Punjab
    "abbbottabad": "Abbottabad", "attok": "Attock", "campbellpur": "Attock", "bahawlpur": "Bahawalpur",
    "bahwalnagar": "Bahawalnagar", "lyallpur": "Faisalabad", "lyallpur faisalabad": "Faisalabad",
    "faisalabad lyallpur": "Faisalabad", "gujranwalla": "Gujranwala", "layyah": "Leiah", "m b din": "Mandi Bahauddin",
    "mandi bahuddin": "Mandi Bahauddin", "mandi bahauddin": "Mandi Bahauddin", "muzaffaragarh": "Muzaffargarh",
    "muzaffaragrah": "Muzaffargarh", "rahimyar khan": "Rahim Yar Khan", "rahim yar khan": "Rahim Yar Khan",
    "rajan pur": "Rajanpur", "d g khan": "Dera Ghazi Khan", "dg khan": "Dera Ghazi Khan", "t t singh": "Toba Tek Singh",
    "nankana sahuib": "Nankana Sahib", "sheikhupura": "Sheikhupura",
    # Sindh
    "karachi city": "Karachi", "karachi": "Karachi", "krachi": "Karachi", "karachi central": "Central Karachi",
    "karachi east": "East Karachi", "karachi south": "South Karachi", "karachi west": "West Karachi",
    "karachi keamari": "West Karachi", "keamari": "West Karachi", "kemari": "West Karachi",
    "karachi malir": "Malir Karachi", "malir": "Malir Karachi", "karachi korangi": "Korangi Karachi",
    "korangi": "Korangi Karachi", "korangi karachi": "Korangi Karachi", "dadau": "Dadu", "hyederabad": "Hyderabad",
    "nawabshah": "Shaheed Benazir Abad", "shaheed benazirabad": "Shaheed Benazir Abad",
    "shaheed benazir abad": "Shaheed Benazir Abad", "naushahro feroze": "Naushahro Feroze",
    "naushehro feroze": "Naushahro Feroze", "naushehro feroz": "Naushahro Feroze", "naushero feroze": "Naushahro Feroze",
    "naushero feroz": "Naushahro Feroze", "kambar shahdadkot": "Kambar Shahdad Kot",
    "kamber shahdadkot": "Kambar Shahdad Kot", "qambar shahdadkot": "Kambar Shahdad Kot",
    "kambar shahdad kot": "Kambar Shahdad Kot", "matiyari": "Matiari", "mirpurkhas": "Mirpur Khas",
    "mirpur khas": "Mirpur Khas", "sukkar": "Sukkur", "t m khan": "Tando Muhammad Khan", "tm khan": "Tando Muhammad Khan",
    "tando allayar": "Tando Allahyar", "tando allah yar": "Tando Allahyar", "thar": "Tharparkar",
    "umerkot": "Umer Kot", "umarkot": "Umer Kot", "umer kot": "Umer Kot",
    # Khyber Pakhtunkhwa incl. former FATA
    "batagram": "Batagram", "battagram": "Batagram", "bunair": "Buner", "d i khan": "D. I. Khan",
    "di khan": "D. I. Khan", "dera ismail khan": "D. I. Khan", "kulachi": "D. I. Khan", "bbannu": "Bannu",
    "lower din": "Lower Dir", "upper cum lower dir": ["Upper Dir", "Lower Dir"], "manshera": "Mansehra",
    "m p a": "Malakand", "malakand p area": "Malakand", "malakand protected area": "Malakand",
    "nowshehra": "Nowshera", "torghar": "Tor Ghar", "tor ghar": "Tor Ghar", "kohistan lower": "Kohistan Lower",
    "lower kohistan": "Kohistan Lower", "kohistan upper": "Kohistan Upper", "upper kohistan": "Kohistan Upper",
    "kolai palas kohistan": "Kolai Palas Kohistan", "lower kolai pallas kohistan": "Kolai Palas Kohistan",
    "kolai pallas": "Kolai Palas Kohistan", "kolai palas": "Kolai Palas Kohistan",
    "chitral lower": "Chitral Lower", "lower chitral": "Chitral Lower", "chitral upper": "Chitral Upper",
    "upper chitral": "Chitral Upper", "mohmand agency": "Mohmand", "mohmand": "Mohmand", "kurram agency": "Kurram",
    "kuram agency": "Kurram", "kurram": "Kurram", "khurram": "Kurram", "orakzai agency": "Orakzai", "orakzai": "Orakzai",
    "north waziristan agency": "North Waziristan", "north waziristan": "North Waziristan",
    "south waziristan agency": "South Waziristan", "south waziristan": "South Waziristan",
    "bajaur agency": "Bajaur", "bajuar agency": "Bajaur", "bajaur": "Bajaur", "khyber agency": "Khyber",
    "khyber": "Khyber", "tribal area": "Tribal Area", "trial area": "Tribal Area", "tribal areas": "Tribal Area",
    # Balochistan
    "bolan": "Kachhi", "kacchi": "Kachhi", "dara bugti": "Dera Bugti", "dukki": "Duki", "gawadar": "Gwadar",
    "gwadur": "Gwadar", "jafarabad": "Jaffarabad", "jhall magsi": "Jhal Magsi", "kallat": "Kalat", "labdela": "Lasbela",
    "lasbla": "Lasbela", "las bela": "Lasbela", "musa khail": "Musakhel", "musakhail": "Musakhel",
    "naseerabad": "Nasirabad", "pashin": "Pishin", "sibbi": "Sibi", "sohbat pur": "Sohbatpur", "turbat": "Kech",
    "killa abdullah": "Killa Abdullah", "qila abdullah": "Killa Abdullah", "killa saifullah": "Killa Saifullah",
    "qila saifullah": "Killa Saifullah", "surab": "Shaheed Sikandarabad",
    # Historical
    "hazara": "Hazara", "dir": "Dir", "kohistan": "Kohistan", "chitral": "Chitral",
}
for nm in CODE:  # every current district name is its own alias
    ALIAS.setdefault(words(nm), nm)
ALIAS_KEYS = sorted(ALIAS, key=lambda k: -len(k))
STOP = set("cum old i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx xxi xxii xxiii xxiv xxv "
           "xxvi xxvii xxviii xxix xxx xxxi xxxii xxxiii xxxiv xxxv xxxvi xxxvii xxxviii xxxix xl xli xlii xlii "
           "xxlii xl xli ill area agency full complete general vote of and parts part tehsils tehsil the frontier "
           "region attached to districts district na pp ps pk pb city protected fr upper lower birmal wana trikhel "
           "tiarzara ladha makin sarogha sarakai manmond nawagai chamarkand khar salarzai utmankhel barang jamrud "
           "landi kotal mulagore bara".split())
# Districts notified 2022-23 that the atlas (OCHA COD-AB) does not carry: mapped to the district they
# were carved from. Manual; flagged uncertain in the crosswalk.
MANUAL_ALIAS = {"murree": "Rawalpindi", "talagang": "Chakwal", "wazirabad": "Gujranwala", "kot addu": "Muzaffargarh",
                "taunsa": "Dera Ghazi Khan", "usta muhammad": "Jaffarabad", "hub": "Lasbela"}
ALIAS.update(MANUAL_ALIAS)
ALIAS_KEYS = sorted(ALIAS, key=lambda k: -len(k))

# LINEAGE: parent unit -> children carved out later. (parent, child, source).
#   aiwan  = hibasameen/aiwan-e-jamhoor scripts/historic/build_1990s_districts.py, PARENT (present-day
#            district -> its October 1993 district) and FOLD_1990/FOLD_1993 (units the 1990/1993
#            returns had not yet split out); described there as "researched, sourced".
#   manual = added here for pre-1990 units the aiwan tables do not reach. Flagged uncertain in
#            the crosswalk; each is a review item.
LINEAGE = [
    # aiwan PARENT
    ("Killa Abdullah", "Chaman", "aiwan"), ("Jhang", "Chiniot", "aiwan"), ("Chitral", "Chitral Upper", "aiwan"),
    ("Chitral", "Chitral Lower", "aiwan"), ("Loralai", "Duki", "aiwan"), ("Sibi", "Harnai", "aiwan"),
    ("Dadu", "Jamshoro", "aiwan"), ("Larkana", "Kambar Shahdad Kot", "aiwan"), ("Jacobabad", "Kashmore", "aiwan"),
    ("Kohistan", "Kohistan Upper", "aiwan"), ("Kohistan", "Kohistan Lower", "aiwan"),
    ("Kohistan", "Kolai Palas Kohistan", "aiwan"), ("East Karachi", "Korangi Karachi", "aiwan"),
    ("Sibi", "Lehri", "aiwan"), ("Hyderabad", "Matiari", "aiwan"), ("Sheikhupura", "Nankana Sahib", "aiwan"),
    ("Chagai", "Nushki", "aiwan"), ("Kalat", "Shaheed Sikandarabad", "aiwan"), ("Zhob", "Sherani", "aiwan"),
    ("Jaffarabad", "Sohbatpur", "aiwan"), ("Thatta", "Sujawal", "aiwan"), ("Hyderabad", "Tando Allahyar", "aiwan"),
    ("Hyderabad", "Tando Muhammad Khan", "aiwan"), ("Mansehra", "Tor Ghar", "aiwan"), ("Kharan", "Washuk", "aiwan"),
    # aiwan FOLD_1993
    ("Swat", "Shangla", "aiwan"), ("Kohat", "Hangu", "aiwan"), ("Dir", "Lower Dir", "aiwan"),
    ("Dir", "Upper Dir", "aiwan"), ("East Karachi", "Malir Karachi", "aiwan"),
    # aiwan FOLD_1990
    ("Tharparkar", "Mirpur Khas", "aiwan"), ("Tharparkar", "Umer Kot", "aiwan"), ("Sukkur", "Ghotki", "aiwan"),
    ("Sialkot", "Narowal", "aiwan"), ("Gujranwala", "Hafizabad", "aiwan"), ("Gujrat", "Mandi Bahauddin", "aiwan"),
    ("Sahiwal", "Pakpattan", "aiwan"), ("Multan", "Lodhran", "aiwan"), ("Abbottabad", "Haripur", "aiwan"),
    ("Swat", "Buner", "aiwan"), ("Mansehra", "Batagram", "aiwan"), ("Bannu", "Lakki Marwat", "aiwan"),
    ("D. I. Khan", "Tank", "aiwan"), ("Pishin", "Killa Abdullah", "aiwan"), ("Khuzdar", "Awaran", "aiwan"),
    ("Loralai", "Barkhan", "aiwan"), ("Loralai", "Musakhel", "aiwan"), ("Kalat", "Mastung", "aiwan"),
    ("Kachhi", "Jhal Magsi", "aiwan"), ("Jaffarabad", "Nasirabad", "aiwan"),
    # whole-unit historical names
    ("Karachi", "Central Karachi", "definition"), ("Karachi", "East Karachi", "definition"),
    ("Karachi", "South Karachi", "definition"), ("Karachi", "West Karachi", "definition"),
    ("Tribal Area", "Bajaur", "definition"), ("Tribal Area", "Khyber", "definition"),
    ("Tribal Area", "Kurram", "definition"), ("Tribal Area", "Mohmand", "definition"),
    ("Tribal Area", "North Waziristan", "definition"), ("Tribal Area", "Orakzai", "definition"),
    ("Tribal Area", "South Waziristan", "definition"),
    # manual, pre-1990 (review)
    ("Hazara", "Abbottabad", "manual"), ("Hazara", "Mansehra", "manual"), ("Mansehra", "Kohistan", "manual"),
    ("Lahore", "Kasur", "manual"), ("Multan", "Vehari", "manual"), ("Multan", "Khanewal", "manual"),
    ("Hyderabad", "Badin", "manual"), ("Rawalpindi", "Islamabad", "manual"), ("Sargodha", "Khushab", "manual"),
    ("Mianwali", "Bhakkar", "manual"), ("Muzaffargarh", "Leiah", "manual"), ("Dera Ghazi Khan", "Rajanpur", "manual"),
    ("Faisalabad", "Toba Tek Singh", "manual"), ("Sahiwal", "Okara", "manual"), ("Jhelum", "Chakwal", "manual"),
    ("Attock", "Chakwal", "manual"), ("Sukkur", "Shikarpur", "manual"),
    ("Shaheed Benazir Abad", "Naushahro Feroze", "manual"), ("Peshawar", "Charsadda", "manual"),
    ("Peshawar", "Nowshera", "manual"), ("Mardan", "Swabi", "manual"), ("Kohat", "Karak", "manual"),
    ("Swat", "Malakand", "manual"), ("Dir", "Malakand", "manual"), ("Nasirabad", "Jaffarabad", "manual"),
    ("Zhob", "Killa Saifullah", "manual"), ("Sibi", "Ziarat", "manual"), ("Sibi", "Kohlu", "manual"),
    ("Sibi", "Dera Bugti", "manual"), ("Quetta", "Chagai", "manual"),
]
CHILDREN = defaultdict(list)
for p, c, s in LINEAGE:
    CHILDREN[p].append((c, s))
for nm in atlas.loc[atlas.province_code == "PK2", "district_name"]:
    CHILDREN["Balochistan (whole province)"].append((nm, "definition"))


def compat(prov):
    """Provinces a seat's district names may come from: its own, plus ICT<->Punjab (Islamabad was carved
    from Rawalpindi, and Gallup files the Islamabad seat under Punjab in 1977-1990)."""
    return {prov, None} | ({"PK4"} if prov == "PK6" else {"PK6"} if prov == "PK4" else set())


def scan(text: str, prov: str | None):
    """Find canonical units named in a constituency name. Returns (units, aliases_used, residue)."""
    w = " " + words(text) + " "
    found, used = [], []
    for k in ALIAS_KEYS:
        pat = " " + k + " "
        while pat in w:
            tgt = ALIAS[k]
            tl = tgt if isinstance(tgt, list) else [tgt]
            if prov and any(UPROV.get(t) not in compat(prov) for t in tl):
                break  # same spelling, other province: leave it in the residue
            for t in tl:
                if t not in found:
                    found.append(t)
            used.append(k)
            w = w.replace(pat, " | ", 1)
    residue = [x for x in w.replace("|", " ").split() if x not in STOP and not x.isdigit()]
    return found, used, residue


def expand(unit: str, named: set, force: bool):
    """Unit plus every descendant not separately named this election x assembly."""
    out, srcs, seen = [], set(), set()

    def walk(u):
        if u in seen:
            return
        seen.add(u)
        if u in CODE:
            out.append(CODE[u])
        for c, s in CHILDREN.get(u, []):
            if force or c not in named:
                if c not in seen:
                    srcs.add(s)
                walk(c)

    walk(unit)
    return out, srcs


class UF:
    def __init__(self):
        self.p = {}

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


# ----------------------------------------------------------------------------------------------
# Party classification
# ----------------------------------------------------------------------------------------------
GROUPS = ["ppp", "pda", "pmln", "iji", "pmlq", "pmlf", "pml_other", "pti", "mqm", "anp", "ji", "deobandi",
          "barelvi", "mma", "other_religious", "pna", "independent", "other"]
EXACT = {
    "ppp": ["PPP", "Pakistan Peoples Party Parliamentarians", "Pakistan Peoples Party", "PPPP"],
    "pda": ["PDA", "PDA`"],
    "pmln": ["PML-N", "Pakistan Muslim League (Nawaz)", "PML(N)", "PMLN"],
    "iji": ["IJI"],
    "pmlf": ["Pakistan Muslim League (Functional)", "PML-F", "PML (F)", "PML(F)", "Pakistan Muslim League (F)",
             "GDA", "Grand Democratic Alliance"],
    "pti": ["Pakistan Tehreek-e-Insaf", "PTI", "IND (PTI)"],
    "mqm": ["Muttahida Qaumi Movement", "Muttahida Qaumi Movement Pakistan", "MQM", "MQM-P", "HPG",
            "Haq Parast Group"],
    "anp": ["Awami National Party", "ANP", "NAP-W"],
    "ji": ["Jamaat-e-Islami", "JI", "JI-P", "JIP", "Pakistan Islamic Front", "PIF"],
    "deobandi": ["JUI-F", "Jamiat Ulema-e Islam (Fazl)", "JUI-S", "Jamiat Ulama-e-Islam (Sami)", "JUI-N", "JUI-NI",
                 "Jamiat Ulama-e-Islam Nazryati Pakistan", "JUI-W.P", "JUI-H", "JUI (Hazarvi)", "JUI-D", "JUI - D",
                 "JUI", "JUIP", "MDM", "MUTAHIDA DEENI MAHAZ", "Muttahida Deeni Mahaz", "Pakistan Rah-e-Haq Party",
                 "PRHP", "PRP"],
    "barelvi": ["TLP", "Tehreek-e-Labbaik Pakistan", "Tehreek-e-Labbaik Islam", "TLI", "JUP", "JUP (Noorani)",
                "JUP-N", "JUP(F)", "JUP-Niazi", "Jamiat Ulema-e-Pakistan (Noorani)", "Jamiat Ulama-e-Pakistan (Noorani)",
                "Jamiat Ulama-e-Pakistan (Niazi)", "MJUP", "Sunni Tehreek", "Pakistan Sunni Tehreek",
                "Sunni Ittehad Council", "SIC", "Nizam-e-Mustafa Party"],
    "mma": ["Muttahidda Majlis-e-Amal Pakistan", "MMA", "Muttahida Majlis-e-Amal"],
    "other_religious": ["PAT", "Pakistan Awami Tehreek", "MWM", "MWMP", "Majlis-e-Wahdat-e-Muslimeen Pakistan",
                        "Islami Tehreek Pakistan", "TNFJ", "Pakistan Shia Political Party", "Allah-o-Akbar Tehreek",
                        "PMML", "Jamat Ahle-Hadith Pakistan (Elahi Zaheer)", "MJAHP", "JAHP", "Islami Jamhoori Mahaz"],
    "pna": ["PNA"],
    "independent": ["IND", "Independent", "Independents", "Indpendent", "Indepdnent"],
}
SECT = {"deobandi": "deobandi", "barelvi": "barelvi", "ji": "jamaat-e-islami", "mma": "alliance (JUI-F, JI, JUP, "
        "MJAH, ITP; 2002 and 2018)", "other_religious": "see note"}
NOTE = {
    "PDA": "PPP-led alliance, 1990", "IJI": "PML-led alliance incl. JI, 1988 and 1990",
    "PNA": "nine-party opposition alliance incl. JI, JUI, JUP, PML, TI; 1977 only",
    "IND (PTI)": "Gallup label for PTI-backed independents, 2024",
    "NAP-W": "National Awami Party (Wali), 1970; ANP's predecessor",
    "GDA": "Grand Democratic Alliance, led by Pir Pagaro's PML-F", "Grand Democratic Alliance": "led by PML-F",
    "Pakistan Islamic Front": "Jamaat-e-Islami's 1993 electoral front", "PIF": "Jamaat-e-Islami's 1993 front",
    "MDM": "Muttahida Deeni Mahaz, JUI-S-led Deobandi alliance (2013)", "MUTAHIDA DEENI MAHAZ": "JUI-S-led alliance",
    "Muttahida Deeni Mahaz": "JUI-S-led alliance",
    "Pakistan Rah-e-Haq Party": "Deobandi (ASWJ-linked)", "PRHP": "Deobandi (ASWJ-linked)",
    "PRP": "aiwan 2024 label; same candidates Gallup labels PRHP (Rah-e-Haq)",
    "JUI-W.P": "JUI (West Pakistan), 1970", "MJUP": "Markazi Jamiat Ulema-e-Pakistan, 1970",
    "PAT": "Pakistan Awami Tehreek (Minhaj-ul-Quran); not counted as barelvi_parties",
    "Pakistan Awami Tehreek": "Minhaj-ul-Quran; not counted as barelvi_parties",
    "MWM": "Shia", "MWMP": "Shia", "Majlis-e-Wahdat-e-Muslimeen Pakistan": "Shia", "Islami Tehreek Pakistan": "Shia",
    "TNFJ": "Shia", "Pakistan Shia Political Party": "Shia", "Allah-o-Akbar Tehreek": "Ahl-e-Hadith (MML), 2018",
    "PMML": "Pakistan Markazi Muslim League, Ahl-e-Hadith, 2024; not a PML faction",
    "Jamat Ahle-Hadith Pakistan (Elahi Zaheer)": "Ahl-e-Hadith", "MJAHP": "Markazi Jamiat Ahl-e-Hadith",
    "JAHP": "Jamiat Ahl-e-Hadith",
    "Islami Jamhoori Mahaz": "religious front; sect not established here, left in other_religious",
    "HUI-F": "possibly a typo for JUI-F; not reclassified", "ju": "unidentified; not reclassified",
}
EXACT_KEY = {}
for g, labs in EXACT.items():
    for lab in labs:
        EXACT_KEY[key(lab)] = g


def classify(label, year):
    if label is None or (isinstance(label, float) and np.isnan(label)) or str(label).strip() == "":
        return ("nonparty" if year == 1985 else "other"), "blank"
    lab = str(label).strip()
    k = key(lab)
    if re.fullmatch(r"pml-?\s*\(?q\)?|pmlq|pml q|pakistan muslim league\s*\(q(aid-e-azam|a)?\)|pakistan mulim league\(qa\)",
                    lab.lower()):
        return ("pmlq" if year >= 2002 else "pml_other"), ("regex" if year >= 2002 else "PML-Q before 2002 = Qayyum/other faction")
    if k in EXACT_KEY:
        return EXACT_KEY[k], "exact"
    low = lab.lower()
    if "muslim league" in low or re.match(r"^(a?pml|aml|apml)\b", low):
        if "markazi" in low:
            return "other_religious", "regex"
        return "pml_other", "regex: Muslim League variant"
    return "other", "default"


# ----------------------------------------------------------------------------------------------
# Title tokens
# ----------------------------------------------------------------------------------------------
TOKENS = {
    "pir": r"pir|peer",
    "pirzada": r"pirzada|peerzada|pirzado",
    "makhdoom": r"makhdoom|makhdum|makhdom|makhdoomzada|makhdumzada",
    "sahibzada": r"sahibzada|sahibzadi|sahibzadah|sahabzada|sahebzada|sahibzado",
    "diwan": r"diwan|dewan|deewan",
    "sajjada": r"sajjada|sajjadah|sajjada nashin|sajjada nasheen",
    "gaddi_nashin": r"gaddi nashin|gadi nashin|gaddi nasheen|gaddinashin",
    "gilani": r"gilani|gillani|geelani|jilani|jillani|jeelani|jellani",
    "qureshi": r"qureshi|qureshy|quraishi|qurashi|qureishi|kureshi|qureshe",
    "shah": r"shah",
    "syed": r"syed|sayed|sayyed|sayyid|syeda|sayeda|sayyida|seyyed|syyed",
    "bukhari": r"bukhari|bokhari",
    "khawaja": r"khawaja|khwaja|khuwaja|khawja|khowaja|khwajah",
}
TOK_RE = {t: re.compile(r"(?:^| )(?:" + p + r")(?: |$)") for t, p in TOKENS.items()}
# Pirzada added 31 October 2026 (Rauf: "pirzada is a title").
STRICT = ["pir", "pirzada", "makhdoom", "sahibzada", "diwan", "sajjada", "gaddi_nashin"]


def title_flags(name):
    w = words(name) if isinstance(name, str) else ""
    return {f"tok_{t}": int(bool(w) and bool(r.search(w))) for t, r in TOK_RE.items()}


# ----------------------------------------------------------------------------------------------
# Loaders -> candidate rows and constituency rows in one shape
# ----------------------------------------------------------------------------------------------
def nanum(s):
    return pd.to_numeric(s, errors="coerce")


def na_num(s):
    m = re.search(r"(\d+)", str(s))
    return int(m.group(1)) if m else None


gallup = pd.read_csv(F_GALLUP, encoding="utf-8-sig", low_memory=False)
gallup["Votes"] = nanum(gallup["Votes"])
GALLUP_PROV = {(int(r.Year), r.NA): PROVINCE.get(words(r.Province)) for r in
               gallup.drop_duplicates(["Year", "NA"]).itertuples()}


def load_gallup(year):
    g = gallup[gallup.Year == year].copy()
    cand = pd.DataFrame({
        "year": year, "assembly": "national", "constituency_number": g.NA, "candidate_name": g["Candidate Name"],
        "party_raw": g.Party, "votes": g.Votes, "source": "gallup"})
    agg = g.groupby("NA").agg(rv=("Registered Voters", "max"), rej=("Rejected Votes", "max"),
                              to=("Turnout N", "max"), nrv=("Registered Voters", "count"), prov=("Province", "first"),
                              dist=("District", "first"))
    cons = pd.DataFrame({
        "year": year, "assembly": "national", "constituency_number": agg.index,
        "registered": agg.rv.values, "rejected": agg.rej.values, "turnout_src": agg.to.values / 100,
        "province": [PROVINCE.get(words(p)) for p in agg.prov], "gallup_district": agg.dist.values})
    check(f"Gallup {year}: one registered-voter value per seat", "integrity",
          f"{int((agg.nrv > 1).sum())} seats with >1", "0", (agg.nrv <= 1).all(), hard=True)
    return cand, cons


cook = pd.read_csv(F_COOK, low_memory=False)
cook = cook[cook.election_type == "General Election"].copy()
cook["year"] = cook.election_date.str[:4].astype(int)


def load_cookman(year, assembly):
    c = cook[(cook.year == year) & (cook.assembly == ("National" if assembly == "national" else "Provincial"))]
    cand = pd.DataFrame({
        "year": year, "assembly": assembly, "constituency_number": c.constituency_number,
        "candidate_name": c.candidate_name, "party_raw": c.candidate_party, "votes": nanum(c.candidate_votes),
        "won_src": c.outcome.eq("Win"), "contest_status": c.contest_status, "source": "cookman",
        "election_date": c.election_date})
    u = c.drop_duplicates("constituency_number")
    cons = pd.DataFrame({
        "year": year, "assembly": assembly, "constituency_number": u.constituency_number,
        "constituency_name": u.constituency_name, "registered": nanum(u.voter_reg).values,
        "rejected": nanum(u.votes_disq).values, "valid_src": nanum(u.validated_votes).values,
        "province": [PROVINCE.get(words(p)) for p in u.province]})
    return cand, cons


def load_aiwan_names(year):
    d = pd.read_csv(F_A_CONST[year])
    return dict(zip(d.na, d.constituency_name))


def load_1985():
    c = pd.read_csv(F_A_CAND[1985])
    cand = pd.DataFrame({"year": 1985, "assembly": "national", "constituency_number": c.na, "candidate_name": c.candidate_name,
                         "party_raw": c.party, "votes": nanum(c.votes), "won_src": c["rank"].eq(1),
                         "source": "aiwan_electionpakistani"})
    cn = load_aiwan_names(1985)
    seats = sorted(set(c.na), key=na_num)
    cons = pd.DataFrame({"year": 1985, "assembly": "national", "constituency_number": seats,
                         "constituency_name": [cn.get(s) for s in seats],
                         # ElectionPakistani's 1985 numbering differs from 1988-97 (aiwan
                         # na_1985_to_207map.csv), so no province is borrowed: names are scanned unrestricted
                         "province": None})
    return cand, cons


def load_2024():
    c = pd.read_csv(F_A_CAND[2024])
    cand = pd.DataFrame({"year": 2024, "assembly": "national", "constituency_number": c.na,
                         "candidate_name": c.candidate_name, "party_raw": c.party, "votes": nanum(c.votes),
                         "won_src": c["rank"].eq(1), "source": "aiwan_electionpakistani", "election_date": "2024-02-08"})
    x = pd.read_excel(F_CSSR, header=None)
    hdr = x.index[x[1].astype(str).str.contains("NA Constituency", na=False)][0]
    x = x.iloc[hdr + 1:].copy()
    x = x[x[1].astype(str).str.match(r"\s*NA\s*-?\s*\d+")]
    x["na"] = ["NA-" + str(na_num(s)) for s in x[1]]
    cons = pd.DataFrame({
        "year": 2024, "assembly": "national", "constituency_number": x.na.values,
        "cssr_name": x[1].astype(str).str.replace(r"^\s*NA\s*-?\s*\d+\s*-?\s*", "", regex=True).values,
        "registered": nanum(x[3]).values, "votes_cast": nanum(x[6]).values, "rejected": nanum(x[11]).values,
        "cssr_winner_votes": nanum(x[9]).values, "cssr_runnerup_votes": nanum(x[10]).values,
        "turnout_src": nanum(x[12]).values / 100, "province": [PROVINCE.get(words(p)) for p in x[0]],
        "cssr_district": x[2].values})
    check("CSSR Form-47 2024: seats", "coverage", len(cons), "266", len(cons) == 266, hard=False)
    # PTI backing from Gallup's IND (PTI) label, matched by name within the seat
    g = gallup[(gallup.Year == 2024) & (gallup.Party == "IND (PTI)")]
    cand["pti_backed"] = 0
    cand["pti_match"] = ""
    hits, miss = 0, []
    for na, gname, gvotes in g[["NA", "Candidate Name", "Votes"]].values:
        pool = cand[(cand.constituency_number == na) & (cand.party_raw == "Independent")]
        if pool.empty:
            miss.append(na)
            continue
        sc = pool.candidate_name.map(lambda n: SequenceMatcher(None, words(n), words(gname)).ratio())
        vd = (pool.votes - gvotes).abs() / max(gvotes if gvotes == gvotes else 0, 1)
        best = sc.idxmax()
        if sc[best] >= 0.6 or (vd.min() <= 0.02 and (vd <= 0.02).sum() == 1):
            i = best if sc[best] >= 0.6 else vd.idxmin()
            cand.loc[i, "pti_backed"] = 1
            cand.loc[i, "pti_match"] = f"name {sc[i]:.2f}" if sc[i] >= 0.6 else f"votes within 2% (name {sc[i]:.2f})"
            hits += 1
        else:
            miss.append(na)
    check("2024: Gallup IND (PTI) rows matched to an aiwan independent", "integrity", f"{hits} of {len(g)}",
          "all", hits == len(g), hard=False, note=("unmatched seats: " + ", ".join(miss[:20])) if miss else "")
    form47_roles(cand, cons)
    return cand, cons


def form47_roles(cand, cons):
    """The Form-47 result is the 2024 result of record (Rauf, 31 October 2026: "form 47 is verified so use that as
    an actual and then the new results as the post change results"). Form 47 names the winner and runner-up and
    their votes: aiwan-e-jamhoor's extraction of the scanned forms (254 seats, names and votes) and CSSR's
    compilation (266 seats, votes only). Each is located among the seat's candidates of the revised count
    (ElectionPakistani): by name where aiwan has the form, else by the nearest revised vote total to CSSR's figure.
    Sets won_src to the Form-47 winner, and adds won_revised (first in the revised count), form47_role and
    votes_form47. Nothing is imputed for the other candidates: only the top two have Form-47 votes."""
    f47 = pd.read_csv(F_A_F47).set_index("na")
    # Where a reading of the ECP's own scanned form (form47/spot_check.csv, 31 Oct 2026) contradicts aiwan's
    # extraction, the form wins. Today that is NA-5's runner-up: aiwan took the third-placed candidate (Najmuddin
    # Khan, 37,615); the form's runner-up is Sahibzada Tariqullah (JI), 48,246, as CSSR also has it.
    sc = HERE / "form47" / "spot_check.csv"
    if sc.exists():
        s = pd.read_csv(sc, dtype=str)
        s = s[s.scan_vs_aiwan.eq("no")]
        for _, r in s.iterrows():
            col = {"winner_name": "winner_name", "winner_votes": "winner_votes", "runner_up_name": "runnerup_name",
                   "runner_up_votes": "runnerup_votes"}.get(r.field)
            if col is None or r.seat not in f47.index:
                continue
            val = r.scan_value
            if col.endswith("_name"):
                m = re.search(r"\(([^)]+)\)", val)
                val = m.group(1) if m else val
            else:
                val = float(val)
            f47.at[r.seat, col] = val
            print(f"  Form 47 {r.seat} {r.field}: aiwan {r.aiwan_value!r} -> scan {val!r} ({r.source_document})")
    cs = cons.set_index("constituency_number")
    cand["won_revised"] = cand.won_src.astype(bool)
    cand["form47_role"] = ""
    cand["votes_form47"] = np.nan
    cand["form47_match"] = ""
    found, weak = {"winner": 0, "runner_up": 0}, []
    for na, pool in cand.groupby("constituency_number"):
        for role, ncol, vcol, ccol in (("winner", "winner_name", "winner_votes", "cssr_winner_votes"),
                                       ("runner_up", "runnerup_name", "runnerup_votes", "cssr_runnerup_votes")):
            pool_left = pool[cand.loc[pool.index, "form47_role"] == ""]
            if na in f47.index and isinstance(f47.at[na, ncol], str):
                v47 = f47.at[na, vcol]
                # Whole-string similarity fails here ("Ali Muhammad" is nearer "Zar Muhammad" than "Ali Muhammad
                # Khan"), so: the share of the form's name tokens found in the candidate's name, plus how near the
                # revised votes are to the form's (1 when equal, 0 at 5% apart).
                nm = name_tokens(f47.at[na, ncol])
                nsc = pool_left.candidate_name.map(lambda n: name_score(f47.at[na, ncol], nm, n))
                vsc = (1 - 20 * (pool_left.votes - v47).abs() / v47).clip(lower=0).fillna(0)
                sc = nsc + 0.5 * vsc  # the name leads; the votes break near-ties
                i = sc.idxmax()
                how = f"aiwan Form 47 name {nsc[i]:.2f} + votes {vsc[i]:.2f}"
                if nsc[i] < 0.5 or sc[i] < 0.75:
                    weak.append(f"{na} {role} ({f47.at[na, ncol]} ~ {pool_left.at[i, 'candidate_name']}, name "
                                f"{nsc[i]:.2f}, votes {vsc[i]:.2f})")
            elif na in cs.index and cs.at[na, ccol] == cs.at[na, ccol]:
                v47 = cs.at[na, ccol]
                gap = (pool_left.votes - v47).abs()
                i = gap.idxmin()
                how = f"CSSR Form 47 votes, nearest revised total (gap {int(gap[i])})"
                if gap[i] > 0.02 * v47:
                    weak.append(f"{na} {role} (CSSR votes, gap {int(gap[i])})")
            else:
                continue
            cand.loc[i, ["form47_role", "votes_form47", "form47_match"]] = [role, v47, how]
            found[role] += 1
    # Seats with Form-47 figures in either source; NA-8 Bajaur has none in both (polling there was postponed),
    # so its winner stays the revised count's, and form47_match says so.
    has47 = {na for na in cs.index if (na in f47.index and isinstance(f47.at[na, "winner_name"], str))
             or cs.at[na, "cssr_winner_votes"] == cs.at[na, "cssr_winner_votes"]}
    with47 = cand.constituency_number.isin(has47)
    cand.loc[with47, "won_src"] = cand.loc[with47, "form47_role"].eq("winner")
    cand.loc[~with47 & cand.won_revised, "form47_match"] = "no Form-47 figures for this seat; winner from the revised count"
    check("2024: Form-47 winner located in every seat with Form-47 figures", "coverage",
          f"{found['winner']} of {len(has47)} ({len(cs) - len(has47)} seat without: "
          f"{', '.join(sorted(set(cs.index) - has47))})", str(len(has47)), found["winner"] == len(has47), hard=True)
    check("2024: Form-47 runner-up located", "coverage", f"{found['runner_up']} of {len(has47)}", str(len(has47)),
          found["runner_up"] == len(has47), hard=False)
    wins = cand[cand.constituency_number.isin(cs.index)].groupby("constituency_number").won_src.sum()
    check("2024: exactly one winner per seat after the Form-47 roles", "integrity", f"{int((wins != 1).sum())} seats",
          "0", bool((wins == 1).all()), hard=True)
    check("2024: Form-47 roles located with a weak name or vote match", "integrity", f"{len(weak)}", "0",
          not weak, hard=False, note="; ".join(weak[:12]))
    both = f47.index.intersection(cs.index)
    agree = int((f47.loc[both, "winner_votes"] == cs.loc[both, "cssr_winner_votes"]).sum())
    check("2024: aiwan Form-47 winner votes equal CSSR's", "cross-source", f"{agree} of {len(both)}", str(len(both)),
          agree / len(both) > 0.95, hard=False)
    rev = sorted(set(cand.loc[cand.form47_role.eq("winner") & ~cand.won_revised, "constituency_number"]), key=na_num)
    known = ["NA-79", "NA-81", "NA-154", "NA-251", "NA-261"]
    check("2024: seats whose Form-47 winner is not first in the revised count equal aiwan's five reversals",
          "cross-source", ", ".join(rev), ", ".join(known) + " (aiwan's SOURCES.md)", rev == known, hard=True)


HONORIFIC = {"s", "o", "d", "w", "son", "of", "dr", "mr", "ch", "chaudhry", "chaudhary", "chaudhri", "haji",
             "maulana", "mufti", "mian", "malik", "mir", "syed", "sayed", "rana", "sardar", "nawabzada", "engineer",
             "engr", "khan", "muhammad", "mohammad", "md"}


def name_tokens(n):
    """Distinctive tokens of a name: words of 3+ letters with honorifics and very common names dropped, and
    'ud din' style particles joined to the next word ("azeem ud din" -> "azeem uddin")."""
    w = name_join(n) if isinstance(n, str) else ""
    toks = [t for t in w.split() if len(t) >= 3]
    return [t for t in toks if t not in HONORIFIC] or toks  # "Mian Khan" is all honorific and common name


def name_score(form_name, form_tokens, cand_name):
    """Token cover of the form's distinctive tokens among all the candidate's tokens, or 1 when the two names
    are the same once spaces and punctuation go ("Sana Ullah" = "Sanaullah")."""
    if not isinstance(cand_name, str):
        return 0.0
    if key(form_name) and SequenceMatcher(None, key(form_name), key(cand_name)).ratio() >= 0.9:
        return 1.0
    return token_cover(form_tokens, [t for t in name_join(cand_name).split() if len(t) >= 3])


def name_join(n):
    """words(n) with 'ud din' style particles and a detached 'ullah'/'uddin' joined into one word."""
    w = re.sub(r"\b(ud|ul|ur|us|un)\s+", r"\1", words(n))
    return re.sub(r"\s+(ullah|uddin)\b", r"\1", w)


def token_cover(a, b):
    """Share of the tokens of a with a close match (SequenceMatcher >= 0.8) among the tokens of b."""
    if not a or not b:
        return 0.0
    return sum(any(SequenceMatcher(None, x, y).ratio() >= 0.8 for y in b) for x in a) / len(a)


# ----------------------------------------------------------------------------------------------
# Assemble
# ----------------------------------------------------------------------------------------------
print("loading sources")
CANDS, CONS = [], []
NAME_SRC = {}
for y in (1970, 1977, 1988, 1990):
    ca, co = load_gallup(y)
    ca["election_date"] = {1970: "1970-12-07", 1977: "1977-03-07", 1988: "1988-11-16", 1990: "1990-10-24"}[y]
    if y == 1970:
        co["constituency_name"] = co.gallup_district
        NAME_SRC[y] = "gallup District column (no constituency names in source)"
    else:
        an = load_aiwan_names(y)
        co["constituency_name"] = co.constituency_number.map(an)
        NAME_SRC[y] = "aiwan-e-jamhoor constituency_name (ElectionPakistani / NA roster), joined on seat number"
        miss = co.constituency_name.isna()
        co.loc[miss, "constituency_name"] = co.loc[miss, "gallup_district"]
        check(f"{y}: seat names from aiwan joined on seat number", "coverage", f"{int((~miss).sum())} of {len(co)}",
              "all", not miss.any(), hard=False, note="fallback: Gallup District column")
    CANDS.append(ca)
    CONS.append(co)
ca, co = load_1985()
ca["election_date"] = "1985-02-25"
NAME_SRC[1985] = "aiwan-e-jamhoor constituency_name"
CANDS.append(ca)
CONS.append(co)
for y in (1993, 1997, 2002, 2008, 2013, 2018):
    ca, co = load_cookman(y, "national")
    CANDS.append(ca)
    CONS.append(co)
for y in (2008, 2013, 2018):
    ca, co = load_cookman(y, "provincial")
    CANDS.append(ca)
    CONS.append(co)
ca, co = load_2024()
d24 = pd.read_csv(F_A_2024D)
co["constituency_name"] = co.constituency_number.map(dict(zip(d24.na, d24.constituency_name)))
co["mapping_name"] = co.constituency_number.map(dict(zip(d24.na, d24.districts.str.replace(";", " cum ", regex=False))))
CANDS.append(ca)
CONS.append(co)

cand = pd.concat(CANDS, ignore_index=True)
cons = pd.concat(CONS, ignore_index=True)
cons["seat"] = cons.year.astype(str) + "|" + cons.assembly + "|" + cons.constituency_number
cand["seat"] = cand.year.astype(str) + "|" + cand.assembly + "|" + cand.constituency_number
check("every candidate row belongs to a listed constituency", "integrity",
      f"{int((~cand.seat.isin(cons.seat)).sum())} orphan rows", "0", cand.seat.isin(cons.seat).all())
check("one row per constituency", "integrity", f"{int(cons.seat.duplicated().sum())} duplicates", "0",
      not cons.seat.duplicated().any())

# Province for seats whose source lacks it (1977 aiwan names; Gallup gives province by seat)
miss = cons.province.isna()
cons.loc[miss, "province"] = [GALLUP_PROV.get((r.year, r.constituency_number)) for r in cons[miss].itertuples()]

# Names used for district mapping. FATA seats named only "Tribal Area N" borrow an agency name:
# 2008/2013 from the 2002 name of the same seat (same 2002 delimitation, same ECP source);
# 2018 from the district label in aiwan's 2018 delimitation layer.
cons["mapping_name"] = cons.get("mapping_name").fillna(cons.constituency_name) if "mapping_name" in cons else cons.constituency_name
cons["name_borrowed"] = ""
n2002 = dict(cons[(cons.year == 2002) & (cons.assembly == "national")][["constituency_number", "constituency_name"]].values)
l2018 = {f["properties"]["na"]: f["properties"]["dist"] for f in
         json.load(open(F_A_2018, encoding="utf-8"))["features"]}
for i, r in cons.iterrows():
    if r.assembly == "national" and re.fullmatch(r"(?i)tribal area\s*[-:]?\s*([0-9]+|[ivxl]+)", str(r.constituency_name).strip()):
        if r.year in (2008, 2013) and r.constituency_number in n2002:
            cons.at[i, "mapping_name"] = n2002[r.constituency_number]
            cons.at[i, "name_borrowed"] = "2002 name of the same seat (Cookman)"
        elif r.year == 2018 and r.constituency_number in l2018:
            cons.at[i, "mapping_name"] = l2018[r.constituency_number].replace("/", " cum ")
            cons.at[i, "name_borrowed"] = "aiwan 2018 delimitation layer `dist`"

# ---------------- district mapping
print("mapping constituencies to districts")
FR_RE = re.compile(r"(?i)tribal areas? (attached to|of) |\bFR\b")
xw_rows = []
for (y, asm), grp in cons.groupby(["year", "assembly"]):
    scans = {}
    named = set()
    for r in grp.itertuples():
        units, used, residue = scan(r.mapping_name if isinstance(r.mapping_name, str) else "", r.province)
        fuzzy = []
        if residue:  # fuzzy fallback on leftover words
            for wd in list(residue):
                hit = get_close_matches(wd, [k for k in ALIAS_KEYS if " " not in k and len(k) > 4], n=1, cutoff=0.88)
                if hit and len(wd) > 4:
                    t = ALIAS[hit[0]]
                    for tt in (t if isinstance(t, list) else [t]):
                        if UPROV.get(tt) in compat(r.province) and tt not in units:
                            units.append(tt)
                            fuzzy.append(f"{wd}->{hit[0]}")
                    residue.remove(wd)
        scans[r.seat] = (units, used, residue, fuzzy)
        named.update(units)
    # Seats the primary source lacks (ECP scrape gaps) still occupy their districts: their Gallup
    # District names join the named set so a neighbouring parent is not stretched over them.
    extra = []
    if asm == "national" and 1993 <= y <= 2018:
        gy = gallup[gallup.Year == y]
        for na_, dist_, prov_ in gy.drop_duplicates("NA")[["NA", "District", "Province"]].values:
            if na_ not in set(grp.constituency_number):
                u_, _, _ = scan(dist_, PROVINCE.get(words(prov_)))
                named.update(u_)
                extra.append(f"{na_} {dist_}")
    if extra:
        check(f"{y} {asm}: seats absent from the primary source (their districts held out of parents)",
              "coverage", len(extra), "0", True, hard=False, note="; ".join(extra))
    uf = UF()
    seat_codes = {}
    for r in grp.itertuples():
        units, used, residue, fuzzy = scans[r.seat]
        mname = r.mapping_name if isinstance(r.mapping_name, str) else ""
        old = bool(re.search(r"(?i)\bold\b", mname))
        codes, srcs, methods, unc, notes = [], set(), [], 0, []
        if y <= 1977 and r.province == "PK2":
            units = ["Balochistan (whole province)"]
            methods.append("province_group_pre1985")
            unc = 1
            notes.append("1970/1977 Balochistan seats named only by division-sized units")
        for u in units:
            cs, ss = expand(u, named - {u}, force=(u == "Balochistan (whole province)"))
            codes += [c for c in cs if c not in codes]
            srcs |= ss
        if units and all(u in CODE for u in units) and not srcs:
            methods.append("exact" if all(isinstance(ALIAS[k], str) and words(ALIAS[k]) == k for k in used) else "alias")
        if srcs - {"manual", "definition"} or "definition" in srcs:
            methods.append("lineage")
        if "manual" in srcs:
            methods.append("manual_lineage")
            unc = 1
        if any(k in MANUAL_ALIAS for k in used):
            methods.append("manual_alias")
            unc = 1
            notes.append("district notified 2022-23, not in the atlas: mapped to its parent")
        if fuzzy:
            methods.append("fuzzy")
            unc = 1
            notes.append("fuzzy: " + "; ".join(fuzzy))
        if old:
            notes.append("'Old' = district as of the 2002 delimitation")
        if "Tribal Area" in units:
            unc = 1
            notes.append("generic tribal-area seat: all seven former agencies")
        if FR_RE.search(mname):
            methods.append("fr_named_districts")
            unc = 1
            notes.append("Frontier Regions seat: districts the FR strips were attached to")
        if r.name_borrowed:
            methods.append("borrowed_name")
            unc = 1
            notes.append("agency name from " + r.name_borrowed)
        if residue:
            notes.append("unparsed: " + " ".join(residue))
        if not codes:
            methods = ["unmapped"]
            unc = 1
        badprov = [c for c in codes if r.province and c[:3] not in compat(r.province)]
        is_fr = bool(FR_RE.search(mname))
        if not is_fr:  # a Frontier Regions seat is kept as its own unit (FR:...) so one small seat does
            seat_codes[r.seat] = codes  # not fuse six districts for a whole election
            for c in codes:
                uf.u(codes[0], c)
        xw_rows.append({"year": y, "assembly": asm, "constituency_number": r.constituency_number,
                        "constituency_name": r.constituency_name, "name_used_for_mapping": mname,
                        "province_code": r.province, "units_named": ";".join(units),
                        "district_codes": "+".join(sorted(codes)),
                        "district_names": "; ".join(NAME[c] for c in sorted(codes)),
                        "method": "+".join(dict.fromkeys(methods)) or "exact", "uncertain": unc,
                        "lineage_sources": ";".join(sorted(srcs)), "note": " | ".join(notes),
                        "_badprov": ",".join(badprov), "seat": r.seat})
    comp = defaultdict(set)
    for codes in seat_codes.values():
        for c in codes:
            comp[uf.f(c)].add(c)
    gid = {c: "+".join(sorted(s)) for s in comp.values() for c in s}
    for row in xw_rows:
        if row["year"] == y and row["assembly"] == asm:
            cs = row["district_codes"].split("+") if row["district_codes"] else []
            if cs and FR_RE.search(row["name_used_for_mapping"]):
                row["district_group"] = "FR:" + row["district_codes"]
            else:
                row["district_group"] = gid[cs[0]] if cs else ""
            row["group_merged"] = int(bool(cs) and row["district_group"] != row["district_codes"])

xw = pd.DataFrame(xw_rows)
bad = xw[xw._badprov != ""]
check("mapped districts lie in the constituency's province", "integrity", f"{len(bad)} seats off-province",
      "0", bad.empty, note="; ".join((bad.seat + ":" + bad._badprov).head(10)))
valid = set(atlas.district_code)
allc = {c for s in xw.district_codes for c in s.split("+") if c}
check("every crosswalk code is an atlas district code", "integrity", f"{len(allc - valid)} unknown", "0",
      allc <= valid)
for (y, asm), g in xw.groupby(["year", "assembly"]):
    unm = g[g.method == "unmapped"]
    check(f"{y} {asm}: constituencies mapped", "coverage", f"{len(g) - len(unm)} of {len(g)}",
          "all mapped or listed unmapped", True, note=("unmapped: " + ", ".join(unm.constituency_number)) if len(unm) else "")
    grp_codes = [set(s.split("+")) for s in g.district_group.unique() if s and not s.startswith("FR:")]
    flat = [c for s in grp_codes for c in s]
    check(f"{y} {asm}: district groups partition the districts", "integrity",
          f"{len(flat) - len(set(flat))} codes in two groups", "0", len(flat) == len(set(flat)))
    if asm == "national":
        miss = sorted(NA_SCOPE - set(flat))
        check(f"{y} NA: districts covered by some seat", "coverage", f"{len(NA_SCOPE) - len(miss)} of {len(NA_SCOPE)}",
              f"{len(NA_SCOPE)} (excl. AJK, GB)", not miss, hard=False,
              note=("not covered: " + ", ".join(NAME[c] for c in miss)) if miss else "")
    res = g[g.note.str.contains("unparsed", na=False)]
    if len(res):
        check(f"{y} {asm}: name residue after parsing (review)", "review", f"{len(res)} seats", "0", False, hard=False,
              note="; ".join((res.constituency_number + ": " + res.note.str.extract(r"unparsed: ([^|]*)")[0].fillna("")).head(15)))

# cross-check 1990/1993/1997 against aiwan's own district units (their 'mods')
a90 = json.load(open(F_A_1990S, encoding="utf-8"))
for y in ("1990", "1993", "1997"):
    sub = xw[(xw.year == int(y)) & (xw.assembly == "national")]
    mine = {frozenset(s.split("+")) for s in sub.district_group.unique() if s}
    mod_sets = [frozenset(CODE[m] for m in v["mods"] if m in CODE) for v in a90[y].values() if v.get("seats")]
    contained = sum(any(ms <= g for g in mine) for ms in mod_sets)
    check(f"{y} NA: each aiwan 1990s district unit lies inside one of our groups", "cross-source",
          f"{contained} of {len(mod_sets)}", "all", contained == len(mod_sets), hard=False,
          note="ours are coarser where seats cross district lines (union-find)")

cons = cons.merge(xw[["seat", "district_codes", "district_group", "method", "uncertain"]], on="seat", how="left")
cand = cand.merge(xw[["seat", "district_group"]], on="seat", how="left")
cand = cand.merge(cons[["seat", "constituency_name", "province"]], on="seat", how="left")

# ---------------- candidates: classify, rank, winners
print("candidates")
cand["party_group"], cand["party_rule"] = zip(*[classify(p, y) for p, y in zip(cand.party_raw, cand.year)])
if "pti_backed" in cand:
    cand["pti_backed"] = cand.pti_backed.fillna(0).astype(int)
    cand.loc[cand.pti_backed.eq(1), "party_group"] = "pti"
    cand.loc[cand.pti_backed.eq(1), "party_rule"] = "PTI-backed independent (Gallup IND (PTI) match)"
cand["rank"] = cand.groupby("seat").votes.rank(ascending=False, method="min")
seat_valid = cand.groupby("seat").votes.sum(min_count=1)
cand["vote_share"] = cand.votes / cand.seat.map(seat_valid)
ncand = cand.groupby("seat").size()
nvot = cand.groupby("seat").votes.count()
# winner: the source's own outcome flag where it has one, else top votes; a lone candidate with no
# vote count is the unopposed winner
has_flag = cand.won_src.notna() & cand.source.isin(["cookman", "aiwan_electionpakistani"])
cand["won"] = np.where(has_flag, cand.won_src.fillna(False).astype(bool), cand["rank"].eq(1))
lone = cand.seat.map(ncand).eq(1) & cand.votes.isna()
cand.loc[lone, "won"] = True
wins = cand.groupby("seat").won.sum()
check("winners per seat", "integrity", f"{int((wins == 1).sum())} seats with 1, {int((wins > 1).sum())} with >1, "
      f"{int((wins == 0).sum())} with 0", "1 each", (wins <= 2).all() and (wins >= 1).mean() > 0.99, hard=True,
      note="ties: " + ", ".join(wins[wins > 1].index[:10]) + "; none: " + ", ".join(wins[wins == 0].index[:10]))
for t in TOKENS:
    cand[f"tok_{t}"] = 0
flags = pd.DataFrame([title_flags(n) for n in cand.candidate_name], index=cand.index)
cand[flags.columns] = flags
cand["title_strict"] = cand[[f"tok_{t}" for t in STRICT]].max(axis=1)
cand["title_broad"] = cand[[f"tok_{t}" for t in TOKENS]].max(axis=1)
cand.loc[cand.candidate_name.isna(), ["title_strict", "title_broad"] + [f"tok_{t}" for t in TOKENS]] = np.nan

# ---------------- constituency-level derived
print("constituency measures")
cons["n_candidates"] = cons.seat.map(ncand)
cons["valid_votes"] = cons.seat.map(seat_valid)
cons["votes_cast"] = cons.get("votes_cast")
vc = cons.valid_votes + cons.rejected
cons["votes_cast"] = cons.votes_cast.where(cons.votes_cast.notna(), vc)
cons["turnout"] = cons.votes_cast / cons.registered
over = cons.turnout > 1
check("seat-level turnout <= 1 in source figures", "source anomaly", f"{int(over.sum())} seats above 1", "0",
      not over.any(), hard=False, note="excluded from district turnout: " + ", ".join(cons.seat[over].head(15)))
cons.loc[over, "turnout"] = np.nan
cons["turnout_ok"] = cons.turnout.notna()
top2 = cand.dropna(subset=["votes"]).sort_values("votes", ascending=False).groupby("seat").votes.apply(
    lambda s: list(s.iloc[:2]))
cons["margin"] = cons.seat.map(lambda s: (top2[s][0] - top2[s][1]) / seat_valid[s]
                               if s in top2 and len(top2[s]) == 2 and seat_valid[s] > 0 else np.nan)


def enp(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v) & (v > 0)]
    return 1 / np.sum((v / v.sum()) ** 2) if len(v) and v.sum() > 0 else np.nan


cand["party_key"] = np.where(cand.party_group.isin(["independent", "nonparty"]),
                             "IND:" + cand.index.astype(str), cand.party_raw.astype(str).map(key))
cons["enp_seat"] = cons.seat.map(cand.groupby("seat").votes.apply(enp))
w = cand[cand.won].drop_duplicates("seat")
cons = cons.merge(w[["seat", "candidate_name", "party_raw", "party_group", "title_strict", "title_broad"]].rename(
    columns={"candidate_name": "winner_name", "party_raw": "winner_party_raw", "party_group": "winner_group",
             "title_strict": "winner_title_strict", "title_broad": "winner_title_broad"}), on="seat", how="left")

# ---------------- cross-source checks
print("cross-source checks")
gs = gallup.groupby(["Year", "NA"]).agg(gv=("Votes", "sum"), grv=("Registered Voters", "max")).reset_index()
for y in (1993, 1997, 2002, 2008, 2013, 2018):
    m = cons[(cons.year == y) & (cons.assembly == "national")].merge(gs[gs.Year == y], left_on="constituency_number",
                                                                right_on="NA", how="left")
    ok = ((m.gv - m.valid_votes).abs() <= 0.005 * m.valid_votes)
    check(f"{y} NA: Cookman seat vote totals within 0.5% of Gallup", "cross-source", f"{int(ok.sum())} of {len(m)}",
          f"{len(m)}", ok.mean() > 0.9, hard=False)
    gw = gallup[gallup.Year == y].sort_values("Votes").groupby("NA").tail(1).set_index("NA")
    mm = m.set_index("constituency_number")
    wv = cand[cand.won & (cand.year == y) & (cand.assembly == "national")].set_index("constituency_number").votes
    agree = sum(1 for s in mm.index if s in gw.index and (
        (isinstance(gw.at[s, "Candidate Name"], str) and isinstance(mm.winner_name.get(s), str)
         and SequenceMatcher(None, words(gw.at[s, "Candidate Name"]), words(mm.winner_name[s])).ratio() >= 0.6)
        or abs(gw.at[s, "Votes"] - wv.get(s, np.nan)) <= 0.01 * wv.get(s, np.nan)))
    check(f"{y} NA: winner agrees with Gallup (name similarity >= 0.6, or winning votes within 1%)", "cross-source",
          f"{agree} of {len(mm)}", f"{len(mm)}", agree / max(len(mm), 1) > 0.9, hard=False,
          note="party labels differ by compiler (e.g. Gallup 2008 'Pakistan Muslim League' = Cookman PML-Q), so names are compared")
check("Cookman seats Gallup lists that Cookman lacks", "coverage",
      "; ".join(f"{y}: {len(set(gallup[gallup.Year == y].NA) - set(cons[(cons.year == y) & (cons.assembly == 'national')].constituency_number))}"
                for y in (1993, 1997, 2002, 2008, 2013, 2018)), "0", True, hard=False,
      note="ECP scrape lacks these seats (postponed or not reported); not filled from Gallup")
for y in (1977, 1988, 1990):
    ac = pd.read_csv(F_A_CONST[y])
    m = cons[(cons.year == y)].merge(ac, left_on="constituency_number", right_on="na", how="left")
    sim = [SequenceMatcher(None, words(a), words(b)).ratio() if isinstance(a, str) and isinstance(b, str) else 0
           for a, b in zip(m.winner_name_x if "winner_name_x" in m else m.winner_name, m.winner_name_y if "winner_name_y" in m else [None] * len(m))]
    agree = int(sum(s >= 0.6 for s in sim))
    check(f"{y} NA: Gallup winner name matches aiwan/ElectionPakistani winner", "cross-source",
          f"{agree} of {len(m)}", f"{len(m)}", agree / len(m) > 0.9, hard=False,
          note="disagreements: " + ", ".join(m.constituency_number[[s < 0.6 for s in sim]].head(12)))
c24 = cons[cons.year == 2024]
wv = c24.seat.map(cand[cand.won].groupby("seat").votes.max())
ok = (wv == c24.cssr_winner_votes)
check("2024 NA: winner's votes equal CSSR Form-47 winner's votes", "cross-source", f"{int(ok.sum())} of {len(c24)}",
      "266", False if ok.sum() < len(c24) else True, hard=False,
      note="ElectionPakistani reflects some post-Form-47 revisions; Form-47 and final results differ")
f47 = pd.read_csv(F_A_F47)
mm = c24.merge(f47, left_on="constituency_number", right_on="na", how="inner")
check("2024 NA: CSSR registered voters equal aiwan Form-47 extraction", "cross-source",
      f"{int((mm.registered == mm.reg_total).sum())} of {len(mm)}", f"{len(mm)}",
      (mm.registered == mm.reg_total).mean() > 0.95, hard=False)
g24 = gallup[gallup.Year == 2024].groupby("NA").Votes.sum()
ok = (c24.constituency_number.map(g24) - c24.valid_votes).abs() <= 0.01 * c24.valid_votes
check("2024 NA: seat vote totals within 1% of Gallup", "cross-source", f"{int(ok.sum())} of {len(c24)}", "266",
      False, hard=False, note="Gallup 2024 has duplicated rows and misplaced registered-voter values; not used for votes")
for y in (1970, 1977, 1988, 1990):
    sub = cons[cons.year == y]
    calc = sub.votes_cast / sub.registered
    ok = (calc - sub.turnout_src).abs() <= 0.005
    check(f"{y} NA: (valid + rejected) / registered equals Gallup's turnout field", "cross-source",
          f"{int(ok.sum())} of {int(calc.notna().sum())}", "all", ok.sum() >= 0.95 * calc.notna().sum(), hard=False)
cv = cons[cons.valid_src.notna()]
ok = (cv.valid_src - cv.valid_votes).abs() <= 1
check("Cookman: sum of candidate votes equals reported validated votes", "integrity",
      f"{int(ok.sum())} of {len(cv)}", f"{len(cv)}", ok.mean() > 0.95, hard=False,
      note="seat valid votes here are the candidate sum; differences: " + ", ".join(cv.seat[~ok].head(10)))

# ---------------- district panel
print("panel")
cand_v = cand[cand.votes.notna()]
rows = []
DERIVED = {"ppp_family": ["ppp", "pda"], "pmln_family": ["pmln", "iji"],
           "pml_all": ["pmln", "iji", "pmlq", "pmlf", "pml_other"],
           "religious_total": ["ji", "deobandi", "barelvi", "mma", "other_religious"]}
for (y, asm, gid), cg in cons.groupby(["year", "assembly", "district_group"]):
    if not gid:
        continue
    codes = gid.replace("FR:", "").split("+")
    seats = set(cg.seat)
    cv_ = cand_v[cand_v.seat.isin(seats)]
    tot = cv_.votes.sum()
    r = {"year": y, "assembly": asm, "district_group": gid,
         "unit_type": "fr_seat" if gid.startswith("FR:") else ("district" if len(codes) == 1 else "district_group"),
         "n_districts": len(codes),
         "district_names": "; ".join(NAME[c] for c in codes),
         "province_code": codes[0][:3] if len({c[:3] for c in codes}) == 1 else "mixed",
         "group_uncertain": int(cg.uncertain.max()), "n_seats": len(cg),
         "n_seats_with_votes": int(cg.seat.isin(cv_.seat).sum()),
         "n_candidates": int(cg.n_candidates.sum())}
    t = cg[cg.turnout_ok]
    r["registered_voters"] = cg.registered.sum(min_count=1)
    r["votes_cast"] = cg.votes_cast.sum(min_count=1)
    r["valid_votes"] = tot if len(cv_) else np.nan
    r["rejected_votes"] = cg.rejected.sum(min_count=1)
    r["turnout"] = t.votes_cast.sum() / t.registered.sum() if len(t) and t.registered.sum() > 0 else np.nan
    r["turnout_seats"] = len(t)
    party = y != 1985 and len(cv_) > 0
    for gname in GROUPS:
        r[f"vs_{gname}"] = cv_.loc[cv_.party_group == gname, "votes"].sum() / tot if party else np.nan
    for dname, parts in DERIVED.items():
        r[f"vs_{dname}"] = sum(r[f"vs_{p}"] for p in parts) if party else np.nan
    r["vs_barelvi_parties"] = r["vs_barelvi"]
    r["vs_deobandi_parties"] = r["vs_deobandi"]
    r["vs_independent_incl_pti_backed"] = (cv_.loc[cv_.party_group.eq("independent") | cv_.get("pti_backed", pd.Series(0, index=cv_.index)).eq(1), "votes"].sum() / tot) if party else np.nan
    r["enp_votes"] = enp(cv_.groupby("party_key").votes.sum()) if len(cv_) else np.nan
    r["enp_seat_mean"] = cg.enp_seat.mean()
    r["margin_mean"] = cg.margin.mean()
    r["margin_seats"] = int(cg.margin.notna().sum())
    known = cg[cg.winner_group.notna()]
    r["n_seats_winner_known"] = len(known)
    for gname in GROUPS:
        r[f"seats_{gname}"] = int((known.winner_group == gname).sum()) if y != 1985 else np.nan
    for dname, parts in DERIVED.items():
        r[f"seats_{dname}"] = int(known.winner_group.isin(parts).sum()) if y != 1985 else np.nan
    for gname in GROUPS + list(DERIVED):
        r[f"seatshare_{gname}"] = r[f"seats_{gname}"] / len(known) if len(known) and y != 1985 else np.nan
    named = cg[cg.winner_title_strict.notna()]
    r["n_seats_winner_named"] = len(named)
    r["seats_title_strict"] = int(named.winner_title_strict.sum()) if len(named) else np.nan
    r["seats_title_broad"] = int(named.winner_title_broad.sum()) if len(named) else np.nan
    r["seatshare_title_strict"] = named.winner_title_strict.mean() if len(named) else np.nan
    r["seatshare_title_broad"] = named.winner_title_broad.mean() if len(named) else np.nan
    cn = cand[cand.seat.isin(seats) & cand.title_strict.notna()]
    r["candshare_title_strict"] = cn.title_strict.mean() if len(cn) else np.nan
    r["candshare_title_broad"] = cn.title_broad.mean() if len(cn) else np.nan
    rows.append(r)
panel = pd.DataFrame(rows)

vs = panel[[f"vs_{g}" for g in GROUPS]].sum(axis=1)
withv = panel.vs_ppp.notna()
check("district vote shares (exclusive groups) sum to 1", "integrity",
      f"max {vs[withv].max():.6f}, min {vs[withv].min():.6f}", "<= 1.0001 and >= 0.9999",
      (vs[withv] <= 1.0001).all() and (vs[withv] >= 0.9999).all())
check("district turnout <= 1", "integrity", f"max {panel.turnout.max():.4f}", "<= 1", (panel.turnout.dropna() <= 1).all())
ss = panel[[f"seats_{g}" for g in GROUPS]].sum(axis=1)
okseats = (ss[withv] == panel.n_seats_winner_known[withv])
check("seat counts by group add to seats with a known winner", "integrity", f"{int(okseats.sum())} of {int(withv.sum())}",
      "all", okseats.all())
tot_seats = panel.groupby(["year", "assembly"]).n_seats.sum()
src_seats = cons[cons.district_group.fillna("") != ""].groupby(["year", "assembly"]).size()
n_unm = int((cons.district_group.fillna("") == "").sum())
check("panel seats + listed unmapped seats equal constituencies", "integrity",
      f"{int(tot_seats.sum())} + {n_unm} unmapped vs {len(cons)}", "equal",
      tot_seats.sort_index().equals(src_seats.sort_index()) and int(tot_seats.sum()) + n_unm == len(cons))

# ---------------- write
print("writing")
LT = {"lineterminator": "\n", "index": False}
order = ["year", "election_date", "assembly", "province", "constituency_number", "constituency_name",
         "district_group", "candidate_name", "party_raw", "party_group", "party_rule", "pti_backed", "pti_match",
         "votes", "vote_share", "rank", "won", "contest_status", "title_strict", "title_broad"] + \
        [f"tok_{t}" for t in TOKENS] + ["source", "won_revised", "form47_role", "votes_form47", "form47_match"]
cand["province"] = cand.province
cand_out = cand.reindex(columns=order).sort_values(["year", "assembly", "constituency_number", "rank"],
                                                    key=lambda s: s.map(na_num) if s.name == "constituency_number" else s)
cand_out.to_csv(HERE / "elections_candidates.csv", **LT)
panel = panel.sort_values(["assembly", "year", "district_group"])
panel.round(6).to_csv(HERE / "elections_district_panel.csv", **LT)
xw_out = xw.drop(columns=["_badprov", "seat"]).sort_values(["assembly", "year", "constituency_number"],
                                                           key=lambda s: s.map(na_num) if s.name == "constituency_number" else s)
xw_out.to_csv(HERE / "constituency_district_crosswalk.tsv", sep="\t", **LT)

# party map: every raw label seen, with group
pm = cand.groupby(["party_raw", "party_group", "party_rule"]).agg(
    years=("year", lambda s: ",".join(map(str, sorted(set(s))))), candidates=("year", "size"),
    votes=("votes", "sum")).reset_index().sort_values("votes", ascending=False)
pm["sect_or_type"] = pm.party_group.map(SECT).fillna("")
pm["note"] = pm.party_raw.map(NOTE).fillna("")
pm.to_csv(HERE / "party_map.tsv", sep="\t", **LT)
check("party labels classified other than 'other' by default with >1% of an election's votes", "review",
      "see party_map.tsv", "", True, hard=False,
      note="; ".join(f"{r.party_raw} ({r.years})" for r in pm[(pm.party_rule == 'default')].head(12).itertuples()))

# sources.tsv
FETCH = {
    SRC / "cssr_pdf" / "Elections_2024_data.pdf":
        ("https://old.researchcollective.org/Documents/Elections_2024_data.pdf",
         "source of record for CSSR's Form-47 compilation (equal to the xlsx in all 3,192 cells; form47/cssr_pdf_vs_xlsx.csv)"),
    SRC / "aiwan_public" / "data_results_2024_na_2024_form47_official.csv":
        ("https://aiwan.adaad.org/data/results_2024/na_2024_form47_official.csv",
         "public copy of aiwan's Form-47 extraction, byte-identical to aiwan/; scans indexed in form47/form47_pdf_index.csv"),
    SRC / "aiwan_public" / "data_results_2024_na_2024_candidates.csv":
        ("https://aiwan.adaad.org/data/results_2024/na_2024_candidates.csv", "public copy, byte-identical to aiwan/"),
    SRC / "aiwan_public" / "data_na_2023delim_app.geojson":
        ("https://aiwan.adaad.org/data/na_2023delim_app.geojson", "2023-delimitation seat outlines (verify_crosswalk.py)"),
    SRC / "aiwan_public" / "tlp_margin_seats_2024.csv":
        ("https://adaad.org/data/2026-10/tlp_margin_seats_2024.csv",
         "adaad.org 'Punching above its vote' (14 Oct 2026), CC BY 4.0; TLP seat file used in F_form47.do"),
    F_GALLUP: ("https://opendata.com.pk/dataset/31ed67e7-b1b1-4eb3-a115-92184a24abc9/resource/9e385875-efa0-4f58-aa8c-c2bac028b086/download/gallup-pakistan-elections-database-1970-2024-national-assembly.csv",
               "primary NA 1970/1977/1988/1990; cross-check 1993-2024; PTI backing 2024"),
    F_COOK: ("https://raw.githubusercontent.com/colincookman/pakistan_election_results_2018/master/data/pk_candidate_data_consolidated_090418.csv",
             "primary NA 1993-2018, PA 2008-2018"),
    SRC / "cookman" / "pakistan_election_results_2018__data_pk_constituency_data_consolidated_090418.csv":
        ("https://raw.githubusercontent.com/colincookman/pakistan_election_results_2018/master/data/pk_constituency_data_consolidated_090418.csv", "reference only"),
    SRC / "cookman" / "pakistan_election_results_2018__README.md":
        ("https://raw.githubusercontent.com/colincookman/pakistan_election_results_2018/master/README.md", "documentation"),
    SRC / "cookman" / "pakistan_elections__data_README.md":
        ("https://raw.githubusercontent.com/colincookman/pakistan_elections/master/data/README.md", "variable key"),
    F_CSSR: ("https://docs.google.com/spreadsheets/d/1I5vrxyF1ZBmrKpt47I4Ace8anmb25CVG/export?format=xlsx",
             "primary 2024 registered / polled / rejected (Collective for Social Science Research, ECP Form 47, downloaded by CSSR 12 Feb 2024)"),
}
for f in sorted(A.iterdir()):
    rel = f.name.replace("__", "/")
    FETCH[f] = (f"https://raw.githubusercontent.com/hibasameen/aiwan-e-jamhoor/main/{rel}",
                "primary NA 1985; 2024 candidate votes; seat names 1977-1990; district lineage; cross-checks"
                if "results" in rel or "districts" in rel or "2018" in rel or "historic" in rel else "documentation")
src_rows = []
# Publisher and licence by source folder, as each source states them (README.md, "Licences").
CITE = {"opendata_pk": ("Gallup Pakistan, Elections Database 1970-2024, via opendata.com.pk", "CC BY"),
        "cookman": ("Colin Cookman, pakistan_election_results_2018 (ECP scrape)", "GPL-3.0"),
        "aiwan": ("aiwan-e-jamhoor (Hiba Sameen), github.com/hibasameen/aiwan-e-jamhoor", "CC BY 4.0, subject to upstream terms"),
        "aiwan_public": ("aiwan-e-jamhoor / Adaad (aiwan.adaad.org, adaad.org)", "CC BY 4.0"),
        "cssr_form47_2024": ("Collective for Social Science Research, compilation of ECP Form 47", "none stated"),
        "cssr_pdf": ("Collective for Social Science Research, compilation of ECP Form 47", "none stated")}
for f, (url, use) in FETCH.items():
    b = f.read_bytes()
    cite, lic = CITE.get(f.relative_to(SRC).parts[0], ("", ""))
    src_rows.append({"file": str(f.relative_to(GIS)).replace("\\", "/"), "url": url, "fetched": "2026-10-31",
                     "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "used_for": use,
                     "citation": cite, "licence": lic})
pd.DataFrame(src_rows).to_csv(HERE / "sources.tsv", sep="\t", **LT)

# codebook
cb = [
    ("panel", "year", "election year"), ("panel", "assembly", "NA = National Assembly, PA = Provincial Assembly"),
    ("panel", "district_group", "panel unit: atlas district_code, or '+'-joined codes where seats crossed district "
                                 "lines or a parent district later split (union-find within election x assembly)"),
    ("panel", "unit_type", "district (one atlas district) | district_group (several, merged) | fr_seat (a Frontier "
                           "Regions seat, kept apart; its strips now lie inside the listed districts)"),
    ("panel", "n_districts", "number of current districts in the unit"),
    ("panel", "district_names", "atlas names of the unit's districts"), ("panel", "province_code", "atlas province code"),
    ("panel", "group_uncertain", "1 if any seat in the unit was mapped with an uncertain method (see crosswalk)"),
    ("panel", "n_seats", "general-seat constituencies in the unit with a result in the source"),
    ("panel", "n_seats_with_votes", "of which with candidate vote counts"),
    ("panel", "n_candidates", "candidate rows"), ("panel", "registered_voters", "sum of seat electorates (source)"),
    ("panel", "votes_cast", "valid + rejected (2024: Form-47 votes polled)"),
    ("panel", "valid_votes", "sum of candidate votes"), ("panel", "rejected_votes", "rejected / disqualified ballots"),
    ("panel", "turnout", "votes_cast / registered_voters over seats having both and turnout <= 1"),
    ("panel", "turnout_seats", "seats entering turnout"),
] + [("panel", f"vs_{g}", f"vote share of party group '{g}' (exclusive groups; sum to 1)") for g in GROUPS] + [
    ("panel", f"vs_{d}", "vote share, " + " + ".join(p)) for d, p in DERIVED.items()] + [
    ("panel", "vs_barelvi_parties", "= vs_barelvi: TLP, TLI, JUP factions, MJUP, Sunni Tehreek, Sunni Ittehad Council, Nizam-e-Mustafa"),
    ("panel", "vs_deobandi_parties", "= vs_deobandi: JUI factions, JUI-S-led MDM, Rah-e-Haq"),
    ("panel", "vs_independent_incl_pti_backed", "independents including 2024 PTI-backed independents"),
    ("panel", "enp_votes", "Laakso-Taagepera effective number of parties on unit vote totals by raw party label; "
                           "each independent counted as its own party"),
    ("panel", "enp_seat_mean", "mean of seat-level ENP"), ("panel", "margin_mean", "mean of (winner - runner-up) / valid votes"),
    ("panel", "margin_seats", "seats entering margin_mean"), ("panel", "n_seats_winner_known", "seats with a winner"),
] + [("panel", f"seats_{g}", f"seats won by group '{g}'") for g in GROUPS + list(DERIVED)] + [
    ("panel", f"seatshare_{g}", f"seats_{g} / n_seats_winner_known") for g in GROUPS + list(DERIVED)] + [
    ("panel", "n_seats_winner_named", "seats whose winner has a name in the source"),
    ("panel", "seats_title_strict", "winners with Pir/Makhdoom/Sahibzada/Diwan/Sajjada/Gaddi Nashin in name"),
    ("panel", "seats_title_broad", "winners with any title token (strict + Gilani/Jilani, Qureshi, Shah, Syed, Bukhari, Khawaja)"),
    ("panel", "seatshare_title_strict", "seats_title_strict / n_seats_winner_named"),
    ("panel", "seatshare_title_broad", "seats_title_broad / n_seats_winner_named"),
    ("panel", "candshare_title_strict", "share of named candidates with a strict title"),
    ("panel", "candshare_title_broad", "share of named candidates with any title token"),
    ("candidates", "party_raw", "party label as in the source"), ("candidates", "party_group", "see party_map.tsv"),
    ("candidates", "party_rule", "how party_group was assigned"),
    ("candidates", "pti_backed", "2024 only: 1 if Gallup labels this candidate IND (PTI)"),
    ("candidates", "votes", "candidate votes; empty if the source gives none (unopposed / withdrawn / missing)"),
    ("candidates", "vote_share", "votes / seat sum of candidate votes"), ("candidates", "rank", "within seat"),
    ("candidates", "won", "source outcome flag where present, else top votes; lone candidate without votes = unopposed; 2024: the Form-47 winner, the result of record (Rauf, 31 October 2026)"),
    ("candidates", "won_revised", "2024 only: first in the revised count (ElectionPakistani), the post-change result"),
    ("candidates", "form47_role", "2024 only: winner or runner_up on Form 47; empty for the other candidates"),
    ("candidates", "votes_form47", "2024 only: Form-47 votes of the winner and runner-up (aiwan's extraction, else CSSR); `votes` is the revised count"),
    ("candidates", "form47_match", "2024 only: how the Form-47 name or votes were located among the revised count's candidates"),
    ("candidates", "title_strict", "any of tok_pir, tok_pirzada, tok_makhdoom, tok_sahibzada, tok_diwan, tok_sajjada, tok_gaddi_nashin"),
    ("candidates", "title_broad", "any tok_*"),
] + [("candidates", f"tok_{t}", "name contains (whole word, case-insensitive): " + p.replace("|", ", "))
     for t, p in TOKENS.items()]
pd.DataFrame(cb, columns=["file", "column", "description"]).to_csv(HERE / "codebook.csv", **LT)

# sanity table to stdout
sanity = cons[cons.winner_title_strict.notna()].groupby(["assembly", "year"]).agg(
    seats=("seat", "size"), strict=("winner_title_strict", "sum"), broad=("winner_title_broad", "sum"))
print(sanity.to_string())
mr = xw.groupby(["assembly", "year"]).agg(seats=("seat", "size"), mapped=("method", lambda s: (s != "unmapped").sum()),
                                          uncertain=("uncertain", "sum"), units=("district_group", "nunique"))
print(mr.to_string())
check("build summary", "info", f"{len(cand_out)} candidate rows, {len(panel)} panel rows", "", True, hard=False)
pd.DataFrame(CHECKS).to_csv(HERE / "checks.csv", **LT)
fails = [c for c in CHECKS if c["result"] == "FAIL"]
print(f"{len(fails)} hard failures")
sys.exit(1 if fails else 0)
