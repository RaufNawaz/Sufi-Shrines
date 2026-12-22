"""Re-extract daily VNP46A2 radiance for Sehwan and its controls from Earth Engine.

Why a second extraction: the cloud session's export (data/sehwan_viirs_daily.csv)
centres Sehwan on the GeoNames town centroid rather than the shrine, does not record
its control coordinates, and keeps only quality flags 0 and 1 mixed together. This
script writes, per zone and night:

  ntl_q01   mean DNB_BRDF_Corrected_NTL over pixels with Mandatory_Quality_Flag <= 1
            (the cloud session's definition, for reproduction)
  ntl_q0    the same over flag 0 only (NASA's only high quality value in Collection 2)
  ntl_gf    mean Gap_Filled_DNB_BRDF_Corrected_NTL, no mask
  lunar     mean DNB_Lunar_Irradiance
  sh_q0, sh_q1, sh_q2, sh_q255   share of zone pixels carrying each flag value
            (Collection 2, which this asset is: 1 = poor quality, outlier or potential cloud;
            2 = poor quality, solar zenith 102-108; 255 = no retrieval. The labels first written
            here, "1 = high quality, ephemeral", were Collection 1's; corrected 7 Nov 2026.)

Zone sets
---------
  orig_*   Sehwan rings around 67.8611 E, 26.4247 N, the point the cloud session used
           (the GeoNames centroid of Sehwan town, rounded). Lets us check that this
           extraction reproduces the CSV.
  pin_*    the same rings around the archive's shrine pin, data/shrines.csv row
           lal-shahbaz-qalandar (26.428390, 67.862471; moved there 31 Oct 2026 after
           a satellite check, point of osm:relation/12152063).
  gn_*     2 km buffers around the GeoNames centres of the four control towns
           (pipeline/gis/sources/shrine_dbs/refetch_2026-11-01/PK.txt).

Run (needs `earthengine authenticate` once, then):
  ~/.venvs/gis312/Scripts/python -I research/urs_shock/ee_extract.py
Output: data/urs_shock/viirs_daily_v2.csv (long format, one row per zone and night).
"""

from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ee
import pandas as pd

PROJECT = "shrines-project"
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "urs_shock" / "viirs_daily_v2.csv"
START, END = "2012-01-19", "2026-11-03"  # END exclusive

ORIG = (67.8611, 26.4247)
PIN = (67.862471, 26.428390)
CONTROLS_GN = {  # lon, lat from GeoNames PK.txt
    "gn_dadu": (67.7769, 26.73033),  # geonameid 1180809
    "gn_moro": (68.00016, 26.66317),  # 1170013
    "gn_mehar": (67.82051, 27.18027),  # 1170584
    "gn_thatta": (67.92353, 24.74745),  # 1163582
}
SCALE = 500  # metres. Matches the cloud export exactly (tested on 14-19 Feb 2025:
# weighted mean at 500 m reproduces every value; at the native 463.83 m sparse nights
# move by up to 15%). Kept at 500 so v1 and v2 compare like for like.


def rings(prefix: str, lonlat: tuple[float, float]) -> list[ee.Feature]:
    p = ee.Geometry.Point(list(lonlat))
    b1, b3, b8 = p.buffer(1000), p.buffer(3000), p.buffer(8000)
    return [
        ee.Feature(b1, {"name": f"{prefix}_core_0_1km"}),
        ee.Feature(b3.difference(b1, 1), {"name": f"{prefix}_ring_1_3km"}),
        ee.Feature(b8.difference(b3, 1), {"name": f"{prefix}_ring_3_8km"}),
    ]


def features() -> ee.FeatureCollection:
    fs = rings("orig", ORIG) + rings("pin", PIN)
    fs += [ee.Feature(ee.Geometry.Point(list(v)).buffer(2000), {"name": k}) for k, v in CONTROLS_GN.items()]
    return ee.FeatureCollection(fs)


def prep(img: ee.Image) -> ee.Image:
    qf = img.select("Mandatory_Quality_Flag")
    ntl = img.select("DNB_BRDF_Corrected_NTL")
    out = ee.Image.cat(
        [
            ntl.updateMask(qf.lte(1)).rename("ntl_q01"),
            ntl.updateMask(qf.eq(0)).rename("ntl_q0"),
            img.select("Gap_Filled_DNB_BRDF_Corrected_NTL").rename("ntl_gf"),
            img.select("DNB_Lunar_Irradiance").rename("lunar"),
            qf.eq(0).unmask(0).rename("sh_q0"),
            qf.eq(1).unmask(0).rename("sh_q1"),
            qf.eq(2).unmask(0).rename("sh_q2"),
            qf.eq(255).Or(qf.mask().Not()).unmask(1).rename("sh_q255"),
        ]
    )
    return out.set("date", img.date().format("YYYY-MM-dd"))


def extract(start: str, end: str, fc: ee.FeatureCollection) -> pd.DataFrame:
    col = ee.ImageCollection("NASA/VIIRS/002/VNP46A2").filterDate(start, end).map(prep)

    def per_image(img):
        rr = img.reduceRegions(collection=fc, reducer=ee.Reducer.mean(), scale=SCALE)
        return rr.map(lambda f: f.set("date", img.get("date")).setGeometry(None))

    flat = col.map(per_image).flatten()
    for attempt in range(5):
        try:
            rows = flat.getInfo()["features"]
            break
        except Exception as e:  # transient EE errors: back off and retry
            if attempt == 4:
                raise
            print(f"  retry {start}: {e}", file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    return pd.DataFrame([r["properties"] for r in rows])


def main() -> None:
    ee.Initialize(project=PROJECT)
    fc = features()
    # one request per quarter keeps each response well under the 5000-element limit
    edges = pd.date_range(START, END, freq="QS").strftime("%Y-%m-%d").tolist()
    edges = [START] + [e for e in edges if START < e < END] + [END]
    chunks = list(zip(edges[:-1], edges[1:]))
    with ThreadPoolExecutor(max_workers=6) as ex:
        parts = list(ex.map(lambda se: extract(se[0], se[1], fc), chunks))
    d = pd.concat(parts, ignore_index=True)
    cols = ["date", "name", "ntl_q01", "ntl_q0", "ntl_gf", "lunar", "sh_q0", "sh_q1", "sh_q2", "sh_q255"]
    d = d.reindex(columns=cols).sort_values(["name", "date"]).reset_index(drop=True)
    if d.duplicated(["date", "name"]).any():
        sys.exit("duplicate zone-nights: refusing to write")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    print(f"wrote {len(d)} rows, {d['date'].nunique()} nights, {d['name'].nunique()} zones -> {OUT}")


if __name__ == "__main__":
    main()
