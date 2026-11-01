"""
Satellite panels over time for the shrines x welfare research: night lights every year 1992-2024,
night lights every month 2012-2025, and GHSL built-up surface and population every five years
1975-2030, for every H3 r6 hexagon (22,982), tehsil (577) and district (160).

Every value is computed from a downloaded file whose SHA-256 is recorded in sources.tsv; nothing is
typed in. Raw downloads live in pipeline/gis/sources/satellite/<dataset>/ (gitignored). Each one is
clipped to Pakistan before it is saved; the global file is never kept.

Sources (all without a login; see README.md for the ones that need one)
  * ntl_li2020    Li, Zhou, Zhao and Zhao (2020), harmonized DMSP/VIIRS annual night lights, figshare
                  9828827 v10: calDMSP 1992-2013, simVIIRS 2014-2024, and the 2013 simVIIRS overlap
                  file the existing atlas uses for ntl_2013_popw. Plus v8's 2014 simVIIRS, only to
                  measure how much the 2025 re-issue moved the series.
  * ghsl_built_s  JRC GHS-BUILT-S R2023A, 100 m World Mollweide tiles, epochs 1975-2030.
  * ghsl_pop      JRC GHS-POP R2023A, 1 km World Mollweide tiles, same epochs.
  * viirs_monthly EOG VIIRS DNB monthly composites (stray-light corrected, v10) as mirrored in the
                  World Bank "Light Every Night" open bucket, s3://globalnightlight; read by HTTP range
                  requests for the Pakistan window only (the files are 4 GB global COGs).

Method (mirrors pipeline/gis/welfare/build_welfare_layers.py so the numbers line up)
  * Population-weighted values use Kontur's 2023 res-8 population hexagons as the carrier, exactly as
    the welfare layers do: each populated cell takes the raster pixel under its centre, is placed in a
    tehsil by point-in-polygon, and is averaged with population weights. The weights are 2023's in
    every year, so ntl_popw for 1992 is "1992 brightness where people lived in 2023".
  * Area statistics assign every pixel to the unit containing the pixel's centre (rasterized
    polygons), counting only pixels inside a tehsil, i.e. inside Pakistan. A border hexagon is
    therefore measured on its Pakistani part, as in research/geography.
  * GHSL is used in its native equal-area World Mollweide grid, so every 100 m pixel is exactly
    10,000 m2 and built surface (m2 per cell) adds up without area correction. Unit polygons are
    projected to Mollweide instead.

Usage (from the repo root):
  python -I pipeline/gis/research/satellite/build_satellite.py            # fetch what is missing, then build
  python -I pipeline/gis/research/satellite/build_satellite.py fetch      # fetch only
  python -I pipeline/gis/research/satellite/build_satellite.py build      # build only (verifies hashes)
  add --only ntl|ghsl|monthly to restrict either step

Exits non-zero on any failed hard check (RULE 4); every check goes to checks.csv.
"""
import argparse, csv, datetime, gzip, hashlib, io, json, math, re, shutil, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import h3
import rasterio
from rasterio.features import rasterize
from rasterio.transform import Affine

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
GIS = RESEARCH.parent
SRC = GIS / "sources" / "satellite"
GPKG = GIS / "shrines_foundation.gpkg"
KONTUR = GIS / "sources" / "kontur" / "kontur_population_PK_20231101.gpkg"
STATA = RESEARCH / "stata" / "data"
GEO = RESEARCH / "geography"
SOURCES_TSV = HERE / "sources.tsv"

BBOX = (60.0, 23.0, 79.0, 38.0)          # lon/lat window, the same as research/geography
MOLL = "ESRI:54009"
GHSL_ORIGIN = (-18041000.0, 9000000.0)   # World Mollweide tile grid origin (read from a tile, R5_C26)
GHSL_TILES = [(r, c) for r in (5, 6, 7) for c in (24, 25)]
GHSL_EPOCHS = list(range(1975, 2031, 5))
GHSL_BUILT_URL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/"
                  "GHS_BUILT_S_E{e}_GLOBE_R2023A_54009_100/V1-0/tiles/"
                  "GHS_BUILT_S_E{e}_GLOBE_R2023A_54009_100_V1_0_R{r}_C{c}.zip")
GHSL_POP_URL = ("https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/"
                "GHS_POP_E{e}_GLOBE_R2023A_54009_1000/V1-0/tiles/"
                "GHS_POP_E{e}_GLOBE_R2023A_54009_1000_V1_0_R{r}_C{c}.zip")
FIGSHARE_API = "https://api.figshare.com/v2/articles/9828827/versions/{v}"
WB_BUCKET = "https://globalnightlight.s3.amazonaws.com"
DN_LIT = 7                               # "We suggested using pixels with DN values greater than 7."
                                         # (figshare 9828827 v10 description, read 31 Oct 2026)
CENSUS_2023_POP_4PROV_ICT = 241.5e6      # PBS Census 2023 headline, as in welfare/build_welfare_layers.py

LIC = {
    "ntl_li2020": ("CC BY 4.0 (figshare record)",
                   "Li, X., Zhou, Y., Zhao, M. and Zhao, X. 2020. A harmonized global nighttime light dataset "
                   "1992-2018. Scientific Data 7: 168, doi:10.1038/s41597-020-0510-y. Data: Harmonization of DMSP and VIIRS nighttime light "
                   "data from 1992-2024 at the global scale, figshare, doi:10.6084/m9.figshare.9828827.v10"),
    "ghsl_built_s": ("CC BY 4.0 (European Commission reuse policy, Decision 2011/833/EU; see copyright.txt)",
                     "Pesaresi, M. and Politis, P. 2023. GHS-BUILT-S R2023A - GHS built-up surface grid, derived "
                     "from Sentinel2 composite and Landsat, multitemporal (1975-2030). European Commission, JRC. "
                     "doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA"),
    "ghsl_pop": ("CC BY 4.0 (European Commission reuse policy, Decision 2011/833/EU; see copyright.txt)",
                 "Schiavina, M., Freire, S., Carioli, A. and MacManus, K. 2023. GHS-POP R2023A - GHS population "
                 "grid multitemporal (1975-2030). European Commission, JRC. "
                 "doi:10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE"),
    "viirs_monthly": ("World Bank open data licence as stated in the AWS Open Data registry entry "
                      "wb-light-every-night (links CC BY 4.0)",
                      "Elvidge, C.D., Baugh, K., Zhizhin, M., Hsu, F.C. and Ghosh, T. 2017. VIIRS night-time "
                      "lights. International Journal of Remote Sensing 38(21): 5860-5879, doi:10.1080/01431161.2017.1342050. Monthly DNB "
                      "composites (v10, stray-light corrected) by the Earth Observation Group, Payne Institute, "
                      "Colorado School of Mines; mirrored in World Bank, Light Every Night, "
                      "s3://globalnightlight (registry.opendata.aws/wb-light-every-night)"),
}
CHECKS = []
STEP = ["setup"]                       # which build step a check belongs to (checks.csv column `step`)


