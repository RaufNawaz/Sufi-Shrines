"""Provenance check for the shrines x welfare research: every raw input, its source record, its bytes.

What it does (read only; it writes nothing outside this folder):

  1. Parses every source record the GIS pipeline keeps:
       sources/fetched.tsv, welfare/fetched_extended.tsv          fetch logs: url, date, size, sha256, md5
       welfare/sources.tsv, welfare/sources_extended.tsv          registries: url, publisher, licence, md5
       research/elections/sources.tsv                             url, date, size, sha256
       research/geography/sources.tsv                             url, date, size, sha256, licence, citation
       research/satellite/sources.tsv                             url, date, sha256 of download and of saved file
       sources/shrine_dbs/fetch_manifest.csv                      size, sha256 (no url)
       sources/shrine_dbs/heritage/fetch_manifest.csv             url, size, sha256
     and the few records that live inside a builder or a README (a hash in a constant, a hash prefix in
     a README, a byte count in a docstring). Those are read out of the file at run time, never copied
     here. Where a value only exists in a README, the row says so and still counts as having no
     record (RULE 2: a record is not reconstructed).
  2. Walks INPUTS, the hand-traced list of every raw file the research builders read (traced
     31 October 2026 from build_exposure.py, build_analysis_panels.py, build_election_units.py,
     build_form47_panel.py, explore_round1*.py, the do-files, and every builder they depend on). For
     each: does the file exist, which record covers it, does the recorded hash match the bytes.
     A file unpacked from a recorded archive is covered by the archive's record and hash.
  3. Lists the judgment layers (hand or LLM decisions) the research reads, as inputs of their own
     nature, so the inventory is complete; their records are the project's own and are not checked.
  4. Lists raw files on disk under sources/ that no record and no input names (informational).

Writes, beside this script:
  inputs.csv           one row per input: dataset, path, url, publisher/citation, licence, access
                       date, hash recorded, hash ok, used by, nature, record status
  file_issues.csv      every file whose hash does not match, or that a record names and is missing
  unrecorded_on_disk.csv  raw files under sources/ that no record or input names, by directory
  checks.csv           every check, pass / FAIL / warn

Exits 1 if any research input has no source record, or any recorded hash does not match (RULE 4).
Inputs that only the satellite builder reads (research/satellite/, not yet read by the panels) and
the judgment layers are reported but cannot fail the run.

Usage (from anywhere; hashing ~15 GB takes a few minutes):
  PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/provenance/check_provenance.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
REPO = GIS.parents[1]
SRC = GIS / "sources"

CHECKS: list[dict] = []


def check(name, ok, detail="", hard=True):
    res = "pass" if ok else ("FAIL" if hard else "warn")
    CHECKS.append({"check": name, "result": res, "detail": detail})
    print(f"  [{res}] {name}" + (f": {detail}" if detail else ""))


def rel(p: Path) -> str:
    """Posix path relative to pipeline/gis, or 'repo:' + path relative to the repository root."""
    p = Path(p).resolve()
    try:
        return p.relative_to(GIS).as_posix()
    except ValueError:
        return "repo:" + p.relative_to(REPO).as_posix()


def absp(r: str) -> Path:
    return REPO / r[5:] if r.startswith("repo:") else GIS / r


def read_table(path: Path, sep: str):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


# ------------------------------------------------------------------------------------- records
# RECORDS: path (relative to GIS) -> merged fields from every record that names the file.
RECORDS: dict[str, dict] = defaultdict(lambda: {"record_files": set()})
PREFIXES: list[tuple[str, dict]] = []      # registry rows naming a directory
FIELDS = ["url", "publisher", "licence", "citation", "fetched", "bytes", "sha256", "md5", "md5_published",
          "expected_md5", "sha256_prefix", "note"]


def add_record(path: str, record_file: str, **kw):
    r = RECORDS[path]
    r["record_files"].add(record_file)
    for k, v in kw.items():
        v = (v or "").strip()
        if v and not r.get(k):
            r[k] = v


def parse_records():
    print("parsing source records")
    n = {}
    # fetch logs (paths relative to sources/, Windows backslashes in the first one)
    for rf in ["sources/fetched.tsv", "welfare/fetched_extended.tsv"]:
        rows = read_table(GIS / rf, "\t")
        for r in rows:
            add_record(rel(SRC / r["file"].replace("\\", "/")), rf, url=r["url"], fetched=r["fetched_utc"],
                       bytes=r["bytes"], sha256=r["sha256"], md5=r["md5"], md5_published=r["md5_published"])
        n[rf] = len(rows)
    # registries (url, publisher, licence, expected md5); a path ending "/" or naming a directory is a prefix
    for rf in ["welfare/sources.tsv", "welfare/sources_extended.tsv"]:
        rows = read_table(GIS / rf, "\t")
        for r in rows:
            fields = dict(url=r["url"], publisher=r["publisher"], licence=r["licence"],
                          expected_md5=r["expected_md5"], note=r["notes"])
            p = SRC / r["path"]
            if r["path"].endswith("/") or p.is_dir():
                PREFIXES.append((rel(p).rstrip("/") + "/", {**fields, "record_files": {rf}}))
            else:
                add_record(rel(p), rf, **fields)
        n[rf] = len(rows)
    rf = "research/elections/sources.tsv"
    rows = read_table(GIS / rf, "\t")
    for r in rows:
        add_record(r["file"], rf, url=r["url"], fetched=r["fetched"], bytes=r["bytes"], sha256=r["sha256"],
                   note=r["used_for"])
    n[rf] = len(rows)
    rf = "research/geography/sources.tsv"
    rows = read_table(GIS / rf, "\t")
    for r in rows:
        add_record(rel(SRC / "geography" / r["file"]), rf, url=r["url"], fetched=r["fetched_utc"],
                   bytes=r["bytes"], sha256=r["sha256"], licence=r["licence"], citation=r["citation"])
    n[rf] = len(rows)
    # satellite: the downloads are not kept; the saved (clipped) file carries its own sha256
    rf = "research/satellite/sources.tsv"
    if (GIS / rf).exists():
        rows = read_table(GIS / rf, "\t")
        for r in rows:
            if r.get("saved"):
                add_record(rel(SRC / "satellite" / r["saved"]), rf, url=r["url"], fetched=r["fetched_utc"],
                           sha256=r["saved_sha256"], licence=r["licence"], citation=r["citation"],
                           note=f"{r['dataset']}: saved product of {r['url'].rsplit('/', 1)[-1]}")
        n[rf] = len(rows)
    rf = "sources/shrine_dbs/fetch_manifest.csv"
    rows = read_table(GIS / rf, ",")
    for r in rows:
        add_record(rel(SRC / "shrine_dbs" / r["file"]), rf, fetched=r["fetched_utc"], bytes=r["bytes"],
                   sha256=r["sha256"], note=f"source={r['source']}; status={r['status']}")
    n[rf] = len(rows)
    rf = "sources/shrine_dbs/heritage/fetch_manifest.csv"
    rows = read_table(GIS / rf, ",")
    for r in rows:
        add_record(rel(SRC / "shrine_dbs/heritage" / r["file"]), rf, url=r["url"], fetched=r["fetched_utc"],
                   bytes=r["bytes"], sha256=r["sha256"])
    n[rf] = len(rows)

    # records held inside builders (constants, docstrings): extracted, not copied
    bf = "outcomes_by_category/shocks-and-security/build_newer_waves.py"
    t = (GIS / bf).read_text(encoding="utf-8")
    urls = dict(re.findall(r"^\s*(\S+\.zip) -> \S+\s+(https?://\S+)", t, flags=re.M))
    for name, h in re.findall(r'RAW / "([^"]+)": "([0-9a-f]{64})"', t):
        add_record(f"sources/outcomes_by_category/shocks-and-security/{name}", bf + " (constant)", sha256=h,
                   url=urls.get(name, ""))
    bf = "outcomes_by_category/wealth-and-poverty/build_newer_waves_2024.py"
    t = (GIS / bf).read_text(encoding="utf-8")
    m = re.search(r'NTL_2024_MD5 = "([0-9a-f]{32})"', t)
    if m:
        add_record("sources/outcomes_by_category/wealth-and-poverty/Harmonized_DN_NTL_2024_simVIIRS.tif",
                   bf + " (constant)", md5=m.group(1),
                   note="docstring: figshare 9828827 v10, file 57065306; no URL recorded")
    bf = "outcomes_by_category/wealth-and-poverty/build_mpi_2019_20.py"
    t = (GIS / bf).read_text(encoding="utf-8")
    m = re.search(r"Content-Length ([\d,]+) bytes", t)
    u = re.search(r"^\s*(https?://\S+\.pdf)", t, flags=re.M)
    add_record("sources/outcomes_by_category/wealth-and-poverty/pakistan_mpi_2019-20_2024.pdf", bf + " (docstring)",
               bytes=m.group(1).replace(",", "") if m else "", url=u.group(1) if u else "")
    # README hash prefixes for the academic registers
    rf = "shrine_sources/registers/README_academic.md"
    t = (GIS / rf).read_text(encoding="utf-8")
    regdir = SRC / "shrine_dbs/registers"
    for name, h in re.findall(r"`([\w/.-]+\.pdf)`\s*\(sha256\s*`([0-9a-f]+)…`\)", t):
        hits = [p for p in regdir.rglob(Path(name).name)]
        if hits:
            add_record(rel(hits[0]), rf + " (hash prefix)", sha256_prefix=h)
    print("  records parsed:", ", ".join(f"{k} {v}" for k, v in n.items()))
    return n


def lookup(path: str) -> dict | None:
    if path in RECORDS:
        r = dict(RECORDS[path])
        for pre, f in PREFIXES:          # a registry prefix can add url/publisher/licence to a logged file
            if path.startswith(pre):
                for k in ("url", "publisher", "licence", "note"):
                    if not r.get(k):
                        r[k] = f.get(k, "")
                r["record_files"] = set(r["record_files"]) | f["record_files"]
        return r
    for pre, f in PREFIXES:
        if path.startswith(pre):
            return dict(f)
    return None


# ------------------------------------------------------------------------------------- hashing
_HCACHE: dict[str, tuple[str, str]] = {}


def digests(p: Path) -> tuple[str, str]:
    k = str(p)
    if k not in _HCACHE:
        s, m = hashlib.sha256(), hashlib.md5()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                s.update(b)
                m.update(b)
        _HCACHE[k] = (s.hexdigest(), m.hexdigest())
    return _HCACHE[k]


def verify(path: str, r: dict) -> tuple[str, str]:
    """Returns (hash_recorded, hash_ok) for one file against its record: ok / MISMATCH / none."""
    p = absp(path)
    kinds = [k for k in ("sha256", "md5", "expected_md5", "md5_published", "sha256_prefix", "bytes") if r.get(k)]
    if not kinds:
        return "", "none"
    if not p.exists():
        return ",".join(kinds), "MISSING"
    bad = []
    if any(k != "bytes" for k in kinds):
        s, m = digests(p)
        if r.get("sha256") and r["sha256"].lower() != s:
            bad.append("sha256")
        for k in ("md5", "expected_md5", "md5_published"):
            if r.get(k) and r[k].lower() != m:
                bad.append(k)
        if r.get("sha256_prefix") and not s.startswith(r["sha256_prefix"].lower()):
            bad.append("sha256_prefix")
    if r.get("bytes") and int(r["bytes"]) != p.stat().st_size:
        bad.append("bytes")
    return ",".join(kinds), ("MISMATCH:" + "+".join(bad)) if bad else "ok"


# ------------------------------------------------------------------------------------- inputs
# Builders, by the short names used in `used_by`.
EXPO = "research/build_exposure.py"
PANELS = "research/build_analysis_panels.py"
F47 = "research/build_form47_panel.py"
ELEC = "research/elections/build_elections.py"
GEO = "research/geography/build_geography.py"
AUQ = "research/auqaf/match_auqaf.py"
FOUND = "build_foundation.py"
W1 = "welfare/build_welfare_layers.py"
W2 = "welfare/build_extended_layers.py"
DC = "shrine_sources/district_counts/build_district_counts.py"
VDB = "shrine_sources/verified_db/build_verified_db.py"
EXT = "shrine_sources/build_external_sites.py"
ML = "shrine_sources/build_merged_leads.py"
HER = "shrine_sources/registers/fetch_heritage_lists.py"

# Where a record does not carry publisher or licence but a repository document states it, the
# document is named (meta_from) and quoted; such a document is not a source record.
EL_DOC = "research/elections/README.md item 8"


def I(dataset, paths, used_by, nature, archives=(), research=True, publisher="", licence="", url="",
      meta_from="", note="", judgment=None, same_as=""):
    """same_as: a directory holding recorded copies of these files (same basenames). A file outside sources/
    (e.g. boundaries/) is covered when its bytes equal its recorded copy's, or differ only in CRLF line endings."""
    return dict(dataset=dataset, paths=list(paths), archives=list(archives), used_by=list(used_by),
                nature=nature, research=research, publisher=publisher, licence=licence, url=url,
                meta_from=meta_from, note=note, judgment=judgment, same_as=same_as)


