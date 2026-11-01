"""
Verify two intermediary-sourced core inputs against the publisher's own release, and re-check the files.

1. Census 2023. The research reads it through the PakPC2023 0.2.0 R package (a third-party repackaging).
   Here it is compared, district by district, with the Pakistan Bureau of Statistics' own district-wise
   tables (pbs.gov.pk/census/, Tables 1, 6 and 12, PDF), for every district both cover:
     population, urban population and urban share         (Table 1)
     population 10+, literate 10+ and literacy rate,       (Table 12)
       total, female and male
     girls 15-19 and women 20-24: total and ever married   (Table 6; the research's girls_15_19_ever_married)
   The package is summed to districts exactly as outcomes/build_census_outcomes.py and
   build_census_extended.py sum it (all census units of a district, counts first, rates last).

2. MICS 6. Punjab 2017-18 came from an opendata.com.pk mirror, Sindh 2018-19 from the Sindh Bureau
   of Statistics. Checked here:
     - byte identity (sha256) of each mirror file with the copy the publisher serves, where the
       publisher's copy could be obtained whole;
     - for Punjab Vol. III, whose official copy survives only truncated in the Wayback Machine, that
       the capture is an exact byte prefix of the mirror, and then the district values the research
       uses (mics_reading_skills = LN.22a, mics_married_before_15/18 = PR.4a/PR.4b) against the
       district tables of the official, hash-identical Vol. II.

Every downloaded file is listed with URL, date and sha256 in downloads.tsv; a hash that no longer
matches fails the run. Writes census_pbs_vs_package.csv and mics_official_vs_mirror.csv next to this
file. Exits 1 on any mismatch beyond rounding that is not listed in EXPLAINED with its reason.

Usage (from the repo root):
  python pipeline/gis/research/provenance/official/verify_official.py
Needs pdfplumber, pandas, pyreadr. The downloads live in pipeline/gis/sources/ (gitignored); fetch
them again from the URLs in downloads.tsv.
"""
import csv, hashlib, json, re, sys
from pathlib import Path

import pandas as pd
import pdfplumber
import pyreadr

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[2]
SRC = GIS / "sources"
PKG = SRC / "census_pakpc2023/PakPC2023/data"
PBS = SRC / "census_pbs_official"
MICS_LONG = GIS / "outcomes/mics_district_long.csv"

COUNT_TOL = 0          # census counts must agree exactly
RATE_TOL_2DP = 0.005 + 1e-9   # PBS prints rates to 2 decimals; package rates are computed unrounded
MICS_TOL_1DP = 0.05 + 1e-6    # Vol. II prints 1 decimal; Vol. III (via the builder) 2 decimals

# Known differences, each with its diagnosis: (dataset, district, indicator) -> (category, reason).
#   research_input_error: PBS is right and the value the research uses is wrong (fix the builder or the package
#                         reading, then delete the entry: an entry whose difference has gone fails the run as stale)
#   research_input_gap:   the research has no value where the publisher has one
#   package_error_corrected: the PakPC2023 package itself differs from PBS, and the builder corrects it, so the
#                         "[as built]" rows agree with PBS
# The run prints every entry it uses; it does not fail on them. It fails on any mismatch not listed here.
# On 31 October 2026 the three research_input_error entries (Tando Muhammad Khan, Muzaffargarh, Batagram) and
# the research_input_gap (Jhelum PR.4a) were fixed in the builders and deleted here (HANDOVER 9.465).
TMK = ("package_error_corrected",
       "PakPC2023 0.2.0 TABLE_01 has no row for the TANDO MUHAMMAD KHAN taluka (PBS Table 1: 272,427 people, urban "
       "114,406). outcomes/build_census_outcomes.py adds it from PBS's own table (outcomes/census_pbs_supplement.csv), "
       "so the [as built] rows for this district agree with PBS.")