def check(name, kind, measured, reference, ok, hard=True, note=""):
    res = "pass" if ok else ("FAIL" if hard else "warn")
    CHECKS.append({"step": STEP[0], "check": name, "kind": kind, "measured": measured, "reference": reference,
                   "result": res, "note": note})
    print(f"  [{res}] {name}: {measured} vs {reference}")


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest, tries=4):
    """Stream url to dest, returning (bytes, sha256, md5)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "shrines-research/1.0"})
            hs, hm, n = hashlib.sha256(), hashlib.md5(), 0
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
                for b in iter(lambda: r.read(1 << 20), b""):
                    f.write(b); hs.update(b); hm.update(b); n += len(b)
            return n, hs.hexdigest(), hm.hexdigest()
        except Exception as e:                                  # network hiccup: retry
            print(f"    retry {t + 1} {url}: {e}")
            time.sleep(5 * (t + 1))
    raise RuntimeError(f"download failed: {url}")


def rmtree(path):
    """Remove a download directory. Windows briefly holds handles (indexer, antivirus), so retry, then leave it."""
    for t in range(6):
        try:
            shutil.rmtree(path)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            time.sleep(2 * (t + 1))
    print(f"    could not remove {path}; delete it by hand (it is only a download cache)")


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "shrines-research/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


# --------------------------------------------------------------------------------------------
# sources.tsv: one row per downloaded object; `saved` is the clipped file it went into.
COLS = ["key", "dataset", "url", "fetched_utc", "bytes", "sha256", "md5", "md5_published",
        "saved", "saved_sha256", "licence", "citation", "note"]


def load_sources():
    if SOURCES_TSV.exists():
        return pd.read_csv(SOURCES_TSV, sep="\t", dtype=str, keep_default_na=False)
    return pd.DataFrame(columns=COLS)


def save_sources(df):
    # Merge with what is on disk, so two fetch processes (e.g. ghsl and monthly) do not drop each other's rows.
    if SOURCES_TSV.exists():
        disk = pd.read_csv(SOURCES_TSV, sep="\t", dtype=str, keep_default_na=False)
        df = pd.concat([disk[~disk.key.isin(df.key)], df], ignore_index=True)
    df = df[COLS].sort_values(["dataset", "key"]).reset_index(drop=True)
    df.to_csv(SOURCES_TSV, sep="\t", index=False, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")


def already(src, saved_rel):
    """True when the saved clip exists and matches the hash recorded for it."""
    rows = src[src.saved == saved_rel]
    p = SRC / saved_rel
    if rows.empty or not p.exists():
        return False
    ok = sha256(p) == rows.saved_sha256.iloc[0]
    if not ok:
        print(f"    {saved_rel}: hash differs from sources.tsv, fetching again")
    return ok


def upsert(src, rows):
    keys = {r["key"] for r in rows}
    src = src[~src.key.isin(keys)]
    return pd.concat([src, pd.DataFrame(rows)], ignore_index=True)


def write_clip(path, arr, transform, crs, nodata=None, predictor=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    prof = dict(driver="GTiff", width=arr.shape[1], height=arr.shape[0], count=1, dtype=arr.dtype,
                crs=crs, transform=transform, tiled=True, blockxsize=512, blockysize=512,
                compress="deflate", predictor=predictor, nodata=nodata)
    with rasterio.open(path, "w", **prof) as d:
        d.write(arr, 1)


def bbox_window(transform, bounds):
    """Integer pixel window covering bounds on a north-up grid (keeps the grid exactly)."""
    x0, y0, x1, y1 = bounds
    c0 = math.floor((x0 - transform.c) / transform.a)
    c1 = math.ceil((x1 - transform.c) / transform.a)
    r0 = math.floor((y1 - transform.f) / transform.e)
    r1 = math.ceil((y0 - transform.f) / transform.e)
    return rasterio.windows.Window(c0, r0, c1 - c0, r1 - r0)


# --------------------------------------------------------------------------------------------
def ntl_files():
    """Annual harmonized files from the pinned figshare version, plus v8's 2014 for the vintage check."""
    out = []
    v10 = get_json(FIGSHARE_API.format(v=10))
    for f in v10["files"]:
        m = re.match(r"(?:Harmonized_)?DN_NTL_(\d{4})_(calDMSP|simVIIRS)\.tif$", f["name"])
        if not m:
            continue
        y, prod = int(m.group(1)), m.group(2)
        vint = "v2020" if f["name"].startswith("DN_NTL_2013") else "v10"
        out.append(dict(year=y, product=prod, vintage=vint, id=f["id"], name=f["name"],
                        md5=f["computed_md5"], url=f"https://ndownloader.figshare.com/files/{f['id']}"))
    v8 = get_json(FIGSHARE_API.format(v=8))
    for f in v8["files"]:
        if f["name"] == "Harmonized_DN_NTL_2014_simVIIRS.tif":
            out.append(dict(year=2014, product="simVIIRS", vintage="v8", id=f["id"], name=f["name"],
                            md5=f["computed_md5"], url=f"https://ndownloader.figshare.com/files/{f['id']}"))
    return sorted(out, key=lambda d: (d["year"], d["product"], d["vintage"]))


def ntl_saved(f):
    return f"ntl_li2020/ntl_{f['year']}_{f['product']}_{f['vintage']}_pk.tif"


def fetch_ntl(src):
    print("fetch: harmonized annual night lights (figshare 9828827)")
    files = ntl_files()
    lic, cit = LIC["ntl_li2020"]
    for f in files:
        rel = ntl_saved(f)
        if already(src, rel):
            continue
        tmp = SRC / "ntl_li2020" / f"_dl_{f['id']}" / f["name"]
        print(f"    {f['name']} ({f['vintage']})")
        n, s, m = download(f["url"], tmp)
        if m != f["md5"]:
            raise RuntimeError(f"{f['name']}: md5 {m} != published {f['md5']}")
        with rasterio.open(tmp) as r:
            w = bbox_window(r.transform, BBOX)
            a = r.read(1, window=w)
            write_clip(SRC / rel, a, r.window_transform(w), r.crs, r.nodata)
        rmtree(tmp.parent)
        src = upsert(src, [dict(key=f"ntl_{f['year']}_{f['product']}_{f['vintage']}", dataset="ntl_li2020",
                                url=f["url"], fetched_utc=now(), bytes=str(n), sha256=s, md5=m,
                                md5_published=f["md5"], saved=rel, saved_sha256=sha256(SRC / rel),
                                licence=lic, citation=cit,
                                note=f"{f['name']}, figshare file {f['id']}; clipped to lon/lat {BBOX}")])
        save_sources(src)
    return src


def ghsl_mosaic(kind, epoch, src):
    """Download the six Pakistan tiles of one epoch and write their Pakistan window as one GeoTIFF."""
    url_t, res, ds = ((GHSL_BUILT_URL, 100.0, "ghsl_built_s") if kind == "built"
                      else (GHSL_POP_URL, 1000.0, "ghsl_pop"))
    rel = f"{ds}/{kind}_E{epoch}_54009_{int(res)}_pk.tif"
    if already(src, rel):
        return src
    print(f"    {kind} {epoch}")
    x0, y0, x1, y1 = pak_moll_bounds()
    ox, oy = GHSL_ORIGIN
    c0 = math.floor((x0 - ox) / res); c1 = math.ceil((x1 - ox) / res)
    r0 = math.floor((oy - y1) / res); r1 = math.ceil((oy - y0) / res)
    tr = Affine(res, 0, ox + c0 * res, 0, -res, oy - r0 * res)
    out, nodata, dtype, crs, rows = None, None, None, None, []
    tmpdir = SRC / ds / f"_dl_E{epoch}"
    lic, cit = LIC[ds]
    for (r, c) in GHSL_TILES:
        url = url_t.format(e=epoch, r=r, c=c)
        z = tmpdir / url.rsplit("/", 1)[1]
        n, s, m = download(url, z)
        with zipfile.ZipFile(z) as zf:
            tif = [x for x in zf.namelist() if x.lower().endswith(".tif")]
            if len(tif) != 1:
                raise RuntimeError(f"{z.name}: expected one .tif, found {tif}")
            raw = zf.read(tif[0])                     # read in memory: GDAL's /vsizip/ cache keeps the zip locked
        with rasterio.MemoryFile(raw) as mf, mf.open() as t:
            if out is None:
                nodata, dtype, crs = t.nodata, t.dtypes[0], t.crs
                out = np.full((r1 - r0, c1 - c0), nodata if nodata is not None else 0, dtype=dtype)
            tc = round((t.transform.c - ox) / res) - c0       # tile origin in mosaic pixels
            trr = round((oy - t.transform.f) / res) - r0
            a = t.read(1)
            rs, cs = max(0, -trr), max(0, -tc)
            re_, ce = min(a.shape[0], out.shape[0] - trr), min(a.shape[1], out.shape[1] - tc)
            if rs < re_ and cs < ce:
                out[trr + rs:trr + re_, tc + cs:tc + ce] = a[rs:re_, cs:ce]
        rows.append(dict(key=f"{ds}_E{epoch}_R{r}_C{c}", dataset=ds, url=url, fetched_utc=now(), bytes=str(n),
                         sha256=s, md5=m, md5_published="", saved=rel, licence=lic, citation=cit,
                         note=f"tile R{r}_C{c} of epoch {epoch}; mosaicked and clipped to Pakistan + 20 km"))
    write_clip(SRC / rel, out, tr, crs, nodata, predictor=(3 if np.dtype(dtype).kind == "f" else 2))
    h = sha256(SRC / rel)
    for x in rows:
        x["saved_sha256"] = h
    rmtree(tmpdir)
    src = upsert(src, rows)
    save_sources(src)
    return src


def fetch_ghsl(src):
    print("fetch: GHSL R2023A built-up surface (100 m) and population (1 km)")
    for e in GHSL_EPOCHS:
        src = ghsl_mosaic("built", e, src)
    for e in GHSL_EPOCHS:
        src = ghsl_mosaic("pop", e, src)
    return src


