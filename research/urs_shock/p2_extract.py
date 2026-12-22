"""Phase 2: daily VNP46A2 (Collection 2) radiance for the sample shrines and controls.

Zones (from inputs/p2_sample.csv and inputs/p2_controls.csv, written by p2_sample.py):
  <shrine_id>|core_0_1km, |ring_1_3km, |ring_3_8km   rings round the Auqaf place point
  ctl|gn<geonameid>                                     2 km buffer round a control town
  ctl|gn<id> for Phase 1's four Sehwan controls (Dadu, Moro, Mehar, Thatta), kept so the
  pilot's specification can be rerun inside Phase 2.

Quality flags. NASA's Collection 2.0 user guide (Table 9; copy in
pipeline/gis/sources/ntl/blackmarble_docs/) defines Mandatory_Quality_Flag as
  0 high quality; 1 poor quality (outlier, potential cloud contamination or other
  issues); 2 poor quality (solar zenith 102-108); 3 lunar eclipse; 4 aurora; 5 glint;
  255 no retrieval.
The "1 = ephemeral lights" reading in Phase 1 came from the Collection 1 table (v1.3
guide, Table 7), which the Earth Engine catalogue page still shows. This asset carries
flag 5, which exists only in the Collection 2 coding (checked 7 Nov 2026), so the
Collection 2 table governs.

Bands written per zone and night:
  ntl_q0     mean DNB_BRDF_Corrected_NTL over flag 0 pixels: NASA's only high quality
             value. THE MAIN MEASURE (decision 4, Rauf, 7 Nov 2026: "use NASA").
  ntl_q0c1   flag 0, plus flag 1 pixels whose cloud mask (QF_Cloud_Mask bits 6-7) says
             confident or probably clear: outliers on a clear night. Sensitivity.
  ntl_q01    flags 0 and 1 (Phase 1's main measure; now an upper bound).
  ntl_gf     gap filled band, unmasked (never for events; kept for comparison).
  lunar      DNB_Lunar_Irradiance (fill handled downstream, as in Phase 1).
  sh_q0, sh_q1, sh_q2p, sh_q255   share of zone pixels with flag 0, 1, 2-5, no retrieval.
  sh_clear   share of pixels the cloud mask calls confident or probably clear.
  sh_q1_clear, sh_q1_cloudy       share with flag 1 and clear / and probably or confident
             cloudy. On festival nights these say whether flag 1 is light or cloud.

Scale 500 m, weighted mean, as Phase 1 (which reproduced the cloud export at 500 m).

Run: ~/.venvs/gis312/Scripts/python -I research/urs_shock/p2_extract.py
Out: data/urs_shock/viirs_daily_p2.csv (long: date, zone, bands).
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
OUT = REPO / "data" / "urs_shock" / "viirs_daily_p2.csv"
START, END = "2012-01-19", "2026-11-03"  # END exclusive
SCALE = 500
PHASE1_CONTROLS = {  # lon, lat; GeoNames ids as in ee_extract.py
    "ctl|gn1180809": ("Dadu", 67.7769, 26.73033),
    "ctl|gn1170013": ("Moro", 68.00016, 26.66317),
    "ctl|gn1170584": ("Mehar", 67.82051, 27.18027),
    "ctl|gn1163582": ("Thatta", 67.92353, 24.74745),
}
BANDS = ["ntl_q0", "ntl_q0c1", "ntl_q01", "ntl_gf", "lunar", "sh_q0", "sh_q1", "sh_q2p", "sh_q255",
         "sh_clear", "sh_q1_clear", "sh_q1_cloudy"]


def zones() -> pd.DataFrame:
    s = pd.read_csv(HERE / "inputs" / "p2_sample.csv")
    s = s[s["stratum"] == "town"]
    c = pd.read_csv(HERE / "inputs" / "p2_controls.csv")
    rows = []
    for r in s.itertuples():
        for z, (a, b) in {"core_0_1km": (0, 1000), "ring_1_3km": (1000, 3000), "ring_3_8km": (3000, 8000)}.items():
            rows.append({"zone": f"{r.shrine_id}|{z}", "lon": r.lon, "lat": r.lat, "r_in": a, "r_out": b})
    cc = c.drop_duplicates("control")
    for r in cc.itertuples():
        rows.append({"zone": f"ctl|{r.control}", "lon": r.lon, "lat": r.lat, "r_in": 0, "r_out": 2000})
    for k, (_, lon, lat) in PHASE1_CONTROLS.items():
        if k not in {x["zone"] for x in rows}:
            rows.append({"zone": k, "lon": lon, "lat": lat, "r_in": 0, "r_out": 2000})
    z = pd.DataFrame(rows)
    if z["zone"].duplicated().any():
        sys.exit("duplicate zone names")
    return z


def features(z: pd.DataFrame) -> ee.FeatureCollection:
    fs = []
    for r in z.itertuples():
        p = ee.Geometry.Point([float(r.lon), float(r.lat)])
        g = p.buffer(r.r_out)
        if r.r_in > 0:
            g = g.difference(p.buffer(r.r_in), 1)
        fs.append(ee.Feature(g, {"zone": r.zone}))
    return ee.FeatureCollection(fs)


def prep(img: ee.Image) -> ee.Image:
    qf = img.select("Mandatory_Quality_Flag")
    ntl = img.select("DNB_BRDF_Corrected_NTL")
    cm = img.select("QF_Cloud_Mask")
    conf = cm.rightShift(6).bitwiseAnd(3)  # 0 confident clear, 1 probably clear, 2 probably cloudy, 3 confident cloudy
    clear = conf.lte(1)
    cloudy = conf.gte(2)
    q0 = qf.eq(0)
    q1 = qf.eq(1)
    out = ee.Image.cat([
        ntl.updateMask(q0).rename("ntl_q0"),
        ntl.updateMask(q0.Or(q1.And(clear))).rename("ntl_q0c1"),
        ntl.updateMask(qf.lte(1)).rename("ntl_q01"),
        img.select("Gap_Filled_DNB_BRDF_Corrected_NTL").rename("ntl_gf"),
        img.select("DNB_Lunar_Irradiance").rename("lunar"),
        q0.unmask(0).rename("sh_q0"),
        q1.unmask(0).rename("sh_q1"),
        qf.gte(2).And(qf.lte(5)).unmask(0).rename("sh_q2p"),
        qf.eq(255).Or(qf.mask().Not()).unmask(1).rename("sh_q255"),
        clear.unmask(0).rename("sh_clear"),
        q1.And(clear).unmask(0).rename("sh_q1_clear"),
        q1.And(cloudy).unmask(0).rename("sh_q1_cloudy"),
    ])
    return out.set("date", img.date().format("YYYY-MM-dd"))


def extract(start: str, end: str, fc: ee.FeatureCollection) -> pd.DataFrame:
    col = ee.ImageCollection("NASA/VIIRS/002/VNP46A2").filterDate(start, end).map(prep)

    def per_image(img):
        rr = img.reduceRegions(collection=fc, reducer=ee.Reducer.mean(), scale=SCALE)
        return rr.map(lambda f: f.set("date", img.get("date")).setGeometry(None))

    flat = col.map(per_image).flatten()
    for attempt in range(6):
        try:
            rows = flat.getInfo()["features"]
            break
        except Exception as e:
            if attempt == 5:
                raise
            print(f"  retry {start}: {e}", file=sys.stderr, flush=True)
            time.sleep(15 * (attempt + 1))
    print(f"  done {start}", flush=True)
    return pd.DataFrame([r["properties"] for r in rows])


def main() -> None:
    ee.Initialize(project=PROJECT)
    z = zones()
    print(f"{len(z)} zones", flush=True)
    fc = features(z)
    edges = pd.date_range(START, END, freq="MS").strftime("%Y-%m-%d").tolist()
    edges = [START] + [e for e in edges if START < e < END] + [END]
    chunks = list(zip(edges[:-1], edges[1:]))
    with ThreadPoolExecutor(max_workers=6) as ex:
        parts = list(ex.map(lambda se: extract(se[0], se[1], fc), chunks))
    d = pd.concat(parts, ignore_index=True)
    d = d.reindex(columns=["date", "zone"] + BANDS).sort_values(["zone", "date"]).reset_index(drop=True)
    if d.duplicated(["date", "zone"]).any():
        sys.exit("duplicate zone-nights: refusing to write")
    missing = set(z["zone"]) - set(d["zone"])
    if missing:
        sys.exit(f"zones with no rows: {sorted(missing)}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    z.to_csv(HERE / "inputs" / "p2_zones.csv", index=False)
    print(f"wrote {len(d)} rows, {d['date'].nunique()} nights, {d['zone'].nunique()} zones -> {OUT}")


if __name__ == "__main__":
    main()
