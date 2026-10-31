"""Match the Auqaf shrine registers to the verified shrine database, and give each row a district.

Two stages, both run by this script:

1. **Mechanical candidate pass** (always runs). For each of the 560 rows of
   `shrine_sources/registers/auqaf_registers.csv` it normalises the name, scores every place of
   `shrine_sources/verified_db/shrines_verified.csv` in the same province (and every place with no
   district), ranks places inside the districts consistent with the row's Auqaf zone or circle first,
   and writes the best few to `auqaf_candidates.tsv`. It also lists **locality hints**: words in the
   entry that are a district or tehsil name of `boundaries/pk_dictionary.csv`, or a GeoNames
   populated place (`sources/geonames_cities/cities1000.zip`, placed in a district by point in
   polygon against `boundaries/pk_districts.gpkg`). Hints are proposals; many saints share a name
   with a town.

2. **Merge of the hand judgments** (runs when `auqaf_judgments.tsv` exists). Every candidate was
   read and judged by hand (`match` / `possible` / `no_match`), and every district assignment was
   made by hand with its method. The script joins those judgments to the candidates, derives the
   district of a `match` from the matched place, and writes `auqaf_match_verdicts.tsv`,
   `auqaf_district_counts.csv` and `checks.csv`. It exits non-zero if a judgment refers to a row,
   place or district that does not exist, if a row is judged twice or not at all, or if a quoted
   locality does not occur in the entry as written.

Nothing here edits the registers or the verified database.

Run from anywhere:  python -I pipeline/gis/research/auqaf/match_auqaf.py
"""
from __future__ import annotations

import csv
import io
import math
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
REGISTER = GIS / "shrine_sources/registers/auqaf_registers.csv"
VERIFIED = GIS / "shrine_sources/verified_db/shrines_verified.csv"
DICTIONARY = GIS / "boundaries/pk_dictionary.csv"
DISTRICTS = GIS / "boundaries/pk_districts.gpkg"
GEONAMES = GIS / "sources/geonames_cities/cities1000.zip"
OUT_CANDIDATES = HERE / "auqaf_candidates.tsv"
JUDGMENTS = HERE / "auqaf_judgments.tsv"
OUT_VERDICTS = HERE / "auqaf_match_verdicts.tsv"
OUT_COUNTS = HERE / "auqaf_district_counts.csv"
OUT_CHECKS = HERE / "checks.csv"

# --------------------------------------------------------------------------------------------
# Zone / circle -> districts consistent with it.
#
# NO SOURCE STATES THESE. The Punjab register gives only the zone; the department's offices page
# (punjab_auqaf_web/our-offices.html) gives one office per zone and no district list; /zones is a
# 404. The lists below are the analyst's grouping, built from (a) the district-named Auqaf circles
# in the 2024-26 auction schedules (punjab_auqaf_auctions/*.pdf), which come in files named for
# zones ("Lhr_Gu_Fsd_Sarg_Pak", "Mu_Bhw_DGK_KGF", "RWP", "Zone_Multan_DG_Khan"), and (b) the
# place-name hints inside each zone's entries. They are deliberately generous: they only decide
# which candidates are ranked first, and every district assignment is made per row, not per zone.
# checks.csv reports matched places that fall outside their zone's list.
ZONE_DISTRICTS = {
    "Lahore Zone": ["Lahore", "Kasur", "Sheikhupura", "Nankana Sahib"],
    "Gujranwala Zone": ["Gujranwala", "Hafizabad", "Sialkot", "Narowal", "Gujrat", "Mandi Bahauddin"],
    "Rawalpindi Zone": ["Rawalpindi", "Attock", "Jhelum", "Chakwal", "Islamabad"],
    "Faisalabad Zone": ["Faisalabad", "Toba Tek Singh", "Jhang", "Chiniot", "Nankana Sahib"],
    "Sargodha Zone": ["Sargodha", "Khushab", "Mianwali", "Bhakkar", "Chiniot"],
    "Pakpattan Zone": ["Pakpattan", "Sahiwal", "Okara", "Vehari"],
    "Multan Zone": ["Multan", "Khanewal", "Lodhran", "Vehari"],
    "Dera Ghazi Khan Zone": ["Dera Ghazi Khan", "Rajanpur", "Muzaffargarh", "Leiah", "Bhakkar"],
    "Bahawalpur Zone": ["Bahawalpur", "Rahim Yar Khan", "Bahawalnagar"],
    "Data Darbar": ["Lahore"],
}
# Sindh headings (circles; three are districts). Same caveat: the analyst's grouping.
KARACHI = ["Central Karachi", "East Karachi", "Korangi Karachi", "Malir Karachi", "South Karachi",
           "West Karachi"]
