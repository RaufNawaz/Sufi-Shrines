"""Re-download every research input that had no source record (check_provenance.py, 31 October 2026), each
into a NEW directory beside the file the builders read, and compare the bytes.

Nothing the builders read is touched: every download lands in a `refetch_2026-11-01/` folder. The result
(old path, new path, url, fetch time, bytes and sha256 of both, same or not) goes to refetch_2026-11-01.csv
beside this script. The records themselves are then written by hand from that table into
welfare/sources_extended.tsv + welfare/fetched_extended.tsv and the heritage manifest (see README.md).

Two inputs are handled outside this script and only hashed here:
  - the Overpass re-runs and today's GeoNames dumps (curl, shrine_dbs/refetch_2026-11-01/*.log), and
  - the JEEA online appendix, whose only source is an expiring signed link on the OUP article page; it was
    downloaded by hand into the folder named below.

Usage:  PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/provenance/refetch_2026_11_01.py
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
SRC = GIS / "sources"
TAG = "refetch_2026-11-01"
UA = "shrines-archive-gis/1.0 (research; raufnawaz.github.io/Sufi-Shrines)"

MAP_WCS = ("https://data.malariaatlas.org/geoserver/ows?service=WCS&version=2.0.1&request=GetCoverage"
           "&format=image/geotiff&subset=Long(60.5,78.0)&subset=Lat(23.5,37.2)"
           "&coverageId=Malaria__202608_Global_{S}_Incidence_Rate&subset=time(%22{Y}-01-01T00:00:00.000Z%22)")
OOKLA = "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type={k}/year={y}/quarter={q}/{d}_performance_{k}_tiles.parquet"
DHS_API = ("https://api.dhsprogram.com/rest/dhs/data?countryIds=PK&surveyIds=PK2017DHS&breakdown=subnational&f=json"
           "&perpage=5000&returnFields=IndicatorId,Indicator,CharacteristicLabel,Value,IsPreferred&page=")


def items():
    m = "outcomes_by_category/health-and-nutrition/map"
    for s, S in (("pv", "Pv"), ("pf", "Pf")):
        for y in (2025, 2024):
            yield (f"map_{s}_{y}_newer_wave", MAP_WCS.format(S=S, Y=y), f"{m}/{s}_incidence_rate_{y}.tif")
    o = "outcomes_by_category/access-and-connectivity/ookla"
    for d, y, q in (("2026-04-01", 2026, 2), ("2026-07-01", 2026, 3)):
        for k in ("mobile", "fixed"):
            yield (f"ookla_{y}q{q}_{k}", OOKLA.format(k=k, y=y, q=q, d=d), f"{o}/{d}_performance_{k}_tiles.parquet")
    yield ("mpi_2019_20", "https://ophi.org.uk/sites/default/files/2025-01/Pakistan_MPI_2019%E2%80%9320_%282024%29.pdf",
           "outcomes_by_category/wealth-and-poverty/pakistan_mpi_2019-20_2024.pdf")
    r = "shrine_dbs/registers"
    yield ("auqaf_punjab_shrines", "https://auqaf.punjab.gov.pk/shrines", f"{r}/punjab_auqaf_web/shrines.html")
    yield ("auqaf_punjab_faqs", "https://auqaf.punjab.gov.pk/faqs", f"{r}/punjab_auqaf_web/faqs.html")
    yield ("auqaf_sindh_dargahs", "https://arazud.sindh.gov.pk/list-of-dargahs-mosques",
           f"{r}/sindh_arazud/list-of-dargahs-mosques.html")
    yield ("auqaf_sindh_about", "https://arazud.sindh.gov.pk/about-auqaf", f"{r}/sindh_arazud/about-auqaf.html")
    yield ("doam_index", "https://doam.gov.pk/public/heritage-sites", "shrine_dbs/heritage/doam/heritage-sites.html")
    yield ("malik_mirza_wp30",
           "https://cgspace.cgiar.org/server/api/core/bitstreams/623a8599-183d-4729-8b53-da5da61043ae/content",
           f"{r}/academic_malik_mirza/ifpri_pssp_wp30.pdf")
    yield ("malik_mirza_jeea_accepted", "https://kar.kent.ac.uk/93306/1/SLP_Jan2021%20%281%29.pdf",
           f"{r}/academic_malik_mirza/malik_mirza_2021_jeea_accepted.pdf")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def new_path(old: str) -> Path:
    p = SRC / old
    return p.parent / TAG / p.name


def curl(url: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    # -4: doam.gov.pk publishes an AAAA record that does not answer (fetch_heritage_lists.py)
    r = subprocess.run(["curl", "-4", "-sfL", "--retry", "3", "--retry-delay", "10", "-m", "1800", "-A", UA,
                        "-o", str(dest), url], capture_output=True, text=True)
    return "" if r.returncode == 0 else f"curl exit {r.returncode}"


def dhs_pages(dest: Path) -> str:
    """The same procedure as welfare/build_dhs_regions.py: every page of the API, merged into {"Data": rows}."""
    import urllib.request
    rows, page = [], 1
    while True:
        req = urllib.request.Request(DHS_API + str(page), headers={"User-Agent": "shrines-gis/1.0"})
        d = json.load(urllib.request.urlopen(req, timeout=120))
        rows += d["Data"]
        if page >= d.get("TotalPages", 1):
            break
        page += 1
    dest.parent.mkdir(parents=True, exist_ok=True)
    json.dump({"Data": rows}, open(dest, "w"))
    return ""


def row(key, url, old, new, err=""):
    o, n = SRC / old, new
    now = datetime.datetime.fromtimestamp(n.stat().st_mtime, datetime.timezone.utc) if n.exists() else None
    out = {"key": key, "url": url, "old_path": old, "new_path": n.relative_to(SRC).as_posix(),
           "fetched_utc": now.isoformat(timespec="seconds") if now else "",
           "old_bytes": o.stat().st_size if o.exists() else "", "old_sha256": sha(o) if o.exists() else "",
           "old_mtime_utc": datetime.datetime.fromtimestamp(o.stat().st_mtime, datetime.timezone.utc)
           .isoformat(timespec="seconds") if o.exists() else "",
           "new_bytes": n.stat().st_size if n.exists() else "", "new_sha256": sha(n) if n.exists() else "",
           "error": err}
    out["same"] = "yes" if out["old_sha256"] and out["old_sha256"] == out["new_sha256"] else (
        "no" if out["new_sha256"] and out["old_sha256"] else "n/a")
    print(f"  {key}: {out['same']} {err}")
    return out


def main():
    out = []
    only = set(sys.argv[1:])
    for key, url, old in items():
        if only and key not in only:
            continue
        n = new_path(old)
        err = "" if n.exists() else curl(url, n)
        out.append(row(key, url, old, n, err))
        time.sleep(1)
    if not only or "dhs_all_subnational" in only:
        old = "dhs/api_2017_all_subnational.json"
        n = new_path(old)
        err = "" if n.exists() else dhs_pages(n)
        out.append(row("dhs_all_subnational", DHS_API + "1..N (pages merged, as build_dhs_regions.py)", old, n, err))
    # fetched outside this script (see docstring): hashed here only
    sd = "shrine_dbs"
    for key, old, new, url in [
        ("osm_counts", f"{sd}/counts/osm_counts.json", f"{sd}/{TAG}/counts/osm_counts.json",
         "POST https://overpass-api.de/api/interpreter, data=shrine_sources/overpass_counts.ql"),
        ("osm_effort", f"{sd}/counts/osm_effort.json", f"{sd}/{TAG}/counts/osm_effort.json",
         "POST https://overpass-api.de/api/interpreter, data=shrine_sources/overpass_effort.ql"),
        ("osm_overpass", f"{sd}/osm_overpass.json", f"{sd}/{TAG}/osm_overpass.json",
         "POST https://overpass-api.de/api/interpreter, data=shrine_sources/overpass.ql"),
        ("geonames_pk", f"{sd}/PK.zip", f"{sd}/{TAG}/PK.zip", "https://download.geonames.org/export/dump/PK.zip"),
        ("geonames_cities1000", "geonames_cities/cities1000.zip", f"geonames_cities/{TAG}/cities1000.zip",
         "https://download.geonames.org/export/dump/cities1000.zip"),
        ("malik_mirza_jeea_appendix", f"{sd}/registers/academic_malik_mirza/malik_mirza_2022_jeea_online_appendix.pdf",
         f"{sd}/registers/academic_malik_mirza/{TAG}/malik_mirza_2022_jeea_online_appendix.pdf",
         "https://academic.oup.com/jeea/article/20/2/907/6425745, Supplementary data, "
         "jvab050_malik_mirza_online_appendix.pdf (oup.silverchair-cdn.com, signed link)"),
    ]:
        if not only or key in only:
            out.append(row(key, url, old, SRC / new))
    f = HERE / "refetch_2026-11-01.csv"
    prev = {r["key"]: r for r in csv.DictReader(open(f, encoding="utf-8"))} if f.exists() else {}
    prev.update({r["key"]: r for r in out})
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(prev.values())


if __name__ == "__main__":
    main()