EXPLAINED = {("census", "TANDO MUHAMMAD KHAN", _i): TMK for _i in ["pop2023", "urban_pop", "urban_share"]}

PROVINCE_FILES = {"PUNJAB": "punjab_districts", "SINDH": "sindh_districts", "KPK": "kp_districts",
                  "BALOCHISTAN": "balochistan_districts", "ISLAMABAD": "islamabad"}
T12_FILE = {"BALOCHISTAN": "table_12_balochistan_district"}   # PBS's own file name
# PBS district name (normalised) -> package district name (normalised), where they spell it differently
PBS_TO_PKG = {"TANDO ALLAHYAR": "TANDO AHYAR"}
# PBS unit headers in Tables 6 and 12 that name a district without the word DISTRICT
PBS_UNIT_ALIAS = {"MALAKAND PROTECTED AREA": "MALAKAND"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(s):
    s = re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r" DISTRICT$", "", s)


def num(tok):
    tok = tok.replace(",", "")
    return 0.0 if tok in ("-", "--", "") else float(tok)


NUMTOK = re.compile(r"^(-|-?[\d,]+(\.\d+)?)$")   # "-" is PBS's zero; growth rates can be negative


def lines(page, gap=1.0):
    """Text lines of a page as token lists. PBS's PDFs set the first digit of many numbers as a
    separate glyph run ("1 ,890,704"), so runs that touch (gap < 1pt) are joined into one token."""
    rows = {}
    for w in page.extract_words(x_tolerance=1.5):
        rows.setdefault(round(w["top"] / 2), []).append(w)
    out = []
    for k in sorted(rows):
        toks, px = [], None
        for w in sorted(rows[k], key=lambda w: w["x0"]):
            if toks and w["x0"] - px < gap:
                toks[-1] += w["text"]
            else:
                toks.append(w["text"])
            px = w["x1"]
        out.append(toks)
    return out


_CACHE = None


def pdf_lines(path):
    """Token lines of a whole PDF. Parsing takes minutes, so results are cached next to the downloads,
    keyed by the file's sha256: a changed file is parsed again."""
    global _CACHE
    cache_file = path.parent / "_lines_cache.json"
    if _CACHE is None:
        _CACHE = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    key = f"{path.name}:{sha256(path)}"
    if key not in _CACHE:
        with pdfplumber.open(str(path)) as p:
            _CACHE[key] = [t for page in p.pages for t in lines(page)]
        cache_file.write_text(json.dumps(_CACHE), encoding="utf-8")
    return _CACHE[key]


