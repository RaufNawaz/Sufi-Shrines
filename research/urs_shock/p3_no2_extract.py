"""Phase 3, Study N: daily tropospheric NO2 (Sentinel-5P TROPOMI) at the Phase 2 shrines and controls.

PHASE3_PLAN.md fixes everything here. Zones: a 5 km and a 10 km radius round each Phase 2 town shrine point
(inputs/p2_sample.csv) and round each Phase 2 control town (inputs/p2_controls.csv). Zone mean per orbit, then the mean of
orbit means per UTC day, at the L3 grid (1113.2 m), weighted mean.

Earth Engine's COPERNICUS/S5P/OFFL/L3_NO2 keeps L2 pixels with qa_value > 0.5 (harpconvert
'tropospheric_NO2_column_number_density_validity>50', in the asset description, read 8 Nov 2026), so:
  no2_cf30   tropospheric_NO2_column_number_density where cloud_fraction <= 0.3   THE MAIN MEASURE
  no2_all    the same band with no extra filter                                    sensitivity
  cf         mean cloud_fraction
  sh_cf30    share of the zone's grid cells with a no2_cf30 value
Units: mol/m2 as Earth Engine serves them; the estimator converts to umol/m2.

Run: ~/.venvs/gis312/Scripts/python -I research/urs_shock/p3_no2_extract.py
Out: data/urs_shock/s5p_no2_daily.csv (long: date, zone, bands); exits non-zero on a failed check.
"""

from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ee
import pandas as pd

PROJECT = "shrines-project"
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "data" / "urs_shock" / "s5p_no2_daily.csv"
START, END = "2018-07-01", "2026-11-03"  # END exclusive
SCALE = 1113.2
RADII = {"r5": 5000, "r10": 10000}
BANDS = ["no2_cf30", "no2_all", "cf", "sh_cf30"]
CACHE = REPO / "data" / "urs_shock" / ".s5p_chunks"  # per-month cache, deleted after a successful write
ASSET = "COPERNICUS/S5P/OFFL/L3_NO2"


def zones() -> pd.DataFrame:
    s = pd.read_csv(HERE / "inputs" / "p2_sample.csv")
    s = s[s["stratum"] == "town"]
    c = pd.read_csv(HERE / "inputs" / "p2_controls.csv").drop_duplicates("control")
    rows = []
    for tag, rad in RADII.items():
        rows += [{"zone": f"{r.shrine_id}|{tag}", "lon": r.lon, "lat": r.lat, "r": rad} for r in s.itertuples()]
        rows += [{"zone": f"ctl|{r.control}|{tag}", "lon": r.lon, "lat": r.lat, "r": rad} for r in c.itertuples()]
    z = pd.DataFrame(rows)
    if z["zone"].duplicated().any():
        sys.exit("duplicate zone names")
    return z


def features(z: pd.DataFrame) -> ee.FeatureCollection:
    return ee.FeatureCollection([
        ee.Feature(ee.Geometry.Point([float(r.lon), float(r.lat)]).buffer(r.r), {"zone": r.zone}) for r in z.itertuples()
    ])


def prep(img: ee.Image) -> ee.Image:
    no2 = img.select("tropospheric_NO2_column_number_density")
    cf = img.select("cloud_fraction")
    ok = cf.lte(0.3)
    return ee.Image.cat([no2.updateMask(ok).rename("no2_cf30"), no2.rename("no2_all"), cf.rename("cf")])


def extract(start: str, end: str, fc: ee.FeatureCollection) -> pd.DataFrame:
    """Zone means per orbit image (one aggregation per image, as p2_extract.py), then per UTC day locally.

    A first version built a daily mosaic inside Earth Engine (filterDate + size + mean per day); Earth Engine
    refused it with 'Too many concurrent aggregations' at any thread count (8 Nov 2026).
    """
    cache = CACHE / f"{start}.csv"
    if cache.exists():
        return pd.read_csv(cache)
    region = fc.geometry().bounds()
    col = ee.ImageCollection(ASSET).filterDate(start, end).filterBounds(region).map(prep)

    def per_image(img):
        img = img.addBands(img.select("no2_cf30").mask().unmask(0).rename("sh_cf30"))
        rr = img.select(BANDS).reduceRegions(collection=fc, reducer=ee.Reducer.mean(), scale=SCALE)
        # an orbit tile that misses a zone returns an all-null row: dropped here, or a month passes Earth
        # Engine's 5,000-element limit
        rr = rr.filter(ee.Filter.notNull(["cf"]))
        return rr.map(lambda f: f.set("date", img.date().format("YYYY-MM-dd")).setGeometry(None))

    flat = col.map(per_image).flatten()
    for attempt in range(10):
        try:
            rows = flat.getInfo()["features"]
            break
        except Exception as e:  # transient Earth Engine errors: retry with backoff
            if attempt == 9:
                raise
            print(f"  retry {start}: {e}", file=sys.stderr, flush=True)
            time.sleep(20 * (attempt + 1))
    o = pd.DataFrame([r["properties"] for r in rows]).reindex(columns=["date", "zone"] + BANDS)
    # several orbits can cover a zone on one UTC day: mean of the orbit means where the orbit has a value;
    # the share of cells with a main value is the best orbit's
    d = o.groupby(["date", "zone"], as_index=False).agg(
        no2_cf30=("no2_cf30", "mean"), no2_all=("no2_all", "mean"), cf=("cf", "mean"), sh_cf30=("sh_cf30", "max"),
        n_orbits=("no2_all", "count"))
    CACHE.mkdir(parents=True, exist_ok=True)
    d.to_csv(cache, index=False)
    print(f"  done {start}", flush=True)
    return d


def main() -> None:
    ee.Initialize(project=PROJECT)
    z = zones()
    print(f"{len(z)} zones", flush=True)
    fc = features(z)
    edges = pd.date_range(START, END, freq="MS").strftime("%Y-%m-%d").tolist()
    edges = [START] + [e for e in edges if START < e < END] + [END]
    chunks = list(zip(edges[:-1], edges[1:]))
    with ThreadPoolExecutor(max_workers=2) as ex:
        parts = list(ex.map(lambda se: extract(se[0], se[1], fc), chunks))
    d = pd.concat(parts, ignore_index=True)
    d = d.reindex(columns=["date", "zone"] + BANDS + ["n_orbits"]).sort_values(["zone", "date"]).reset_index(drop=True)
    checks = [
        ("no duplicate zone-days", not d.duplicated(["date", "zone"]).any()),
        ("every zone has rows", set(z["zone"]) <= set(d["zone"])),
        ("cloud filter only removes values", bool((d["no2_cf30"].notna() <= d["no2_all"].notna()).all())),
        ("some valid main values", d["no2_cf30"].notna().mean() > 0.2),
    ]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    if not all(ok for _, ok in checks):
        sys.exit(1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    z.to_csv(HERE / "inputs" / "p3_no2_zones.csv", index=False)
    import shutil

    shutil.rmtree(CACHE, ignore_errors=True)
    print(f"wrote {len(d)} rows, {d['date'].nunique()} days, {d['zone'].nunique()} zones -> {OUT}")


if __name__ == "__main__":
    main()