CIRCLE_DISTRICTS = {
    "HYDERABAD (CIRCLE-I)": ["Hyderabad", "Jamshoro", "Matiari", "Tando Allahyar"],
    "HYDERABAD (CIRCLE-II)": ["Hyderabad", "Jamshoro", "Matiari", "Tando Allahyar"],
    "BHITSHAH (CIRCLE)": ["Matiari", "Hyderabad"],
    "DISTRICT MIRPURKHAS": ["Mirpur Khas", "Badin", "Hyderabad", "Umer Kot", "Sanghar"],
    "THATTA (CIRCLE)": ["Thatta", "Sujawal"],
    "SHAH YAQEEK CIRCLE": ["Thatta", "Sujawal"],
    "DISTRICT TANDO MUHAMMAD KHAN": ["Tando Muhammad Khan", "Badin"],
    "SEHWAN CIRCLE": ["Jamshoro", "Dadu"],
    "MEHAR CIRCLE": ["Dadu", "Kambar Shahdad Kot"],
    "SUKKUR CIRCLE": ["Sukkur", "Khairpur"],
    "LARKANA CIRCLE": ["Larkana", "Kambar Shahdad Kot", "Shikarpur", "Jacobabad", "Kashmore"],
    "NAWAB SHAH CIRCLE": ["Shaheed Benazir Abad"],
    "DARAZA CICLE": ["Khairpur", "Naushahro Feroze", "Sukkur"],
    "EAST CIRCLE KARACHI": KARACHI,
    "DISTRICT WEST KARACHI": KARACHI,
    "SOUTH CIRCLE-I KARACHI": KARACHI,
    "SOUTH CIRCLE-II KARACHI": KARACHI,
    "SOUTH CIRCLE-III KARACHI": KARACHI,
    "CLIFTON CIRCLE": KARACHI,
}

# Words that say what kind of place it is, or are honorifics, connectives or address words.
# Removed before scoring. "Shah", "Pir", "Syed" etc. are NOT removed outright: inverse document
# frequency weighting makes them count for little, and in names like "Masoom Shah" they are half
# the name.
STOP = {
    "darbar", "darabr", "dargah", "masjid", "jamia", "jama", "mudrassa", "madrassa", "madrasa",
    "hazrat", "hazart", "hazarat", "hadrat", "ra", "rh", "rah", "and", "the", "of", "at", "near",
    "opp", "alias", "alais", "alies", "almaroof", "al", "maroof", "tomb", "shrine", "mazar",
    "mausoleum", "ziarat", "khanqah", "khangah", "dargha", "durbar", "sharif", "shareef", "sahib",
    "sahab", "saheb", "mauza", "muza", "muaza", "mouza", "moza", "distt", "dist", "district",
    "tehsil", "road", "no", "chak", "village", "goth", "complex", "graveyard", "qabristan",
    "baithak", "ul", "ud", "ur", "us", "un", "e", "i", "u", "o", "a", "&",
}
LOW = {"shah", "pir", "peer", "syed", "sayyid", "saiyid", "sayed", "said", "baba", "sakhi",
       "khawaja", "khwaja", "khuwaja", "khawja", "sheikh", "shaikh", "seikh", "shiekh", "mian",
       "makhdoom", "makhdum", "sain", "saien", "saeen", "sarkar", "bukhari", "bokhari", "muhammad",
       "mohammad", "muhammed", "ali", "din", "deen", "uddin", "hussain", "husain", "imam", "wali",
       "qadri", "qadiri", "gilani", "jilani", "jeelani", "gillani", "chishti", "ghazi", "shaheed",
       "badshah", "sultan", "bibi", "mai", "maee", "data", "dewan", "diwan", "noor", "nur"}
SPLIT_GLUED = re.compile(r"(hazrat)(?=[a-z])", re.I)


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("ʿ", "").replace("ʾ", "").replace("'", "").replace("’", "")