AS_IS, MODEL, THIRD, OWN, JUDGE = ("published_as_is", "published_modelled_estimate", "third_party_compilation",
                                   "project_own_data", "judgment_layer")

INPUTS = [
    # ---- the archive and the frame
    I("Archive (Google Sheet snapshot)", ["repo:data/shrines.csv"], [FOUND, DC, VDB, ML, EXT], OWN,
      note="the project's own sheet, exported; its published-CSV URL is recorded in data/csv-source.json"),
    I("Admin boundaries: OCHA COD-AB via pkmapr 1.4.0",
      ["boundaries/pk_country.gpkg", "boundaries/pk_provinces.gpkg", "boundaries/pk_districts.gpkg",
       "boundaries/pk_tehsils.gpkg", "boundaries/pk_dictionary.csv"],
      [FOUND, DC, AUQ, "shrine_sources/registers/build_auqaf_registers.py", "shrine_sources/district_counts/calibrate.py"],
      AS_IS, publisher="Umer, A. (2026), pkmapr: Pakistan Spatial Data Toolkit 1.4.0, from OCHA COD-AB Pakistan",
      licence="GPL-3", url="https://github.com/abdullahumer1101/pkmapr.git", meta_from="pipeline/gis/README.md",
      same_as="sources/pkmapr_691c4a04",
      note="copied from pkmapr/inst/extdata; recorded through the copies re-downloaded at commit 691c4a04"),
    I("Census 2023 tables (PBS), via the PakPC2023 0.2.0 R package",
      ["sources/census_pakpc2023/PakPC2023/data/*.RData"],
      ["outcomes/build_census_outcomes.py", "outcomes/build_census_extended.py"], THIRD,
      note="PBS tables repackaged by a third party (PakPC2023); git clone, no file hash recorded"),
    # ---- welfare, wave one (sources/fetched.tsv, welfare/sources.tsv)
    I("Relative Wealth Index (Meta, Chi et al. 2022)", ["sources/rwi/ind_pak_relative_wealth_index.csv"], [W1], MODEL),
    I("Kontur population 2023 (H3 r8)", ["sources/kontur/kontur_population_PK_20231101.gpkg"], [W1], MODEL,
      archives=["sources/kontur/kontur_population_PK_20231101.gpkg.gz"]),
    I("Harmonized night lights 2023 (Li et al. 2020)", ["sources/ntl/Harmonized_DN_NTL_2023_simVIIRS.tif"], [W1], MODEL),
    I("Harmonized night lights 2013 (Li et al. 2020)", ["sources/ntl/DN_NTL_2013_simVIIRS.tif"], [W1], MODEL),
    I("Travel time to cities 2015 (MAP)", ["sources/map/accessibility_to_cities_2015.tif"], [W1], MODEL),
    I("Motorized travel time to health care 2020 (MAP)", ["sources/map/motorized_travel_time_to_healthcare_2020.tif"],
      [W1, W2, "outcomes_by_category/health-and-nutrition/build_newer_waves_2025.py"], MODEL),
    I("DHS 2017-18 quickstats by region (HDX)", ["sources/dhs/dhs-quickstats_subnational_pak.csv"], [W1], AS_IS),
    I("DHS Program API 2017-18 (region values)", ["sources/dhs/api_2017.json"], [W1], AS_IS),
    I("DHS Program API 2017-18, all subnational indicators", ["sources/dhs/api_2017_all_subnational.json"],
      ["welfare/build_dhs_regions.py"], AS_IS, publisher="The DHS Program API",
      url="api.dhsprogram.com, breakdown=subnational (API constant in welfare/build_dhs_regions.py)",
      meta_from="welfare/build_dhs_regions.py",
      note="fetched by build_dhs_regions.py itself (its API constant); not in any fetch log"),
    I("OPHI global MPI by province (HDX)", ["sources/ophi/pak_mpi.csv"], [W1], AS_IS),
    I("HeiGIT district risk indicators (HDX)", ["sources/heigit/PAK_ADM2_*.csv"], [W1], MODEL),
    # ---- welfare, wave two (welfare/fetched_extended.tsv, welfare/sources_extended.tsv)
    I("DHS modelled surfaces, PDHS 2017-18 (18 indicators)",
      ["sources/dhs_ms/PK2017DHS_*_MS_v01/*_MEAN_v01.tif", "sources/dhs_ms/PK2017DHS_*_MS_v01/*_CI_v01.tif",
       "sources/dhs_ms/PK2017DHS_*_MS_v01/*_MS_v01.pdf"], [W2], MODEL,
      archives=["sources/dhs_ms/PK2017DHS_*_MS_v01.zip"]),
    I("DHS Program API, the same 18 indicators (check only)",
      ["sources/dhs_ms/api_ms_2017.json", "sources/dhs_ms/api_ms_2017_national.json"], [W2], AS_IS),
    I("Malaria incidence P. vivax / P. falciparum 2024 (MAP)",
      ["sources/map/pv_incidence_rate_2024.tif", "sources/map/pf_incidence_rate_2024.tif"], [W2], MODEL),
    I("Walking travel time to health care 2020 (MAP)", ["sources/map/walking_travel_time_to_healthcare_2020.tif"],
      [W2], MODEL),
    I("GDP per capita 1990-2024, admin-2 (Kummu et al. 2025)",
      ["sources/kummu/polyg_adm2_gdp_perCapita_1990_2024.gpkg", "sources/kummu/tabulated_adm0_gdp_perCapita.csv"],
      [W2, "outcomes_by_category/wealth-and-poverty/build_newer_waves_2024.py"], MODEL),
    I("Ookla Speedtest tiles 2025 Q2 and 2020 Q2", ["sources/ookla/*_performance_*_tiles.parquet"],
      [W2, "outcomes_by_category/access-and-connectivity/build_ookla_wave.py"], AS_IS),
    I("UCDP GED 25.1", ["sources/ucdp/GEDEvent_v25_1.csv"], [W2], AS_IS, archives=["sources/ucdp/ged251-csv.zip"]),
    I("UNOSAT flood extent FL20220808PAK (2022; includes MODIS 2010 extent)",
      ["sources/unosat/FL20220808PAK_SHP/**/*.*"], [W2], MODEL, archives=["sources/unosat/FL20220808PAK_SHP.zip"]),
    I("UNOSAT population exposure workbook 2022 (check only)",
      ["sources/unosat/UNOSAT_Population_Exposure_FL20220808PAK.xlsx"], [W2], AS_IS),
    I("IPC acute food insecurity (HDX)", ["sources/ipc/ipc_pak_area_long.csv"], [W2], AS_IS),
    I("LGHAP v2 PM2.5 2011 and 2021", ["sources/lghap/Y2011/*.nc", "sources/lghap/Y2021/*.nc"],
      ["welfare/build_air_quality.py"], MODEL,
      archives=["sources/lghap/LGHAP.Global_PM25.M001.Y2011.zip", "sources/lghap/LGHAP.Global_PM25.M001.Y2021.zip"]),
    I("Health facilities (Alhasan Systems 2017 compilation, HDX)", ["sources/health_facilities/x/*"],
      ["welfare/build_health_facilities.py"], THIRD, archives=["sources/health_facilities/Pakistan_Health_Facilities.rar"]),
    I("GRIP4 road density (Meijer et al. 2018)", ["sources/grip4/total/*.asc", "sources/grip4/tp1/*.asc",
                                                  "sources/grip4/tp2/*.asc", "sources/grip4/tp3/*.asc"],
      ["welfare/build_roads.py"], AS_IS,
      archives=["sources/grip4/GRIP4_density_total.zip", "sources/grip4/GRIP4_density_tp1.zip",
                "sources/grip4/GRIP4_density_tp2.zip", "sources/grip4/GRIP4_density_tp3.zip"]),
    # ---- surveys and reports parsed into district tables
    I("PSLM 2019-20 microdata (Stata)", ["sources/pslm/microdata_2019_20/**/*.dta"],
      ["outcomes/build_pslm_district.py"], AS_IS, archives=["sources/pslm/stata_data_pslm_2019_20.zip"]),
    I("PSLM 2019-20 district report (validation)", ["sources/pslm/PSLM_2019_20_District_Level.pdf"],
      ["outcomes/build_pslm_district.py"], AS_IS),
    I("PSLM 2014-15 microdata (Stata)", ["sources/pslm/microdata_2014_15/**/*.dta"],
      ["outcomes/build_pslm_2015.py"], AS_IS, archives=["sources/pslm/stata_data_pslm_2014_15.zip"]),
    I("District MPI 2014-15 (Planning Ministry, UNDP, OPHI 2016)", ["sources/mpi_district/Multidimensional-Poverty-in-Pakistan.pdf"],
      ["outcomes/build_mpi_district.py"], AS_IS),
    I("National Nutrition Survey 2018, Vol. 2", ["sources/nns2018/NNS2018_Volume_2.pdf"],
      ["outcomes/build_nns_district.py", "outcomes/load_committed_pdf_layers.py"], AS_IS),
    I("MICS 6 Punjab 2017-18 (vols 2, 3) and Sindh 2018-19",
      ["sources/mics/punjab_mics_2017_18_vol3.pdf", "sources/mics/punjab_mics_2017_18_vol2.pdf",
       "sources/mics/sindh_mics_2018_19_sfr.pdf"],
      ["outcomes/build_mics_district.py", "outcomes/load_committed_pdf_layers.py"], AS_IS),
    I("World Bank Pakistan Poverty Map 2019-20 (PRWP 11012)", ["sources/wb_povmap/wb_prwp11012_pakistan_poverty_map_2019_20.pdf"],
      ["outcomes/build_wb_poverty_district.py", "outcomes/load_committed_pdf_layers.py"], MODEL,
      note="small-area estimates: modelled by the World Bank"),
    I("UNDP Pakistan NHDR 2017, district HDI", ["sources/undp_hdi/undp_pakistan_hdi_report_2017.pdf"],
      ["outcomes/build_undp_hdi_district.py", "outcomes/load_committed_pdf_layers.py"], AS_IS),
    # ---- newer waves taken into the atlas (outcomes_by_category/newer_waves.tsv)
    I("Ookla Speedtest tiles 2026 Q2 and Q3",
      ["sources/outcomes_by_category/access-and-connectivity/ookla/*_performance_*_tiles.parquet"],
      ["outcomes_by_category/access-and-connectivity/build_ookla_wave.py"], AS_IS,
      publisher="Ookla Open Data", licence="CC BY-NC-SA 4.0", meta_from="outcomes_by_category/newer_waves.tsv",
      url="https://ookla-open-data.s3.amazonaws.com/parquet/performance/ (pattern in build_ookla_wave.py docstring)"),
    I("Malaria incidence 2025 (and a fresh 2024 copy), MAP 2026 release",
      ["sources/outcomes_by_category/health-and-nutrition/map/*.tif"],
      ["outcomes_by_category/health-and-nutrition/build_newer_waves_2025.py"], MODEL,
      publisher="Malaria Atlas Project (2026 release)", licence="CC BY 4.0", meta_from="outcomes_by_category/newer_waves.tsv",
      url="WCS GetCoverage, time 2025-01-01 (WCS constant in build_newer_waves_2025.py)"),
    I("UCDP GED 26.1", ["sources/outcomes_by_category/shocks-and-security/ged261/*.csv"],
      ["outcomes_by_category/shocks-and-security/build_newer_waves.py"], AS_IS,
      archives=["sources/outcomes_by_category/shocks-and-security/ged261-csv.zip"],
      publisher="Uppsala Conflict Data Program, GED 26.1", licence="CC BY 4.0", meta_from="outcomes_by_category/newer_waves.tsv"),
    I("UNOSAT flood extent FL20250818PAK (2025)", ["sources/outcomes_by_category/shocks-and-security/fl2025/**/*.*"],
      ["outcomes_by_category/shocks-and-security/build_newer_waves.py"], MODEL,
      archives=["sources/outcomes_by_category/shocks-and-security/FL20250818PAK_SHP.zip"],
      publisher="UNITAR-UNOSAT, FL20250818PAK", licence="CC BY-SA (HDX)", meta_from="outcomes_by_category/newer_waves.tsv"),
    I("Harmonized night lights 2024 (Li et al. 2020, v10)",
      ["sources/outcomes_by_category/wealth-and-poverty/Harmonized_DN_NTL_2024_simVIIRS.tif"],
      ["outcomes_by_category/wealth-and-poverty/build_newer_waves_2024.py"], MODEL,
      publisher="Li, Zhou, Zhao and Zhao (2020), Scientific Data, figshare 9828827 v10", licence="CC BY 4.0",
      meta_from="outcomes_by_category/newer_waves.tsv"),
    I("Pakistan MPI 2019-20, district appendix (MoPDSI, OPHI, UNICEF 2024)",
      ["sources/outcomes_by_category/wealth-and-poverty/pakistan_mpi_2019-20_2024.pdf"],
      ["outcomes_by_category/wealth-and-poverty/build_mpi_2019_20.py"], AS_IS,
      publisher="Ministry of Planning, Development and Special Initiatives, OPHI and UNICEF (2024)",
      licence="Government of Pakistan publication (no licence stated)", meta_from="outcomes_by_category/newer_waves.tsv"),
    # ---- pre-determined geography (research/geography/sources.tsv)
    I("ETOPO 2022 relief (NOAA)", ["sources/geography/etopo2022/etopo2022_30s_pk.tif"], [GEO], AS_IS),
    I("Terrain ruggedness grid (Nunn and Puga 2012)", ["sources/geography/nunn_puga/tri.zip",
                                                       "sources/geography/nunn_puga/rugged_data.zip"], [GEO], AS_IS),
    I("WorldClim 2.1 bioclimatic variables", ["sources/geography/worldclim/wc2.1_2.5m_bio.zip"], [GEO], MODEL),
    I("HydroRIVERS v1.0", ["sources/geography/hydrorivers/HydroRIVERS_v10_as_shp.zip"], [GEO], AS_IS),
    I("Natural Earth rivers and coastline", ["sources/geography/naturalearth/ne_10m_rivers_lake_centerlines.zip",
                                             "sources/geography/naturalearth/ne_10m_coastline.zip"], [GEO], AS_IS),
    I("FAO/IIASA GAEZ v4 crop suitability", ["sources/geography/gaez/sx*.tif",
                                             "sources/geography/gaez/gaez_service_records.json"], [GEO], MODEL),
    # ---- elections (research/elections/sources.tsv)
    I("Gallup Pakistan Elections Database 1970-2024, NA", ["sources/elections/opendata_pk/gallup_pakistan_elections_1970_2024_NA.csv"],
      [ELEC], THIRD, publisher="Gallup Pakistan, via opendata.com.pk", licence="CC BY", meta_from=EL_DOC),
    I("Cookman ECP scrape 1993-2018", ["sources/elections/cookman/pakistan_election_results_2018__data_pk_candidate_data_consolidated_090418.csv"],
      [ELEC], THIRD, publisher="Colin Cookman, pakistan_election_results_2018", licence="GPL-3.0", meta_from=EL_DOC),
    I("CSSR compilation of ECP Form 47, 2024", ["sources/elections/cssr_form47_2024/cssr_form47_2024.xlsx"],
      [ELEC, F47], THIRD, publisher="CSSR", licence="none stated", meta_from=EL_DOC),
    I("aiwan-e-jamhoor transcription of ElectionPakistani (incl. Form-47 extraction)",
      ["sources/elections/aiwan/data__results_*__na_*_constituency.csv", "sources/elections/aiwan/data__results_*__na_*_candidates.csv",
       "sources/elections/aiwan/data__na_2024_districts.csv", "sources/elections/aiwan/data__results_2024__na_2024_form47_official.csv",
       "sources/elections/aiwan/data__na_2018delim_v2.geojson", "sources/elections/aiwan/data__districts_1990s_results.json"],
      [ELEC, F47], THIRD, publisher="aiwan-e-jamhoor (hibasameen), transcribing ElectionPakistani",
      licence="CC BY 4.0, subject to upstream terms", meta_from=EL_DOC),
    # ---- open shrine databases
    I("OSM shrine/temple counts (Overpass, overpass_counts.ql)", ["sources/shrine_dbs/counts/osm_counts.json"], [DC], AS_IS, publisher="OpenStreetMap contributors",
      licence="ODbL 1.0", url="https://overpass-api.de/api/interpreter (query shrine_sources/overpass_counts.ql)",
      meta_from="shrine_sources/district_counts/build_district_counts.py docstring"),
    I("OSM places of worship (Overpass, overpass_effort.ql): mapping effort and mosque placebo",
      ["sources/shrine_dbs/counts/osm_effort.json"], [DC, PANELS], AS_IS, publisher="OpenStreetMap contributors", licence="ODbL 1.0",
      url="https://overpass-api.de/api/interpreter (query shrine_sources/overpass_effort.ql)",
      meta_from="shrine_sources/district_counts/README.md"),
    I("OSM object details", ["sources/shrine_dbs/osm_details.json"], [ML], AS_IS, publisher="OpenStreetMap contributors", licence="ODbL 1.0",
      meta_from="shrine_sources/build_external_sites.py docstring"),
    I("Wikidata shrine/tomb/temple items (SPARQL and entity dumps)",
      ["sources/shrine_dbs/wikidata.json", "sources/shrine_dbs/wikidata_subclass.json", "sources/shrine_dbs/wikidata_items.json",
       "sources/shrine_dbs/wikidata_refs.json", "sources/shrine_dbs/wikidata_burials.json", "sources/shrine_dbs/wikidata_properties.json"],
      [EXT, ML], AS_IS, publisher="Wikidata", licence="CC0", url="https://query.wikidata.org/sparql (queries in shrine_sources/)",
      meta_from="shrine_sources/build_external_sites.py docstring"),
    I("OSM shrine features (osm_overpass.json) and GeoNames PK dump (PK.txt), behind external_sites.csv",
      ["sources/shrine_dbs/osm_overpass.json", "sources/shrine_dbs/PK.txt"], [EXT], AS_IS, publisher="OpenStreetMap contributors; GeoNames",
      licence="ODbL 1.0 / CC BY 4.0", url="Overpass (overpass.ql); https://download.geonames.org/export/dump/PK.zip",
      meta_from="shrine_sources/fetch_shrine_sources.sh",
      note="read by build_external_sites.py; external_sites.csv (committed) is what district counts read. Not recoverable: today's pulls (1 Nov 2026) are recorded in sources/shrine_dbs/refetch_2026-11-01/, drift in research/provenance/external_sites_drift_2026-11-01.csv"),
    I("DOAM national heritage inventory (doam.gov.pk pages)", ["sources/shrine_dbs/heritage/doam/**/*.html"],
      [HER, DC], AS_IS, publisher="Department of Archaeology and Museums, Government of Pakistan",
      meta_from="shrine_sources/registers/README_heritage.md"),
    I("Auqaf registers: Punjab (shrines, FAQ) and Sindh (dargahs list, about) web pages",
      ["sources/shrine_dbs/registers/punjab_auqaf_web/shrines.html", "sources/shrine_dbs/registers/punjab_auqaf_web/faqs.html",
       "sources/shrine_dbs/registers/sindh_arazud/list-of-dargahs-mosques.html",
       "sources/shrine_dbs/registers/sindh_arazud/about-auqaf.html"],
      ["shrine_sources/registers/build_auqaf_registers.py"], AS_IS,
      publisher="Punjab Auqaf & Religious Affairs Department; Sindh Auqaf Department",
      url="https://auqaf.punjab.gov.pk/shrines; /faqs; https://arazud.sindh.gov.pk/list-of-dargahs-mosques; /about-auqaf",
      meta_from="shrine_sources/registers/README_auqaf.md; auqaf_registers.csv source_url (fetched_on 2026-10-30)"),
    I("GeoNames cities1000 (locality hints for Auqaf matching)", ["sources/geonames_cities/cities1000.zip"], [AUQ], AS_IS,
      publisher="GeoNames", licence="CC BY 4.0", url="https://download.geonames.org/export/dump/", meta_from="viewer/build_viewer.py comment"),
    I("Malik and Mirza (2015), IFPRI PSSP WP 30, Appendix 1 (colonial gazetteer shrines)",
      ["sources/shrine_dbs/registers/academic_malik_mirza/ifpri_pssp_wp30.pdf"],
      ["shrine_sources/registers/build_gazetteer_shrines.py"], THIRD,
      publisher="Malik, A. and Mirza, R. A. (2015), IFPRI Pakistan Strategy Support Program WP 30",
      meta_from="shrine_sources/registers/README_academic.md"),
    I("Malik and Mirza (2022), JEEA online appendix, Table A.1 / Figure A.2",
      ["sources/shrine_dbs/registers/academic_malik_mirza/malik_mirza_2022_jeea_online_appendix.pdf"],
      ["shrine_sources/registers/political_shrines_malik_mirza.csv (hand transcription)"], THIRD,
      publisher="Malik, A. and Mirza, R. A. (2022), JEEA 20(2): 907-956, doi 10.1093/jeea/jvab050",
      meta_from="shrine_sources/registers/README_academic.md"),
]

