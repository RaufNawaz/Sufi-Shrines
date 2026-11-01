"""
Read what the census builders need from the Pakistan Bureau of Statistics' own Census 2023 tables
(district-wise PDFs from https://www.pbs.gov.pk/census/), and write it to two small committed CSVs:

  census_pbs_table1_districts.csv   every district's total, rural and urban population as PBS Table 1
                                    prints it (the reference for build_census_outcomes.py's hard check)
  census_pbs_supplement.csv         census units PBS publishes that the PakPC2023 package lacks, cell by
                                    cell as printed, for build_census_outcomes.rd() to add (see SUPPLY)

Every value is a number read from the PDF, never computed. Each row carries the file, its sha256 and the
1-based page it was read from, and the printed tokens, so it can be checked by eye.

The PDFs are those listed in research/provenance/official/downloads.tsv, saved in
sources/census_pbs_official/ (gitignored). Usage, from the repo root:
  python pipeline/gis/outcomes/extract_pbs_census.py
"""
import csv, hashlib, re, sys
from pathlib import Path

import pdfplumber

HERE = Path(__file__).resolve().parent
PBS = HERE.parent / "sources/census_pbs_official"
URL = "https://www.pbs.gov.pk/wp-content/uploads/census_tables/tables/"
TABLE1 = {"PUNJAB": "table_1_punjab_districts.pdf", "SINDH": "table_1_sindh_districts.pdf",
          "KPK": "table_1_kp_districts.pdf", "BALOCHISTAN": "table_1_balochistan_districts.pdf",
          "ISLAMABAD": "table_1_islamabad.pdf"}
# Units the package lacks, found by build_census_outcomes.py's unit-matching measurement
# (census_unit_matching.csv): (package table, province, district, unit name as PBS prints it, unit word).
SUPPLY = [("TABLE_01", "SINDH", "TANDO MUHAMMAD KHAN", "TANDO MUHAMMAD KHAN", "TALUKA")]
# The package's Table 13A has no Islamabad at all. build_census_extended.py reads its Population and
# Literate rows for ages 15-24; those are supplied from PBS's Table 13(a) for Islamabad, block "FEDERAL
# CAPITAL AREA" (the census unit; the "ISLAMABAD CAPITAL TERRITORY" block above it prints the same numbers).
T13A = ("table_13a_islamabad.pdf", "ISLAMABAD", "ISLAMABAD", "ISLAMABAD", "TEHSIL", "FEDERAL CAPITAL AREA",
        ["Population", "Literate"], "15 - 24")
T13A_BRACKETS = ["5 - 9", "10 - 12", "13 - 14", "15 - 24", "25 - 40", "41 - 60", ">60", ">18", "5 - 16", "15 - 49"]
LOCALITY = {"ALL LOCALITIES": "OVERALL", "RURAL": "RURAL", "URBAN": "URBAN"}
SEX = {"ALL SEXES": "ALL_SEXES", "MALE": "MALE", "FEMALE": "FEMALE", "TRANSGENDER": "TGEND"}
UNIT_COLS = ["AREA_SQKM", "ALL_SEXES", "MALE", "FEMALE", "TGEND", "SEX_RATIO", "POP_DEN_SQKM", "URBAN_PROP",
             "AVG_HH_SIZE", "POP_2017", "AVG_ANNUAL_GR_RATE_17_23"]
SUB_COLS = ["ALL_SEXES", "MALE", "FEMALE", "TGEND", "SEX_RATIO", "AVG_HH_SIZE", "POP_2017",
            "AVG_ANNUAL_GR_RATE_17_23"]
NUMTOK = re.compile(r"^(-|-?[\d,]+(\.\d+)?)$")   # "-" is PBS's zero (or "not applicable")
UNIT_WORDS = {"DISTRICT", "TEHSIL", "TALUKA", "SUB-DIVISION", "SUB-TEHSIL", "AREA"}


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lines(page, gap=1.0):
    """Token lines. PBS sets the first digit of many numbers as its own glyph run ("1 ,890,704"),
    so runs that touch (under 1 pt apart) are joined."""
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


def numbers(t, n):
    u = t[1:] if t and t[0] in ("RURAL", "URBAN") else t
    return u if len(u) == n and all(NUMTOK.match(x) for x in u) else None


def num(tok):
    return "" if tok == "-" else tok.replace(",", "")


def units(path):
    """Every unit row of a Table 1 file: (page, name, word, 11 tokens, rural 8 tokens, urban 8 tokens).
    A unit is NAME WORD followed by 11 numbers on one line, or (long names) NAME / 11 numbers / WORD on
    three lines. Its next two 8-number rows are RURAL then URBAN."""
    ls = []
    with pdfplumber.open(str(path)) as p:
        for i, page in enumerate(p.pages, start=1):
            ls += [(i, t) for t in lines(page)]
    out = []
    for k, (pg, t) in enumerate(ls):
        name = word = vals = None
        w = next((j for j, x in enumerate(t) if x in UNIT_WORDS), None)
        if w and numbers(t[w + 1:], 11):
            name, word, vals = " ".join(t[:w]), t[w], t[w + 1:]
        elif (t and not any(NUMTOK.match(x) for x in t) and k + 2 < len(ls) and len(ls[k + 2][1]) == 1
              and ls[k + 2][1][0] in UNIT_WORDS and numbers(ls[k + 1][1], 11)):
            name, word, vals = " ".join(t), ls[k + 2][1][0], ls[k + 1][1]
        if not name:
            continue
        sub = [(p2, s) for p2, s in ((p2, numbers(x, 8)) for p2, x in ls[k + 1:k + 7]) if s][:2]
        if len(sub) != 2:
            sys.exit(f"{path.name} p{pg}: {name} {word}: rural and urban rows not found")
        out.append((pg, name, word, vals, sub[0][1], sub[1][1], [ls[k][1], sub[0][1], sub[1][1]]))
    return out


