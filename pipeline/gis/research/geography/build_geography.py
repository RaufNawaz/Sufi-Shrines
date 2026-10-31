"""
Pre-determined geography for regressions on shrine density: terrain, rivers, coast, climate and
agro-climatic crop suitability, for every district (160), tehsil (577), H3 r6 hexagon (22,982) and
verified-database place with coordinates.

Every value is computed from a downloaded file whose SHA-256 is recorded in sources.tsv; nothing is
typed in. Raw downloads live in pipeline/gis/sources/geography/ (gitignored).

Method
  * Areal units are sampled on a regular lattice in the foundation's Lambert azimuthal equal-area
    projection (PK_LAEA, the same string as build_foundation.py). Spacing is 1 km, or finer for a
    unit under 200 km2 so that it still gets about 200 samples. Each sample carries weight
    spacing^2, so every mean is an area mean and every share an area share. This also replaces the
    cell-area weighting Nunn and Puga ask for when averaging their 30-arc-second grid.
  * Rasters are read at the sample point (the cell the point falls in); distances are to the
    nearest line, in metres, in PK_LAEA.
  * H3 r6 values are the district samples falling in each hexagon (the part of the hexagon inside
    Pakistan); a hexagon holding no sample takes the value at its centroid.
  * Places are valued at their own coordinate, plus 5 km neighbourhood statistics from the
    district samples.

The GeoPackage is opened read-only.

Usage (from the repo root):
  python pipeline/gis/research/geography/build_geography.py fetch   # download what is missing, hash into sources.tsv
  python pipeline/gis/research/geography/build_geography.py         # build; verifies every hash first

Exits non-zero on any failed check (RULE 4); the checks and their measured values go to checks.csv.
"""
import argparse, csv, datetime, hashlib, io, shutil, subprocess, sys, urllib.request, zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GIS = HERE.parent.parent
SRC = GIS / "sources" / "geography"
GPKG = GIS / "shrines_foundation.gpkg"
PLACES = GIS / "shrine_sources" / "verified_db" / "shrines_verified.csv"
PK_LAEA = "+proj=laea +lat_0=30 +lon_0=69 +datum=WGS84 +units=m +no_defs"
BBOX = (60.0, 23.0, 79.0, 38.0)               # lon/lat window read from every raster
VEC_BBOX = (50.0, 15.0, 85.0, 42.0)           # wider window for rivers and coast (nearest may lie abroad)
RIVER_BUFFER_M = 10_000
HR_MIN_CMS = 100.0                             # HydroRIVERS "large river" threshold, m3/s
RUGGED_TRI_M = 240.0                           # Riley et al. threshold used by Nunn-Puga's rugged_pc
SMALL_UNIT_SAMPLES = 200

WC = "wc2.1_2.5m_bio.zip"
GAEZ_URL = "https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/res05/CRUTS32/Hist/"
GAEZ_LAYERS = {  # file -> (column, description); descriptions are the GAEZ service's own file_description
    "sxLr_whe": "gaez_wheat_rainfed_low",
    "sxHr_whe": "gaez_wheat_rainfed_high",
    "sxLr_rcw": "gaez_wetrice_rainfed_low",
    "sxHr_rcw": "gaez_wetrice_rainfed_high",
}

SOURCES = [
    # key, local path under SRC, url, licence, citation
    ("etopo2022", "etopo2022/etopo2022_30s_pk.tif",
     "https://www.ngdc.noaa.gov/thredds/wcs/global/ETOPO2022/30s/30s_surface_elev_netcdf/"
     "ETOPO_2022_v1_30s_N90W180_surface.nc?service=WCS&version=1.0.0&request=GetCoverage&coverage=z"
     "&crs=OGC:CRS84&bbox=60.0,23.0,79.0,38.0&format=GeoTIFF_Float",
     "US Government work (NOAA NCEI); no use restriction stated",
     "NOAA National Centers for Environmental Information. 2022. ETOPO 2022 15 Arc-Second Global Relief "
     "Model (30 arc-second surface version, WCS subset). doi:10.25921/fd45-gt74"),
    ("nunn_puga_tri", "nunn_puga/tri.zip", "https://diegopuga.org/data/rugged/tri.zip",
     "No licence stated; users asked to cite Nunn and Puga (2012)",
     "Nunn, N. and Puga, D. 2012. Ruggedness: The blessing of bad geography in Africa. Review of "
     "Economics and Statistics 94(1): 20-36. Grid: diegopuga.org/data/rugged"),
    ("nunn_puga_country", "nunn_puga/rugged_data.zip", "https://diegopuga.org/data/rugged/rugged_data.zip",
     "No licence stated; users asked to cite Nunn and Puga (2012)",
     "Nunn and Puga (2012), country-level data; used only to check the national TRI"),
    ("worldclim", f"worldclim/{WC}", f"https://geodata.ucdavis.edu/climate/worldclim/2_1/base/{WC}",
     "Free for academic and non-commercial use; redistribution of the data not allowed (worldclim.org/about)",
     "Fick, S.E. and Hijmans, R.J. 2017. WorldClim 2: new 1km spatial resolution climate surfaces for "
     "global land areas. International Journal of Climatology 37(12): 4302-4315"),
    ("hydrorivers", "hydrorivers/HydroRIVERS_v10_as_shp.zip",
     "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_as_shp.zip",
     "HydroSHEDS licence agreement; free for non-commercial and commercial use (HydroRIVERS TechDoc 4.1)",
     "Lehner, B. and Grill, G. 2013. Global river hydrography and network routing. Hydrological "
     "Processes 27(15): 2171-2186. www.hydrosheds.org"),
    ("ne_rivers", "naturalearth/ne_10m_rivers_lake_centerlines.zip",
     "https://naciscdn.org/naturalearth/10m/physical/ne_10m_rivers_lake_centerlines.zip",
     "Public domain (Natural Earth)", "Natural Earth 1:10m Rivers + lake centerlines"),
    ("ne_coastline", "naturalearth/ne_10m_coastline.zip",
     "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip",
     "Public domain (Natural Earth)", "Natural Earth 1:10m Coastline"),
] + [
    (f"gaez_{f}", f"gaez/{f}.tif", GAEZ_URL + ("8110L/" if f[2] == "L" else "8110H/") + f + ".tif",
     "FAO/IIASA GAEZ v4 data portal terms (the v4 documentation is CC BY-NC-SA 3.0 IGO)",
     "FAO and IIASA. 2021. Global Agro-Ecological Zones version 4 (GAEZ v4). Fischer et al. 2021, "
     "GAEZ v4 Model documentation, doi:10.4060/cb4744en")
    for f in GAEZ_LAYERS
] + [
    ("gaez_records", "gaez/gaez_service_records.json",
     "https://gaez-services.fao.org/server/rest/services/res05/ImageServer/query?where=name%20IN%20"
     "(%27sxLr_whe%27,%27sxHr_whe%27,%27sxLr_rcw%27,%27sxHr_rcw%27)%20AND%20model%3D%27CRUTS32%27%20AND%20"
     "year%3D%271981-2010%27&outFields=*&returnGeometry=false&f=json",
     "FAO GAEZ v4 catalogue metadata", "The GAEZ image service's own record of each layer (definitions)"),
]