def raw_tokens(s: str) -> list[str]:
    s = SPLIT_GLUED.sub(r"\1 ", fold(s))
    s = re.sub(r"(?i)\b(ud|ul|ur|us|un)-", " ", s)  # -ud-Din, Abu-Ul-Muali
    return [t for t in re.split(r"[^a-z]+", s.lower()) if t]


def skeleton(tok: str) -> str:
    """A transliteration-tolerant key: first letter, then consonants with h-digraphs and doubled
    letters collapsed. Muali/Muaali -> ml; Qadri/Qadiri -> kdr; Bukhari/Bokhari -> bkr;
    Jilani/Gilani -> glan... -> gln."""
    t = tok.replace("q", "k").replace("j", "g").replace("ph", "f").replace("w", "v")
    t = re.sub(r"([bcdgkpstz])h", r"\1", t)
    head, rest = t[0], re.sub(r"[aeiouy]", "", t[1:])
    if head in "aeiouy":
        head = "a"
    s = head + rest
    return re.sub(r"(.)\1+", r"\1", s)


def core_tokens(name: str) -> list[str]:
    return [t for t in raw_tokens(name) if t not in STOP and len(t) > 1]


class Scorer:
    def __init__(self, docs: list[list[str]]):
        df = Counter()
        for d in docs:
            df.update({skeleton(t) for t in d})
        self.n = len(docs)
        self.df = df

    def w(self, tok: str) -> float:
        k = skeleton(tok)
        base = math.log((self.n + 1) / (self.df.get(k, 0) + 1)) + 1
        return base * (0.35 if tok in LOW else 1.0)

    def prep(self, toks: list[str]):
        """Precompute what score() needs for one name."""
        k = {skeleton(t): self.w(t) for t in toks}
        return k, sum(k.values()), "".join(toks), "".join(sorted(toks))

    def score(self, r, c) -> float:
        rk, rsum, rj, rs = r
        ck, csum, cj, cs = c
        if not rk or not ck:
            return 0.0
        shared = rk.keys() & ck.keys()
        tok = 0.7 * sum(rk[k] for k in shared) / rsum + 0.3 * sum(ck[k] for k in shared) / csum
        fz = 0.0
        for a, b in ((rj, cj), (rs, cs)):
            sm = SequenceMatcher(None, a, b)
            if sm.real_quick_ratio() >= 0.8 and sm.quick_ratio() >= 0.8:
                fz = max(fz, sm.ratio())
        return round(max(tok, 0.85 * fz if fz >= 0.8 else 0.0), 3)


def read_csv(p: Path, delim=",") -> list[dict]:
    """CSV with standard quoting; TSV is read literally (notes begin with quotation marks)."""
    kw = {"quoting": csv.QUOTE_NONE, "quotechar": None} if delim == "\t" else {}
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=delim, **kw))


def write_table(p: Path, cols: list[str], rows: list[dict], delim=","):
    kw = {"quoting": csv.QUOTE_NONE, "quotechar": None} if delim == "\t" else {}
    if delim == "\t":  # a TSV cell must not hold a tab or a newline
        for r in rows:
            for k in cols:
                v = str(r.get(k, ""))
                if "\t" in v or "\n" in v:
                    sys.exit(f"{p.name}: tab or newline inside a cell: {v[:80]!r}")
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=delim, lineterminator="\n",
                           extrasaction="ignore", **kw)
        w.writeheader()
        w.writerows(rows)


def unit_of(r: dict) -> tuple[str, str]:
    """(kind, label): ('zone', 'Lahore Zone') or ('circle', 'HYDERABAD (CIRCLE-I)')."""
    m = re.search(r"zone=([^;]+)", r["note"])
    if m:
        return "zone", m.group(1).strip()
    if "Data Darbar" in r["source_locator"] or r["name_as_written"].startswith("Hazrat Data Gunj"):
        return "zone", "Data Darbar"
    m = re.search(r"heading '([^']+)'", r["source_locator"])
    return ("circle", m.group(1)) if m else ("", "")


