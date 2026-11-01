"""Shared readers for the Form-47 provenance tables (build_form47_db.py writes them, check_form47.py re-verifies).

Three sources carry 2024 National Assembly Form-47 numbers into the research:
- the ECP's own Form-47 PDFs, one per seat, linked from the ECP results portal (fetch_form47_pdfs.py);
- aiwan-e-jamhoor's vision-model extraction of those PDFs (na_2024_form47_official.csv, 254 seats);
- the Collective for Social Science Research's typed compilation, published as a PDF on CSSR's site
  (the source of record) and as the Google Sheet xlsx the build actually reads.
"""
import hashlib
import re
from pathlib import Path

import openpyxl
import pypdf

HERE = Path(__file__).resolve().parent
ELEC = HERE.parent
GIS = HERE.parents[2]
SRC = GIS / "sources" / "elections"

CSSR_PDF = SRC / "cssr_pdf" / "Elections_2024_data.pdf"
CSSR_PDF_URL = "https://old.researchcollective.org/Documents/Elections_2024_data.pdf"
CSSR_PDF_SHA256 = "96d051ea90a1fcba7cb749b0875247ee8e767147b4f3897a8360abb0cc38f74a"
CSSR_XLSX = SRC / "cssr_form47_2024" / "cssr_form47_2024.xlsx"
CSSR_XLSX_URL = "https://docs.google.com/spreadsheets/d/1I5vrxyF1ZBmrKpt47I4Ace8anmb25CVG/export?format=xlsx"
AIWAN_F47 = SRC / "aiwan" / "data__results_2024__na_2024_form47_official.csv"
AIWAN_F47_URL = "https://aiwan.adaad.org/data/results_2024/na_2024_form47_official.csv"
PDF_DIR = SRC / "form47_pdfs"
MANIFEST = HERE / "form47_download_manifest.csv"

# CSSR's ten numeric columns, in sheet order (xlsx columns D..M), with our field names.
CSSR_FIELDS = ["registered", "registered_women", "registered_men", "polled", "polled_women", "polled_men",
               "winner_votes", "runner_up_votes", "rejected", "turnout_pct"]
PROVINCES = ("KPK", "Islamabad", "Punjab", "Sindh", "Balochistan")
VALUE_TOKEN = re.compile(r"^(\d[\d,]*(\.\d+)?|N/A|-|Repoll)$")
SEAT_RE = re.compile(r"^NA\s*-?\s*(\d+)\s*-?")


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pdf_pages(p):
    return len(pypdf.PdfReader(str(p)).pages)


def seat_of(text):
    m = SEAT_RE.match(text.strip())
    return f"NA-{int(m.group(1))}" if m else None


def squash(s):
    """Whitespace-free lower-case text, so a seat name wrapped across lines compares equal to the cell."""
    return re.sub(r"\s+", "", str(s or "")).lower()


def parse_cssr_pdf(path=CSSR_PDF):
    """One dict per seat from the CSSR PDF's text layer: page, province, the seat-and-district text, and the
    ten value cells as printed. A record starts at a line beginning with a province; a wrapped seat name or
    district continues on following lines until the line that carries the value cells. Value cells are the
    trailing tokens that look like a number, "N/A", "-" or "Repoll", at most ten. NA-88 prints eight
    "Repoll" cells and nothing for rejected votes and turnout; the cells are assigned left to right, as in
    the xlsx, whose last two cells for NA-88 are empty."""
    reader = pypdf.PdfReader(str(path))
    recs, cur = [], None
    for pno, page in enumerate(reader.pages, 1):
        for line in page.extract_text().splitlines():
            s = line.strip()
            if not s or s.startswith(("Source:", "Compiled by", "Province NA Constituency")):
                continue
            first = s.split()[0]
            if first in PROVINCES:
                if cur:
                    recs.append(cur)
                cur = {"page": pno, "province": first, "text": s[len(first):].strip()}
            elif cur is not None:
                cur["text"] += " " + s
    if cur:
        recs.append(cur)
    out = []
    for r in recs:
        toks = r["text"].split()
        vals = []
        while toks and VALUE_TOKEN.match(toks[-1]) and len(vals) < 10:
            vals.insert(0, toks.pop())
        vals += [""] * (10 - len(vals))
        lead = " ".join(toks)
        out.append({"seat": seat_of(lead), "page": r["page"], "province": r["province"], "name_district": lead,
                    **dict(zip(CSSR_FIELDS, vals))})
    return out