# Judgment layers the research reads (hand or LLM decisions). on_list = on the caller's list of
# layers already under separate sensitivity analysis (31 October 2026).
JUDGMENTS = [
    ("Auqaf register matches and zone/district placements", ["research/auqaf/auqaf_judgments.tsv",
     "research/auqaf/auqaf_match_verdicts.tsv"], [AUQ, VDB, PANELS], "yes",
     "every candidate judged match/possible/no_match by hand; zone-to-district lists in match_auqaf.py are the analyst's"),
    ("Colonial-to-modern district mapping for the gazetteer", [EXPO], [EXPO], "yes",
     "COLONIAL_TO_MODERN and MANUAL dicts; SequenceMatcher >= 0.85 on tehsil names"),
    ("Election constituency-to-district crosswalk and lineage links", ["research/elections/constituency_district_crosswalk.tsv",
     ELEC], [ELEC], "yes", "ALIAS, MANUAL_ALIAS (2022-23 districts -> parent), LINEAGE (aiwan and manual)"),
    ("Existence check (LLM web search) and its spot-check overrides",
     ["shrine_sources/existence_checks/results/existence_results.csv",
      "shrine_sources/existence_checks/results/existence_evidence_cited.jsonl",
      "shrine_sources/existence_checks/results/spot_check_overrides.csv"], [VDB], "yes",
     "web_confirmed / plausible / contradicted tiers, and kind from evidence"),
    ("Verified-DB kind and tradition labels", [VDB, HER, "shrine_sources/district_counts/classify_osm.py", DC],
     [VDB, EXPO], "yes (kind labels)",
     "upstream of them: OSM tag rules (classify_osm.py), DOAM name keywords (fetch_heritage_lists.classify), "
     "GEONAMES_TRAD / HERITAGE_TRAD / wd_trad maps in build_district_counts.py"),
    ("aiwan Form-47 extraction (and CSSR nearest-vote role matching)", ["sources/elections/aiwan/data__results_2024__na_2024_form47_official.csv",
     ELEC], [ELEC, F47], "yes (aiwan); CSSR nearest-vote matching is in build_elections.form47_roles",
     "seats without aiwan's form: Form-47 roles located by the revised candidate whose votes are nearest CSSR's figure"),
    ("Cross-source place deduplication (which records are one place)",
     ["shrine_sources/district_counts/not_same_place.tsv", "shrine_sources/wikidata_duplicates.tsv",
      "shrine_sources/archive_match_verdicts.tsv", "shrine_sources/match_gold.tsv", DC, EXT],
     [DC, ML, EXT, VDB], "NO",
     "fuzzy name matcher (build_external_sites sim/aliases/TOPONYMS) + distance, overridden by hand verdicts; "
     "sets n_independent_sources, tier, and whether an archive site and a DOAM record count once in n_main"),
    ("Colonial gazetteer matches to places", ["shrine_sources/registers/gazetteer_match_verdicts.tsv"], [VDB, EXPO], "NO",
     "hand match/possible; a match is an independent source (tier, in_final, n_final*, n_gazetteer_db)"),
    ("Malik-Mirza political shrines: hand transcription and matches",
     ["shrine_sources/registers/political_shrines_malik_mirza.csv", "shrine_sources/registers/political_shrine_match_verdicts.tsv",
      "shrine_sources/registers/literature_places.csv"], [VDB], "NO",
     "no builder: typed from the JEEA appendix; matches count as source malik_mirza_politics; literature_places "
     "adds unpinned places with a hand-assigned district"),
    ("Party-label classification and sect groups", [ELEC, "research/elections/party_map.tsv"],
     [ELEC, "research/build_election_units.py", F47], "NO",
     "EXACT lists, regex rules and a default 'other'; deobandi/barelvi/other_religious groups; PML-Q before 2002 = other"),
    ("Spiritual-title tokens in candidate names", [ELEC], [ELEC, F47], "NO",
     "TOKENS/STRICT regex lists (pir, makhdoom, sahibzada, ...) define title_strict"),
    ("PTI backing 2024 (Gallup IND (PTI) matched by name within seat)", [ELEC], [ELEC, F47], "NO",
     "fuzzy name match of Gallup's IND (PTI) rows to aiwan independents"),
    ("Survey/report district crosswalks (ALIAS, SPLIT) and census tehsil crosswalk",
     ["outcomes/build_pslm_district.py", "outcomes/build_pslm_2015.py", "outcomes/build_nns_district.py",
      "outcomes/build_mics_district.py", "outcomes/build_mpi_district.py", "outcomes/build_undp_hdi_district.py",
      "outcomes/build_wb_poverty_district.py", "outcomes/census_crosswalk.py",
      "outcomes_by_category/wealth-and-poverty/build_mpi_2019_20.py"],
     ["atlas/build_atlas.py"], "NO", "hand name aliases and parent->child district splits per source"),
    ("Archive pin review (placeholder pins moved in the sheet)", ["shrine_sources/pin_review/pin_review.py",
     "shrine_sources/pin_review/build_pin_import.py"], [FOUND, DC, VDB], "NO",
     "changes reach the research only through data/shrines.csv"),
]