def geonames_localities(name_to_code: dict) -> list[tuple[str, str, str]]:
    """(lowercased name, district_code, label) for every Pakistani GeoNames populated place."""
    import geopandas as gpd
    from shapely.geometry import Point

    rows = []
    with zipfile.ZipFile(GEONAMES) as z:
        for line in io.TextIOWrapper(z.open("cities1000.txt"), encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if f[8] == "PK":
                rows.append(f)
    g = gpd.GeoDataFrame({"gid": [f[0] for f in rows], "name": [f[1] for f in rows],
                          "alts": [f[3] for f in rows]},
                         geometry=[Point(float(f[5]), float(f[4])) for f in rows], crs=4326)
    d = gpd.read_file(DISTRICTS)[["district_code", "geometry"]]
    j = gpd.sjoin(g, d, how="left", predicate="within")
    out = []
    for _, r in j.iterrows():
        if not isinstance(r["district_code"], str):
            continue
        names = {r["name"]} | {a for a in r["alts"].split(",") if a and a.isascii()}
        for n in names:
            out.append((" ".join(raw_tokens(n)), r["district_code"], f"GeoNames {r['gid']} '{r['name']}'"))
    return out


def main() -> int:
    reg = read_csv(REGISTER)
    ver = read_csv(VERIFIED)
    dic = read_csv(DICTIONARY)
    dist_name = {r["district_code"]: r["district_name"] for r in dic if r["level"] == "district"}
    name_to_code = {v: k for k, v in dist_name.items()}
    for zl in list(ZONE_DISTRICTS.values()) + list(CIRCLE_DISTRICTS.values()):
        for n in zl:
            assert n in name_to_code, f"zone table names unknown district {n!r}"
    prov_of = {r["district_code"]: r["province_name"] for r in dic if r["level"] == "district"}

    # Locality lexicon: dictionary districts and tehsils (exact), plus GeoNames towns.
    lex: list[tuple[str, str, str]] = []
    for r in dic:
        if r["level"] == "district":
            lex.append((" ".join(raw_tokens(r["district_name"])), r["district_code"], "dictionary district"))
        elif r["level"] == "tehsil":
            lex.append((" ".join(raw_tokens(r["tehsil_name"])), name_to_code[r["district_name"]],
                        f"dictionary tehsil of {r['district_name']}"))
    lex += geonames_localities(name_to_code)
    lex_by_key = defaultdict(set)
    for key, code, lab in lex:
        if key:
            lex_by_key[key].add((code, lab))
            joined = key.replace(" ", "")
            if len(skeleton(joined)) >= 4:
                lex_by_key["~" + skeleton(joined)].add((code, lab))

    place_tokens = []
    for p in ver:
        names = [p["name"]] + [n for n in p["other_names"].split(";") if n.strip()]
        place_tokens.append([core_tokens(n) for n in names])
    scorer = Scorer([t for pt in place_tokens for t in pt] + [core_tokens(r["name_as_written"]) for r in reg])
    place_tokens = [[scorer.prep(t) for t in pt] for pt in place_tokens]

    cand_rows = []
    for i, r in enumerate(reg):
        kind, unit = unit_of(r)
        zone_codes = {name_to_code[n] for n in (ZONE_DISTRICTS if kind == "zone" else CIRCLE_DISTRICTS).get(unit, [])}
        # Islamabad is not in the dictionary's Punjab list; allow it for Rawalpindi Zone by province.
        rt = scorer.prep(core_tokens(r["name_as_written"]))
        scored = []
        for p, pts in zip(ver, place_tokens):
            prov_ok = p["province"] in (r["province"], "") or (unit == "Rawalpindi Zone" and p["province"] == "Islamabad")
            if not prov_ok:
                continue
            s = max(scorer.score(rt, t) for t in pts) if pts else 0.0
            if s < 0.3:
                continue
            in_zone = p["district_code"] in zone_codes or (unit == "Rawalpindi Zone" and p["province"] == "Islamabad")
            scored.append((in_zone, s, p))
        inz = sorted([x for x in scored if x[0]], key=lambda x: -x[1])[:6]
        noz = sorted([x for x in scored if not x[0] and (x[1] >= 0.6 or not x[2]["district_code"])],
                     key=lambda x: -x[1])[:3]
        # locality hints: n-grams of the raw entry text
        toks = raw_tokens(r["name_as_written"])
        hints = []
        for n in (3, 2, 1):
            for k in range(len(toks) - n + 1):
                gram = " ".join(toks[k:k + n])
                if len(gram) < 4 or gram in STOP or gram in {"shah", "pir", "ali", "din"}:
                    continue
                hits = lex_by_key.get(gram, set()) | lex_by_key.get("~" + skeleton(gram.replace(" ", "")), set())
                for code, lab in sorted(hits):
                    if prov_of.get(code) == r["province"]:
                        tag = "in-zone" if code in zone_codes else "OUT-of-zone"
                        hints.append(f"'{gram}'->{code} {dist_name[code]} [{lab}; {tag}]")
        hints = list(dict.fromkeys(hints))
        base = {"row": i, "province": r["province"], "unit": unit, "name_as_written": r["name_as_written"],
                "stated_district_code": r["district_code"], "locality_hints": " | ".join(hints)}
        if not inz and not noz:
            cand_rows.append({**base, "rank": 0})
        for rank, (z, s, p) in enumerate(inz + noz, 1):
            cand_rows.append({**base, "rank": rank, "place_id": p["place_id"], "place_name": p["name"],
                              "other_names": p["other_names"][:200], "place_district": p["district_code"],
                              "place_district_name": dist_name.get(p["district_code"], ""),
                              "in_zone": "yes" if z else "no", "score": s, "tier": p["tier"],
                              "in_final": p["in_final"], "sources": p["sources"], "kind": p["kind"]})
    write_table(OUT_CANDIDATES, ["row", "province", "unit", "name_as_written", "stated_district_code",
                                 "rank", "place_id", "place_name", "other_names", "place_district",
                                 "place_district_name", "in_zone", "score", "tier", "in_final", "sources",
                                 "kind", "locality_hints"], cand_rows, delim="\t")
    print(f"candidates: {len(cand_rows)} lines for {len(reg)} rows -> {OUT_CANDIDATES.name}")

    if not JUDGMENTS.exists():
        print("no auqaf_judgments.tsv yet; stopping after the candidate pass")
        return 0
    return merge(reg, ver, dist_name, prov_of, cand_rows, name_to_code)


VERDICTS = {"match", "possible", "no_match"}
METHODS = {"stated_in_register", "matched_place", "locality_in_name", ""}


def merge(reg, ver, dist_name, prov_of, cand_rows, name_to_code) -> int:
    errors: list[str] = []
    warnings: list[str] = []
    hints_of = {c["row"]: c["locality_hints"] for c in cand_rows}
    by_id = {p["place_id"]: p for p in ver}
    score_of = {(c["row"], c.get("place_id")): c.get("score", "") for c in cand_rows}
    judg = read_csv(JUDGMENTS, delim="\t")
    rows_seen = Counter(int(j["row"]) for j in judg)
    for i in range(len(reg)):
        if rows_seen[i] == 0:
            errors.append(f"row {i} not judged")
    for i, n in rows_seen.items():
        if not 0 <= i < len(reg):
            errors.append(f"judgment for nonexistent row {i}")

    out = []
    for j in judg:
        i = int(j["row"])
        r = reg[i]
        kind, unit = unit_of(r)
        v = j["verdict"].strip()
        pid = j["place_id"].strip()
        method = j["district_method"].strip()
        code = j["district_code"].strip()
        loc = j["locality"].strip()
        locsrc = j["locality_source"].strip()
        if v not in VERDICTS:
            errors.append(f"row {i}: bad verdict {v!r}")
        if v in ("match", "possible") and pid not in by_id:
            errors.append(f"row {i}: place {pid!r} not in the verified db")
        if v == "no_match" and pid:
            errors.append(f"row {i}: no_match carries a place id")
        if method not in METHODS:
            errors.append(f"row {i}: bad method {method!r}")
        p = by_id.get(pid, {})
        if method == "matched_place":
            if v != "match":
                errors.append(f"row {i}: district from a place that is not a match")
            if code and code != p.get("district_code"):
                errors.append(f"row {i}: district {code} differs from the matched place's {p.get('district_code')}")
            code = p.get("district_code", "")
            if not code:
                errors.append(f"row {i}: matched place has no district")
        if method == "stated_in_register" and code != r["district_code"]:
            errors.append(f"row {i}: stated district {code} != register {r['district_code']}")
        # The quoted locality, resolved through the candidate pass's hints (in-zone only).
        loc_codes = set()
        if loc:
            key = " ".join(raw_tokens(loc))
            for h in hints_of.get(i, "").split(" | "):
                m = re.match(r"'([^']+)'->(PK\d+) .*; in-zone\]$", h)
                if m and m.group(1) == key:
                    loc_codes.add(m.group(2))
        if method == "locality_in_name" and not code:
            if len(loc_codes) == 1:
                code = loc_codes.pop()
            else:
                errors.append(f"row {i}: locality {loc!r} resolves to {sorted(loc_codes)}; give the code explicitly")
        if method == "locality_in_name" and code and loc_codes and code not in loc_codes:
            warnings.append(f"row {i}: explicit district {code} for {loc!r}, hints say {sorted(loc_codes)}")
        if method == "matched_place" and loc and loc_codes and p.get("district_code") not in loc_codes:
            errors.append(f"row {i}: matched place district {p.get('district_code')} disagrees with locality {loc!r} {sorted(loc_codes)}")
        if method == "locality_in_name":
            if not loc or loc.lower() not in r["name_as_written"].lower():
                errors.append(f"row {i}: locality {loc!r} not found in the entry text")
            if locsrc.split(":")[0] not in ("dictionary", "geonames", "analyst", "verified_db"):
                errors.append(f"row {i}: locality source {locsrc!r} must be dictionary/geonames/analyst/verified_db")
        if code and code not in dist_name:
            errors.append(f"row {i}: unknown district code {code}")
        if code and prov_of.get(code) != r["province"] and not (unit == "Rawalpindi Zone" and code == "PK401"):
            errors.append(f"row {i}: district {code} is not in {r['province']}")
        if not method and code:
            errors.append(f"row {i}: district without a method")
        zone_codes = {name_to_code[n] for n in (ZONE_DISTRICTS if kind == "zone" else CIRCLE_DISTRICTS).get(unit, [])}
        out.append({
            "register_row": i, "province": r["province"], "zone_or_circle": unit,
            "name_as_written": r["name_as_written"], "candidate_place_id": pid,
            "candidate_name": p.get("name", ""), "candidate_district_code": p.get("district_code", ""),
            "candidate_tier": p.get("tier", ""), "candidate_in_final": p.get("in_final", ""),
            "score": score_of.get(i, {}) if False else score_of.get((i, pid), "") if pid else "",
            "verdict": v, "district_code": code, "district_name": dist_name.get(code, ""),
            "district_method": method, "locality_quoted": loc, "locality_source": locsrc,
            "district_in_zone_list": ("" if not code else "yes" if code in zone_codes else "no"),
            "evidence_note": j["note"].strip(),
        })
    for w in warnings:
        print("note:", w)
    if errors:
        for e in errors[:60]:
            print("ERROR:", e, file=sys.stderr)
        print(f"{len(errors)} errors; nothing written", file=sys.stderr)
        return 1

    out.sort(key=lambda x: (x["register_row"], {"match": 0, "possible": 1, "no_match": 2}[x["verdict"]]))
    write_table(OUT_VERDICTS, list(out[0].keys()), out, delim="\t")

    # One district per register row: the judgment lines of a row must agree on it.
    row_code: dict[int, str] = {}
    row_method: dict[int, str] = {}
    row_matched: dict[int, set] = defaultdict(set)
    conflicts = []
    for o in out:
        i = o["register_row"]
        if o["district_code"]:
            if row_code.get(i, o["district_code"]) != o["district_code"]:
                conflicts.append(i)
            row_code.setdefault(i, o["district_code"])
            row_method.setdefault(i, o["district_method"])
        if o["verdict"] == "match":
            row_matched[i].add(o["candidate_place_id"])
    if conflicts:
        print("ERROR: rows with two different districts:", sorted(set(conflicts)), file=sys.stderr)
        return 1

    counts = defaultdict(lambda: {"auqaf_rows_with_district": 0, "of_which_matched_to_place": 0,
                                  "of_which_matched_in_final": 0, "by_stated": 0, "by_matched_place": 0,
                                  "by_locality": 0})
    for i, code in row_code.items():
        c = counts[code]
        c["auqaf_rows_with_district"] += 1
        c["by_" + {"stated_in_register": "stated", "matched_place": "matched_place",
                   "locality_in_name": "locality"}[row_method[i]]] += 1
        if row_matched[i]:
            c["of_which_matched_to_place"] += 1
            if any(by_id[x]["in_final"] == "yes" for x in row_matched[i]):
                c["of_which_matched_in_final"] += 1
    crow = [{"district_code": k, "district_name": dist_name[k], "province": prov_of[k], **v}
            for k, v in sorted(counts.items())]
    write_table(OUT_COUNTS, ["district_code", "district_name", "province", "auqaf_rows_with_district",
                             "of_which_matched_to_place", "of_which_matched_in_final", "by_stated",
                             "by_matched_place", "by_locality"], crow)

    # checks
    checks = []

    def chk(name, value, expect, ok, note=""):
        checks.append({"check": name, "value": value, "expected": expect, "ok": "yes" if ok else "NO", "note": note})

    nrows = len(reg)
    row_verdict = {}
    for o in out:
        i = o["register_row"]
        rank = {"match": 0, "possible": 1, "no_match": 2}[o["verdict"]]
        row_verdict[i] = min(row_verdict.get(i, 9), rank)
    chk("register rows", nrows, 560, nrows == 560)
    chk("rows judged", len(row_verdict), nrows, len(row_verdict) == nrows)
    for prov in ("Punjab", "Sindh"):
        idx = [i for i, r in enumerate(reg) if r["province"] == prov]
        for k, lab in ((0, "match"), (1, "possible"), (2, "no_match")):
            chk(f"{prov}: rows whose best verdict is {lab}", sum(1 for i in idx if row_verdict[i] == k), "", True)
        chk(f"{prov}: rows with a district", sum(1 for i in idx if i in row_code), "", True)
    for m in ("stated_in_register", "matched_place", "locality_in_name"):
        chk(f"rows with district by {m}", sum(1 for i in row_method if row_method[i] == m), "", True)
    stated_rows = [i for i, r in enumerate(reg) if r["district_code"]]
    disagree = [i for i in stated_rows if row_code.get(i) not in (None, reg[i]["district_code"])]
    chk("rows with a register-stated district given a different one", len(disagree), 0, not disagree,
        ";".join(map(str, disagree)))
    multi = [i for i, s in row_matched.items() if len(s) > 1]
    chk("rows matched to more than one place (duplicates in the verified db)", len(multi), "", True,
        ";".join(map(str, sorted(multi))))
    place_rows = defaultdict(set)
    for i, s in row_matched.items():
        for x in s:
            place_rows[x].add(i)
    shared = {x: sorted(v) for x, v in place_rows.items() if len(v) > 1}
    chk("places matched by more than one register row", len(shared), "", True,
        "; ".join(f"{x}<-{v}" for x, v in sorted(shared.items())))
    outz = [o for o in out if o["district_in_zone_list"] == "no"]
    chk("district outside the zone/circle's analyst list", len(outz), "", True,
        "; ".join(f"row {o['register_row']} {o['district_code']}" for o in outz))
    crossp = [i for i, c in row_code.items() if prov_of[c] != reg[i]["province"]]
    chk("rows in the Punjab register whose district is Islamabad (a different province)", len(crossp), "", True,
        ";".join(map(str, sorted(crossp))))
    nodist = [i for i in row_matched if i not in row_code]
    chk("rows matched to a place but left without a district", len(nodist), "", True,
        ";".join(map(str, sorted(nodist))))
    analyst = [o["register_row"] for o in out if o["locality_source"] == "analyst"]
    chk("rows whose district rests on the analyst's knowledge of a locality", len(set(analyst)), "", True,
        ";".join(map(str, sorted(set(analyst)))))
    matched_ids = {x for s in row_matched.values() for x in s}
    for t, n in sorted(Counter(by_id[x]["tier"] for x in matched_ids).items()):
        chk(f"matched places of tier {t}", n, "", True)
    chk("distinct places matched", len(matched_ids), "", True)
    chk("distinct matched places with in_final == yes", sum(1 for x in matched_ids if by_id[x]["in_final"] == "yes"), "", True)
    chk("register rows matched to an in_final place",
        sum(1 for s in row_matched.values() if any(by_id[x]["in_final"] == "yes" for x in s)), "", True)
    chk("sum of district counts equals rows with a district", sum(c["auqaf_rows_with_district"] for c in crow),
        len(row_code), sum(c["auqaf_rows_with_district"] for c in crow) == len(row_code))
    write_table(OUT_CHECKS, ["check", "value", "expected", "ok", "note"], checks)
    bad = [c for c in checks if c["ok"] != "yes"]
    for c in checks:
        print(f"{c['ok']:>3}  {c['check']}: {c['value']}" + (f"  ({c['note'][:120]})" if c["note"] else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