# ------------------------------------------------------------------ downloads
def check_downloads():
    bad = []
    with open(HERE / "downloads.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            p = GIS / r["local_path"]
            if not p.exists():
                bad.append(f"missing: {r['local_path']} (fetch {r['url']})")
            elif sha256(p) != r["sha256"]:
                bad.append(f"sha256 changed: {r['local_path']}")
    return bad


# ------------------------------------------------------------------ census, PBS side
def pbs_table1(path):
    """{district: {pop, rural_pop, urban_pop, urban_share_published}} from a PBS Table 1 district file.

    A district row is NAME DISTRICT followed by 11 numbers; a long name is set on its own line with
    the numbers on the next and the word DISTRICT on the one after. The next two 8-number rows are
    RURAL then URBAN (their labels sometimes land on a line of their own; '-' means none)."""
    out, ls = {}, pdf_lines(path)

    def nums(t, n):
        u = t[1:] if t and t[0] in ("RURAL", "URBAN") else t
        return [num(x) for x in u] if len(u) == n and all(NUMTOK.match(x) for x in u) else None

    for i, t in enumerate(ls):
        name = vals = None
        if "DISTRICT" in t and t.index("DISTRICT") > 0 and nums(t[t.index("DISTRICT") + 1:], 11):
            k = t.index("DISTRICT")
            name, vals = " ".join(t[:k]), nums(t[k + 1:], 11)
        elif (t and not any(NUMTOK.match(x) for x in t) and i + 2 < len(ls) and ls[i + 2] == ["DISTRICT"]
              and nums(ls[i + 1], 11)):
            name, vals = " ".join(t), nums(ls[i + 1], 11)
        if not name:
            continue
        sub = [r for r in (nums(x, 8) for x in ls[i + 1:i + 7]) if r][:2]
        rural, urban = (sub[0][0], sub[1][0]) if len(sub) == 2 else (None, None)
        if rural is not None and rural + urban != vals[1]:
            raise SystemExit(f"Table 1 parse: {path.name}: {name}: rural {rural} + urban {urban} != {vals[1]}")
        out[norm(name)] = {"pop": vals[1], "urban_share_published": vals[7], "rural_pop": rural, "urban_pop": urban}
    return out


def pbs_table12(path):
    """{district: {indicator: [12 values]}}: TOTAL (all, male, female, trans), RURAL (...), URBAN (...)."""
    out, cur = {}, None
    for t in pdf_lines(path):
        if not t:
            continue
        if " ".join(t) in PBS_UNIT_ALIAS:
            cur = PBS_UNIT_ALIAS[" ".join(t)]
            out.setdefault(cur, {})
            continue
        if all(not NUMTOK.match(x) for x in t) and t[-1] in ("DISTRICT", "TEHSIL", "TALUKA", "SUB-DIVISION",
                                                                "SUB-TEHSIL", "AGENCY", "AREA", "CITY") or (
                len(t) >= 2 and t[-1] == "DISTRICT"):
            cur = norm(" ".join(t)) if t[-1] == "DISTRICT" else None
            if cur:
                out.setdefault(cur, {})
            continue
        if cur is None or len(t) < 13:
            continue
        vals, label = t[-12:], " ".join(t[:-12])
        if label in ("Population >=10", "Literate >=10", "Literate %") and all(NUMTOK.match(v) for v in vals):
            out[cur].setdefault(label, [num(v) for v in vals])
    return out


def pbs_table6(path):
    """{district: {(locality, sex, age): (total, never_married)}} for ages 15-19 and 20-24."""
    out, cur, loc, sex = {}, None, None, None
    for t in pdf_lines(path):
        s = " ".join(t)
        if (t and t[-1] == "DISTRICT" and not any(NUMTOK.match(x) for x in t)) or s in PBS_UNIT_ALIAS:
            cur, loc, sex = PBS_UNIT_ALIAS.get(s, norm(s)), None, None
            out.setdefault(cur, {})
            continue
        if s in ("ALL LOCALITIES", "RURAL", "URBAN"):
            loc = s
            continue
        if s in ("ALL SEXES", "MALE", "FEMALE", "TRANSGENDER"):
            sex = s
            continue
        m = re.match(r"^(15|20) -+ (19|24)$", " ".join(t[:3])) if len(t) >= 9 else None
        if cur and loc and sex and m:
            vals = t[-6:]
            if all(NUMTOK.match(v) for v in vals):
                out[cur].setdefault((loc, sex, f"{m.group(1)}-{m.group(2)}"), (num(vals[0]), num(vals[1])))
    return out


# ------------------------------------------------------------------ census, package side
PKG_ALIAS = {"TANDO ALLAHYAR": "TANDO AHYAR"}   # the package's TABLE_06 and TABLE_12 spelling -> its TABLE_01 one


def pkg_norm(s):
    return PKG_ALIAS.get(norm(s), norm(s))


def package():
    t1 = pyreadr.read_r(str(PKG / "TABLE_01.RData"))["TABLE_01"]
    t1["D"] = t1.DISTRICT.map(pkg_norm)
    # Grouped on the district name alone, as the builders do: 180 TABLE_12 rows (12 units) carry no
    # PROVINCE, and TABLE_06 spells Khyber Pakhtunkhwa KP where TABLE_01 has KPK.
    prov = t1.groupby("D").PROVINCE.first()
    pop = t1[t1.REGION == "OVERALL"].groupby("D").ALL_SEXES.sum()
    urb = t1[t1.REGION == "URBAN"].groupby("D").ALL_SEXES.sum(min_count=1).reindex(pop.index).fillna(0)
    p = pd.DataFrame({"PROVINCE": prov, "pop": pop, "urban_pop": urb})
    t12 = pyreadr.read_r(str(PKG / "TABLE_12.RData"))["TABLE_12"]
    t12["D"] = t12.DISTRICT.map(pkg_norm)
    for var, tag in [("Population >=10", "pop10"), ("Literate >=10", "lit10")]:
        x = t12[t12.VARS == var].groupby("D")[["ALL_SEXES_OVERALL", "FEMALE_OVERALL", "MALE_OVERALL"]].sum()
        x.columns = [f"{tag}_all", f"{tag}_fem", f"{tag}_mal"]
        p = p.join(x)
    t6 = pyreadr.read_r(str(PKG / "TABLE_06.RData"))["TABLE_06"]
    t6["D"] = t6.DISTRICT.map(pkg_norm)
    t6["ag"] = t6.AGE_GROUP.astype(str).str.replace(r"\s+", "", regex=True)
    t6["ever"] = t6.MARITAL_STATUS.astype(str).str.strip() != "NEVER MARRIED"
    for ag, tag in [("15-19", "1519"), ("20-24", "2024")]:
        x = t6[t6.ag == ag]
        for col, s in [("FEMALE_OVERALL", "f"), ("MALE_OVERALL", "m"), ("FEMALE_RURAL", "frur")]:
            p = p.join(x.groupby("D")[col].sum().rename(f"pop_{s}{tag}"))
            p = p.join(x[x.ever].groupby("D")[col].sum().rename(f"ever_{s}{tag}"))
    return p.reset_index().rename(columns={"index": "D"})


def census():
    rows, pk = [], package()
    pbs_all = {}
    for prov, stem in PROVINCE_FILES.items():
        fix = lambda tab: {PBS_TO_PKG.get(k, k): v for k, v in tab.items()}
        t1 = fix(pbs_table1(PBS / f"table_1_{stem}.pdf"))
        t12 = fix(pbs_table12(PBS / f"{T12_FILE.get(prov, 'table_12_' + stem)}.pdf"))
        t6 = fix(pbs_table6(PBS / f"table_6_{stem}.pdf"))
        for d in set(t1) | set(t12) | set(t6):
            pbs_all[(prov, d)] = (t1.get(d), t12.get(d), t6.get(d))
    pkd = {(r["PROVINCE"], r["D"]): r for r in pk.to_dict("records")}
    pbs_keys = {k: k for k in pbs_all}

    def add(prov, d, ind, kind, pv, bv, tol, source_table):
        if pv is None or bv is None or pd.isna(pv) or pd.isna(bv):
            status, diff = "NOT_COMPARED", ""
        else:
            diff = round(float(pv) - float(bv), 6)
            status = "match" if diff == 0 else ("rounding" if abs(diff) <= tol else "MISMATCH")
        cat, note = EXPLAINED.get(("census", d, ind), ("", ""))
        rows.append({"province": prov, "district": d, "indicator": ind, "kind": kind, "pbs_table": source_table,
                     "package_value": pv, "pbs_value": bv, "difference": diff, "tolerance": tol,
                     "status": status, "category": cat if status in ("MISMATCH", "NOT_COMPARED") else "",
                     "explanation": note if status in ("MISMATCH", "NOT_COMPARED") else "",
                     "_key": ("census", d, ind)})

    for key in sorted(set(pkd) | set(pbs_keys)):
        prov, d = key
        if key not in pbs_keys:
            add(prov, d, "district_present", "coverage", 1, None, 0, "Table 1")
            continue
        if key not in pkd:
            add(prov, d, "district_present", "coverage", None, 1, 0, "Table 1")
            continue
        t1, t12, t6 = pbs_all[pbs_keys[key]]
        r = pkd[key]
        if t1:
            add(prov, d, "pop2023", "count", r["pop"], t1["pop"], COUNT_TOL, "Table 1")
            add(prov, d, "urban_pop", "count", r["urban_pop"], t1["urban_pop"], COUNT_TOL, "Table 1")
            add(prov, d, "urban_share", "rate (package computed; PBS published, 2 dp)",
                round(100 * r["urban_pop"] / r["pop"], 6), t1["urban_share_published"], RATE_TOL_2DP, "Table 1")
        else:
            add(prov, d, "pop2023", "count", r["pop"], None, COUNT_TOL, "Table 1")
        if t12 and all(k in t12 for k in ("Population >=10", "Literate >=10", "Literate %")):
            for j, sx, tag in [(0, "all", "literacy"), (2, "fem", "literacy_female"), (1, "mal", "literacy_male")]:
                add(prov, d, f"pop10_{sx}", "count", r[f"pop10_{sx}"], t12["Population >=10"][j], COUNT_TOL, "Table 12")
                add(prov, d, f"literate10_{sx}", "count", r[f"lit10_{sx}"], t12["Literate >=10"][j], COUNT_TOL, "Table 12")
                add(prov, d, tag, "rate (package computed; PBS published, 2 dp)",
                    round(100 * r[f"lit10_{sx}"] / r[f"pop10_{sx}"], 6), t12["Literate %"][j], RATE_TOL_2DP, "Table 12")
        else:
            add(prov, d, "literacy", "rate", None, None, RATE_TOL_2DP, "Table 12")
        if t6:
            for (loc, sex, age, s, tag) in [("ALL LOCALITIES", "FEMALE", "15-19", "f", "1519"),
                                            ("ALL LOCALITIES", "MALE", "15-19", "m", "1519"),
                                            ("RURAL", "FEMALE", "15-19", "frur", "1519"),
                                            ("ALL LOCALITIES", "FEMALE", "20-24", "f", "2024")]:
                v = t6.get((loc, sex, age))
                if v is None:
                    add(prov, d, f"pop_{s}{tag}", "count", r[f"pop_{s}{tag}"], None, COUNT_TOL, "Table 6")
                    continue
                tot, never = v
                add(prov, d, f"pop_{s}{tag}", "count", r[f"pop_{s}{tag}"], tot, COUNT_TOL, "Table 6")
                add(prov, d, f"ever_married_{s}{tag}", "count", r[f"ever_{s}{tag}"], tot - never, COUNT_TOL, "Table 6")
                if s == "f" and tag == "1519":
                    add(prov, d, "girls_15_19_ever_married", "rate (both from counts)",
                        round(100 * r[f"ever_{s}{tag}"] / r[f"pop_{s}{tag}"], 6), round(100 * (tot - never) / tot, 6),
                        RATE_TOL_2DP, "Table 6")
        else:
            add(prov, d, "girls_15_19_ever_married", "rate", None, None, RATE_TOL_2DP, "Table 6")

    # The same counts as the research actually carries them: outcomes/build_census_outcomes.py's own
    # build_counts() (which keys every table to the units of Table 1 and drops what Table 1 lacks),
    # summed to its district names (census_crosswalk.DISTRICT_FIX, which also merges KEAMARI into
    # WEST KARACHI). The PBS counts are summed the same way.
    sys.path.insert(0, str(GIS / "outcomes"))
    from build_census_outcomes import build_counts      # noqa: E402  (read only; nothing is written)
    from census_crosswalk import DISTRICT_FIX           # noqa: E402
    built = build_counts(str(PKG)).groupby("D")[["all_sexes_all", "all_sexes_urb", "pop10_all", "lit10_all",
                                                  "pop10_fem", "lit10_fem", "pop10_mal", "lit10_mal"]].sum(min_count=1)
    agg = {}
    for (prov, d), (t1, t12, _) in pbs_all.items():
        k = DISTRICT_FIX.get(d, d)
        a = agg.setdefault(k, {"prov": prov, "n": 0})
        a["n"] += 1
        if t1:
            for f, v in [("all_sexes_all", t1["pop"]), ("all_sexes_urb", t1["urban_pop"])]:
                a[f] = a.get(f, 0) + (v if v is not None else float("nan"))
        if t12:
            for j, sx in [(0, "all"), (2, "fem"), (1, "mal")]:
                a[f"pop10_{sx}"] = a.get(f"pop10_{sx}", 0) + t12["Population >=10"][j]
                a[f"lit10_{sx}"] = a.get(f"lit10_{sx}", 0) + t12["Literate >=10"][j]
    for k in sorted(set(built.index) | set(agg)):
        prov = agg.get(k, {}).get("prov", "")
        for f, ind, tab in [("all_sexes_all", "pop2023", "Table 1"), ("all_sexes_urb", "urban_pop", "Table 1"),
                            ("pop10_all", "pop10_all", "Table 12"), ("lit10_all", "literate10_all", "Table 12"),
                            ("pop10_fem", "pop10_fem", "Table 12"), ("lit10_fem", "literate10_fem", "Table 12"),
                            ("pop10_mal", "pop10_mal", "Table 12"), ("lit10_mal", "literate10_mal", "Table 12")]:
            pv = built.loc[k, f] if k in built.index else None
            if f == "all_sexes_urb" and pv is not None and pd.isna(pv):
                pv = 0.0                                   # all-rural district: the builder's fillna(0)
            add(prov, k, f"{ind} [as built]", "count (builder's build_counts vs PBS)", pv, agg.get(k, {}).get(f),
                COUNT_TOL, tab)
        if k in built.index and k in agg and all(f in agg[k] for f in ("all_sexes_all", "all_sexes_urb", "lit10_all")):
            b, a = built.loc[k], agg[k]
            for ind, pv, bv in [
                    ("urban_share [as built]", 100 * b.all_sexes_urb / b.all_sexes_all if pd.notna(b.all_sexes_urb) else 0.0,
                     100 * a["all_sexes_urb"] / a["all_sexes_all"]),
                    ("literacy [as built]", 100 * b.lit10_all / b.pop10_all, 100 * a["lit10_all"] / a["pop10_all"]),
                    ("literacy_female [as built]", 100 * b.lit10_fem / b.pop10_fem, 100 * a["lit10_fem"] / a["pop10_fem"]),
                    ("literacy_male [as built]", 100 * b.lit10_mal / b.pop10_mal, 100 * a["lit10_mal"] / a["pop10_mal"])]:
                add(prov, k, ind, "rate (both from counts, as the builder computes it)", round(pv, 6), round(bv, 6),
                    RATE_TOL_2DP, "Table 1" if "urban" in ind else "Table 12")
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ MICS
MICS_HASH = [  # (mirror file, official file, what the official copy is)
    ("mics/punjab_mics_2017_18_vol2.pdf", "mics_official/bos_punjab_vol2_wb20240629.pdf",
     "Bureau of Statistics Punjab, MICS SFR Vol. II, as captured whole by the Wayback Machine 2024-06-29"),
    ("mics/sindh_mics_2018_19_sfr.pdf", "mics_official/sbos_sindh_mics_2018_19_sfr.pdf",
     "Sindh Bureau of Statistics, Sindh MICS 2018-19 SFR, fetched again from sbos.sindh.gov.pk 2026-10-31"),
]
MICS_PREFIX = [  # truncated official captures: must be an exact byte prefix of the mirror
    ("mics/punjab_mics_2017_18_vol3.pdf", "mics_official/bos_punjab_vol3_wb20240629.pdf",
     "Bureau of Statistics Punjab, MICS SFR Vol. III, Wayback capture 2024-06-29 (truncated)"),
    ("mics/punjab_mics_2017_18_vol3.pdf", "mics_official/bos_punjab_vol3_wb20230819.pdf",
     "Bureau of Statistics Punjab, MICS SFR Vol. III, Wayback capture 2023-08-19 (truncated)"),
]
# Vol. II district names -> the names the builder took from Vol. III
VOL2_ALIAS = {"M. B. Din": "Mandi Bahauddin", "N. Sahib": "Nankana Sahib"}


def vol2_tables(path):
    """{table: {district: [numbers]}} for D LN.4.1 (reading) and D PR.4.1W (women's early marriage)."""
    want = {"Table D LN.4.1": ("LN.4.1", 16), "Table D PR.4.1W": ("PR.4.1W", 14)}
    cache_file = path.parent / "_vol2_cache.json"
    key = f"{path.name}:{sha256(path)}"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    if key not in cache:
        pages = []
        with pdfplumber.open(str(path)) as p:
            for page in p.pages:
                txt = page.extract_text() or ""
                tab = next((v[0] for k, v in want.items() if txt.lstrip().startswith(k) or f"\n{k}:" in txt), None)
                if tab and "...." not in txt:          # not the table of contents
                    pages.append([tab, lines(page)])
        cache[key] = pages
        cache_file.write_text(json.dumps(cache), encoding="utf-8")
    ncols = {v[0]: v[1] for v in want.values()}
    out = {"LN.4.1": {}, "PR.4.1W": {}}
    for name, page_lines in cache[key]:
        n = ncols[name]
        section, pending = "District", None   # continuation pages list districts only
        for t in page_lines:
            if t in (["Division"], ["District"]):
                section, pending = t[0], None
                continue
            if t and all(re.match(r"^[A-Z][A-Za-z.]*$", x) for x in t) and len(t) <= 3:
                pending = " ".join(t)          # a district name set on its own line (DG Khan, PR.4.1W)
                continue
            k = next((i for i, x in enumerate(t) if NUMTOK.match(x) and x != "-"), None)
            if k is None:
                pending = None
                continue
            label, vals = (" ".join(t[:k]), t[k:]) if k > 0 else (pending, t)
            pending = None
            if not label or label == "Punjab" or section != "District" or len(vals) != n:
                continue
            if not all(NUMTOK.match(v) for v in vals):
                continue
            out[name].setdefault(VOL2_ALIAS.get(label, label), [num(v) for v in vals])
    return out


def mics():
    rows = []
    for mirror, official, what in MICS_HASH:
        a, b = sha256(SRC / mirror), sha256(SRC / official)
        rows.append({"check": "sha256 identity", "survey": mirror, "district": "", "indicator": "",
                     "mirror_value": a, "official_value": b, "official_source": what,
                     "status": "match" if a == b else "MISMATCH", "explanation": ""})
    for mirror, official, what in MICS_PREFIX:
        n = (SRC / official).stat().st_size
        with open(SRC / mirror, "rb") as f:
            a = hashlib.sha256(f.read(n)).hexdigest()
        b = sha256(SRC / official)
        total = (SRC / mirror).stat().st_size
        rows.append({"check": f"byte prefix ({n:,} of {total:,} bytes, {100 * n / total:.0f}%)", "survey": mirror,
                     "district": "", "indicator": "", "mirror_value": a, "official_value": b, "official_source": what,
                     "status": "match" if a == b else "MISMATCH", "explanation": ""})

    v2 = vol2_tables(SRC / "mics_official/bos_punjab_vol2_wb20240629.pdf")
    long = pd.read_csv(MICS_LONG)
    long = long[long.survey == "Punjab MICS 2017-18"]
    spec = [("LN.22a", "mics_reading_skills", "LN.4.1", 13), ("PR.4a", "mics_married_before_15", "PR.4.1W", 6),
            ("PR.4b", "mics_married_before_18", "PR.4.1W", 7)]
    for code, ind, tab, j in spec:
        mine = long[long.code == code].drop_duplicates("mics_district").set_index("mics_district").value
        for d in sorted(set(mine.index) | set(v2[tab])):
            mv = mine.get(d)
            ov = v2[tab][d][j] if d in v2[tab] else None
            if mv is None or ov is None:
                status, diff = "NOT_COMPARED", ""
            else:
                diff = round(float(mv) - ov, 6)
                status = "match" if abs(diff) <= 1e-9 else ("rounding" if abs(diff) <= MICS_TOL_1DP else "MISMATCH")
            cat, why = EXPLAINED.get(("mics", d, ind), ("", "")) if status in ("MISMATCH", "NOT_COMPARED") else ("", "")
            rows.append({"check": f"district value, Vol. III (mirror, via outcomes/mics_district_long.csv) vs "
                                  f"Vol. II table D {tab} (official)", "survey": "Punjab MICS 2017-18",
                         "district": d, "indicator": f"{ind} ({code})", "mirror_value": mv, "official_value": ov,
                         "official_source": "BoS Punjab Vol. II (sha256-identical to the official file)",
                         "status": status, "category": cat, "explanation": why, "difference": diff,
                         "_key": ("mics", d, ind)})
    return pd.DataFrame(rows)


def main():
    bad = check_downloads()
    for b in bad:
        print("DOWNLOAD:", b)
    c, m = census(), mics()
    used = set(c.loc[c.explanation != "", "_key"]) | set(m.loc[m.explanation != "", "_key"])
    c.drop(columns="_key").to_csv(HERE / "census_pbs_vs_package.csv", index=False)
    m.drop(columns="_key").to_csv(HERE / "mics_official_vs_mirror.csv", index=False)

    cmp_ = c[c.status != "NOT_COMPARED"]
    raw, built = cmp_[~cmp_.indicator.str.contains(r"\[as built\]")], cmp_[cmp_.indicator.str.contains(r"\[as built\]")]
    print(f"census, package tables vs PBS: {raw.district.nunique()} districts, {len(raw)} values:",
          raw.status.value_counts().to_dict())
    print(f"census, as the builder carries it vs PBS: {built.district.nunique()} districts, {len(built)} values:",
          built.status.value_counts().to_dict())
    print("mics:", m.status.value_counts().to_dict())

    known = pd.concat([c[c.category != ""][["district", "indicator", "category", "explanation"]],
                       m[m.category != ""][["district", "indicator", "category", "explanation"]]])
    for (cat, why), g in known.groupby(["category", "explanation"]):
        print(f"KNOWN {cat}: {', '.join(sorted(set(g.district)))} ({len(g)} values): {why}")

    fails = []
    for df, tag in [(c, "census"), (m, "mics")]:
        for _, r in df[(df.status == "MISMATCH") & (df.explanation == "")].iterrows():
            fails.append(f"{tag}: mismatch: {r.get('district', '')} {r.get('indicator', '')} {r.get('check', '')}")
        # a value that could not be compared is not verified either
        for _, r in df[(df.status == "NOT_COMPARED") & (df.explanation == "")].iterrows():
            fails.append(f"{tag}: not compared: {r.get('province', '')} {r.get('district', '')} {r.get('indicator', '')}")
    for k in sorted(set(EXPLAINED) - used):
        fails.append(f"stale explanation (that difference is gone; delete the entry): {k}")
    for f in fails[:80]:
        print("FAIL", f)
    if bad or fails:
        print(f"{len(bad)} download problems, {len(fails)} unexplained mismatches, gaps or stale explanations")
        sys.exit(1)
    print("every comparison agrees within rounding, or is a listed, diagnosed difference")


if __name__ == "__main__":
    main()