CHECKS = []

# variable -> (files it appears in, units, definition, source keys). Written to codebook.csv; the build
# fails if an output column has no entry here.
D, T, H, P = "district", "tehsil", "h3r6", "places"
AREAL = f"{D};{T};{H}"
CODEBOOK = {
    "district_code": (f"{D};{T}", "", "OCHA COD-AB P-code of the district (foundation layer admin_district)", ""),
    "district_name": (D, "", "District name (admin_district)", ""),
    "province_code": (f"{D};{T}", "", "Province P-code; PK1 Azad Kashmir, PK3 Gilgit Baltistan", ""),
    "tehsil_code": (T, "", "OCHA COD-AB P-code of the tehsil (admin_tehsil)", ""),
    "tehsil_name": (T, "", "Tehsil name (admin_tehsil)", ""),
    "area_km2": (f"{D};{T}", "km2", "Polygon area as stored in the foundation (equal-area projection)", ""),
    "h3_id": (H, "", "H3 resolution-6 cell id (foundation layer grid_h3_r6)", ""),
    "place_id": (P, "", "Verified-database place id (shrine_sources/verified_db/shrines_verified.csv)", ""),
    "lat": (P, "degrees", "Place latitude as in the verified database", ""),
    "lon": (P, "degrees", "Place longitude as in the verified database", ""),
    "centroid_lat": (AREAL, "degrees", "Latitude of the polygon centroid computed in PK_LAEA (hexagons: the foundation's cx_m, cy_m)", ""),
    "centroid_lon": (AREAL, "degrees", "Longitude of the same centroid", ""),
    "centroid_x_m": (f"{D};{T}", "m", "Centroid easting in PK_LAEA (+proj=laea +lat_0=30 +lon_0=69), for Conley errors and spatial bases", ""),
    "centroid_y_m": (f"{D};{T}", "m", "Centroid northing in PK_LAEA", ""),
    "n_samples": (AREAL, "count", "Equal-area lattice points inside the unit used for every mean and share (hexagons: 0 = valued at the centroid)", ""),
    "sample_spacing_m": (f"{D};{T}", "m", "Lattice spacing: 1000, or finer for units under 200 km2 so each has about 200 points", ""),
    "elev_mean_m": (AREAL, "m", "Area-mean surface elevation, ETOPO 2022 30 arc-second (EGM2008 heights; bathymetry where the boundary polygon covers sea)", "etopo2022"),
    "elev_sd_m": (AREAL, "m", "Area-weighted standard deviation of elevation within the unit", "etopo2022"),
    "share_elev_below_0": (AREAL, "share", "Area share of the unit where ETOPO is below 0 m: sea or tidal flat inside the boundary polygon (coastal Sindh and Balochistan only)", "etopo2022"),
    "tri_mean_m": (AREAL, "m", "Area-mean Terrain Ruggedness Index (Riley et al. 1999) from Nunn and Puga's 30 arc-second grid (GTOPO30), mm/1000; their country figure is this in hundreds of metres", "nunn_puga_tri"),
    "share_rugged_tri240": (AREAL, "share", "Area share with TRI above 240 m, Riley et al.'s 'moderately to highly rugged' (Nunn-Puga rugged_pc / 100)", "nunn_puga_tri"),
    "dist_river_ne_km": (AREAL, "km", "Area-mean distance to the nearest Natural Earth 10m river or lake centreline (in Pakistan: Indus, Jhelum, Chenab, Ravi, Beas, Sutlej; the nearest may lie abroad, e.g. Helmand, Panj)", "ne_rivers"),
    "share_within_10km_river_ne": (AREAL, "share", "Area share within 10 km of a Natural Earth 10m river", "ne_rivers"),
    "dist_river_hr100_km": (AREAL, "km", "Area-mean distance to the nearest HydroRIVERS v1.0 reach with long-term (1971-2000) naturalised average discharge >= 100 m3/s (WaterGAP, downscaled)", "hydrorivers"),
    "share_within_10km_river_hr100": (AREAL, "share", "Area share within 10 km of such a reach", "hydrorivers"),
    "dist_coast_km": (AREAL, "km", "Area-mean distance to the Natural Earth 10m coastline south of 30N (Arabian Sea, Gulf of Oman; the Caspian excluded)", "ne_coastline"),
    "temp_mean_c": (AREAL, "deg C", "Area-mean annual mean temperature, WorldClim 2.1 BIO1, 2.5 arc-minute, 1970-2000", "worldclim"),
    "precip_annual_mm": (AREAL, "mm", "Area-mean annual precipitation, WorldClim 2.1 BIO12, 2.5 arc-minute, 1970-2000", "worldclim"),
    "gaez_wheat_rainfed_low": (AREAL, "index 0-10000", "GAEZ v4 sxLr_whe: suitability index, all land in grid cell, wheat, rainfed, low input, 1981-2010 (CRU TS 3.2), 5 arc-minute", "gaez_sxLr_whe;gaez_records"),
    "gaez_wheat_rainfed_high": (AREAL, "index 0-10000", "GAEZ v4 sxHr_whe: as above, high input", "gaez_sxHr_whe;gaez_records"),
    "gaez_wetrice_rainfed_low": (AREAL, "index 0-10000", "GAEZ v4 sxLr_rcw: suitability index, all land, wetland rice, rainfed, low input, 1981-2010", "gaez_sxLr_rcw;gaez_records"),
    "gaez_wetrice_rainfed_high": (AREAL, "index 0-10000", "GAEZ v4 sxHr_rcw: as above, high input", "gaez_sxHr_rcw;gaez_records"),
    "elev_m": (P, "m", "ETOPO 2022 elevation of the cell holding the place", "etopo2022"),
    "tri_m": (P, "m", "Nunn-Puga TRI of the cell holding the place", "nunn_puga_tri"),
    "within_10km_river_ne": (P, "0/1", "1 if within 10 km of a Natural Earth 10m river", "ne_rivers"),
    "within_10km_river_hr100": (P, "0/1", "1 if within 10 km of a HydroRIVERS reach >= 100 m3/s", "hydrorivers"),
    "elev_sd_5km_m": (P, "m", "SD of elevation over the district lattice points within 5 km (points inside Pakistan's boundary only)", "etopo2022"),
    "tri_mean_5km_m": (P, "m", "Mean TRI over the district lattice points within 5 km", "nunn_puga_tri"),
    "n_samples_5km": (P, "count", "Lattice points within 5 km (0: the place lies outside the boundary file; the 5 km measures are blank)", ""),
}
for _c in ["dist_river_ne_km", "dist_river_hr100_km", "dist_coast_km", "temp_mean_c", "precip_annual_mm",
           "gaez_wheat_rainfed_low", "gaez_wheat_rainfed_high", "gaez_wetrice_rainfed_low", "gaez_wetrice_rainfed_high"]:
    _f, _u, _d, _s = CODEBOOK[_c]
    CODEBOOK[_c] = (f"{_f};{P}", _u, _d + ". In places: the value at the place's own coordinate, not an area mean", _s)