def wb_list(prefix):
    keys, token = [], None
    while True:
        u = f"{WB_BUCKET}/?list-type=2&prefix={prefix}" + (f"&continuation-token={urllib.parse.quote(token)}" if token else "")
        req = urllib.request.Request(u, headers={"User-Agent": "shrines-research/1.0"})
        x = urllib.request.urlopen(req, timeout=120).read().decode()
        # One <Contents> block per object; each field parsed on its own. Objects written since 2025 carry
        # <ChecksumAlgorithm> and <ChecksumType> between ETag and Size, and the first, fixed-order pattern
        # silently skipped every month from 2024-12 on (found 31 Oct 2026).
        for c in re.findall(r"<Contents>(.*?)</Contents>", x):
            f = {t: (re.search(f"<{t}>([^<]*)</{t}>", c) or [None, ""])[1]
                 for t in ("Key", "LastModified", "ETag", "Size")}
            keys.append(dict(key=f["Key"], modified=f["LastModified"], etag=f["ETag"].replace("&quot;", ""),
                             size=int(f["Size"])))
        m = re.search(r"<NextContinuationToken>([^<]*)</NextContinuationToken>", x)
        if not m:
            return keys
        token = m.group(1)


def monthly_files():
    """S-NPP monthly composites, stray-light corrected: avg radiance and cloud-free count.

    The stream is named `vcm-slcorr` / `ecm-slcorr` in every month but one: 2024-10 names it `ecmslcfg`
    (its pair there is `ecmcfg`, the counterpart of `slexcl`, not used). The name is kept as found, in the
    saved file and in the `version` column."""
    out = []
    for k in wb_list("composites/npp_"):
        m = re.match(r"composites/npp_(\d{6})_(rp2|ops)/DNB_npp_\d{8}-\d{8}_global_"
                     r"(vcm-slcorr|ecm-slcorr|vcmslcfg|ecmslcfg)_v10_\2\.(avg_rade9|n_cf)\.tif$", k["key"])
        if m:
            out.append(dict(k, ym=m.group(1), version=m.group(2), stream=m.group(3), layer=m.group(4)))
    # 2017-10 and 2017-11 have no n_cf file in the bucket (only avg_rade9); they are kept, flagged, and
    # averaged over all pixels. Anything else unexpected stops the fetch.
    lay = pd.DataFrame(out)
    per = lay.groupby("ym").layer.apply(lambda x: tuple(sorted(x)))
    odd = per[~per.isin([("avg_rade9", "n_cf"), ("avg_rade9",)])]
    if len(odd):
        raise RuntimeError(f"months without one avg_rade9 (and at most one n_cf): {odd.to_dict()}")
    months = {k["key"].split("/")[1][4:10] for k in wb_list("composites/npp_")}
    if months - set(per.index):
        raise RuntimeError(f"months in the bucket with no recognised stray-light-corrected pair: "
                           f"{sorted(months - set(per.index))}")
    return sorted(out, key=lambda d: (d["ym"], d["layer"]))


