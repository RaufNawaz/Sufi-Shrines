"""Build the Form-47 provenance tables: which PDF every 2024 Form-47 number in the research comes from.

Writes, in this folder:
- cssr_pdf_vs_xlsx.csv     every field of every seat, CSSR's published PDF against the xlsx the build reads
- form47_pdf_index.csv     one row per PDF a number comes from or can be checked against
- form47_values_tagged.csv one row per seat x field x source: the value, the PDF it comes from, who extracted it
- spot_check.csv           scan readings (spot_check_scan_readings.txt) against aiwan's and CSSR's values

Inputs: form47_download_manifest.csv (fetch_form47_pdfs.py), the PDFs in sources/elections/form47_pdfs/, the CSSR
PDF and xlsx, aiwan-e-jamhoor's na_2024_form47_official.csv. Nothing is fetched here.

Run: python -I build_form47_db.py
"""
import csv
import sys

from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with python -I
import form47_lib as L

OUT_CMP = L.HERE / "cssr_pdf_vs_xlsx.csv"
OUT_INDEX = L.HERE / "form47_pdf_index.csv"
OUT_TAGS = L.HERE / "form47_values_tagged.csv"
OUT_SPOT = L.HERE / "spot_check.csv"
READINGS = L.HERE / "spot_check_scan_readings.txt"
RETRIEVED = "2026-10-31"
EMS_PAGE = "https://www.elections.gov.pk/national-assembly"

# Hashes Adaad published for three of the Form-47 PDFs aiwan-e-jamhoor read ("archived in Aiwan-e-Jamhoor
# sources/National Assembly 2024"): https://adaad.org/data/2026-10/women_turnout_source_checks.json (fetched
# 2026-10-31). They tie aiwan's user-provided folder to the files the ECP portal links.
AIWAN_ARCHIVED_SHA256 = {
    "NA-59": "15c1f8a63f29b73a8aea7964eeec5571b4e0f04db18756c2c7c75204371b19f6",
    "NA-186": "b3fa163b328f3a8739d694840b16a2feb14fcfd49e2a94dfdb89ef6f2982ca71",
    "NA-236": "3fb7f6312d7e4e738a7a1a9734bce472b2cbef31eaa8fd322e6a7170a3957843",
}
AIWAN_ARCHIVED_URL = "https://adaad.org/data/2026-10/women_turnout_source_checks.json"

# Our field name -> aiwan column; CSSR fields are form47_lib.CSSR_FIELDS.
AIWAN_COLS = {"registered": "reg_total", "polled": "polled_total", "rejected": "rejected_votes",
              "valid": "valid_votes", "winner_votes": "winner_votes", "runner_up_votes": "runnerup_votes",
              "winner_name": "winner_name", "runner_up_name": "runnerup_name"}
TAG_FIELDS = list(AIWAN_COLS)
CSSR_TAG_FIELDS = ["registered", "polled", "rejected", "winner_votes", "runner_up_votes"]
SPOT_FIELDS = ["registered", "polled", "valid", "rejected", "winner_name", "winner_votes", "runner_up_name",
               "runner_up_votes"]

# Where each field goes downstream (for the index's "supports" column).
DOWNSTREAM = {
    "aiwan": ("aiwan extraction -> elections_candidates.csv form47_role / votes_form47 / won (form47_roles in "
              "build_elections.py); stata/data/form47_seats.csv w47_*, r47_*, valid_f47; and cross-checks of "
              "CSSR registered and winner votes"),
    "cssr_only": ("no aiwan extraction: CSSR's values for this seat (registered, polled, rejected, winner and "
                  "runner-up votes) can be checked against this PDF"),
    "cssr": ("CSSR compilation (read from cssr_form47_2024.xlsx, equal to this PDF in every cell) -> "
             "elections_candidates.csv votes_form47 where aiwan has no form; 2024 registered, votes_cast, "
             "rejected, turnout in the district panel; stata/data/form47_seats.csv registered, polled_f47, "
             "rejected_f47; stata/data/form47_strict.csv (CSSR only)"),
}


def seat_key(s):
    return int(str(s).split("-")[1])


def num(v):
    """A comparable number, or None for text cells (N/A, Repoll) and blanks."""
    if v is None or (isinstance(v, float) and v != v) or v == "":
        return None
    try:
        return float(str(v).replace(",", "").replace("%", ""))
    except ValueError:
        return None