def check(name, ok, value=""):
    CHECKS.append({"check": name, "ok": bool(ok), "value": value})
    print(("PASS " if ok else "FAIL ") + name + (f"  [{value}]" if value != "" else ""))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest):
    """curl first: Windows' curl.exe uses the system certificate store, which Python's does not
    (docs/GIS_FOUNDATION.md, 'Rebuilt on Windows')."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    curl = shutil.which("curl") or (r"C:\Windows\System32\curl.exe" if Path(r"C:\Windows\System32\curl.exe").exists() else None)
    if curl:
        subprocess.run([curl, "-sSfL", "--retry", "3", "-o", str(tmp), url], check=True)
    else:
        with urllib.request.urlopen(url) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
    tmp.replace(dest)


def fetch(refresh):
    rows, failed = [], []
    old = {}
    if (HERE / "sources.tsv").exists():
        old = {r["key"]: r for r in csv.DictReader(open(HERE / "sources.tsv", encoding="utf-8"), delimiter="\t")}
    for key, rel, url, lic, cit in SOURCES:
        dest = SRC / rel
        fetched = old.get(key, {}).get("fetched_utc", "")
        if refresh or not dest.exists():
            print("fetch", rel)
            try:
                download(url, dest)
                fetched = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
            except Exception as e:
                failed.append(f"{key}: {e}")
                continue
        if not fetched:
            fetched = datetime.datetime.fromtimestamp(dest.stat().st_mtime, datetime.timezone.utc).isoformat(timespec="seconds")
        rows.append({"key": key, "file": rel, "bytes": dest.stat().st_size, "sha256": sha256(dest),
                     "fetched_utc": fetched, "url": url, "licence": lic, "citation": cit})
    with open(HERE / "sources.tsv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    if failed:
        sys.exit("fetch failed: " + "; ".join(failed))


def verify_sources():
    rows = list(csv.DictReader(open(HERE / "sources.tsv", encoding="utf-8"), delimiter="\t"))
    keys = {r["key"] for r in rows}
    missing = [k for k, *_ in SOURCES if k not in keys]
    check("every source is recorded in sources.tsv", not missing, ",".join(missing))
    bad = [r["key"] for r in rows if not (SRC / r["file"]).exists() or sha256(SRC / r["file"]) != r["sha256"]]
    check("every raw file matches its recorded sha256", not bad, ",".join(bad))
    if missing or bad:
        sys.exit("sources do not match sources.tsv; run with 'fetch' (or --refresh) first")


# --------------------------------------------------------------------------------------------- rasters
class Grid:
    """A north-up lon/lat raster window held in memory, sampled by the cell a point falls in."""

    def __init__(self, arr, transform, nodata=None, scale=1.0):
        a = arr.astype("float64")
        if nodata is not None:
            a[a == nodata] = np.nan
        self.a = a * scale
        self.t = transform

    def sample(self, lon, lat):
        c = np.floor((lon - self.t.c) / self.t.a).astype(int)
        r = np.floor((lat - self.t.f) / self.t.e).astype(int)
        ok = (r >= 0) & (r < self.a.shape[0]) & (c >= 0) & (c < self.a.shape[1])
        out = np.full(lon.shape, np.nan)
        out[ok] = self.a[r[ok], c[ok]]
        return out


def read_window(path):
    import rasterio
    from rasterio.windows import from_bounds
    with rasterio.open(path) as r:
        w = from_bounds(*BBOX, transform=r.transform).round_offsets().round_lengths()
        return r.read(1, window=w), r.window_transform(w), r.nodata


def tri_grid():
    """Nunn-Puga TRI (ESRI ASCII grid, 30 arc-seconds, millimetres) cut to BBOX. The 3 GB text file
    is streamed out of the zip once; the cut is cached beside the zip and keyed to the zip's hash."""
    from affine import Affine
    z = SRC / "nunn_puga/tri.zip"
    cache = SRC / "nunn_puga" / f"tri_pk_{sha256(z)[:16]}.npy"
    with zipfile.ZipFile(z) as zf, zf.open("tri.txt") as raw:
        f = io.TextIOWrapper(raw, encoding="ascii")
        hdr = {}
        for _ in range(6):
            k, v = f.readline().split()
            hdr[k.lower()] = float(v)
        cs = hdr["cellsize"]
        top = hdr["yllcorner"] + hdr["nrows"] * cs
        r0, r1 = int(round((top - BBOX[3]) / cs)), int(round((top - BBOX[1]) / cs))
        c0, c1 = int(round((BBOX[0] - hdr["xllcorner"]) / cs)), int(round((BBOX[2] - hdr["xllcorner"]) / cs))
        t = Affine(cs, 0, hdr["xllcorner"] + c0 * cs, 0, -cs, top - r0 * cs)
        if cache.exists():
            a = np.load(cache)
        else:
            print("  streaming tri.txt out of tri.zip (once)")
            for _ in range(r0):
                f.readline()
            a = np.empty((r1 - r0, c1 - c0), dtype="int32")
            for i in range(r1 - r0):
                row = np.array(f.readline().split()[c0:c1], dtype="int32")
                a[i] = row
            np.save(cache, a)
    return Grid(a, t, nodata=int(hdr["nodata_value"]), scale=1 / 1000.0)   # mm -> m


