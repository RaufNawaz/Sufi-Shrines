"""The provincial Auqaf urs calendars, transcribed, parsed and matched to places with a point.

Purpose: the urs event study (stata/U_urs.do, build_urs_panel.py) needs shrines whose urs is dated in the
Hijri calendar, with a point. The archive itself gives 18. The Punjab and Sindh Auqaf departments publish
official urs calendars; this script turns them into the same kind of input.

Reads (raw pages, gitignored, kept locally; hashes recorded in auqaf_urs_sources.csv):
    sources/shrine_dbs/registers/punjab_auqaf_web/event-calendar.html
    sources/shrine_dbs/registers/sindh_arazud/calendar-of-annual-urs-of-auqaf-department.html
    research/auqaf/auqaf_match_verdicts.tsv            (register rows already judged against places)
    shrine_sources/registers/auqaf_registers.csv       (the register rows those verdicts refer to)
    shrine_sources/verified_db/shrines_verified.csv    (places, with points)
    auqaf_urs_judgments.tsv                            (HAND input: one verdict per calendar entry)
    auqaf_urs_spotcheck.tsv                            (HAND input: the 25-match spot check)
Writes, beside this script:
    auqaf_urs_calendar.csv    1. the calendars verbatim, one row per entry
    auqaf_urs_dates.csv       2. each date as written, parsed into a calendar system (one row per observance)
    auqaf_urs_candidates.tsv  4a. mechanical candidates for each entry (register rows and places), for judging
    auqaf_urs_matches.csv     4b. the hand verdicts joined to entries, places and points
    auqaf_vs_archive_dates.csv    the Auqaf date beside the archive's, where a matched place is an archive shrine
    auqaf_urs_checks.csv      every count and invariant; the script exits 1 if one fails
Also reads urs_windows.csv and data/shrines.csv (the archive's own dates) for the comparison.
auqaf_urs_windows.csv (3.) is written by export_auqaf_urs_windows.ts from auqaf_urs_dates.csv; this script
checks it against the dates (run the builder, the exporter, then the builder again). See README_auqaf_urs.md.

Rules (CLAUDE.md RULE 2): a date the source does not state stays empty. A weekday rule ("First Friday of
Muharram") is month precision with rule_based = 1, as src/lib/data/ursDates.ts does. A bare "Rabi" or
"Jamadi" gets no month. Punjabi solar (desi) months are recorded as written and never converted.

Run:  PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python -I pipeline/gis/research/urs/build_auqaf_urs.py
"""
from __future__ import annotations

import calendar as pycal
import csv
import hashlib
import html
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
REG = GIS / "sources/shrine_dbs/registers"
PUNJAB_FILE = REG / "punjab_auqaf_web/event-calendar.html"
SINDH_FILE = REG / "sindh_arazud/calendar-of-annual-urs-of-auqaf-department.html"
PUNJAB_URL = "https://auqaf.punjab.gov.pk/event-calendar"
SINDH_URL = "https://arazud.sindh.gov.pk/calendar-of-annual-urs-of-auqaf-department"
SOURCES = HERE / "auqaf_urs_sources.csv"
VERDICTS = GIS / "research/auqaf/auqaf_match_verdicts.tsv"
REGISTER = GIS / "shrine_sources/registers/auqaf_registers.csv"
VERIFIED = GIS / "shrine_sources/verified_db/shrines_verified.csv"
DICTIONARY = GIS / "boundaries/pk_dictionary.csv"
JUDGMENTS = HERE / "auqaf_urs_judgments.tsv"
SPOTCHECK = HERE / "auqaf_urs_spotcheck.tsv"
OUT_CAL = HERE / "auqaf_urs_calendar.csv"
OUT_DATES = HERE / "auqaf_urs_dates.csv"
OUT_CAND = HERE / "auqaf_urs_candidates.tsv"
OUT_MATCH = HERE / "auqaf_urs_matches.csv"
OUT_CHECKS = HERE / "auqaf_urs_checks.csv"
WINDOWS = HERE / "auqaf_urs_windows.csv"
SPOT_SEED, SPOT_N = 20261101, 25

# Entries per heading, counted by eye on the rendered pages on 1 November 2026, and independently below
# by counting <li> items (Punjab) and numbered rows (Sindh) in the raw HTML.
PUNJAB_EXPECTED = {"Data Darbar": 1, "Lahore Zone": 64, "Gujranwala Zone": 33, "Rawalpindi Zone": 10,
                   "Faisalabad Zone": 13, "Sargodha Zone": 16, "Pakpattan Zone": 29, "Multan Zone": 17,
                   "Bahawalpur Zone": 11, "Dera Ghazi Khan Zone": 18}