def write(path, rows, fields=None):
    fields = fields or list(rows[0])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def load_manifest():
    with open(L.MANIFEST, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_index(aiwan, manifest):
    rows = [{
        "doc_id": "CSSR-2024", "seat": "all 266", "document": "CSSR compilation",
        "file_name": L.CSSR_PDF.name, "local_path": str(L.CSSR_PDF.relative_to(L.GIS)).replace("\\", "/"),
        "source_url": L.CSSR_PDF_URL, "published_via": "Collective for Social Science Research website",
        "retrieved": RETRIEVED, "status": "retrieved", "bytes": L.CSSR_PDF.stat().st_size,
        "sha256": L.sha256(L.CSSR_PDF), "pages": L.pdf_pages(L.CSSR_PDF), "aiwan_extracted": "",
        "aiwan_hash_match": "",
        "supports": DOWNSTREAM["cssr"],
        "note": ("Typed by CSSR from ECP Form 47 (PDF created 14 Feb 2024 by Excel, per its metadata; the research's "
                 "notes date CSSR's download of the forms 12 Feb 2024, a date neither the PDF nor the xlsx carries). Votes only, no candidate names. 58 registered-total and 55 "
                 "polled-total cells in the xlsx are formulas summing the women and men cells, not typed totals."),
    }]
    for m in manifest:
        seat = m["seat"]
        ok = m["is_pdf"] == "1"
        p = L.PDF_DIR / m["file_name"] if ok else None
        multi = int(m["links_in_cell"]) > 1
        # Three cells (NA-1, NA-30, NA-209) hold two Drive URLs run together in one hyperlink; the second id is
        # listed as its own row so that nothing the portal points at goes unrecorded.
        doc_id = f"F47-{seat}" + (f"-link{m['link_index']}" if m["link_index"] != "1" else "")
        in_aiwan = seat in aiwan.index
        h = L.sha256(p) if ok else ""
        arch = AIWAN_ARCHIVED_SHA256.get(seat)
        rows.append({
            "doc_id": doc_id, "seat": seat, "document": "ECP Form 47",
            "file_name": m["file_name"],
            "local_path": str(p.relative_to(L.GIS)).replace("\\", "/") if ok else "",
            "source_url": m["ems_hyperlink"] if not multi else f"https://drive.google.com/file/d/{m['drive_id']}/view",
            "published_via": f"ECP results portal {EMS_PAGE} (National Assembly Result.xlsx, cell {m['ems_cell']})",
            "retrieved": m["retrieved"], "status": "retrieved" if ok else f"not retrievable (HTTP {m['http_status']})",
            "bytes": m["bytes"], "sha256": h, "pages": L.pdf_pages(p) if ok else "",
            "aiwan_extracted": "yes" if in_aiwan else "no",
            "aiwan_hash_match": ("yes" if arch == h else "NO") if arch else "",
            "supports": DOWNSTREAM["aiwan"] if in_aiwan and ok else (DOWNSTREAM["cssr_only"] if ok else ""),
            "note": ("aiwan-e-jamhoor read a user-provided copy; its notes give no URL. Adaad published the sha256 of "
                     "aiwan's copy of this seat and it equals this file." if arch else
                     ("aiwan-e-jamhoor read a user-provided copy; original URL unknown. This is the file the ECP "
                      "portal links for the seat." if in_aiwan and ok else
                      ("The ECP portal links this seat to a file that no longer resolves; aiwan had no form for it "
                       "either. CSSR's figures for the seat cannot be checked against a form." if not ok else
                       "aiwan had no form for this seat; the ECP portal's file is retrieved here."))),
        })
    return rows


def build_tags(aiwan, cssr_x, cssr_p, index, spot):
    f47_doc = {r["seat"]: r["doc_id"] for r in index if r["document"] == "ECP Form 47" and r["status"] == "retrieved"}
    X = {r["seat"]: r for r in cssr_x}
    P = {r["seat"]: r for r in cssr_p}
    rows = []
    seats = sorted(set(aiwan.index) | set(X), key=seat_key)
    for seat in seats:
        for field in TAG_FIELDS:
            a = aiwan.at[seat, AIWAN_COLS[field]] if seat in aiwan.index else None
            a = None if (isinstance(a, float) and a != a) else a
            c = X[seat][field] if (seat in X and field in CSSR_TAG_FIELDS) else None
            an, cn = num(a), num(c)
            both = a is not None and c is not None and an is not None and cn is not None
            agree = ("yes" if an == cn else "no") if both else "only one source"
            sc = spot.get((seat, field))
            for src, val in (("aiwan", a), ("cssr", c)):
                if val is None:
                    continue
                if src == "aiwan":
                    doc, page, by = f47_doc.get(seat, ""), (sc["page"] if sc else ""), "aiwan vision extraction"
                    underlying, other = "", c
                else:
                    doc, page, by = "CSSR-2024", P[seat]["page"], "CSSR typed compilation"
                    underlying, other = f47_doc.get(seat, ""), a
                if isinstance(val, float) and val.is_integer():
                    val = int(val)
                scan_vs = ""
                if sc:
                    res = sc["scan_vs_aiwan"] if src == "aiwan" else sc["scan_vs_cssr"]
                    scan_vs = ("matches scan" if res == "yes" else
                               f"differs from scan (scan reads {sc['scan_value']})" if res == "no" else
                               f"{res} on the scan (see spot_check.csv)" if res in ("ambiguous",
                                                                                   "same person, spelling differs")
                               else "")
                rows.append({
                    "tag_id": f"{seat}|{field}|{src}", "seat": seat, "field": field, "value": val,
                    "source_document": doc, "page": page, "extracted_by": by,
                    "underlying_form47": underlying,
                    "agrees_with_other_source": agree,
                    "other_source_value": "" if other is None or agree == "only one source" else
                    (int(other) if isinstance(other, float) and other.is_integer() else other),
                    "spot_check": scan_vs,
                })
    return rows


def load_readings():
    """The scan readings typed while looking at the rendered pages: one line per seat,
    seat|pages|field=value|...|note=..."""
    out = {}
    if not READINGS.exists():
        return out
    for line in READINGS.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("|")
        d = {"seat": parts[0], "pages": parts[1]}
        for p in parts[2:]:
            k, _, v = p.partition("=")
            d[k] = v
        out[d["seat"]] = d
    return out


def build_spot(aiwan, cssr_x, index, readings):
    X = {r["seat"]: r for r in cssr_x}
    f47 = {r["seat"]: r for r in index if r["document"] == "ECP Form 47" and r["status"] == "retrieved"}
    rows, lookup = [], {}
    for seat in sorted(readings, key=seat_key):
        r = readings[seat]
        for field in SPOT_FIELDS:
            scan = r.get(field, "")
            a = aiwan.at[seat, AIWAN_COLS[field]] if seat in aiwan.index else ""
            c = X[seat][field] if (seat in X and field in CSSR_TAG_FIELDS) else ""
            if field.endswith("_name"):
                # The scan's name is recorded in its script with a transliteration; the comparison with aiwan's
                # English spelling is the reader's judgement, recorded as name_vs_aiwan in the readings.
                vs_a = r.get(field + "_vs_aiwan", "yes")
                vs_c = "CSSR gives no names"
            else:
                vs_a = "yes" if num(scan) == num(a) else ("no" if a != "" else "aiwan has no value")
                vs_c = ("yes" if num(scan) == num(c) else "no") if field in CSSR_TAG_FIELDS else "not in CSSR"
                if field in CSSR_TAG_FIELDS and num(c) is None:
                    vs_c = f"CSSR prints {c}"
            if scan == "":
                vs_a = vs_c = "not read"
            row = {"seat": seat, "stratum": r.get("stratum", "random sample (seed 20261031) or required seat"), "source_document": f47[seat]["doc_id"], "file_name": f47[seat]["file_name"],
                   "sha256": f47[seat]["sha256"], "pages_read": r["pages"], "field": field, "scan_value": scan,
                   "aiwan_value": a, "cssr_value": c if c is not None else "", "scan_vs_aiwan": vs_a,
                   "scan_vs_cssr": vs_c, "field_note": r.get(field + "_note", ""),
                   "seat_note": r.get("note", "")}
            rows.append(row)
            lookup[(seat, field)] = {"page": r["pages"], "scan_value": scan, "scan_vs_aiwan": vs_a,
                                    "scan_vs_cssr": vs_c}
    return rows, lookup


def main():
    aiwan = pd.read_csv(L.AIWAN_F47).set_index("na")
    cssr_p = L.parse_cssr_pdf()
    cssr_x = L.read_cssr_xlsx()
    cmp_rows = L.compare_cssr(cssr_p, cssr_x)
    write(OUT_CMP, cmp_rows)
    manifest = load_manifest()
    index = build_index(aiwan, manifest)
    write(OUT_INDEX, index)
    spot_rows, spot = build_spot(aiwan, cssr_x, index, load_readings())
    if spot_rows:
        write(OUT_SPOT, spot_rows)
    tags = build_tags(aiwan, cssr_x, cssr_p, index, spot)
    write(OUT_TAGS, tags)
    dis = [r for r in cmp_rows if r["agree"] != "yes"]
    print(f"CSSR PDF vs xlsx: {len(cmp_rows)} cells, {len(dis)} disagree")
    print(f"index: {len(index)} rows ({sum(r['status'] == 'retrieved' for r in index)} retrieved)")
    print(f"tags: {len(tags)} rows; spot check: {len(spot_rows)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