def load_rasters():
    g = {}
    a, t, nd = read_window(SRC / "etopo2022/etopo2022_30s_pk.tif")
    g["elev"] = Grid(a, t, nd)
    g["tri"] = tri_grid()
    for band, name in [(1, "temp"), (12, "precip")]:
        a, t, nd = read_window(f"/vsizip/{(SRC / 'worldclim' / WC).as_posix()}/wc2.1_2.5m_bio_{band}.tif")
        g[name] = Grid(a, t, nd)
    for f, col in GAEZ_LAYERS.items():
        a, t, nd = read_window(SRC / "gaez" / f"{f}.tif")
        g[col] = Grid(a, t, nd)
    return g


# --------------------------------------------------------------------------------------------- vectors
def load_lines():
    import geopandas as gpd
    ne = gpd.read_file(f"zip://{(SRC / 'naturalearth/ne_10m_rivers_lake_centerlines.zip').as_posix()}", bbox=VEC_BBOX)
    hr = gpd.read_file(f"zip://{(SRC / 'hydrorivers/HydroRIVERS_v10_as_shp.zip').as_posix()}"
                       "!HydroRIVERS_v10_as_shp/HydroRIVERS_v10_as.shp", bbox=VEC_BBOX)
    hr = hr[hr.DIS_AV_CMS >= HR_MIN_CMS]
    co = gpd.read_file(f"zip://{(SRC / 'naturalearth/ne_10m_coastline.zip').as_posix()}", bbox=VEC_BBOX)
    # Sea coast only: the Arabian Sea and Gulf of Oman lie south of 30N; this keeps out the Caspian,
    # which Natural Earth draws as coastline.
    co = co.clip((50.0, 15.0, 80.0, 30.0))
    check("Natural Earth rivers in window include the Indus and its five Punjab tributaries",
          {"Indus", "Jhelum", "Chenab", "Ravi", "Beas", "Sutlej"} <= set(ne.name.dropna()), ",".join(sorted(set(ne.name.dropna()))))
    check(f"HydroRIVERS reaches with discharge >= {HR_MIN_CMS:g} m3/s in window", len(hr) > 100, len(hr))
    check("coastline segments in window", len(co) > 0, len(co))
    return {"ne": ne.to_crs(PK_LAEA), "hr": hr.to_crs(PK_LAEA), "coast": co.to_crs(PK_LAEA)}