def read_cssr_xlsx(path=CSSR_XLSX):
    """One dict per seat from the CSSR xlsx: the cached cell values (formulas resolved as saved), and which
    cells were formulas rather than typed numbers."""
    wb_v = openpyxl.load_workbook(path, data_only=True).active
    wb_f = openpyxl.load_workbook(path).active
    out = []
    for rv, rf in zip(wb_v.iter_rows(min_row=4), wb_f.iter_rows(min_row=4)):
        if not rv[1].value or not seat_of(str(rv[1].value)):
            continue
        d = {"seat": seat_of(str(rv[1].value)), "row": rv[1].row, "province": rv[0].value,
             "name": rv[1].value, "district": rv[2].value}
        for k, cv, cf in zip(CSSR_FIELDS, rv[3:13], rf[3:13]):
            d[k] = cv.value
            d[k + "__formula"] = cf.value if isinstance(cf.value, str) and cf.value.startswith("=") else ""
        out.append(d)
    return out


def norm_pdf(v):
    """A printed PDF cell as a comparable value: numbers without thousands separators; '-' is how the
    sheet's accounting format prints zero; 'N/A' and 'Repoll' stay as text; an absent cell is ''."""
    if v in ("", None):
        return ""
    if v == "-":
        return 0.0
    if v in ("N/A", "Repoll"):
        return v
    return float(v.replace(",", ""))


def norm_xlsx(v):
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        return float(v)
    return str(v).strip()


def same(field, a, b):
    if isinstance(a, float) and isinstance(b, float):
        # The PDF prints turnout to two decimals; the sheet stores the unrounded value.
        return round(a, 2) == round(b, 2) if field == "turnout_pct" else a == b
    return a == b


def compare_cssr(pdf_rows=None, xlsx_rows=None):
    """Long table: one row per seat and field, the PDF cell as printed, the xlsx cell, and whether they agree."""
    pdf_rows = pdf_rows if pdf_rows is not None else parse_cssr_pdf()
    xlsx_rows = xlsx_rows if xlsx_rows is not None else read_cssr_xlsx()
    P = {r["seat"]: r for r in pdf_rows}
    X = {r["seat"]: r for r in xlsx_rows}
    rows = []
    for seat in sorted(set(P) | set(X), key=lambda s: int(s.split("-")[1])):
        p, x = P.get(seat), X.get(seat)
        if p is None or x is None:
            rows.append({"seat": seat, "field": "(seat)", "pdf_page": p["page"] if p else "",
                         "pdf_value": "present" if p else "missing", "xlsx_value": "present" if x else "missing",
                         "xlsx_formula": "", "agree": "no", "note": "seat in one source only"})
            continue
        rows.append({"seat": seat, "field": "province", "pdf_page": p["page"], "pdf_value": p["province"],
                     "xlsx_value": x["province"], "xlsx_formula": "",
                     "agree": "yes" if p["province"] == x["province"] else "no", "note": ""})
        xnd = f"{x['name']} {x['district'] or ''}"
        nd_ok = squash(p["name_district"]) == squash(xnd)
        # NA-8 prints "N/A" for its district where the xlsx cell is empty.
        nd_note = ""
        if not nd_ok and squash(p["name_district"]) == squash(f"{x['name']} N/A") and not x["district"]:
            nd_ok, nd_note = True, "PDF prints N/A where the xlsx district cell is empty"
        rows.append({"seat": seat, "field": "seat_name_and_district", "pdf_page": p["page"],
                     "pdf_value": p["name_district"], "xlsx_value": xnd.strip(), "xlsx_formula": "",
                     "agree": "yes" if nd_ok else "no",
                     "note": nd_note or ("compared with all whitespace removed (the PDF wraps names)" if nd_ok else "")})
        for f in CSSR_FIELDS:
            a, b = norm_pdf(p[f]), norm_xlsx(x[f])
            note = []
            if p[f] == "-":
                note.append("PDF prints '-', the accounting format's zero")
            if x[f + "__formula"]:
                note.append(f"xlsx cell is a formula {x[f + '__formula']}, not a typed number")
            rows.append({"seat": seat, "field": f, "pdf_page": p["page"], "pdf_value": p[f],
                         "xlsx_value": "" if x[f] is None else x[f], "xlsx_formula": x[f + "__formula"],
                         "agree": "yes" if same(f, a, b) else "no", "note": "; ".join(note)})
    return rows