def table13a():
    """Table 13(a) cells for T13A: every locality and sex, the chosen indicators, the chosen age bracket."""
    fname, prov, dist, teh, word, block, wanted, bracket = T13A
    path = PBS / fname
    h = sha256(path)
    j = T13A_BRACKETS.index(bracket)
    out, inside, loc, sex = [], False, None, None
    with pdfplumber.open(str(path)) as p:
        for pg, page in enumerate(p.pages, start=1):
            for t in lines(page):
                s = " ".join(t)
                if s == block:
                    inside = True
                    continue
                if not inside:
                    continue
                if s in LOCALITY:
                    loc = LOCALITY[s]
                elif s in SEX:
                    sex = SEX[s]
                elif len(t) > 10 and all(NUMTOK.match(x) for x in t[-10:]):
                    label = " ".join(t[:-10])
                    if label in wanted and loc and sex:
                        out.append({"table": "TABLE_13A", "province": prov, "district": dist, "tehsil": teh,
                                    "admin_unit": word, "row_keys": f"VARS={label};AGE_BRACKET={bracket}",
                                    "column": f"{sex}_{loc}", "value": num(t[-10:][j]),
                                    "printed_row": f"{block} / {loc} / {sex}: " + s, "pbs_table": "Table 13(a)",
                                    "pbs_file": fname, "page": pg, "sha256": h, "url": URL + fname})
    got = {(r["row_keys"], r["column"]): float(r["value"] or 0) for r in out}
    if len(got) != len(out) or len(out) != len(wanted) * 3 * 4:
        sys.exit(f"{fname}: read {len(out)} cells ({len(got)} distinct), expected {len(wanted) * 12}")
    for k, c in got:   # PBS's own arithmetic, as a check on the reading: all localities = rural + urban
        if c.endswith("_OVERALL"):
            s = c[:-len("_OVERALL")]
            if got[(k, c)] != got[(k, f"{s}_RURAL")] + got[(k, f"{s}_URBAN")]:
                sys.exit(f"{fname}: {k} {s}: all localities != rural + urban; misread")
    return out


def main():
    dist_rows, supp_rows = [], []
    for prov, fname in TABLE1.items():
        path = PBS / fname
        h = sha256(path)
        us = units(path)
        for pg, name, word, vals, rur, urb, printed in us:
            if word != "DISTRICT":
                continue
            pop, r, u = int(num(vals[1])), int(num(rur[0]) or 0), int(num(urb[0]) or 0)
            if r + u != pop:
                sys.exit(f"{fname} p{pg}: {name}: rural {r} + urban {u} != {pop}")
            dist_rows.append({"province": prov, "district": name, "pop2023": pop, "rural_pop": r, "urban_pop": u,
                              "pbs_table": "Table 1", "pbs_file": fname, "page": pg, "sha256": h, "url": URL + fname})
        for table, sprov, sdist, sname, sword in SUPPLY:
            if table != "TABLE_01" or sprov != prov:
                continue
            # the unit must sit inside its district's block: after the district row, before the next one
            order = [(i, x) for i, x in enumerate(us)]
            di = next(i for i, x in order if x[2] == "DISTRICT" and x[1] == sdist)
            nxt = next((i for i, x in order if i > di and x[2] == "DISTRICT"), len(us))
            hit = [x for i, x in order if di < i < nxt and x[1] == sname and x[2] == sword]
            if len(hit) != 1:
                sys.exit(f"{fname}: {sdist} / {sname} {sword}: found {len(hit)} times, expected 1")
            pg, name, word, vals, rur, urb, printed = hit[0]
            if int(num(vals[1])) != int(num(rur[0]) or 0) + int(num(urb[0]) or 0):
                sys.exit(f"{fname} p{pg}: {sname}: rural + urban != total; misread")
            for region, cols, toks, pr in [("OVERALL", UNIT_COLS, vals, f"{name} {word} " + " ".join(vals)),
                                           ("RURAL", SUB_COLS, rur, "RURAL " + " ".join(rur)),
                                           ("URBAN", SUB_COLS, urb, "URBAN " + " ".join(urb))]:
                for c, v in zip(cols, toks):
                    supp_rows.append({"table": table, "province": prov, "district": sdist, "tehsil": sname,
                                      "admin_unit": sword, "row_keys": f"REGION={region}", "column": c,
                                      "value": num(v), "printed_row": pr, "pbs_table": "Table 1", "pbs_file": fname,
                                      "page": pg, "sha256": h, "url": URL + fname})
    supp_rows += table13a()
    with open(HERE / "census_pbs_table1_districts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dist_rows[0]))
        w.writeheader()
        w.writerows(dist_rows)
    with open(HERE / "census_pbs_supplement.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(supp_rows[0]))
        w.writeheader()
        w.writerows(supp_rows)
    print(f"{len(dist_rows)} districts from PBS Table 1; {len(supp_rows)} supplement cells")


if __name__ == "__main__":
    main()