def nearest_dist(x, y, lines):
    import shapely
    tree = shapely.STRtree(lines.geometry.values)
    pts = shapely.points(x, y)
    out = np.empty(len(pts))
    step = 200_000
    for i in range(0, len(pts), step):
        idx, d = tree.query_nearest(pts[i:i + step], return_distance=True, all_matches=False)
        out[i + idx[0]] = d
    return out


# --------------------------------------------------------------------------------------------- sampling
def lattice(units, code):
    """Equal-area sample points for each unit: (code, x, y, weight_m2, spacing_m)."""
    import shapely
    u = units.to_crs(PK_LAEA)
    parts = []
    for c, geom in zip(u[code], u.geometry):
        area = geom.area
        s = 1000.0 if area / 1e6 >= SMALL_UNIT_SAMPLES else max(50.0, np.sqrt(area / SMALL_UNIT_SAMPLES))
        minx, miny, maxx, maxy = geom.bounds
        xs = np.arange(np.floor(minx / s) * s + s / 2, maxx, s)
        ys = np.arange(np.floor(miny / s) * s + s / 2, maxy, s)
        X, Y = np.meshgrid(xs, ys)
        X, Y = X.ravel(), Y.ravel()
        shapely.prepare(geom)
        m = shapely.contains_xy(geom, X, Y)
        if m.sum() == 0:                                    # degenerate sliver: use a representative point
            p = geom.representative_point()
            X, Y, m = np.array([p.x]), np.array([p.y]), np.array([True])
        parts.append(pd.DataFrame({code: c, "x": X[m], "y": Y[m], "w": s * s, "spacing_m": s}))
    return pd.concat(parts, ignore_index=True)


def values_at(x, y, rasters, lines):
    from pyproj import Transformer
    lon, lat = Transformer.from_crs(PK_LAEA, "EPSG:4326", always_xy=True).transform(x, y)
    v = {k: g.sample(np.asarray(lon), np.asarray(lat)) for k, g in rasters.items()}
    v["d_ne"] = nearest_dist(x, y, lines["ne"]) / 1000
    v["d_hr"] = nearest_dist(x, y, lines["hr"]) / 1000
    v["d_coast"] = nearest_dist(x, y, lines["coast"]) / 1000
    return pd.DataFrame(v)


def wmean(v, w):
    m = ~np.isnan(v)
    return np.nan if not m.any() else np.average(v[m], weights=w[m])


def wsd(v, w):
    m = ~np.isnan(v)
    if not m.any():
        return np.nan
    mu = np.average(v[m], weights=w[m])
    return float(np.sqrt(np.average((v[m] - mu) ** 2, weights=w[m])))


def summarise(df, key):
    rows = []
    for c, g in df.groupby(key, sort=True):
        w = g.w.to_numpy()
        r = {key: c, "n_samples": len(g), "sample_spacing_m": round(float(g.spacing_m.min()), 1)}
        r["elev_mean_m"] = wmean(g.elev.to_numpy(), w)
        r["elev_sd_m"] = wsd(g.elev.to_numpy(), w)
        r["share_elev_below_0"] = float(np.average(g.elev.to_numpy() < 0, weights=w))
        tri = g.tri.to_numpy()
        r["tri_mean_m"] = wmean(tri, w)
        m = ~np.isnan(tri)
        r["share_rugged_tri240"] = np.nan if not m.any() else float(np.average(tri[m] > RUGGED_TRI_M, weights=w[m]))
        r["dist_river_ne_km"] = wmean(g.d_ne.to_numpy(), w)
        r["share_within_10km_river_ne"] = float(np.average(g.d_ne.to_numpy() <= RIVER_BUFFER_M / 1000, weights=w))
        r["dist_river_hr100_km"] = wmean(g.d_hr.to_numpy(), w)
        r["share_within_10km_river_hr100"] = float(np.average(g.d_hr.to_numpy() <= RIVER_BUFFER_M / 1000, weights=w))
        r["dist_coast_km"] = wmean(g.d_coast.to_numpy(), w)
        r["temp_mean_c"] = wmean(g.temp.to_numpy(), w)
        r["precip_annual_mm"] = wmean(g.precip.to_numpy(), w)
        for col in GAEZ_LAYERS.values():
            r[col] = wmean(g[col].to_numpy(), w)
        rows.append(r)
    return pd.DataFrame(rows)


def centroids(units, code):
    from pyproj import Transformer
    c = units.to_crs(PK_LAEA).geometry.centroid
    lon, lat = Transformer.from_crs(PK_LAEA, "EPSG:4326", always_xy=True).transform(c.x.values, c.y.values)
    return pd.DataFrame({code: units[code].values, "centroid_lat": lat, "centroid_lon": lon,
                         "centroid_x_m": c.x.values, "centroid_y_m": c.y.values})


