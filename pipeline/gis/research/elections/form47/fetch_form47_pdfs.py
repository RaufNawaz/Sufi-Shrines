"""Download the ECP's 2024 National Assembly Form-47 PDFs from the links the ECP itself publishes.

Where the links come from: the ECP's Election Management System results portal,
https://www.elections.gov.pk/national-assembly , embeds a published Google Sheet titled
"National Assembly Result.xlsx : (Provisional)", headed "National Assembly (Provisional Results Form-47)".
Each seat number in that sheet is a hyperlink to a Google Drive file holding the seat's Form 47.
The sheet is exported as xlsx (hyperlinks intact) from
https://docs.google.com/spreadsheets/d/e/2PACX-1vQuhDcMPu9PXxgoLlEy2v44l5WvvGUwXDqE3UHliH6fze1rg1qJfaPrBZe2Fq7qjw/pub?output=xlsx
and saved beside the PDFs as `National Assembly Result.xlsx`.

The ECP's own scanned-forms page (https://ecp.gov.pk/form4546474849) returned the ECP firewall's
"Web Page Blocked! ... Attack ID 20000018" page with HTTP 500 on 31 October 2026 to a browser
user-agent, and the Wayback Machine holds no capture of it. Not retried.

Each PDF is saved under the file name Google Drive gives it (Content-Disposition), in
pipeline/gis/sources/elections/form47_pdfs/ (gitignored). A manifest of every link, download and hash is
written to research/elections/form47/form47_download_manifest.csv. One request per second; files already
present are not fetched again.

Run: python -I fetch_form47_pdfs.py
"""
import csv
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[2]
OUT = GIS / "sources" / "elections" / "form47_pdfs"
EMS_XLSX = OUT / "National Assembly Result.xlsx"
EMS_XLSX_URL = ("https://docs.google.com/spreadsheets/d/e/2PACX-1vQuhDcMPu9PXxgoLlEy2v44l5WvvGUwXDqE3UHliH6fze1rg1qJf"
                "aPrBZe2Fq7qjw/pub?output=xlsx")
MANIFEST = HERE / "form47_download_manifest.csv"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def ems_links():
    """(seat, cell, hyperlink as published, [drive ids]) for every hyperlinked seat number in the EMS sheet."""
    ws = openpyxl.load_workbook(EMS_XLSX).active
    out = []
    for row in ws.iter_rows():
        for c in row:
            if c.hyperlink and isinstance(c.value, (int, float)):
                target = c.hyperlink.target
                ids = re.findall(r"/file/d/([A-Za-z0-9_-]+)", target)
                out.append((f"NA-{int(c.value)}", c.coordinate, target, ids))
    return out


def fetch(drive_id):
    url = f"https://drive.google.com/uc?export=download&id={drive_id}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        cd = r.headers.get("Content-Disposition", "")
        m = re.search(r'filename="([^"]+)"', cd)
        return r.status, (m.group(1) if m else ""), r.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = {}
    if MANIFEST.exists():
        with open(MANIFEST, encoding="utf-8") as f:
            old = {r["drive_id"]: r for r in csv.DictReader(f)}
    rows = []
    for seat, cell, target, ids in ems_links():
        for k, did in enumerate(ids):
            prev = old.get(did)
            if prev and prev["file_name"] and (OUT / prev["file_name"]).exists():
                b = (OUT / prev["file_name"]).read_bytes()
                rows.append({**prev, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
                continue
            try:
                status, name, b = fetch(did)
                err = ""
            except Exception as e:  # recorded, not hidden
                status, name, b, err = getattr(e, "code", ""), "", b"", repr(e)
            ok = b[:5] == b"%PDF-"
            if ok and name:
                (OUT / name).write_bytes(b)
            rows.append({"seat": seat, "ems_cell": cell, "link_index": k + 1, "links_in_cell": len(ids),
                         "drive_id": did, "ems_hyperlink": target,
                         "download_url": f"https://drive.google.com/uc?export=download&id={did}",
                         "http_status": status, "file_name": name if ok else "", "is_pdf": int(ok),
                         "bytes": len(b) if ok else "", "sha256": hashlib.sha256(b).hexdigest() if ok else "",
                         "retrieved": time.strftime("%Y-%m-%d"), "error": err if not ok else ""})
            print(seat, k + 1, status, name, len(b), flush=True)
            time.sleep(1.0)
    with open(MANIFEST, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if not r["is_pdf"] or r["is_pdf"] == "0"]
    print(f"{len(rows)} links, {len(rows) - len(bad)} PDFs, {len(bad)} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