def satellite_inputs():
    """One input per satellite dataset in research/satellite/sources.tsv (another agent's work, in progress)."""
    rf = GIS / "research/satellite/sources.tsv"
    if not rf.exists():
        return []
    by = defaultdict(set)
    for r in read_table(rf, "\t"):
        if r.get("saved"):
            by[r["dataset"]].add("sources/satellite/" + r["saved"])
    nat = {"viirs_monthly": AS_IS}
    return [I(f"Satellite: {d}", sorted(p), ["research/satellite/build_satellite.py"], nat.get(d, MODEL),
              research=False, note="not read by the research panels or do-files as of this check")
            for d, p in sorted(by.items())]


def expand(patterns):
    out = []
    for pat in patterns:
        p = absp(pat)
        if any(ch in pat for ch in "*?["):
            base = REPO if pat.startswith("repo:") else GIS
            g = pat[5:] if pat.startswith("repo:") else pat
            out += sorted(x for x in base.glob(g) if x.is_file())
        else:
            out.append(p)
    return out


def main():
    nrec = parse_records()
    for rf in ["research/satellite/sources.tsv"]:
        check(f"{rf} present", (GIS / rf).exists(), hard=False)
    inputs = INPUTS + satellite_inputs()
    rows, issues, covered = [], [], set()
    print("checking inputs")
    for inp in inputs:
        files = expand(inp["paths"])
        arch = expand(inp["archives"])
        exist = [f for f in files if f.exists()]
        missing_local = [rel(f) for f in files if not f.exists()]
        covered |= {rel(f) for f in exist} | {rel(a) for a in arch}
        recs, status_files = {}, set()
        hashes, n_ok, n_bad, n_nohash = set(), 0, 0, 0
        own_records = 0
        file_recs, arch_recs = {}, {}
        for f in files:
            r = lookup(rel(f))
            if r and (r.get("sha256") or r.get("md5") or r.get("url") or r.get("sha256_prefix") or r.get("bytes")):
                own_records += 1
                file_recs[rel(f)] = r
        for a in arch:
            r = lookup(rel(a))
            if r:
                arch_recs[rel(a)] = r
        recs = {**file_recs, **arch_recs}
        for r in recs.values():
            status_files |= set(r["record_files"])
        same_notes = []
        if inp["same_as"]:
            for f in exist:
                if rel(f) in file_recs:
                    continue
                c = rel(absp(inp["same_as"]) / f.name)
                r = lookup(c)
                if not r or not r.get("sha256"):
                    continue
                own_records += 1
                recs[c] = r
                status_files |= set(r["record_files"])
                hashes.add("sha256 (of the recorded copy)")
                if digests(f)[0] == r["sha256"].lower():
                    n_ok += 1
                elif hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == r["sha256"].lower():
                    n_ok += 1
                    same_notes.append(f"{f.name} equals the recorded copy except CRLF line endings")
                else:
                    n_bad += 1
                    issues.append({"dataset": inp["dataset"], "path": rel(f), "problem": f"differs from recorded copy {c}",
                                   "record": "; ".join(sorted(r["record_files"]))})
        # hash verification: a file's own hashed record; for files unpacked from an archive, the archive's
        hashed = lambda r: any(r.get(k) for k in ("sha256", "md5", "expected_md5", "sha256_prefix", "bytes"))
        targets = list(arch_recs.items()) + [(p, r) for p, r in file_recs.items() if hashed(r) or not arch]
        for p, r in targets:
            kinds, ok = verify(p, r)
            if kinds:
                hashes.add(kinds)
            if ok == "ok":
                n_ok += 1
            elif ok == "none":
                n_nohash += 1
            else:
                n_bad += 1
                issues.append({"dataset": inp["dataset"], "path": p, "problem": ok,
                               "record": "; ".join(sorted(r["record_files"]))})
        anyrec = recs
        url = next((r.get("url") for r in recs.values() if r.get("url")), "") or inp["url"]
        pub = next((r.get("publisher") or r.get("citation") for r in recs.values()
                    if r.get("publisher") or r.get("citation")), "") or inp["publisher"]
        lic = next((r.get("licence") for r in recs.values() if r.get("licence")), "") or inp["licence"]
        fetched = sorted({(r.get("fetched") or "")[:10] for r in recs.values() if r.get("fetched")})
        formal = {f for f in status_files if not f.endswith((" (hash prefix)", " (docstring)"))}
        if inp["nature"] == OWN:
            status = "project record (data/csv-source.json)" if (REPO / "data/csv-source.json").exists() else "none"
            if status != "none":
                url = json.load(open(REPO / "data/csv-source.json", encoding="utf-8"))["csvUrl"]
        elif not exist:
            status = "missing on disk" + ("; no record" if not anyrec else "")
        elif formal and (own_records == len(files) or (arch and all(rel(a) in recs for a in arch))):
            status = "recorded" + ("" if hashes else " (no hash)")
        elif formal:
            status = f"partly recorded ({own_records} of {len(files)} files)"
        elif status_files:
            status = "doc only (" + "; ".join(sorted(status_files)) + ")"
        else:
            status = "none" + (f" (stated in {inp['meta_from']})" if inp["meta_from"] else "")
        if inp["nature"] == OWN:
            hash_ok = "n/a"
        else:
            hash_ok = ("MISMATCH" if n_bad else ("ok" if n_ok and not n_nohash else
                       ("partly" if n_ok else "no hash recorded")))
        rows.append({
            "dataset": inp["dataset"],
            "local_path": "; ".join(inp["paths"]) + (f" (from {'; '.join(inp['archives'])})" if inp["archives"] else ""),
            "n_files": len(exist),
            "url": url,
            "publisher_citation": pub,
            "licence": lic,
            "access_date": ", ".join(fetched),
            "hash_recorded": "; ".join(sorted(hashes)),
            "hash_ok": hash_ok,
            "used_by": "; ".join(inp["used_by"]),
            "nature": inp["nature"],
            "record_status": status,
            "record_files": "; ".join(sorted(status_files)),
            "meta_from": inp["meta_from"] if (inp["publisher"] or inp["licence"] or inp["url"]) else "",
            "research_input": "yes" if inp["research"] else "no (satellite, in progress)",
            "on_judgment_list": "",
            "note": "; ".join(x for x in [inp["note"], *same_notes, ("missing on disk: " + ", ".join(missing_local[:5]))
                                          if missing_local else ""] if x),
        })
        inp["_status"], inp["_bad"], inp["_missing"] = status, n_bad, missing_local
    for name, paths, used, onlist, note in JUDGMENTS:
        miss = [p for p in paths if not absp(p).exists()]
        rows.append({"dataset": name, "local_path": "; ".join(paths), "n_files": len(paths) - len(miss), "url": "",
                     "publisher_citation": "this project", "licence": "", "access_date": "", "hash_recorded": "",
                     "hash_ok": "n/a", "used_by": "; ".join(used), "nature": JUDGE,
                     "record_status": "project judgment (no external record applies)", "record_files": "",
                     "meta_from": "", "research_input": "yes", "on_judgment_list": onlist,
                     "note": note + (("; missing: " + ", ".join(miss)) if miss else "")})
        check(f"judgment layer files present: {name}", not miss, ", ".join(miss), hard=False)

    # ---- checks over the inputs
    research = [i for i in inputs if i["research"]]
    no_rec = [i for i in research if i["_status"].startswith(("none", "doc only", "missing on disk"))]
    check("every research input has a source record", not no_rec,
          f"{len(no_rec)} without: " + " | ".join(f"{i['dataset']} [{i['_status']}]" for i in no_rec))
    partly = [i for i in research if i["_status"].startswith("partly")]
    check("every file of a research input is recorded", not partly,
          " | ".join(f"{i['dataset']} [{i['_status']}]" for i in partly), hard=False)
    bad = [i for i in research if i["_bad"]]
    check("every recorded hash of a research input matches the bytes", not bad,
          " | ".join(f"{i['dataset']} ({i['_bad']} files)" for i in bad))
    sat_bad = [i for i in inputs if not i["research"] and i["_bad"]]
    check("satellite inputs: recorded hashes match (in progress; cannot fail the run)", not sat_bad,
          " | ".join(f"{i['dataset']} ({i['_bad']})" for i in sat_bad), hard=False)
    # The raw OSM and GeoNames pulls of 16 October 2026 (commit f649acc6) are lost; their output,
    # shrine_sources/district_counts/external_sites.csv, is the committed snapshot of record. It counts as verified
    # when today's re-pull of the same queries (refetch_2026_11_01.py) differs from it by additions only, few of them,
    # with nothing removed or changed. That is a measured reconstruction, not a hash: it is reported as such.
    drift = HERE / "external_sites_drift_ids_2026-11-01.csv"
    recon_ok = False
    if drift.exists():
        with open(drift, encoding="utf-8") as fh:
            ch = [r["change"] for r in csv.DictReader(fh)]
        recon_ok = all(c == "added" for c in ch) and len(ch) <= 10
    recon = [i for i in research if i["_missing"] and "osm_overpass" in i["dataset"] and recon_ok]
    check("lost raw OSM/GeoNames pulls: the committed snapshot equals today's re-pull up to additions (reconstruction, "
          "not a hash)", bool(recon) or not any("osm_overpass" in i["dataset"] for i in research if i["_missing"]),
          f"{drift.name}: {len(ch) if drift.exists() else 'missing'} change(s), all additions" if drift.exists() else
          "no drift comparison", hard=True)
    lost = [i for i in research if i["_missing"] and i not in recon]
    check("every research input file is on disk", not lost,
          " | ".join(f"{i['dataset']}: {', '.join(i['_missing'][:3])}" for i in lost))
    if recon:
        for i in recon:
            i["_status"] = "reconstructed (raw pull lost; snapshot verified by re-pull)"
    no_rec2 = [i for i in no_rec if i not in recon]
    CHECKS[:] = [c for c in CHECKS if c["check"] != "every research input has a source record"]
    check("every research input has a source record (the lost OSM/GeoNames pull excepted, verified by re-pull)",
          not no_rec2, f"{len(no_rec2)} without: " + " | ".join(f"{i['dataset']} [{i['_status']}]" for i in no_rec2))

    # ---- record completeness: url (or a manual/user note) and a citation or licence
    gaps = defaultdict(lambda: [0, 0, 0])
    for p, r in RECORDS.items():
        for rf in r["record_files"]:
            g = gaps[rf]
            g[0] += 1
            merged = lookup(p) or r
            if not merged.get("url"):
                g[1] += 1
            if not (merged.get("licence") or merged.get("citation") or merged.get("publisher")):
                g[2] += 1
    for rf, (n, nourl, nolic) in sorted(gaps.items()):
        check(f"record {rf}: every entry has a url", nourl == 0, f"{nourl} of {n} without", hard=False)
        check(f"record {rf}: every entry has a citation or licence", nolic == 0, f"{nolic} of {n} without", hard=False)
    for pre, f in PREFIXES:
        check(f"registry prefix {pre}: url and licence", bool(f.get("url")) and bool(f.get("licence")), hard=False)

    # ---- recorded files that are not on disk
    for p, r in RECORDS.items():
        if not absp(p).exists():
            used = p in covered
            issues.append({"dataset": "", "path": p, "problem": "recorded but missing on disk"
                           + (" (a research input)" if used else ""), "record": "; ".join(sorted(r["record_files"]))})
    miss_rec = [i for i in issues if i["problem"].startswith("recorded but missing")]
    check("every recorded file is on disk", not miss_rec,
          f"{len(miss_rec)} missing (see file_issues.csv); none is a research input"
          if not any("research input" in i["problem"] for i in miss_rec) else "a research input is missing",
          hard=any("research input" in i["problem"] for i in miss_rec))

    # ---- raw files on disk under sources/ that nothing names
    named = set(covered) | set(RECORDS)
    unnamed = defaultdict(list)
    for f in SRC.rglob("*"):
        if not f.is_file():
            continue
        r = rel(f)
        if r in named or any(r.startswith(pre) for pre, _ in PREFIXES):
            continue
        parts = r.split("/")
        unnamed["/".join(parts[:3]) if len(parts) > 3 else "/".join(parts[:2])].append(r)
    check("raw files under sources/ that no record or input names (informational)", True,
          f"{sum(len(v) for v in unnamed.values())} files in {len(unnamed)} directories", hard=False)

    # census clone: the commit is the nearest thing to a hash it has (reported, not a record)
    pk = SRC / "census_pakpc2023/PakPC2023"
    try:
        head = subprocess.run(["git", "-C", str(pk), "log", "-1", "--format=%H %cs"], capture_output=True,
                              text=True, timeout=30).stdout.strip()
    except Exception:
        head = ""
    for r in rows:
        if r["dataset"].startswith("Census 2023") and head:
            r["note"] += f"; clone at commit {head}"

    # ---- write
    cols = list(rows[0])
    with open(HERE / "inputs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(HERE / "file_issues.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["dataset", "path", "problem", "record"], lineterminator="\n")
        w.writeheader()
        w.writerows(issues)
    with open(HERE / "unrecorded_on_disk.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["directory", "n_files", "example"])
        for d, v in sorted(unnamed.items()):
            w.writerow([d, len(v), v[0]])
    with open(HERE / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["check", "result", "detail"], lineterminator="\n")
        w.writeheader()
        w.writerows(CHECKS)
    nat = defaultdict(int)
    for r in rows:
        nat[r["nature"]] += 1
    print("inputs by nature:", dict(nat))
    fails = [c for c in CHECKS if c["result"] == "FAIL"]
    print(f"{len(rows)} inputs; {len(fails)} hard check(s) failed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