# --------------------------------------------------------------------------------------------- checks
RANGES = {  # plausible for Pakistan; a value outside is a bug, not a finding
    # TRI bound: on a 926 m grid, a uniform 45-degree face gives sqrt(6 * 926^2 + 2 * (2 * 926)^2), about
    # 3,300 m at the extreme cell; 2,500 m as a unit mean is beyond anything real. (First written as
    # 1,000, which a Karakoram tehsil exceeded at 1,219 m; the bound was the error, not the value.)
    "centroid_lat": (23.5, 37.2), "centroid_lon": (60.8, 77.9),
    "elev_mean_m": (-5, 6500), "elev_sd_m": (0, 2500), "share_elev_below_0": (0, 1), "tri_mean_m": (0, 2500),
    # Distances: Pakistan is about 1,500 km across, so no distance to a line can exceed that by much.
    "share_rugged_tri240": (0, 1), "dist_river_ne_km": (0, 1000), "dist_river_hr100_km": (0, 1000),
    "share_within_10km_river_ne": (0, 1), "share_within_10km_river_hr100": (0, 1),
    "dist_coast_km": (0, 1600), "temp_mean_c": (-25, 32), "precip_annual_mm": (20, 2500),
    **{c: (0, 10000) for c in GAEZ_LAYERS.values()},
}
VALUE_COLS = list(RANGES)


def check_table(name, t, cols, complete=True):
    for c in cols:
        lo, hi = RANGES[c]
        v = t[c]
        if complete:
            check(f"{name}: {c} present for every unit", v.notna().all(), f"{v.isna().sum()} missing")
        vv = v.dropna()
        check(f"{name}: {c} within [{lo}, {hi}]", ((vv >= lo) & (vv <= hi)).all(),
              f"min {vv.min():.4g}, max {vv.max():.4g}")


def write_csv(df, path):
    df.to_csv(path, index=False, lineterminator="\n", float_format="%.6g")