def fetch_monthly(src):
    print("fetch: VIIRS monthly composites, Pakistan window by range request (World Bank bucket)")
    files = monthly_files()
    lic, cit = LIC["viirs_monthly"]
    env = dict(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MULTIRANGE="YES",
               GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="3",
               VSI_CACHE="TRUE", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
    for f in files:
        rel = f"viirs_monthly/npp_{f['ym']}_{f['stream']}_{f['version']}_{f['layer']}_pk.tif"
        if already(src, rel):
            continue
        url = f"{WB_BUCKET}/{f['key']}"
        for t in range(4):
            try:
                with rasterio.Env(**env), rasterio.open("/vsicurl/" + url) as r:
                    w = bbox_window(r.transform, BBOX)
                    a = r.read(1, window=w)
                    tr, crs, nd = r.window_transform(w), r.crs, r.nodata
                break
            except Exception as e:
                print(f"    retry {t + 1} {f['key']}: {e}")
                time.sleep(10 * (t + 1))
        else:
            raise RuntimeError(f"read failed: {url}")
        if f["layer"] == "n_cf":
            if np.nanmax(a) > 65535 or np.nanmin(a) < 0 or not np.all(np.equal(np.mod(a, 1), 0)):
                raise RuntimeError(f"{f['key']}: n_cf not a small non-negative integer")
            a = a.astype("uint16")
        write_clip(SRC / rel, a, tr, crs, nd, predictor=(3 if a.dtype.kind == "f" else 2))
        src = upsert(src, [dict(key=f"viirs_npp_{f['ym']}_{f['layer']}", dataset="viirs_monthly", url=url,
                                fetched_utc=now(), bytes=str(f["size"]), sha256="", md5="",
                                md5_published="", saved=rel, saved_sha256=sha256(SRC / rel),
                                licence=lic, citation=cit,
                                note=f"window {BBOX} read by HTTP range request; object ETag {f['etag']}, "
                                     f"last modified {f['modified']}; the 4 GB global file was not downloaded")])
        print(f"    {f['ym']} {f['layer']}")
        if len(src) % 20 == 0:
            save_sources(src)
    save_sources(src)
    return src


# --------------------------------------------------------------------------------------------
_PAK = {}


def units():
    """Hexagons, tehsils and districts from the foundation (read-only), checked against research keys."""
    if _PAK:
        return _PAK
    grid = gpd.read_file(GPKG, layer="grid_h3_r6")[["h3_id", "geometry"]]
    teh = gpd.read_file(GPKG, layer="admin_tehsil")[["tehsil_code", "district_code", "province_code", "geometry"]]
    dist = gpd.read_file(GPKG, layer="admin_district")[["district_code", "geometry"]]
    gh = pd.read_csv(GEO / "geography_h3r6.csv", usecols=["h3_id"])
    gt = pd.read_csv(GEO / "geography_tehsil.csv", usecols=["tehsil_code", "district_code"])
    gd = pd.read_csv(GEO / "geography_district.csv", usecols=["district_code"])
    check("hexagon keys match research/geography", "integrity", f"{len(grid)} vs {len(gh)}",
          "same set", set(grid.h3_id) == set(gh.h3_id))
    check("tehsil keys match research/geography", "integrity", f"{len(teh)} vs {len(gt)}",
          "same set", set(teh.tehsil_code) == set(gt.tehsil_code))
    check("district keys match research/geography", "integrity", f"{len(dist)} vs {len(gd)}",
          "same set", set(dist.district_code) == set(gd.district_code))
    check("every tehsil's district is a district", "integrity",
          f"{(~teh.district_code.isin(dist.district_code)).sum()} orphans", "0",
          teh.district_code.isin(dist.district_code).all())
    grid = grid.sort_values("h3_id").reset_index(drop=True)
    teh = teh.sort_values("tehsil_code").reset_index(drop=True)
    dist = dist.sort_values("district_code").reset_index(drop=True)
    teh["d_idx"] = teh.district_code.map({d: i + 1 for i, d in enumerate(dist.district_code)})
    _PAK.update(grid=grid, teh=teh, dist=dist)
    return _PAK


def pak_moll_bounds(buffer_m=20_000):
    d = gpd.read_file(GPKG, layer="admin_district", columns=["district_code"]).to_crs(MOLL)
    x0, y0, x1, y1 = d.total_bounds
    return x0 - buffer_m, y0 - buffer_m, x1 + buffer_m, y1 + buffer_m


def labels(shape, transform, crs, row_off=0):
    """Pixel-centre unit labels (1-based; 0 = none) for hexagons and tehsils; hexagons only inside a tehsil."""
    u = units()
    tr = transform * Affine.translation(0, row_off)
    out = {}
    for name, g in [("hex", u["grid"]), ("teh", u["teh"])]:
        gg = g.to_crs(crs) if g.crs != crs else g
        x0, y1 = tr * (0, 0)
        x1, y0 = tr * (shape[1], shape[0])
        sel = gg.cx[min(x0, x1):max(x0, x1), min(y0, y1):max(y0, y1)]
        if sel.empty:
            out[name] = np.zeros(shape, dtype="int32")
            continue
        out[name] = rasterize(((geom, i + 1) for i, geom in zip(sel.index, sel.geometry)),
                              out_shape=shape, transform=tr, fill=0, dtype="int32", all_touched=False)
    out["hex"][out["teh"] == 0] = 0
    out["dist"] = np.r_[0, u["teh"].d_idx.to_numpy()][out["teh"]]
    return out


def zonal_sums(lab, values_list, n):
    """For each label array level, bincount of pixel count and of each value array."""
    return [np.bincount(lab.ravel(), weights=None if v is None else v.ravel().astype("float64"),
                        minlength=n + 1)[1:] for v in values_list]


_CARRIER = {}


def carrier():
    """Kontur res-8 cells, located in tehsils and res-6 parents (as welfare/build_welfare_layers.py)."""
    if _CARRIER:
        return _CARRIER["k"]
    print("population carrier (Kontur 2023)")
    teh = units()["teh"]
    k = gpd.read_file(KONTUR, ignore_geometry=True)
    lat, lon = np.array([h3.cell_to_latlng(c) for c in k.h3]).T
    k["lat"], k["lon"] = lat, lon
    k["h3_id"] = [h3.cell_to_parent(c, 6) for c in k.h3]
    k = k.rename(columns={"population": "pop"})
    pts = gpd.GeoDataFrame(k, geometry=gpd.points_from_xy(k.lon, k.lat), crs=4326)
    j = gpd.sjoin(pts, teh[["tehsil_code", "district_code", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    k[["tehsil_code", "district_code"]] = j[["tehsil_code", "district_code"]].values
    k = k[k.tehsil_code.notna()].reset_index(drop=True)
    check("Kontur carrier cells inside Pakistan", "integrity", f"{len(k)} cells, {k['pop'].sum() / 1e6:.1f} M people",
          "the same carrier as the welfare layers", len(k) > 300_000)
    _CARRIER["k"] = k
    return k


def carrier_pixels(transform, shape):
    """Row/col of the pixel under each carrier cell's centre (rasterio.sample's rule: floor)."""
    k = carrier()
    inv = ~transform
    col, row = inv * (k.lon.to_numpy(), k.lat.to_numpy())
    col, row = np.floor(col).astype(int), np.floor(row).astype(int)
    ok = (row >= 0) & (row < shape[0]) & (col >= 0) & (col < shape[1])
    if not ok.all():
        raise RuntimeError(f"{(~ok).sum()} carrier cells fall outside the clipped raster")
    return row, col


def popw(values_at_cells, mask=None):
    """Population-weighted means by unit, as wavg() in the welfare script."""
    k = carrier()
    v = pd.Series(values_at_cells, dtype="float64")
    m = v.notna() & (k["pop"] > 0)
    if mask is not None:
        m &= pd.Series(mask)
    x = (v * k["pop"]).where(m)
    w = k["pop"].where(m)
    out = {}
    for lvl, col in [("hex", "h3_id"), ("teh", "tehsil_code"), ("dist", "district_code")]:
        out[lvl] = x.groupby(k[col]).sum(min_count=1) / w.groupby(k[col]).sum(min_count=1)
    return out


LEVELS = [("hex", "h3_id", "grid"), ("teh", "tehsil_code", "teh"), ("dist", "district_code", "dist")]
FILES = {"hex": "hex", "teh": "tehsil", "dist": "district"}


# --------------------------------------------------------------------------------------------
def build_ntl(src):
    print("build: annual night lights")
    u = units()
    files = ntl_files()
    paths = {(f["year"], f["product"], f["vintage"]): SRC / ntl_saved(f) for f in files}
    verify_saved(src, [ntl_saved(f) for f in files])
    # Not every year is on the same grid. The 2009, 2010 and 2011 calDMSP files are georeferenced half a
    # pixel (0.0042 deg) south-east of every other year, and the data really are offset: 2008 against 2009
    # correlates best one half-pixel over, while two same-grid years peak sharply at zero offset (measured
    # 31 Oct 2026). So each file is read on its own georeference: its own pixel labels and its own pixel
    # under each Kontur cell, exactly what rasterio.sample does in the welfare script.
    grids = {}
    for key_, p in paths.items():
        with rasterio.open(p) as r:
            grids.setdefault((tuple(r.transform)[:6], r.shape), []).append(key_)
    check("annual clips: distinct pixel grids", "documented",
          "; ".join(f"{len(v)} files at origin ({k[0][2]:.5f}, {k[0][5]:.5f})" for k, v in grids.items()),
          "each file read on its own georeference", True,
          note="2009-2011 calDMSP sit half a pixel south-east of the rest; the data, not only the header")
    n = {"hex": len(u["grid"]), "teh": len(u["teh"]), "dist": len(u["dist"])}
    gridinfo = {}
    for (t6, shape), keys in grids.items():
        tr = Affine(*t6)
        with rasterio.open(paths[keys[0]]) as r:
            crs = r.crs
        lab = labels(shape, tr, crs)
        gridinfo[(t6, shape)] = dict(lab=lab, npix={lvl: zonal_sums(lab[lvl], [None], n[lvl])[0] for lvl in n},
                                     rc=carrier_pixels(tr, shape))
    which = {k_: g for g, ks in grids.items() for k_ in ks}

    frames = {lvl: [] for lvl in n}
    seam = {}
    for (y, prod, vint), p in sorted(paths.items()):
        with rasterio.open(p) as r:
            a = r.read(1).astype("float64")
        gi = gridinfo[which[(y, prod, vint)]]
        lab, npix, (rr, cc) = gi["lab"], gi["npix"], gi["rc"]
        inside = lab["teh"] > 0
        check(f"NTL {y} {prod} {vint}: no negative DN in Pakistan", "integrity",
              f"min {a[inside].min():.0f}, max {a[inside].max():.0f}", ">= 0", a[inside].min() >= 0)
        v = a[rr, cc]
        pw = popw(v)
        l0 = popw((v > 0).astype(float))
        l7 = popw((v > DN_LIT).astype(float))
        main = int((prod == "calDMSP" and y <= 2013) or (prod == "simVIIRS" and y >= 2014 and vint == "v10"))
        for lvl, key, g in LEVELS:
            s, s7, c0, c7 = zonal_sums(lab[lvl], [a, np.where(a > DN_LIT, a, 0), (a > 0), (a > DN_LIT)], n[lvl])
            ids = u[g][key].to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                df = pd.DataFrame({key: ids, "year": y, "product": prod, "vintage": vint, "main_series": main,
                                   "n_pix": npix[lvl].astype(int), "ntl_sum": s, "ntl_sum_gt7": s7,
                                   "ntl_mean": s / npix[lvl],
                                   "share_area_lit_gt0": 100 * c0 / npix[lvl],
                                   "share_area_lit_gt7": 100 * c7 / npix[lvl]})
            df["ntl_popw"] = df[key].map(pw[lvl])
            df["share_pop_lit_gt0"] = 100 * df[key].map(l0[lvl])
            df["share_pop_lit_gt7"] = 100 * df[key].map(l7[lvl])
            frames[lvl].append(df)
        k = carrier()
        seam[(y, prod, vint)] = dict(popw=float((v * k["pop"]).sum() / k["pop"].sum()),
                                     mean=float(a[inside].mean()), lit0=float((a[inside] > 0).mean()),
                                     lit7=float((a[inside] > DN_LIT).mean()))
    out = {lvl: pd.concat(frames[lvl], ignore_index=True) for lvl in n}
    for lvl in out:
        out[lvl] = out[lvl].round({"ntl_sum": 0, "ntl_sum_gt7": 0, "ntl_mean": 4, "share_area_lit_gt0": 2,
                                   "share_area_lit_gt7": 2, "ntl_popw": 4, "share_pop_lit_gt0": 2,
                                   "share_pop_lit_gt7": 2})
    ntl_checks(out, n, seam)
    return out


def ntl_checks(out, n, seam):
    years = sorted(out["dist"].query("main_series == 1").year.unique())
    check("annual main series covers 1992-2024 without a gap", "integrity", f"{years[0]}-{years[-1]}, {len(years)} years",
          "1992-2024, 33 years", years == list(range(1992, 2025)))
    for lvl in out:
        df = out[lvl]
        per = df.groupby(["year", "product", "vintage"]).size()
        check(f"NTL {FILES[lvl]}: every unit present in every file-year", "integrity",
              f"{per.min()}-{per.max()} rows per file-year, {len(per)} file-years", f"{n[lvl]} each",
              (per == n[lvl]).all())
        num = df.select_dtypes("number").drop(columns=["year", "main_series"])
        check(f"NTL {FILES[lvl]}: no negative values", "integrity", f"{int((num < 0).sum().sum())} negative", "0",
              int((num < 0).sum().sum()) == 0)
        nz = df.query("year == 2023 and vintage == 'v10'")
        zero = int((nz.n_pix == 0).sum())
        check(f"NTL {FILES[lvl]}: units with no 30-arc-second pixel centre inside", "integrity",
              f"{zero} of {n[lvl]}", "0 for tehsils and districts; reported for hexagons",
              zero == 0 if lvl != "hex" else zero / n[lvl] < 0.01, hard=(lvl != "hex"),
              note="their area statistics are blank; population-weighted values do not depend on it")
    # Tehsils add up to districts exactly. Hexagons cannot: grid_h3_r6 leaves a strip along the border
    # uncovered (pixels inside a tehsil but in no research hexagon), so the hexagons hold slightly less.
    q = "year == 2023 and vintage == 'v10'"
    a, b = out["teh"].query(q).ntl_sum.sum(), out["dist"].query(q).ntl_sum.sum()
    check("NTL 2023 sum of lights: tehsils add up to districts", "integrity", f"{a:,.0f} vs {b:,.0f}", "equal",
          a == b)
    a, pa = out["hex"].query(q).ntl_sum.sum(), out["hex"].query(q).n_pix.sum()
    pb = out["dist"].query(q).n_pix.sum()
    check("NTL 2023: share of Pakistan's pixels and lights inside a research hexagon", "integrity",
          f"{100 * pa / pb:.2f}% of pixels, {100 * a / b:.2f}% of the sum of lights",
          ">= 97% of pixels and never above 100%", 0.97 <= pa / pb <= 1 and a <= b,
          note="the rest lie in border slivers that grid_h3_r6 does not cover")

    # Reproduce the atlas's columns (the welfare layers' method, same files).
    print("reproduction of the existing night-light columns")
    rep = [("hex", "hex.csv", "h3_id", [("ntl_2013_popw", 2013, "simVIIRS", "v2020", "ntl_popw"),
                                         ("ntl_2023_popw", 2023, "simVIIRS", "v10", "ntl_popw")]),
           ("teh", "tehsil.csv", "tehsil_code", [("ntl_2013_popw", 2013, "simVIIRS", "v2020", "ntl_popw"),
                                                 ("ntl_2023_popw", 2023, "simVIIRS", "v10", "ntl_popw"),
                                                 ("ntl_2024_popw", 2024, "simVIIRS", "v10", "ntl_popw"),
                                                 ("share_pop_lit_at_night", 2023, "simVIIRS", "v10", "share_pop_lit_gt0"),
                                                 ("share_pop_lit_at_night_2024", 2024, "simVIIRS", "v10", "share_pop_lit_gt0")]),
           ("dist", "district.csv", "district_code", [("ntl_2013_popw", 2013, "simVIIRS", "v2020", "ntl_popw"),
                                                      ("ntl_2023_popw", 2023, "simVIIRS", "v10", "ntl_popw"),
                                                      ("ntl_2024_popw", 2024, "simVIIRS", "v10", "ntl_popw"),
                                                      ("share_pop_lit_at_night", 2023, "simVIIRS", "v10", "share_pop_lit_gt0"),
                                                      ("share_pop_lit_at_night_2024", 2024, "simVIIRS", "v10", "share_pop_lit_gt0")])]
    for lvl, fname, key, items in rep:
        old = pd.read_csv(STATA / fname, usecols=lambda c: c in {key} | {i[0] for i in items})
        for col, y, prod, vint, mine in items:
            if col not in old.columns:
                check(f"reproduce {fname}:{col}", "reproduction", "column absent", "present", False, hard=False)
                continue
            new = out[lvl].query("year == @y and product == @prod and vintage == @vint").set_index(key)[mine]
            j = old.set_index(key)[[col]].join(new.rename("new"), how="outer")
            both = j[col].notna() & j.new.notna()
            na_mismatch = int((j[col].notna() != j.new.notna()).sum())
            d = (j.loc[both, col] - j.loc[both, "new"]).abs()
            tol = 0.011 if "share" in col else 0.0011
            check(f"reproduce {fname}:{col} from {y} {prod} ({vint})", "reproduction",
                  f"max |diff| {d.max():.5f} over {int(both.sum())} units; {na_mismatch} blank in one only",
                  f"<= {tol} (stored rounding), 0 blank mismatches", d.max() <= tol and na_mismatch == 0)

    # The sensor seam and the 2025 re-issue, measured rather than asserted.
    print("seam")
    a, b = seam[(2013, "calDMSP", "v10")], seam[(2013, "simVIIRS", "v2020")]
    c, d = seam[(2014, "simVIIRS", "v10")], seam[(2014, "simVIIRS", "v8")]
    check("seam documented: 2013 calDMSP vs 2013 simVIIRS, national population-weighted DN", "seam",
          f"{a['popw']:.2f} vs {b['popw']:.2f}; lit area >0 {100 * a['lit0']:.1f}% vs {100 * b['lit0']:.1f}%, "
          f">7 {100 * a['lit7']:.1f}% vs {100 * b['lit7']:.1f}%", "reported (main_series switches product at 2014)",
          True, note="the main series is calDMSP to 2013 and simVIIRS from 2014; 2013 is published in both")
    check("vintage documented: 2013 simVIIRS (2020 file) vs 2014 simVIIRS (2025 re-issue)", "seam",
          f"{b['popw']:.2f} vs {c['popw']:.2f}", "reported", True,
          note="figshare v9 replaced every 2014+ simVIIRS file; the 2013 simVIIRS file was not re-issued")
    check("vintage measured: 2014 simVIIRS as issued in v8 vs v10, national population-weighted DN", "seam",
          f"v8 {d['popw']:.2f} vs v10 {c['popw']:.2f}; lit area >0 {100 * d['lit0']:.1f}% vs {100 * c['lit0']:.1f}%",
          "reported", True,
          note="the size of the re-issue's change for one year; ntl_change_13_23 in the atlas spans it")
    ms = {y: v["popw"] for (y, prod, vint), v in seam.items()
          if (prod == "calDMSP" and y <= 2013) or (prod == "simVIIRS" and y >= 2014 and vint == "v10")}
    steps = {y: ms[y] - ms[y - 1] for y in ms if y - 1 in ms}
    big = sorted(steps, key=lambda y: -abs(steps[y]))[:3]
    check("main series: national population-weighted DN by year", "documented",
          "; ".join(f"{y}: {v:.2f}" for y, v in sorted(ms.items())), "reported", True,
          note="largest year-on-year steps: " + ", ".join(f"{y - 1}->{y} {steps[y]:+.2f}" for y in big))
    for lvl in ["dist"]:
        x = out[lvl]
        p = x.query("year == 2013 and product == 'calDMSP'").set_index("district_code").ntl_popw
        q = x.query("year == 2013 and product == 'simVIIRS'").set_index("district_code").ntl_popw
        r = np.corrcoef(p, q.reindex(p.index))[0, 1]
        check("seam: districts' 2013 calDMSP vs 2013 simVIIRS population-weighted DN (r)", "seam",
              f"r = {r:.3f}, n = {len(p)}", "r >= 0.9 (same year, two sensors)", r >= 0.9)
        o = x.query("year == 2014 and vintage == 'v8'").set_index("district_code").ntl_popw
        nw = x.query("year == 2014 and vintage == 'v10'").set_index("district_code").ntl_popw
        r2 = np.corrcoef(o, nw.reindex(o.index))[0, 1]
        check("vintage: districts' 2014 simVIIRS v8 vs v10 (r)", "seam", f"r = {r2:.3f}; mean shift "
              f"{(nw.reindex(o.index) - o).mean():+.2f} DN", "reported", True)


# --------------------------------------------------------------------------------------------
def verify_saved(src, rels):
    bad = [r for r in rels if not (SRC / r).exists()]
    if bad:
        raise SystemExit(f"missing clips (run fetch): {bad[:5]}{' ...' if len(bad) > 5 else ''}")
    rec = src.drop_duplicates("saved").set_index("saved").saved_sha256
    mism = [r for r in rels if r not in rec.index or sha256(SRC / r) != rec[r]]
    check(f"saved clips match sources.tsv ({rels[0].split('/')[0]})", "integrity",
          f"{len(rels) - len(mism)} of {len(rels)}", "all", not mism)


def build_ghsl(src):
    print("build: GHSL built-up surface and population")
    u = units()
    n = {"hex": len(u["grid"]), "teh": len(u["teh"]), "dist": len(u["dist"])}
    built = {e: SRC / f"ghsl_built_s/built_E{e}_54009_100_pk.tif" for e in GHSL_EPOCHS}
    pop = {e: SRC / f"ghsl_pop/pop_E{e}_54009_1000_pk.tif" for e in GHSL_EPOCHS}
    verify_saved(src, [p.relative_to(SRC).as_posix() for p in built.values()])
    verify_saved(src, [p.relative_to(SRC).as_posix() for p in pop.values()])
    acc = {lvl: {"n": np.zeros(n[lvl]), **{e: np.zeros(n[lvl]) for e in GHSL_EPOCHS},
                 **{("gt0", e): np.zeros(n[lvl]) for e in GHSL_EPOCHS}} for lvl in n}
    ds = {e: rasterio.open(p) for e, p in built.items()}
    r0 = ds[GHSL_EPOCHS[0]]
    tr, shape, crs, nd = r0.transform, r0.shape, r0.crs, r0.nodata
    for e, d in ds.items():
        if d.transform != tr or d.shape != shape:
            raise RuntimeError(f"built {e}: grid differs")
    nodata_px = {e: 0 for e in GHSL_EPOCHS}
    nodata_teh = set()
    step = 1024
    for row in range(0, shape[0], step):
        h = min(step, shape[0] - row)
        lab = labels((h, shape[1]), tr, crs, row_off=row)
        if not (lab["teh"] > 0).any():
            continue
        for lvl in n:
            acc[lvl]["n"] += zonal_sums(lab[lvl], [None], n[lvl])[0]
        win = rasterio.windows.Window(0, row, shape[1], h)
        for e, d in ds.items():
            a = d.read(1, window=win)
            bad = (a == nd) if nd is not None else np.zeros(a.shape, bool)
            nodata_px[e] += int((bad & (lab["teh"] > 0)).sum())
            nodata_teh |= set(np.unique(lab["teh"][bad & (lab["teh"] > 0)]).tolist())
            a = np.where(bad, 0, a)
            for lvl in n:
                s, g = zonal_sums(lab[lvl], [a, a > 0], n[lvl])
                acc[lvl][e] += s
                acc[lvl][("gt0", e)] += g
        print(f"    rows {row}-{row + h} of {shape[0]}")
    for d in ds.values():
        d.close()
    # GHSL marks sea outside its land mask NoData. A few boundary polygons reach into the Indus delta's
    # creeks and the Karachi coast, so a handful of NoData pixels fall inside a tehsil. They are counted as
    # no built-up (GHS-POP itself treats built-up NoData as zero) and must stay few and the same each epoch.
    tot_px = acc["dist"]["n"].sum()
    names = ", ".join(u["teh"].tehsil_code.iloc[i - 1] for i in sorted(nodata_teh))
    check("GHSL built: NoData (sea) pixels inside Pakistan, counted as no built-up", "integrity",
          f"{nodata_px[GHSL_EPOCHS[0]]} pixels ({100 * nodata_px[GHSL_EPOCHS[0]] / tot_px:.4f}%) in {names}; "
          f"{len(set(nodata_px.values()))} distinct count(s) across epochs",
          "< 0.01% of pixels and identical in every epoch",
          nodata_px[GHSL_EPOCHS[0]] / tot_px < 1e-4 and len(set(nodata_px.values())) == 1)

    # Population at 1 km: pixel centres, same rule.
    pacc = {lvl: {} for lvl in n}
    with rasterio.open(pop[GHSL_EPOCHS[0]]) as r:
        ptr, pshape, pcrs, pnd = r.transform, r.shape, r.crs, r.nodata
    plab = labels(pshape, ptr, pcrs)
    pnpix = {lvl: zonal_sums(plab[lvl], [None], n[lvl])[0] for lvl in n}
    pbad = {}
    for e, p in pop.items():
        with rasterio.open(p) as r:
            if r.transform != ptr or r.shape != pshape:
                raise RuntimeError(f"pop {e}: grid differs")
            a = r.read(1).astype("float64")
        bad = (a == pnd) if pnd is not None else np.zeros(a.shape, bool)
        inb = bad & (plab["teh"] > 0)
        pbad[e] = (int(inb.sum()), tuple(sorted(set(np.unique(plab["teh"][inb]).tolist()))))
        a[bad] = 0
        for lvl in n:
            pacc[lvl][e] = zonal_sums(plab[lvl], [a], n[lvl])[0]
    nb, tt = pbad[GHSL_EPOCHS[0]]
    check("GHS-POP: NoData (sea) pixels inside Pakistan, counted as no population", "integrity",
          f"{nb} pixels in {', '.join(u['teh'].tehsil_code.iloc[i - 1] for i in tt) or 'none'}; "
          f"{len(set(pbad.values()))} distinct pattern(s) across epochs",
          "<= 10 pixels and identical in every epoch", nb <= 10 and len(set(pbad.values())) == 1)

    basis = {e: ("observed epoch (Landsat collection)" if e in (1975, 1990, 2000) else
                 "extrapolated beyond the observations" if e in (2025, 2030) else
                 "interpolated between observed collections") for e in GHSL_EPOCHS}
    out = {}
    for lvl, key, g in LEVELS:
        ids = u[g][key].to_numpy()
        rows = []
        for e in GHSL_EPOCHS:
            with np.errstate(invalid="ignore", divide="ignore"):
                npx = acc[lvl]["n"]
                rows.append(pd.DataFrame({
                    key: ids, "epoch": e, "epoch_basis": basis[e],
                    "area_km2_100m": npx / 100.0,
                    "built_km2": acc[lvl][e] / 1e6,
                    "built_share": 100 * acc[lvl][e] / (npx * 1e4),
                    "share_area_any_built": 100 * acc[lvl][("gt0", e)] / npx,
                    "n_pix_1km": pnpix[lvl].astype(int),
                    "pop_ghs": pacc[lvl][e],
                }))
        df = pd.concat(rows, ignore_index=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            df["pop_density_ghs"] = df.pop_ghs / df.area_km2_100m
            df["built_m2_per_person"] = np.where(df.pop_ghs > 0, 1e6 * df.built_km2 / df.pop_ghs, np.nan)
        out[lvl] = df.round({"area_km2_100m": 2, "built_km2": 4, "built_share": 4, "share_area_any_built": 3,
                             "pop_ghs": 1, "pop_density_ghs": 2, "built_m2_per_person": 2})
    ghsl_checks(out, n)
    return out


def ghsl_checks(out, n):
    for lvl in out:
        df = out[lvl]
        per = df.groupby("epoch").size()
        check(f"GHSL {FILES[lvl]}: every unit present in every epoch", "integrity",
              f"{per.min()}-{per.max()} rows, {len(per)} epochs", f"{n[lvl]} each, 12 epochs",
              (per == n[lvl]).all() and len(per) == 12)
        num = df.select_dtypes("number").drop(columns=["epoch"])
        neg = int((num < 0).sum().sum())
        check(f"GHSL {FILES[lvl]}: no negative values", "integrity", f"{neg}", "0", neg == 0)
        over = int((df.built_share > 100).sum())
        check(f"GHSL {FILES[lvl]}: built share within 0-100%", "integrity", f"{over} above 100", "0", over == 0)
        zero = int((df.query("epoch == 2020").area_km2_100m == 0).sum())
        check(f"GHSL {FILES[lvl]}: units with no 100 m pixel centre inside", "integrity", f"{zero} of {n[lvl]}",
              "0", zero == 0, hard=(lvl != "hex"))
        w = df.pivot(index=df.columns[0], columns="epoch", values="built_km2")
        dec = (w.diff(axis=1) < -1e-6).sum().sum()
        check(f"GHSL {FILES[lvl]}: built surface never falls from one epoch to the next", "integrity",
              f"{int(dec)} unit-epoch decreases", "0 (the GHSL method only removes built-up going back in time)",
              dec == 0, hard=False)
    q = "epoch == 2020"
    for col, label in [("built_km2", "built km2"), ("pop_ghs", "population"), ("area_km2_100m", "area")]:
        a, b = out["teh"].query(q)[col].sum(), out["dist"].query(q)[col].sum()
        check(f"GHSL 2020 {label}: tehsils add up to districts", "integrity", f"{a:,.1f} vs {b:,.1f}",
              "equal (to rounding)", abs(a / b - 1) < 1e-6)
        h = out["hex"].query(q)[col].sum()
        check(f"GHSL 2020 {label}: share inside a research hexagon", "integrity", f"{100 * h / b:.2f}%",
              ">= 97% and never above 100%", 0.97 <= h / b <= 1 + 1e-9,
              note="the rest lie in border slivers that grid_h3_r6 does not cover")
    d = out["dist"]
    teh = units()["teh"]
    four = set(teh.loc[teh.province_code.isin(["PK2", "PK4", "PK5", "PK6", "PK7"]), "district_code"])
    p20 = d.query("epoch == 2020 and district_code in @four").pop_ghs.sum()
    p25 = d.query("epoch == 2025 and district_code in @four").pop_ghs.sum()
    p23 = p20 + 0.6 * (p25 - p20)
    check("GHS-POP four provinces + ICT, 2023 (linear between 2020 and 2025)", "external",
          f"{p23 / 1e6:.1f} M", f"Census 2023 {CENSUS_2023_POP_4PROV_ICT / 1e6:.1f} M (PBS)",
          abs(p23 / CENSUS_2023_POP_4PROV_ICT - 1) < 0.15, hard=False,
          note="GHS-POP is scaled to UN WPP 2022 national totals, not to the 2023 census")
    k = carrier()
    kd = k.groupby("district_code")["pop"].sum()
    g = d.query("epoch == 2020").set_index("district_code").pop_ghs
    m = pd.concat([kd, g], axis=1, join="inner").query("pop > 0 and pop_ghs > 0")
    r = np.corrcoef(np.log(m["pop"]), np.log(m.pop_ghs))[0, 1]
    check("GHS-POP 2020 vs Kontur 2023 district population (log r)", "convergent", f"r = {r:.3f}, n = {len(m)}",
          "r >= 0.9", r >= 0.9)
    tot = {e: d.query("epoch == @e").built_km2.sum() for e in GHSL_EPOCHS}
    check("GHSL Pakistan built-up km2 by epoch", "documented",
          "; ".join(f"{e}: {tot[e]:,.0f}" for e in GHSL_EPOCHS), "reported", True)


# --------------------------------------------------------------------------------------------
def build_monthly(src):
    print("build: monthly VIIRS")
    u = units()
    n = {"hex": len(u["grid"]), "teh": len(u["teh"]), "dist": len(u["dist"])}
    recs = src[src.dataset == "viirs_monthly"]
    rels = sorted(recs.saved.unique())
    if not rels:
        raise SystemExit("no monthly clips (run fetch --only monthly)")
    verify_saved(src, rels)
    months = sorted({re.search(r"npp_(\d{6})_", r).group(1) for r in rels})
    by = {}
    for r in rels:
        ym = re.search(r"npp_(\d{6})_", r).group(1)
        by.setdefault(ym, {})["n_cf" if r.endswith("n_cf_pk.tif") else "avg"] = (SRC / r, r)
    first = by[months[0]]["avg"][0]
    with rasterio.open(first) as r:
        tr, shape, crs = r.transform, r.shape, r.crs
    lab = labels(shape, tr, crs)
    npix = {lvl: zonal_sums(lab[lvl], [None], n[lvl])[0] for lvl in n}
    rr, cc = carrier_pixels(tr, shape)
    inside = lab["teh"] > 0
    frames = {lvl: [] for lvl in n}
    neg_share = []
    no_cf = [ym for ym in months if "n_cf" not in by[ym]]
    for ym in months:
        if "avg" not in by[ym]:
            check(f"monthly {ym}: radiance layer present", "integrity", f"{sorted(by[ym])}", "avg", False)
            continue
        with rasterio.open(by[ym]["avg"][0]) as r:
            if not r.transform.almost_equals(tr, precision=1e-7) or r.shape != shape:  # 2017-09 differs at 1e-9 deg
                raise RuntimeError(f"{ym}: grid differs")
            a = r.read(1).astype("float64")
        if "n_cf" in by[ym]:
            with rasterio.open(by[ym]["n_cf"][0]) as r:
                if not r.transform.almost_equals(tr, precision=1e-7) or r.shape != shape:
                    raise RuntimeError(f"{ym}: n_cf grid differs")
                cf = r.read(1).astype("float64")
            ok = cf > 0
        else:                       # the bucket has no n_cf for this month: average over every pixel
            cf = np.full(a.shape, np.nan)
            ok = np.ones(a.shape, bool)
        neg_share.append(float((a[inside & ok] < 0).mean()))
        av = np.where(ok, a, 0.0)
        vc = np.where(ok[rr, cc], a[rr, cc], np.nan)
        pw = popw(vc)
        cov = popw(ok[rr, cc].astype(float))
        prefix = by[ym]["avg"][1]
        stream_ver = re.search(r"npp_\d{6}_(.+)_(?:avg_rade9|n_cf)_pk\.tif$", prefix).group(1)
        for lvl, key, g in LEVELS:
            s, nok, cfs = zonal_sums(lab[lvl], [av, ok, np.nan_to_num(cf)], n[lvl])
            if ym in no_cf:
                cfs = np.full(n[lvl], np.nan)
            with np.errstate(invalid="ignore", divide="ignore"):
                df = pd.DataFrame({key: u[g][key].to_numpy(), "ym": int(ym), "year": int(ym[:4]),
                                   "month": int(ym[4:]), "version": stream_ver,
                                   "rad_mean": np.where(nok > 0, s / nok, np.nan),
                                   "rad_sum": np.where(nok > 0, s, np.nan),
                                   "share_area_cf": 100 * nok / npix[lvl],
                                   "cf_obs_mean": cfs / npix[lvl]})
            df["rad_popw"] = df[key].map(pw[lvl])
            df["share_pop_cf"] = 100 * df[key].map(cov[lvl])
            if ym in no_cf:
                df[["share_area_cf", "share_pop_cf"]] = np.nan
            frames[lvl].append(df)
        print(f"    {ym}")
    out = {}
    for lvl in n:
        df = pd.concat(frames[lvl], ignore_index=True)
        out[lvl] = df.round({"rad_mean": 3, "rad_sum": 1, "share_area_cf": 2, "cf_obs_mean": 2, "rad_popw": 3,
                             "share_pop_cf": 2})
    # Checks.
    all_ym = pd.period_range(f"{months[0][:4]}-{months[0][4:]}", f"{months[-1][:4]}-{months[-1][4:]}", freq="M")
    missing = [p.strftime("%Y%m") for p in all_ym if p.strftime("%Y%m") not in months]
    check("monthly: months absent from the bucket", "documented", f"{len(months)} months {months[0]}-{months[-1]}; "
          f"absent: {', '.join(missing) or 'none'}", "reported", True)
    check("monthly: months with no cloud-free count (n_cf) in the bucket", "documented",
          ", ".join(no_cf) or "none", "reported; averaged over all pixels, cloud columns blank", True)
    for lvl in out:
        per = out[lvl].groupby("ym").size()
        check(f"monthly {FILES[lvl]}: every unit present in every month", "integrity",
              f"{per.min()}-{per.max()} rows, {len(per)} months", f"{n[lvl]} each", (per == n[lvl]).all())
    check("monthly: share of cloud-free pixel-months with negative radiance", "documented",
          f"median {100 * np.median(neg_share):.3f}%, max {100 * max(neg_share):.3f}%", "reported; kept as published",
          True, note="background noise around zero in dark areas; not clipped")
    # Annual mean of monthly radiance vs annual harmonized DN (districts): two products should agree in rank.
    try:
        ann = pd.read_csv(HERE / "ntl_annual_district.csv")
        a = ann.query("year == 2019 and main_series == 1").set_index("district_code").ntl_popw
        m = out["dist"].query("year == 2019").groupby("district_code").rad_popw.mean()
        rho = a.rank().corr(m.reindex(a.index).rank())
        check("monthly 2019 mean vs annual harmonized 2019, district population-weighted (Spearman)", "convergent",
              f"rho = {rho:.3f}", "rho >= 0.9", rho >= 0.9)
    except FileNotFoundError:
        pass
    return out


# --------------------------------------------------------------------------------------------
CODEBOOK = [
    # variable, files, units, definition
    ("h3_id", "hex", "", "H3 resolution-6 cell id (foundation grid_h3_r6; = research/geography, stata/data/hex.csv)"),
    ("tehsil_code", "tehsil", "", "OCHA COD-AB P-code of the tehsil (admin_tehsil)"),
    ("district_code", "district", "", "OCHA COD-AB P-code of the district (admin_district)"),
    ("year", "ntl_annual;ntl_monthly", "year", "Calendar year of the composite"),
    ("product", "ntl_annual", "", "calDMSP = inter-calibrated DMSP-OLS (1992-2013); simVIIRS = VIIRS converted to the DMSP scale (2013 overlap file, 2014-2024)"),
    ("vintage", "ntl_annual", "", "Which issue of the file: v10 = figshare 9828827 v10 (2025 re-issue for 2014+ simVIIRS); v2020 = DN_NTL_2013_simVIIRS.tif, uploaded 2020 and not re-issued; v8 = the 2014 simVIIRS as issued before the 2025 re-issue (kept only to measure the change)"),
    ("main_series", "ntl_annual", "0/1", "1 for the one row per unit-year forming the continuous series: calDMSP 1992-2013, simVIIRS v10 2014-2024. Filter on this for a panel"),
    ("n_pix", "ntl_annual", "count", "30-arc-second pixels (about 0.8 km2 at 30N) whose centre lies in the unit and inside Pakistan"),
    ("ntl_sum", "ntl_annual", "DN", "Sum of lights: DN summed over the unit's pixels"),
    ("ntl_sum_gt7", "ntl_annual", "DN", "Sum of DN over pixels with DN > 7, the publisher's suggested noise floor"),
    ("ntl_mean", "ntl_annual", "DN 0-63", "Area mean DN over the unit's pixels; blank when n_pix = 0"),
    ("share_area_lit_gt0", "ntl_annual", "% of pixels", "Pixels with DN > 0"),
    ("share_area_lit_gt7", "ntl_annual", "% of pixels", "Pixels with DN > 7"),
    ("ntl_popw", "ntl_annual", "DN 0-63", "Population-weighted DN: Kontur 2023 res-8 cells (pixel under the cell centre), the welfare layers' method; = ntl_YYYY_popw in the atlas. Blank where Kontur has no population"),
    ("share_pop_lit_gt0", "ntl_annual", "% of people", "Share of Kontur 2023 population in a cell with DN > 0; = share_pop_lit_at_night in the atlas"),
    ("share_pop_lit_gt7", "ntl_annual", "% of people", "Share of Kontur 2023 population in a cell with DN > 7"),
    ("epoch", "ghsl", "year", "GHSL epoch, 1975-2030 every 5 years"),
    ("epoch_basis", "ghsl", "", "From the GHSL Data Package 2023: observed collections support 1975, 1990, 2000, 2014 and 2018; other epochs are interpolated, and 2025 and 2030 are extrapolated"),
    ("area_km2_100m", "ghsl", "km2", "100 m Mollweide pixels whose centre lies in the unit and inside Pakistan, times 0.01 km2 (equal-area grid)"),
    ("built_km2", "ghsl", "km2", "GHS-BUILT-S R2023A total built-up surface (roofed area, all uses) summed over the unit's 100 m pixels"),
    ("built_share", "ghsl", "% of area", "built_km2 / area_km2_100m"),
    ("share_area_any_built", "ghsl", "% of area", "100 m pixels with any built-up surface (> 0 m2)"),
    ("n_pix_1km", "ghsl", "count", "1 km GHS-POP pixels whose centre lies in the unit and inside Pakistan (hexagons get about 36)"),
    ("pop_ghs", "ghsl", "people", "GHS-POP R2023A residential population summed over those 1 km pixels"),
    ("pop_density_ghs", "ghsl", "people/km2", "pop_ghs / area_km2_100m"),
    ("built_m2_per_person", "ghsl", "m2/person", "1e6 * built_km2 / pop_ghs; blank when pop_ghs = 0"),
    ("ym", "ntl_monthly", "YYYYMM", "Month of the composite"),
    ("month", "ntl_monthly", "1-12", "Calendar month"),
    ("version", "ntl_monthly", "", "EOG composite stream and version as named in the bucket: vcm-slcorr_rp2 2012-01 to 2017-03, vcm-slcorr_ops 2017-04 to 2017-12, ecm-slcorr_ops 2018-01 on, ecmslcfg_ops 2024-10; processing breaks"),
    ("rad_mean", "ntl_monthly", "nW/cm2/sr", "Mean avg_rade9 radiance over the unit's cloud-free pixels (n_cf > 0); blank when none. 2017-10 and 2017-11 have no n_cf in the bucket and are averaged over all pixels. Negative values are noise, kept as published"),
    ("rad_sum", "ntl_monthly", "nW/cm2/sr", "Sum of avg_rade9 over the unit's cloud-free pixels"),
    ("share_area_cf", "ntl_monthly", "% of pixels", "15-arc-second pixels in the unit with at least one cloud-free observation that month"),
    ("cf_obs_mean", "ntl_monthly", "observations", "Mean cloud-free observation count per pixel (n_cf); blank for 2017-10 and 2017-11"),
    ("rad_popw", "ntl_monthly", "nW/cm2/sr", "Population-weighted radiance over Kontur 2023 cells whose pixel is cloud-free that month"),
    ("share_pop_cf", "ntl_monthly", "% of people", "Share of Kontur 2023 population in a cloud-free pixel that month"),
]


def write_outputs(ntl, ghsl, monthly):
    written = []

    def put(df, name, gz=False):
        p = HERE / (name + (".csv.gz" if gz else ".csv"))
        tmp = p.with_name(p.name + ".tmp")
        # Write to a temporary name and rename, so a reader or a second build never sees half a file.
        # (On 31 Oct 2026 ntl_annual_hex.csv.gz was found cut off at 564,797 of 804,371 lines, with every
        # check passing, because nothing read the file back. Now the file is read back below.)
        if gz:
            # mtime 0 and no stored name: the same bytes on every rebuild
            with open(tmp, "wb") as raw, \
                    gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as gzf, \
                    io.TextIOWrapper(gzf, encoding="utf-8", newline="") as f:
                df.to_csv(f, index=False, lineterminator="\n")
        else:
            df.to_csv(tmp, index=False, lineterminator="\n")
        tmp.replace(p)
        back = pd.read_csv(p, usecols=[0])
        check(f"{p.name} reads back whole", "integrity", f"{len(back):,} rows", f"{len(df):,} rows",
              len(back) == len(df))
        mb = p.stat().st_size / 1e6
        check(f"{p.name} size", "integrity", f"{mb:.1f} MB", "<= 50 MB", mb <= 50)
        written.append((p.name, df.columns.tolist()))

    for lvl in ["hex", "teh", "dist"]:
        if ntl is not None:
            put(ntl[lvl], f"ntl_annual_{FILES[lvl]}", gz=(lvl == "hex"))
        if ghsl is not None:
            put(ghsl[lvl], f"ghsl_{FILES[lvl]}", gz=(lvl == "hex"))
        if monthly is not None:
            m = monthly[lvl]
            if lvl == "hex":   # 3.6 M rows: keep it under 50 MB; year, month and version follow from ym
                m = m[["h3_id", "ym", "rad_mean", "rad_popw", "share_area_cf", "share_pop_cf"]]
            put(m, f"ntl_monthly_{FILES[lvl]}", gz=(lvl == "hex"))
    cb = pd.DataFrame(CODEBOOK, columns=["variable", "files", "units", "definition"])
    if written:
        cols = {c for _, cs in written for c in cs}
        missing = sorted(cols - set(cb.variable))
        check("every output column is in the codebook", "integrity", f"{len(missing)} missing {missing}", "0",
              not missing)
    cb.to_csv(HERE / "codebook.csv", index=False, lineterminator="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("step", nargs="?", default="all", choices=["all", "fetch", "build"])
    ap.add_argument("--only", nargs="*", choices=["ntl", "ghsl", "monthly"], default=["ntl", "ghsl", "monthly"])
    a = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    src = load_sources()
    if a.step in ("all", "fetch"):
        if "ntl" in a.only:
            src = fetch_ntl(src)
        if "ghsl" in a.only:
            src = fetch_ghsl(src)
        if "monthly" in a.only:
            src = fetch_monthly(src)
        save_sources(src)
    if a.step == "fetch":
        return
    for step, build in [("ntl", build_ntl), ("ghsl", build_ghsl), ("monthly", build_monthly)]:
        if step in a.only:
            STEP[0] = step
            res = build(src)
            write_outputs(*(res if k == step else None for k in ["ntl", "ghsl", "monthly"]))
    # checks.csv keeps the other steps' rows when only some were rebuilt
    new = pd.DataFrame(CHECKS)
    cp = HERE / "checks.csv"
    if cp.exists() and set(a.only) != {"ntl", "ghsl", "monthly"}:
        old = pd.read_csv(cp, dtype=str, keep_default_na=False)
        old = old[~old.step.isin(a.only) & ~old.check.isin(new.check)] if "step" in old else old.iloc[0:0]
        new = pd.concat([old, new], ignore_index=True)
    new.to_csv(cp, index=False, lineterminator="\n")
    fails = new[new.result == "FAIL"]
    print(f"\n{len(new)} checks: {(new.result == 'pass').sum()} pass, {(new.result == 'warn').sum()} warn, "
          f"{len(fails)} FAIL")
    if len(fails):
        print(fails.to_string())
        sys.exit(1)


if __name__ == "__main__":
    main()