SINDH_EXPECTED = {"Karachi": 24, "Hyderabad": 16, "Sukkur": 5, "Larkana": 2, "": 1}  # "": serial 36
SINDH_SERIALS = 48
ZONE_CODE = {"Data Darbar": "DD", "Lahore Zone": "LHR", "Gujranwala Zone": "GUJ", "Rawalpindi Zone": "RWP",
             "Faisalabad Zone": "FSD", "Sargodha Zone": "SGD", "Pakpattan Zone": "PPT", "Multan Zone": "MUL",
             "Bahawalpur Zone": "BWP", "Dera Ghazi Khan Zone": "DGK"}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean(s: str) -> str:
    """Text of an HTML fragment as a browser renders it: tags dropped, entities decoded, runs of
    whitespace (including no-break spaces) collapsed."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"[ \t\r\n\xa0]+", " ", s).strip()


def write_csv(p: Path, cols: list[str], rows: list[dict], delim=","):
    kw = {"quoting": csv.QUOTE_NONE, "quotechar": None, "escapechar": None} if delim == "\t" else {}
    if delim == "\t":
        for r in rows:
            for k in cols:
                if "\t" in str(r.get(k, "")) or "\n" in str(r.get(k, "")):
                    sys.exit(f"{p.name}: tab or newline in a cell: {r.get(k)!r}")
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=delim, lineterminator="\n", extrasaction="ignore", **kw)
        w.writeheader()
        w.writerows(rows)


def read_table(p: Path, delim=",") -> list[dict]:
    kw = {"quoting": csv.QUOTE_NONE, "quotechar": None} if delim == "\t" else {}
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=delim, **kw))


# ================================================================ 1. transcription
CAL_COLS = ["entry_id", "province", "unit_kind", "unit", "entry_no", "section_heading", "name_as_written",
            "location_as_written", "date_as_written", "remarks_as_written", "source_url", "source_file",
            "source_sha256"]


def transcribe_punjab(checks: list) -> list[dict]:
    t = PUNJAB_FILE.read_text(encoding="utf-8")
    t = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    digest = sha256(PUNJAB_FILE)
    rows, zone, n = [], None, 0
    # the first table is the in-page list of zones; the calendar is the second
    tables = re.findall(r"<table.*?</table>", t, flags=re.S)
    if len(tables) != 2:
        sys.exit(f"punjab: expected 2 tables, found {len(tables)}")
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tables[1], flags=re.S):
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", tr, flags=re.S)
        if h3:
            zone, n = clean(h3.group(1)), 0
            if zone not in PUNJAB_EXPECTED:
                sys.exit(f"punjab: unknown heading {zone!r}")
            continue
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)
        if len(cells) != 2 or len(re.findall(r"<li", cells[0])) != 1:
            sys.exit(f"punjab: row is not one name and one date: {clean(tr)!r}")
        n += 1
        rows.append(dict(entry_id=f"PB-{ZONE_CODE[zone]}-{n:02d}", province="Punjab",
                         unit_kind="zone", unit=zone, entry_no=n, section_heading=zone,
                         name_as_written=clean(cells[0]), location_as_written="",
                         date_as_written=clean(cells[1]), remarks_as_written="", source_url=PUNJAB_URL,
                         source_file=PUNJAB_FILE.relative_to(GIS).as_posix(), source_sha256=digest))
    # independent count: <li> items between one zone heading and the next, in the raw HTML
    heads = [(m.start(), clean(m.group(1))) for m in re.finditer(r"<h3[^>]*>(.*?)</h3>", tables[1], flags=re.S)]
    raw = {}
    for k, (pos, h) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(tables[1])
        raw[h] = tables[1][pos:end].count("<li")
    parsed = Counter(r["unit"] for r in rows)
    for z, exp in PUNJAB_EXPECTED.items():
        checks.append(("count", f"Punjab {z}: entries parsed = <li> in raw HTML = expected", exp,
                       f"{parsed[z]} / {raw.get(z)}", parsed[z] == exp and raw.get(z) == exp))
    return rows


def transcribe_sindh(checks: list) -> list[dict]:
    t = SINDH_FILE.read_text(encoding="utf-8")
    t = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    digest = sha256(SINDH_FILE)
    tables = re.findall(r"<table.*?</table>", t, flags=re.S)
    if len(tables) != 1:
        sys.exit(f"sindh: expected 1 table, found {len(tables)}")
    rows, heading = [], None
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", tables[0], flags=re.S)
    header = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", trs[0], flags=re.S)]
    if header != ["SR. NO.", "NAME OF DARGAH", "LOCATION", "DIVISION", "DATE OF ISLAMIC CALENDER", "REMARKS"]:
        sys.exit(f"sindh: header changed: {header}")
    for tr in trs[1:]:
        cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
        if len(cells) == 1:
            heading = cells[0]
            continue
        if len(cells) != 6 or not cells[0].isdigit():
            sys.exit(f"sindh: unexpected row {cells}")
        sr = int(cells[0])
        rows.append(dict(entry_id=f"SD-{sr:02d}", province="Sindh", unit_kind="division", unit=cells[3],
                         entry_no=sr, section_heading=heading, name_as_written=cells[1],
                         location_as_written=cells[2], date_as_written=cells[4], remarks_as_written=cells[5],
                         source_url=SINDH_URL, source_file=SINDH_FILE.relative_to(GIS).as_posix(),
                         source_sha256=digest))
    serials = [r["entry_no"] for r in rows]
    raw = len(re.findall(r"<tr>\s*<td[^>]*>\s*<h5>\d+</h5>", tables[0]))
    checks.append(("count", "Sindh: serials run 1..48 in order, once each; numbered <tr> in raw HTML",
                   SINDH_SERIALS, f"{len(rows)} / {raw}",
                   serials == list(range(1, SINDH_SERIALS + 1)) and raw == SINDH_SERIALS))
    parsed = Counter(r["unit"] for r in rows)
    for d, exp in SINDH_EXPECTED.items():
        checks.append(("count", f"Sindh division {d or '(none: serial 36)'}: entries", exp, parsed[d],
                       parsed[d] == exp))
    return rows


# ================================================================ 2. date parsing
D = r"\d{1,2}(?:st|nd|rd|th)?"
HIJRI_RE = [  # (regex, month). Longest forms first; bare Rabi / Jamadi are matched separately as ambiguous.
    (r"\b(?:rabi|raib|ribi)[\s-]*(?:u[ls]|al)?[\s-]*(?:sani|thani|akhir|aakhir)\b", 4),
    (r"\b(?:rabi|raib|ribi)[\s-]*(?:u[ls]|al)?[\s-]*(?:awal|awwal|aval)\b", 3),
    (r"\bj[au]mad[aiy]?[\s-]*(?:u[ls]|al)?[\s-]*(?:sani|thani|akhir|aakhir)\b", 6),
    (r"\bj[au]mad[aiy]?[\s-]*(?:u[ls]|al)?[\s-]*(?:awal|awwal|ula)\b", 5),
    (r"\bm[ou]harr?am(?:[\s-]*ul[\s-]*haram)?\b", 1),
    (r"\bsafar(?:[\s-]*ul[\s-]*muzaff?ar)?\b", 2),
    (r"\brajab\b", 7),
    (r"\bsha'?ban\b", 8),
    (r"\bram(?:zan|adan|adhan)(?:\s+sharif)?\b", 9),
    (r"\bshaww?al\b", 10),
    (r"\bz[iu]l[\s-]*qa?'?d(?:ah)?\b|\bdhu[\s-]*al[\s-]*qa'?dah\b", 11),
    (r"\bz[iu]l[\s-]*hajj?(?:ah)?\b|\bdhu[\s-]*al[\s-]*hijjah\b", 12),
]
HIJRI_AMBIGUOUS = r"\b(?:rabi|jamadi|jumada)\b(?![\s-]*(?:u[ls]|al)?[\s-]*(?:sani|thani|akhir|awal|awwal|ula))"
EID_RE = r"\beid[\s-]*ul[\s-]*(adha|azha|fitr)\b"
HIJRI_NAMES = ["Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani", "Jumada al-Awwal", "Jumada al-Thani",
               "Rajab", "Shaban", "Ramadan", "Shawwal", "Dhu al-Qadah", "Dhu al-Hijjah"]
GREG = {"January": 1, "Jan": 1, "February": 2, "Feb": 2, "March": 3, "Mar": 3, "April": 4, "Apr": 4, "May": 5,
        "June": 6, "Jun": 6, "July": 7, "Jul": 7, "August": 8, "Aug": 8, "September": 9, "Sept": 9, "Sep": 9,
        "October": 10, "Oct": 10, "November": 11, "Nov": 11, "December": 12, "Dec": 12, "Decemeber": 12}
GREG_RE = r"\b(" + "|".join(sorted(GREG, key=len, reverse=True)) + r")\b"
# Punjabi solar (Bikrami / desi) months, numbered from Chet = 1 as the Bikrami year runs.
DESI = {"Chet": 1, "Chiter": 1, "Chaitar": 1, "Vaisakh": 2, "Visakh": 2, "Baisakh": 2, "Jeth": 3, "Jaith": 3,
        "Haar": 4, "Harh": 4, "Har": 4, "Sawan": 5, "Saawan": 5, "Bhadon": 6, "Bhadron": 6, "Assu": 7,
        "Asu": 7, "Katak": 8, "Kattak": 8, "Maghar": 9, "Poh": 10, "Magh": 11, "Phagan": 12, "Phagun": 12}
DESI_RE = r"\b(" + "|".join(sorted(DESI, key=len, reverse=True)) + r")\b"
DESI_NAMES = ["Chet", "Vaisakh", "Jeth", "Haar", "Sawan", "Bhadon", "Assu", "Katak", "Maghar", "Poh", "Magh",
              "Phagan"]
GREG_NAMES = list(pycal.month_name)[1:]
WEEKDAY = r"(?:Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday)"
ORD = r"(First|Frist|Ist|Last|Second|Third|Fourth|\d{1,2}(?:st|nd|rd|th)?)"
RULE_BEFORE = re.compile(ORD + r"\s+((?:Nau\s+Chandi\s+)?" + WEEKDAY + r"|Sat-Sun|Week|Day)(?:\s+of)?\s*$", re.I)
RULE_AFTER_DAY = re.compile(ORD + r"\s+(" + WEEKDAY + r")\s+after\s+(" + D + r")\s*$", re.I)
DAY_RUN = re.compile(r"((?:" + D + r"\s*(?:,|&|-|–|and)\s*)*" + D + r")\s*$", re.I)
# Text that may remain after the dates are read: separators, and labels that qualify a date without
# being one. Anything else left over fails the build (see EXPECTED_UNREAD).
FILLER = re.compile(r"^[\s,/&()\-]*$")
LABELS = {"(Mela)": "labelled 'Mela'", "(Urs)": "labelled 'Urs'", "(Last Week)": "'(Last Week)' as written"}
# Residue that is known and read as not part of any date. Keyed by entry_id; the build fails on any other.
EXPECTED_UNREAD: dict[str, str] = {}
TYPO = {"Ist": "'Ist' read as '1st'", "Frist": "'Frist' read as 'First'", "Decemeber": "'Decemeber' read as December",
        "Raibus": "'Raibus' read as 'Rabius'", "Chiter": "'Chiter' read as Chet"}
DATE_COLS = ["entry_id", "obs_no", "date_as_written", "calendar", "month", "month_name", "day_start", "month_end",
             "day_end", "rule_based", "rule_as_written", "precision", "label", "parse_note"]


def ordinal(s: str) -> int | None:
    s = s.lower()
    return {"first": 1, "frist": 1, "ist": 1, "1st": 1, "01": 1, "2nd": 2, "second": 2, "3rd": 3, "third": 3,
            "4th": 4, "fourth": 4}.get(s)


def month_hits(text: str) -> list[dict]:
    hits = []
    for rx, m in HIJRI_RE:
        for mo in re.finditer(rx, text, flags=re.I):
            hits.append(dict(cal="hijri", month=m, s=mo.start(), e=mo.end(), word=mo.group(0)))
    for mo in re.finditer(EID_RE, text, flags=re.I):
        hits.append(dict(cal="eid", month=12 if mo.group(1).lower() in ("adha", "azha") else 10, s=mo.start(),
                         e=mo.end(), word=mo.group(0)))
    for mo in re.finditer(GREG_RE, text):
        hits.append(dict(cal="gregorian", month=GREG[mo.group(1)], s=mo.start(), e=mo.end(), word=mo.group(0)))
    for mo in re.finditer(DESI_RE, text):
        hits.append(dict(cal="desi", month=DESI[mo.group(1)], s=mo.start(), e=mo.end(), word=mo.group(0)))
    hits.sort(key=lambda h: h["s"])
    for a, b in zip(hits, hits[1:]):
        if b["s"] < a["e"]:
            sys.exit(f"parse: overlapping month names in {text!r}")
    return hits


def nums(run: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d{1,2}", run)]


def parse_date(entry_id: str, text: str) -> list[dict]:
    """Every observance in one date string, as written. See the module docstring for the rules."""
    base = dict(entry_id=entry_id, date_as_written=text, calendar="", month="", month_name="", day_start="",
                month_end="", day_end="", rule_based=0, rule_as_written="", precision="", label="", parse_note="")
    if text == "":
        return [dict(base, obs_no=1, precision="none", parse_note="no date given (the row says 'No Urs in this month')")]
    if text.strip().lower() == "urs not held":
        return [dict(base, obs_no=1, precision="none", parse_note="source says 'Urs not held'")]
    if re.search(HIJRI_AMBIGUOUS, text, flags=re.I):
        return [dict(base, obs_no=1, precision="unparsed",
                     parse_note="bare 'Rabi' or 'Jamadi' does not identify a month; no month recorded")]
    hits = month_hits(text)
    if not hits:
        return [dict(base, obs_no=1, precision="unparsed", parse_note="no month name recognised")]
    consumed = [(h["s"], h["e"]) for h in hits]
    obs, prev_end = [], 0
    for h in hits:
        pre = text[prev_end:h["s"]]
        o = dict(base, calendar="hijri" if h["cal"] == "eid" else h["cal"], month=h["month"], _pos=h["s"])
        notes = []
        merged = False
        # a cross-month range: "31 May - 02 June" (the previous observance has one day, this pre is "- DD")
        mx = re.fullmatch(r"\s*-\s*(" + D + r")\s*", pre)
        if obs and mx and obs[-1]["calendar"] == o["calendar"] and obs[-1]["day_start"] != "" \
                and obs[-1]["day_end"] == "" and obs[-1]["month_end"] == "":
            obs[-1]["month_end"] = h["month"]
            obs[-1]["day_end"] = nums(mx.group(1))[0]
            consumed.append((prev_end, h["s"]))
            merged = True
        # a month range without days: "August - September"
        elif obs and re.fullmatch(r"\s*-\s*", pre) and obs[-1]["calendar"] == o["calendar"] \
                and obs[-1]["day_start"] == "" and not obs[-1]["rule_based"]:
            obs[-1]["month_end"] = h["month"]
            obs[-1]["parse_note"] = "; ".join(filter(None, [obs[-1]["parse_note"], "a range of whole months"]))
            consumed.append((prev_end, h["s"]))
            merged = True
        if merged:
            prev_end = h["e"]
            continue
        if h["cal"] == "eid":
            m = re.search(r"(" + D + r"|Ist)\s+Day\s+of\s*$", pre, flags=re.I)
            if not m:
                o.update(precision="unparsed", parse_note=f"'{h['word']}' without a day number")
            else:
                n = ordinal(m.group(1)) or nums(m.group(1))[0]
                first = 10 if h["month"] == 12 else 1
                o.update(day_start=first + n - 1, precision="day",
                         parse_note=f"day {n} of {h['word']} = {first + n - 1} {HIJRI_NAMES[h['month'] - 1]} "
                                    f"(Eid-ul-Adha is 10 Dhu al-Hijjah, Eid-ul-Fitr 1 Shawwal)")
                consumed.append((prev_end + m.start(), h["s"]))
            obs.append(o)
            prev_end = h["e"]
            continue
        ra = RULE_AFTER_DAY.search(pre)
        rb = RULE_BEFORE.search(pre)
        dr = DAY_RUN.search(pre)
        if ra:
            o.update(rule_based=1, precision="month", rule_as_written=pre[ra.start():].strip() + " " + h["word"])
            notes.append("a weekday rule anchored on a day; the month is recorded, the day deliberately is not")
            consumed.append((prev_end + ra.start(), h["s"]))
        elif rb and rb.group(2).lower() == "day" and rb.group(1).lower() != "last":
            n = ordinal(rb.group(1)) or nums(rb.group(1))[0]
            o.update(day_start=n, precision="day")
            notes.append(f"'{rb.group(0).strip()}' read as day {n}")
            consumed.append((prev_end + rb.start(), h["s"]))
        elif rb:
            o.update(rule_based=1, precision="month", rule_as_written=pre[rb.start():].strip() + " " + h["word"])
            if "nau chandi" in rb.group(2).lower():
                notes.append("'Nau Chandi Thursday' is the first Thursday after the new moon: a lunar rule inside "
                             "a solar month; not resolved")
            elif rb.group(2).lower() == "day":
                notes.append("'Last Day' of the month; not resolved to a day")
            elif rb.group(2).lower() == "week":
                notes.append("a week of the month; the month is recorded, the day is not")
            else:
                notes.append("a weekday rule; the month is recorded, the day deliberately is not")
            consumed.append((prev_end + rb.start(), h["s"]))
        elif dr:
            ns = nums(dr.group(1))
            lo, hi = min(ns), max(ns)
            o.update(day_start=lo, day_end=hi if hi != lo else "", precision="day")
            if len(ns) == 2 and ns[0] > ns[1]:
                notes.append(f"range written high to low ('{dr.group(1).strip()}'); recorded as {lo}-{hi}")
            if len(ns) > 2 and sorted(ns) != list(range(lo, hi + 1)):
                notes.append("the listed days are not consecutive; recorded as the span")
            consumed.append((prev_end + dr.start(), h["s"]))
        else:
            # month-first ("Shaban 12"): only digits right after the month, not claimed by a later month
            nxt = next((x["s"] for x in hits if x["s"] > h["s"]), len(text))
            after = text[h["e"]:nxt]
            ma = re.match(r"\s*((?:" + D + r"\s*[,&-]\s*)*" + D + r")\s*$", after)
            if ma and nxt == len(text):
                ns = nums(ma.group(1))
                if len(ns) == 1:
                    o.update(day_start=ns[0], precision="day")
                else:
                    o.update(precision="month")
                    notes.append(f"'{h['word']}{after.rstrip()}': which day(s) is not clear, so month only")
                consumed.append((h["e"], h["e"] + ma.end()))
            else:
                o.update(precision="month")
        if o["calendar"] == "gregorian" and o["day_start"] != "":
            for d, mth in ((o["day_start"], o["month"]), (o["day_end"], o["month"])):
                if d != "" and d > pycal.monthrange(2001, mth)[1]:
                    notes.append(f"{GREG_NAMES[mth - 1]} has {pycal.monthrange(2001, mth)[1]} days; "
                                 f"day {d} recorded as written")
        o["parse_note"] = "; ".join(notes)
        obs.append(o)
        prev_end = h["e"]
    # labels and typos
    for o in obs:
        nm = o["calendar"] and int(o["month"])
        o["month_name"] = {"hijri": HIJRI_NAMES, "gregorian": GREG_NAMES, "desi": DESI_NAMES}[o["calendar"]][nm - 1]
        if o["month_end"] != "":
            o["month_name"] += "-" + {"hijri": HIJRI_NAMES, "gregorian": GREG_NAMES,
                                      "desi": DESI_NAMES}[o["calendar"]][int(o["month_end"]) - 1]
    for lab in LABELS:
        i = text.find(lab)
        if i >= 0:
            consumed.append((i, i + len(lab)))
            owner = [o for o in obs if o["_pos"] < i][-1]  # the observance whose month name precedes it
            if lab == "(Last Week)":
                owner["parse_note"] = "; ".join(filter(None, [owner["parse_note"], LABELS[lab]]))
            else:
                owner["label"] = lab.strip("()")
    for word, note in TYPO.items():
        if re.search(r"\b" + word + r"\b", text):
            for o in obs:
                o["parse_note"] = "; ".join(filter(None, [o["parse_note"], note]))
    # what is left unread
    mask = list(text)
    for s, e in consumed:
        for i in range(s, e):
            mask[i] = " "
    residue = "".join(mask)
    if not FILLER.match(residue):
        left = re.sub(r"\s+", " ", residue).strip()
        if EXPECTED_UNREAD.get(entry_id) != left:
            sys.exit(f"parse: {entry_id} {text!r}: unread text {left!r} (add it to EXPECTED_UNREAD with a reason)")
        for o in obs:
            o["parse_note"] = "; ".join(filter(None, [o["parse_note"], f"not read: '{left}'"]))
    if len({o["calendar"] for o in obs}) > 1:
        for o in obs:
            o["parse_note"] = "; ".join(filter(None, [o["parse_note"], "this entry names more than one calendar; "
                                                      "which one dates the urs is not stated"]))
    for k, o in enumerate(obs, 1):
        o["obs_no"] = k
    return obs


# ================================================================ 4. matching
sys.path.insert(0, str(GIS / "research/auqaf"))
import match_auqaf as MA  # noqa: E402  (reused for its name normalisation and zone lists; nothing is run)

# Sindh divisions -> the register's circles and the districts they are consistent with. NO SOURCE STATES
# THESE: the analyst's grouping, used only to rank candidates. The calendar's own LOCATION column, which the
# source does state, is what a judgment rests on.
DIVISION_CIRCLES = {
    "Karachi": ["EAST CIRCLE KARACHI", "DISTRICT WEST KARACHI", "SOUTH CIRCLE-I KARACHI", "SOUTH CIRCLE-II KARACHI",
                "SOUTH CIRCLE-III KARACHI", "CLIFTON CIRCLE"],
    "Hyderabad": ["HYDERABAD (CIRCLE-I)", "HYDERABAD (CIRCLE-II)", "BHITSHAH (CIRCLE)", "DISTRICT MIRPURKHAS",
                  "THATTA (CIRCLE)", "SHAH YAQEEK CIRCLE", "DISTRICT TANDO MUHAMMAD KHAN", "SEHWAN CIRCLE",
                  "MEHAR CIRCLE"],
    "Sukkur": ["SUKKUR CIRCLE", "DARAZA CICLE", "NAWAB SHAH CIRCLE"],
    "Larkana": ["LARKANA CIRCLE"],
}


def unit_districts(province: str, unit: str) -> set[str]:
    if province == "Punjab":
        return set(MA.ZONE_DISTRICTS[unit])
    return {d for c in DIVISION_CIRCLES.get(unit, []) for d in MA.CIRCLE_DISTRICTS[c]}


def match_key(name: str) -> str:
    """Spelling repairs for matching only (the transcription keeps the source's spelling). The page renders
    'Ghulam', 'Sultan', 'Suleman' as 'Gh-ul-am', 'S-ul-tan', 'S-ul-eman' (an '-ul-' substitution gone wrong),
    and writes 'Abd-ul- X' where the register writes 'Abdul X'."""
    s = re.sub(r"\b(Gh|S)-ul-([a-z])", r"\1ul\2", name)
    s = re.sub(r"(?i)\bAbd-ul-\s*", "Abdul ", s)
    s = re.sub(r"(?i)\b(Dabar|Darbr|Darabr)\b", "Darbar", s)
    s = re.sub(r"(?i)\bHaza?r?a?t\b", "Hazrat", s)
    return s


def register_units(reg: list[dict]) -> list[tuple[str, str]]:
    return [MA.unit_of(r) for r in reg]


def candidates(cal: list[dict]) -> list[dict]:
    reg = MA.read_csv(REGISTER)
    ver = MA.read_csv(VERIFIED)
    verdicts = MA.read_csv(VERDICTS, "\t")
    dic = MA.read_csv(DICTIONARY)
    code_of = {r["district_name"]: r["district_code"] for r in dic if r["level"] == "district"}
    by_row = defaultdict(list)
    for v in verdicts:
        by_row[int(v["register_row"])].append(v)
    units = register_units(reg)
    docs = [MA.core_tokens(match_key(r["name_as_written"])) for r in reg]
    docs += [MA.core_tokens(match_key(c["name_as_written"])) for c in cal]
    vnames = [[v["name"]] + [o.strip() for o in v["other_names"].split(";") if o.strip()] for v in ver]
    docs += [MA.core_tokens(n) for ns in vnames for n in ns]
    sc = MA.Scorer(docs)
    reg_prep = [sc.prep(MA.core_tokens(match_key(r["name_as_written"]))) for r in reg]
    ver_prep = [[sc.prep(MA.core_tokens(n)) for n in ns] for ns in vnames]
    out = []
    for c in cal:
        if c["name_as_written"] == "No Urs in this month":
            continue
        cp = sc.prep(MA.core_tokens(match_key(c["name_as_written"])))
        prov = c["province"]
        if prov == "Punjab":
            same_unit = {i for i, u in enumerate(units) if u[1] == c["unit"]}
        else:
            same_unit = {i for i, u in enumerate(units) if u[1] in DIVISION_CIRCLES.get(c["unit"], [])}
        scored = []
        for i, r in enumerate(reg):
            if r["province"] != prov:
                continue
            s = sc.score(cp, reg_prep[i])
            if s >= 0.3 and (i in same_unit or s >= 0.6):
                scored.append((i in same_unit, s, i))
        scored.sort(key=lambda x: (-x[0], -x[1]))
        for inunit, s, i in scored[:4]:
            vs = by_row[i] or [{}]
            for v in vs:
                out.append(dict(entry_id=c["entry_id"], name_as_written=c["name_as_written"],
                                location_as_written=c["location_as_written"], route="register",
                                ref=i, ref_name=reg[i]["name_as_written"], ref_unit=units[i][1],
                                same_unit=int(inunit), score=s, place_id=v.get("candidate_place_id", ""),
                                place_name=v.get("candidate_name", ""),
                                register_verdict=v.get("verdict", ""), note=v.get("evidence_note", "")))
        dcodes = {code_of[d] for d in unit_districts(prov, c["unit"]) if d in code_of}
        vs_scored = []
        for j, v in enumerate(ver):
            if v["district_code"] not in dcodes:
                continue
            s = max(sc.score(cp, p) for p in ver_prep[j])
            if s >= 0.5:
                vs_scored.append((s, j))
        vs_scored.sort(reverse=True)
        for s, j in vs_scored[:5]:
            v = ver[j]
            out.append(dict(entry_id=c["entry_id"], name_as_written=c["name_as_written"],
                            location_as_written=c["location_as_written"], route="verified_db", ref=v["place_id"],
                            ref_name=v["name"] + (f" [{v['other_names'][:80]}]" if v["other_names"] else ""),
                            ref_unit=v["district_code"], same_unit=1, score=s, place_id=v["place_id"],
                            place_name=v["name"], register_verdict="",
                            note=f"tier={v['tier']}; sources={v['sources']}; point={'yes' if v['lat'] else 'no'}"))
    return out


CAND_COLS = ["entry_id", "name_as_written", "location_as_written", "route", "ref", "ref_name", "ref_unit",
             "same_unit", "score", "place_id", "place_name", "register_verdict", "note"]
MATCH_COLS = ["entry_id", "province", "unit", "entry_no", "name_as_written", "location_as_written", "date_as_written",
              "calendars", "hijri_precision", "verdict", "route", "register_row", "register_name", "place_id",
              "place_name", "place_tier", "place_district_code", "lat", "lon", "alt_place_ids", "alt_max_km",
              "no_point_place_id", "reason", "design_hijri", "in_spotcheck"]
VERDICTS_OK = {"match", "possible", "no_match"}
ROUTES_OK = {"register", "verified_db", "none"}
RANK = {"no_match": 0, "possible": 1, "match": 2}


def km(a: dict, b: dict) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (float(a["lat"]), float(a["lon"]), float(b["lat"]), float(b["lon"])))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def join_matches(cal: list[dict], dates: list[dict], checks: list) -> list[dict]:
    reg = MA.read_csv(REGISTER)
    units = register_units(reg)
    ver = {v["place_id"]: v for v in MA.read_csv(VERIFIED)}
    rv = defaultdict(dict)
    for v in MA.read_csv(VERDICTS, "\t"):
        rv[int(v["register_row"])][v["candidate_place_id"]] = v["verdict"]
    dic = MA.read_csv(DICTIONARY)
    code_of = {r["district_name"]: r["district_code"] for r in dic if r["level"] == "district"}
    jud = read_table(JUDGMENTS, "\t")
    by_entry = defaultdict(list)
    for j in jud:
        by_entry[j["entry_id"]].append(j)
    ids = [c["entry_id"] for c in cal]
    problems = []
    if sorted(by_entry) != sorted(ids) or any(len(v) != 1 for v in by_entry.values()):
        problems.append("judgments do not cover every entry exactly once")
    obs = defaultdict(list)
    for d in dates:
        obs[d["entry_id"]].append(d)
    out = []
    for c in cal:
        j = (by_entry.get(c["entry_id"]) or [{}])[0]
        e = c["entry_id"]
        v, route, rr, pid = j.get("verdict", ""), j.get("route", ""), j.get("register_row", ""), j.get("place_id", "")
        if v not in VERDICTS_OK or route not in ROUTES_OK:
            problems.append(f"{e}: verdict {v!r} or route {route!r} not allowed")
        if not j.get("reason"):
            problems.append(f"{e}: no reason")
        place = ver.get(pid) if pid else None
        if v in ("match", "possible"):
            if not place:
                problems.append(f"{e}: {v} names place {pid!r}, which is not in the verified database")
            elif not (place["lat"] and place["lon"]):
                problems.append(f"{e}: {v} names place {pid}, which has no point")
        elif pid:
            problems.append(f"{e}: no_match but a place is named")
        reg_name = ""
        if route == "register":
            if not rr.isdigit() or int(rr) >= len(reg):
                problems.append(f"{e}: register row {rr!r} does not exist")
            else:
                r = reg[int(rr)]
                reg_name = r["name_as_written"]
                if r["province"] != c["province"]:
                    problems.append(f"{e}: register row {rr} is in another province")
                ok_unit = units[int(rr)][1] == c["unit"] if c["province"] == "Punjab" else \
                    units[int(rr)][1] in DIVISION_CIRCLES.get(c["unit"], [])
                if not ok_unit:
                    problems.append(f"{e}: register row {rr} is in {units[int(rr)][1]!r}, not {c['unit']!r}")
                if pid:
                    if pid not in rv[int(rr)]:
                        problems.append(f"{e}: place {pid} is not among register row {rr}'s judged places")
                    elif RANK[v] > RANK[rv[int(rr)][pid]]:
                        problems.append(f"{e}: verdict {v} is stronger than the register's {rv[int(rr)][pid]} for {pid}")
        elif rr:
            problems.append(f"{e}: register row given but route is {route}")
        if route == "verified_db":
            dcodes = {code_of[d] for d in unit_districts(c["province"], c["unit"]) if d in code_of}
            if place and place["district_code"] not in dcodes:
                problems.append(f"{e}: place {pid} lies in {place['district_code']}, outside the unit's districts")
        alts = [a for a in j.get("alt_place_ids", "").split(";") if a]
        alt_km = ""
        for a in alts:
            if a not in ver:
                problems.append(f"{e}: alternative place {a} does not exist")
            elif place and ver[a]["lat"] and place["lat"]:
                alt_km = max(float(alt_km or 0), round(km(place, ver[a]), 2))
        npp = j.get("no_point_place_id", "")
        if npp and (npp not in ver or ver[npp]["lat"]):
            problems.append(f"{e}: no_point_place_id {npp} is missing or has a point")
        cals = sorted({d["calendar"] for d in obs[e] if d["calendar"]})
        hp = [d["precision"] for d in obs[e] if d["calendar"] == "hijri" and d["precision"] in ("day", "month")]
        hijri_prec = "day" if "day" in hp else ("month" if hp else "")
        design = int(cals == ["hijri"] and hijri_prec != "" and v == "match")
        out.append(dict(entry_id=e, province=c["province"], unit=c["unit"], entry_no=c["entry_no"],
                        name_as_written=c["name_as_written"], location_as_written=c["location_as_written"],
                        date_as_written=c["date_as_written"], calendars="+".join(cals), hijri_precision=hijri_prec,
                        verdict=v, route=route, register_row=rr, register_name=reg_name, place_id=pid,
                        place_name=place["name"] if place else "", place_tier=place["tier"] if place else "",
                        place_district_code=place["district_code"] if place else "",
                        lat=place["lat"] if place else "", lon=place["lon"] if place else "",
                        alt_place_ids=";".join(alts), alt_max_km=alt_km, no_point_place_id=npp,
                        reason=j.get("reason", ""), design_hijri=design, in_spotcheck=0))
    checks.append(("invariant", "judgments: each names an existing place with a point (match/possible), a register "
                   "row of the same province and unit, and never outranks the register's own verdict; problems",
                   0, len(problems), not problems))
    for p in problems[:40]:
        print("  problem:", p)
    return out


def spot_check(rows: list[dict], checks: list):
    matched = sorted(r["entry_id"] for r in rows if r["verdict"] == "match")
    sample = random.Random(SPOT_SEED).sample(matched, SPOT_N)
    for r in rows:
        r["in_spotcheck"] = int(r["entry_id"] in sample)
    if not SPOTCHECK.exists():
        checks.append(("spotcheck", f"spot-check file present ({SPOTCHECK.name})", 1, 0, False))
        print("  spot-check sample to record:", ", ".join(sorted(sample)))
        return
    sc = read_table(SPOTCHECK, "\t")
    got = sorted(s["entry_id"] for s in sc)
    checks.append(("spotcheck", f"spot-check file holds exactly the {SPOT_N} sampled matches (seed {SPOT_SEED})",
                   SPOT_N, len(got), got == sorted(sample)))
    place = {r["entry_id"]: r["place_id"] for r in rows}
    stale = [s["entry_id"] for s in sc if place.get(s["entry_id"]) != s["place_id"] or not s["note"]]
    checks.append(("spotcheck", "spot-check rows whose place differs from the current match, or with no note", 0,
                   len(stale), not stale))
    conf = sum(1 for s in sc if s["result"] == "confirmed")
    checks.append(("spotcheck", "spot-checked matches confirmed by hand", SPOT_N, conf, conf == SPOT_N))


OUT_ARCHIVE = HERE / "auqaf_vs_archive_dates.csv"
ARCHIVE_COLS = ["entry_id", "verdict", "place_id", "archive_id", "auqaf_date_as_written", "auqaf_parsed",
                "archive_parsed", "archive_events", "comparison"]


def archive_compare(rows: list[dict], dates: list[dict], checks: list):
    """Where a calendar entry is matched (or possibly matched) to a place that is also an archive shrine, set the
    Auqaf date beside the archive's own. The archive's dates are read from urs_windows.csv, i.e. by the site's parser
    (src/lib/data/ursDates.ts) on the archive's Events text. Nothing is resolved here; disagreements are listed."""
    ver = {v["place_id"]: v for v in MA.read_csv(VERIFIED)}
    events = {r["id"]: r["Events"] for r in MA.read_csv(GIS.parents[1] / "data/shrines.csv")}
    arch = defaultdict(set)
    for w in read_table(HERE / "urs_windows.csv"):
        arch[w["id"]].add((w["calendar"], w["month"], w["day_start"], w["day_end"]))
    obs = defaultdict(list)
    for d in dates:
        if d["calendar"] and d["precision"] in ("day", "month"):
            obs[d["entry_id"]].append(d)
    fmt = lambda c, m, a, b: f"{c} {m}" + (f" {a}" if a != "" else "") + (f"-{b}" if b != "" else "")  # noqa: E731
    out = []
    for r in rows:
        if r["verdict"] == "no_match":
            continue
        for pid in [r["place_id"]] + [a for a in r["alt_place_ids"].split(";") if a]:
            aid = ver[pid]["archive_id"]
            if not aid:
                continue
            mine = {(d["calendar"], str(d["month"])) for d in obs[r["entry_id"]]}
            theirs = {(c, m) for c, m, _, _ in arch.get(aid, set())}
            comp = ("auqaf_undated" if not mine else "archive_undated" if not theirs
                    else "same_month" if mine & theirs else "differ")
            out.append(dict(entry_id=r["entry_id"], verdict=r["verdict"], place_id=pid, archive_id=aid,
                            auqaf_date_as_written=r["date_as_written"],
                            auqaf_parsed="; ".join(fmt(d["calendar"], d["month"], d["day_start"], d["day_end"])
                                                   for d in obs[r["entry_id"]]),
                            archive_parsed="; ".join(sorted(fmt(*t) for t in arch.get(aid, set()))),
                            archive_events=re.sub(r"\s+", " ", events.get(aid, ""))[:300], comparison=comp))
            break  # one archive row per entry
    write_csv(OUT_ARCHIVE, ARCHIVE_COLS, out)
    for k in ("same_month", "differ", "archive_undated", "auqaf_undated"):
        checks.append(("count", f"entries on an archive shrine: Auqaf and archive dates {k}", "",
                       sum(1 for o in out if o["comparison"] == k), True))


def check_windows(dates: list[dict], checks: list):
    if not WINDOWS.exists():
        checks.append(("windows", "auqaf_urs_windows.csv present (npx vite-node export_auqaf_urs_windows.ts)", 1, 0,
                       False))
        return
    w = read_table(WINDOWS)
    n = Counter((r["id"], r["obs_no"]) for r in w)
    proj = [(d["entry_id"], str(d["obs_no"]), d["calendar"]) for d in dates
            if d["calendar"] in ("hijri", "gregorian") and d["precision"] in ("day", "month")]
    bad = [p for p in proj if not (14 <= n[(p[0], p[1])] <= 15 if p[2] == "hijri" else n[(p[0], p[1])] == 14)]
    extra = set(n) - {(p[0], p[1]) for p in proj}
    checks.append(("windows", "Hijri observances with other than 14-15 windows in 2012-2025, Gregorian with other "
                   "than 14, or windows that belong to nothing", 0, len(bad) + len(extra), not bad and not extra))
    for b in bad[:10]:
        print("  windows:", b, n[(b[0], b[1])])


def check_sources(checks: list):
    rec = {r["path"]: r for r in read_table(SOURCES)}
    for p in (PUNJAB_FILE, SINDH_FILE):
        rel = p.relative_to(GIS / "sources").as_posix()
        ok = rel in rec and rec[rel]["sha256"] == sha256(p)
        checks.append(("source", f"{rel}: sha256 equals the one recorded in {SOURCES.name}", 1, int(ok), ok))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    checks: list = []
    check_sources(checks)
    cal = transcribe_punjab(checks) + transcribe_sindh(checks)
    write_csv(OUT_CAL, CAL_COLS, cal)
    dates = []
    for c in cal:
        obs = parse_date(c["entry_id"], c["date_as_written"])
        if "date" in c["remarks_as_written"].lower():
            for o in obs:
                o["parse_note"] = "; ".join(filter(None, [o["parse_note"],
                                                          f"source remark: '{c['remarks_as_written']}'"]))
        dates += obs
    write_csv(OUT_DATES, DATE_COLS, dates)
    per = Counter(d["entry_id"] for d in dates)
    checks.append(("parse", "entries with at least one parsed row", len(cal),
                   sum(1 for c in cal if per[c["entry_id"]]), all(per[c["entry_id"]] for c in cal)))
    unparsed = [d["entry_id"] for d in dates if d["precision"] == "unparsed"]
    checks.append(("parse", "observances left unparsed", 0, len(unparsed), not unparsed))
    sindh_bad = []
    for c in cal:
        if c["province"] != "Sindh" or c["section_heading"] == "MISC":
            continue
        hh = month_hits(c["section_heading"])
        for d in dates:
            if d["entry_id"] == c["entry_id"] and d["calendar"] and (not hh or int(d["month"]) != hh[0]["month"]):
                sindh_bad.append(c["entry_id"])
    checks.append(("parse", "Sindh: parsed months that differ from the page's month heading above them", 0,
                   len(sindh_bad), not sindh_bad))
    for cal_name in ("hijri", "gregorian", "desi"):
        for prec in ("day", "month"):
            n = sum(1 for d in dates if d["calendar"] == cal_name and d["precision"] == prec)
            checks.append(("count", f"observances: {cal_name}, {prec} precision", "", n, True))
    checks.append(("count", "observances: rule_based", "", sum(1 for d in dates if d["rule_based"]), True))
    checks.append(("count", "rows with no date ('Urs not held', 'No Urs in this month')", "",
                   sum(1 for d in dates if d["precision"] == "none"), True))
    write_csv(OUT_CAND, CAND_COLS, candidates(cal), "\t")
    rows = join_matches(cal, dates, checks)
    spot_check(rows, checks)
    write_csv(OUT_MATCH, MATCH_COLS, rows)
    archive_compare(rows, dates, checks)
    check_windows(dates, checks)
    for prov in ("Punjab", "Sindh"):
        pr = [r for r in rows if r["province"] == prov]
        hij = [r for r in pr if r["calendars"] == "hijri" and r["hijri_precision"]]
        checks.append(("count", f"{prov}: entries", "", len(pr), True))
        checks.append(("count", f"{prov}: entries dated in the Hijri calendar only, at day or month precision", "",
                       len(hij), True))
        for v in ("match", "possible", "no_match"):
            checks.append(("count", f"{prov}: Hijri-dated entries, verdict {v}", "",
                           sum(1 for r in hij if r["verdict"] == v), True))
    places = Counter(r["place_id"] for r in rows if r["design_hijri"])
    checks.append(("count", "design sample: Hijri-only entries at day or month precision matched to a place with a "
                   "point", "", sum(r["design_hijri"] for r in rows), True))
    checks.append(("count", "design sample: distinct places", "", len(places), True))
    write_csv(OUT_CHECKS, ["kind", "check", "expected", "observed", "ok"],
              [dict(kind=k, check=c, expected=e, observed=o, ok=int(ok)) for k, c, e, o, ok in checks])
    for k, c, e, o, ok in checks:
        print(f"  {'ok  ' if ok else 'FAIL'} {c}: {o}" + (f" (expected {e})" if e != "" else ""))
    return 1 if any(not c[4] for c in checks) else 0


if __name__ == "__main__":
    sys.exit(main())