# --------------------------------------------------------------------------------------------- build
def build():
    import geopandas as gpd
    import h3
    verify_sources()

    # read-only: pyogrio opens the GeoPackage for reading and nothing here writes to it
    dist = gpd.read_file(GPKG, layer="admin_district")[["district_code", "district_name", "province_code", "area_km2", "geometry"]]
    teh = gpd.read_file(GPKG, layer="admin_tehsil")[["tehsil_code", "tehsil_name", "district_code", "province_code", "area_km2", "geometry"]]
    hexes = gpd.read_file(GPKG, layer="grid_h3_r6", columns=["h3_id", "cx_m", "cy_m"], ignore_geometry=True)
    check("160 districts read", len(dist) == 160, len(dist))
    check("577 tehsils read", len(teh) == 577, len(teh))

    print("loading rasters and lines")
    rasters = load_rasters()
    lines = load_lines()

    out = {}
    samples = {}
    for name, units, code in [("district", dist, "district_code"), ("tehsil", teh, "tehsil_code")]:
        print(f"sampling {name}s")
        s = lattice(units, code)
        v = values_at(s.x.to_numpy(), s.y.to_numpy(), rasters, lines)
        s = pd.concat([s, v], axis=1)
        samples[name] = s
        t = units.drop(columns="geometry").merge(centroids(units, code), on=code).merge(summarise(s, code), on=code, how="left")
        samp_area = s.groupby(code).w.sum() / 1e6
        rel = (samp_area.reindex(t[code]).values - t.area_km2.values) / t.area_km2.values
        check(f"{name}: lattice area within 5% of polygon area for every unit", np.nanmax(np.abs(rel)) < 0.05,
              f"worst {np.nanmax(np.abs(rel)):.3%}")
        check_table(name, t, VALUE_COLS)
        out[name] = t

    d, t = out["district"], out["tehsil"]

    # Tehsils nest in districts: the area-weighted mean of a district's tehsils must equal the district,
    # up to lattice noise (a 15 km2 Karachi town is sampled at ~270 m, its district at 1 km). Measured
    # against the spread of the variable across districts, so near-zero values (Karachi elevation)
    # do not turn a 1 m difference into a large percentage.
    tt = t.assign(_w=t.area_km2)
    for c in ["elev_mean_m", "tri_mean_m", "precip_annual_mm", "dist_coast_km", "dist_river_hr100_km"]:
        agg = tt.groupby("district_code").apply(lambda g: np.average(g[c], weights=g._w), include_groups=False)
        dd = d.set_index("district_code")[c].reindex(agg.index)
        diff = (agg - dd).abs() / d[c].std()
        check(f"tehsils add back to districts: {c} (difference / cross-district SD)", diff.max() < 0.02,
              f"worst {diff.max():.4f} SD in {diff.idxmax()} ({agg[diff.idxmax()]:.2f} vs {dd[diff.idxmax()]:.2f})")

    # Spot checks that would catch a mis-registered raster or a wrong line set.
    def dval(name, col):
        r = d[d.district_name.str.fullmatch(name, case=False)]
        return float(r[col].iloc[0]) if len(r) else np.nan
    gb = d[d.province_code == "PK3"].elev_mean_m.mean()
    sindh = d[d.province_code == "PK7"].elev_mean_m.mean()
    check("Gilgit-Baltistan districts are higher than Sindh districts on average", gb > sindh + 2000,
          f"GB {gb:.0f} m, Sindh {sindh:.0f} m")
    kar = d[d.district_name.str.contains("Karachi", case=False)].dist_coast_km
    check("Karachi districts lie within 40 km of the coast on average", len(kar) > 0 and kar.max() < 40,
          f"{len(kar)} districts, max {kar.max():.1f} km")
    lah = dval("Lahore", "dist_river_ne_km")
    check("Lahore district lies within 15 km of a Natural Earth river (the Ravi)", lah < 15, f"{lah:.1f} km")
    thar = dval("Tharparkar", "precip_annual_mm")
    check("Tharparkar is drier than Islamabad", thar < dval("Islamabad", "precip_annual_mm"),
          f"Tharparkar {thar:.0f} mm, Islamabad {dval('Islamabad', 'precip_annual_mm'):.0f} mm")

    # National TRI against Nunn-Puga's own country figure (same grid, cell-area weights, DCW 2000
    # boundary, inland water excluded). Reported for both boundary readings; checked on the closer.
    with zipfile.ZipFile(SRC / "nunn_puga/rugged_data.zip") as zf:
        np_c = pd.read_csv(zf.open("rugged_data.csv"), encoding="latin-1")
    pak = np_c[np_c.isocode == "PAK"].iloc[0]
    sd = samples["district"].merge(dist[["district_code", "province_code"]], on="district_code")
    nat_all = wmean(sd.tri.to_numpy(), sd.w.to_numpy())
    core = sd[~sd.province_code.isin(["PK1", "PK3"])]
    nat_core = wmean(core.tri.to_numpy(), core.w.to_numpy())
    ref = pak.rugged * 100
    best = min(abs(nat_all - ref), abs(nat_core - ref)) / ref
    check("national mean TRI within 10% of Nunn-Puga's published Pakistan value", best < 0.10,
          f"Nunn-Puga {ref:.1f} m; ours {nat_all:.1f} m all units, {nat_core:.1f} m without AJK and GB")
    rp = pak.rugged_pc / 100
    sh_all = float(np.average(sd.tri.fillna(0).to_numpy() > RUGGED_TRI_M, weights=sd.w))
    sh_core = float(np.average(core.tri.fillna(0).to_numpy() > RUGGED_TRI_M, weights=core.w))
    check("national share TRI > 240 m within 5 points of Nunn-Puga's rugged_pc",
          min(abs(sh_all - rp), abs(sh_core - rp)) < 0.05,
          f"Nunn-Puga {rp:.3f}; ours {sh_all:.3f} all, {sh_core:.3f} without AJK and GB")
    print(f"  national mean distance to coast {wmean(core.d_coast.to_numpy(), core.w.to_numpy()):.0f} km "
          f"without AJK and GB (Nunn-Puga dist_coast {pak.dist_coast * 1000:.0f} km, ice-free coast, DCW)")

    # ---- H3 r6: district samples by hexagon
    print("hexagons")
    from pyproj import Transformer
    s = samples["district"]
    lon, lat = Transformer.from_crs(PK_LAEA, "EPSG:4326", always_xy=True).transform(s.x.values, s.y.values)
    s = s.assign(h3_id=[h3.latlng_to_cell(a, b, 6) for a, b in zip(lat, lon)])
    s = s[s.h3_id.isin(set(hexes.h3_id))]
    hx = summarise(s, "h3_id")
    empty = hexes[~hexes.h3_id.isin(hx.h3_id)]
    if len(empty):
        v = values_at(empty.cx_m.to_numpy(), empty.cy_m.to_numpy(), rasters, lines)
        e = pd.concat([empty[["h3_id"]].reset_index(drop=True), v], axis=1).assign(w=1.0, spacing_m=0.0)
        fill = summarise(e, "h3_id").assign(n_samples=0)
        hx = pd.concat([hx, fill], ignore_index=True)
    hx = hexes[["h3_id", "cx_m", "cy_m"]].merge(hx, on="h3_id", how="left")
    clon, clat = Transformer.from_crs(PK_LAEA, "EPSG:4326", always_xy=True).transform(hx.cx_m.values, hx.cy_m.values)
    hx.insert(1, "centroid_lat", clat)
    hx.insert(2, "centroid_lon", clon)
    check("every hexagon has a row", len(hx) == len(hexes) and hx.h3_id.is_unique, f"{len(hx)} rows, {len(empty)} valued at centroid")
    hx_cols = [c for c in VALUE_COLS if not c.startswith("centroid")]
    # A coastal hexagon can be mostly sea inside the boundary polygon, where ETOPO is bathymetry (down to
    # about -120 m off Gwadar): the elevation floor is wider here than for districts and tehsils.
    RANGES["elev_mean_m"], keep = (-150, 6500), RANGES["elev_mean_m"]
    check_table("h3_r6", hx, ["elev_mean_m", "elev_sd_m", "share_elev_below_0", "dist_coast_km", "dist_river_ne_km",
                              "dist_river_hr100_km", "share_within_10km_river_ne", "share_within_10km_river_hr100"])
    RANGES["elev_mean_m"] = keep
    # Climate, TRI and GAEZ grids are blank over sea and inland water: a hexagon sampled only there stays
    # blank. Reported, not filled.
    gridded = [c for c in hx_cols if c.startswith(("tri", "share_rugged", "gaez", "temp", "precip"))]
    check_table("h3_r6 (blank allowed where the source grid is water)", hx, gridded, complete=False)
    for c in gridded:
        print(f"  h3_r6 {c}: {hx[c].isna().sum()} blank")
        check(f"h3_r6: {c} blank in at most 10 hexagons", hx[c].isna().sum() <= 10, hx[c].isna().sum())

    # ---- places
    print("places")
    p = pd.read_csv(PLACES, usecols=["place_id", "lat", "lon"])
    n_all, n_nocoord = len(p), int(p[["lat", "lon"]].isna().any(axis=1).sum())
    p = p.dropna(subset=["lat", "lon"]).reset_index(drop=True)
    x, y = Transformer.from_crs("EPSG:4326", PK_LAEA, always_xy=True).transform(p.lon.values, p.lat.values)
    v = values_at(np.asarray(x), np.asarray(y), rasters, lines)
    pl = pd.DataFrame({"place_id": p.place_id, "lat": p.lat, "lon": p.lon,
                       "elev_m": v.elev, "tri_m": v.tri, "dist_river_ne_km": v.d_ne,
                       "within_10km_river_ne": (v.d_ne <= 10).astype(int), "dist_river_hr100_km": v.d_hr,
                       "within_10km_river_hr100": (v.d_hr <= 10).astype(int), "dist_coast_km": v.d_coast,
                       "temp_mean_c": v.temp, "precip_annual_mm": v.precip,
                       **{c: v[c] for c in GAEZ_LAYERS.values()}})
    from scipy.spatial import cKDTree
    sd2 = samples["district"]
    tree = cKDTree(np.c_[sd2.x.values, sd2.y.values])
    nb = tree.query_ball_point(np.c_[x, y], r=5000)
    ev, tv, wv = sd2.elev.to_numpy(), sd2.tri.to_numpy(), sd2.w.to_numpy()
    pl["elev_sd_5km_m"] = [wsd(ev[i], wv[i]) if len(i) else np.nan for i in nb]
    pl["tri_mean_5km_m"] = [wmean(tv[i], wv[i]) if len(i) else np.nan for i in nb]
    pl["n_samples_5km"] = [len(i) for i in nb]
    check(f"places: every place with coordinates has a row ({len(pl)} of {n_all})", len(pl) == n_all - n_nocoord,
          f"{n_nocoord} without coordinates omitted")
    for c, rng in [("elev_m", (-10, 8000)), ("dist_coast_km", RANGES["dist_coast_km"]),
                   ("dist_river_ne_km", RANGES["dist_river_ne_km"]), ("dist_river_hr100_km", RANGES["dist_river_hr100_km"]),
                   ("temp_mean_c", RANGES["temp_mean_c"]), ("precip_annual_mm", RANGES["precip_annual_mm"])]:
        vv = pl[c]
        check(f"places: {c} present and within {rng}", vv.notna().all() and vv.between(*rng).all(),
              f"{vv.isna().sum()} missing, min {vv.min():.4g}, max {vv.max():.4g}")
    for c in ["tri_m", "elev_sd_5km_m", "tri_mean_5km_m"] + list(GAEZ_LAYERS.values()):
        print(f"  places {c}: {pl[c].isna().sum()} blank")
        check(f"places: {c} blank for at most 5 places", pl[c].isna().sum() <= 5, pl[c].isna().sum())
    far = pl[pl.n_samples_5km == 0]
    print(f"  places with no boundary sample within 5 km (outside the boundary file): {', '.join(far.place_id)}")

    # ---- write
    d_cols = ["district_code", "district_name", "province_code", "area_km2", "centroid_lat", "centroid_lon",
              "centroid_x_m", "centroid_y_m", "n_samples", "sample_spacing_m"] + [c for c in VALUE_COLS if not c.startswith("centroid")]
    write_csv(d[d_cols].sort_values("district_code"), HERE / "geography_district.csv")
    t_cols = ["tehsil_code", "tehsil_name", "district_code", "province_code"] + d_cols[3:]
    write_csv(t[t_cols].sort_values("tehsil_code"), HERE / "geography_tehsil.csv")
    write_csv(hx[["h3_id", "centroid_lat", "centroid_lon", "n_samples"] + hx_cols].sort_values("h3_id"), HERE / "geography_h3r6.csv")
    write_csv(pl, HERE / "geography_places.csv")
    cols = {"district": d_cols, "tehsil": t_cols, "h3r6": ["h3_id", "centroid_lat", "centroid_lon", "n_samples"] + hx_cols,
            "places": list(pl.columns)}
    undefined = [f"{f}.{c}" for f, cs in cols.items() for c in cs if c not in CODEBOOK or f not in CODEBOOK[c][0].split(";")]
    check("every output column has a codebook entry naming its file", not undefined, ",".join(undefined))
    unused = [c for c, v in CODEBOOK.items() if any(c not in cols[f] for f in v[0].split(";"))]
    check("every codebook entry appears in the files it names", not unused, ",".join(unused))
    write_csv(pd.DataFrame([{"variable": c, "files": v[0], "units": v[1], "definition": v[2], "source_keys": v[3]}
                            for c, v in CODEBOOK.items()]), HERE / "codebook.csv")
    pd.DataFrame(CHECKS).to_csv(HERE / "checks.csv", index=False, lineterminator="\n")

    top = d.nlargest(5, "tri_mean_m")[["district_name", "tri_mean_m", "elev_mean_m"]]
    print("most rugged districts:\n" + top.to_string(index=False))
    failed = [c["check"] for c in CHECKS if not c["ok"]]
    if failed:
        sys.exit(f"{len(failed)} check(s) failed: " + "; ".join(failed))
    print(f"all {len(CHECKS)} checks passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", nargs="?", default="build", choices=["build", "fetch"])
    ap.add_argument("--refresh", action="store_true", help="with fetch: re-download everything")
    a = ap.parse_args()
    fetch(a.refresh) if a.step == "fetch" else build()
