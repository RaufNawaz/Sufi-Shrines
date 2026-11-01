"""Shrine x month panel for the urs event study: VIIRS monthly radiance at the shrine and in a ring around it.

Design (the causal step proposed in the 31 Oct report, §4): an urs dated in the Hijri calendar drifts ~11 days a
year against the solar calendar, so across 2012-2025 each festival moves through every season. Comparing the
shrine's own pixels (the core, within 1 km) with a ring 3-6 km out in the same town, month by month, removes
everything the town shares: season, Ramadan and Muharram, Mawlid illuminations, growth, sensor changes. What
remains, in an urs month and not in others, is the festival.

Inputs, all recorded:
  urs_windows.csv          from export_urs_windows.ts (the site's own urs parser and Umm al-Qura calendar)
  data/shrines.csv         the archive's pins (Latitude, Longitude)
  sources/satellite/viirs_monthly/*_avg_rade9_pk.tif and *_n_cf_pk.tif  (EOG v10 monthly composites, via the
                           World Bank's open bucket; research/satellite/sources.tsv)
Output: stata/data/urs_panel.csv: one row per shrine x zone (core, ring) x month, with radiance, cloud-free
observations, and the share of the month's days inside an urs window (urs_share) for that shrine. Nothing is
imputed: a month with no composite (2014-03, 2021-08, 2022-06, 2022-08) is absent.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
R = HERE.parent
GIS = R.parent
ROOT = GIS.parents[1]
VI = GIS / "sources" / "satellite" / "viirs_monthly"
CORE_KM, RING_KM = (0, 1.0), (3.0, 6.0)

# Units are places of the verified database. Two published sources date their urs:
#   archive  the archive's Events texts (urs_windows.csv; the pin is the archive's own)
#   auqaf    the Punjab and Sindh Auqaf departments' urs calendars (auqaf_urs_windows.csv), Hijri-dated entries
#            matched to a place with a point (auqaf_urs_matches.csv, verdict match, design_hijri = 1)
# Each unit carries both schedules (urs_share_archive, urs_share_auqaf); where both date the same place, whether
# they agree on the month is recorded (auqaf_vs_archive_dates.csv), and U_urs.do estimates every combination.
V = pd.read_csv(GIS / "shrine_sources" / "verified_db" / "shrines_verified.csv", dtype=str)
a2p = dict(zip(V.archive_id, V.place_id))
wa = pd.read_csv(HERE / "urs_windows.csv", parse_dates=["window_start", "window_end"])
wa["place_id"] = wa.id.map(a2p)
arc = pd.read_csv(ROOT / "data" / "shrines.csv", dtype=str).set_index("id")
ua = wa.drop_duplicates("id")[["id", "place_id", "name", "calendar", "precision"]].copy()
ua["lat"] = pd.to_numeric(ua.id.map(arc.Latitude), errors="coerce")
ua["lon"] = pd.to_numeric(ua.id.map(arc.Longitude), errors="coerce")
miss = ua[ua.lat.isna()]
if len(miss):
    print("archive urs without a pin, dropped:", ", ".join(miss.id))
ua = ua.dropna(subset=["lat", "lon"])
mq = pd.read_csv(HERE / "auqaf_urs_matches.csv", dtype=str)
mq = mq[mq.verdict.eq("match") & mq.design_hijri.eq("1")]
wq = pd.read_csv(HERE / "auqaf_urs_windows.csv", parse_dates=["window_start", "window_end"])
wq = wq[wq.id.isin(mq.entry_id)].copy()
wq["place_id"] = wq.id.map(dict(zip(mq.entry_id, mq.place_id)))
uq = mq[["entry_id", "place_id", "name_as_written", "hijri_precision", "lat", "lon"]].rename(
    columns={"entry_id": "id", "name_as_written": "name", "hijri_precision": "precision"})
uq["calendar"] = "hijri"
uq[["lat", "lon"]] = uq[["lat", "lon"]].astype(float)
cmp_ = pd.read_csv(HERE / "auqaf_vs_archive_dates.csv", dtype=str)
agree = dict(zip(cmp_.place_id, cmp_.comparison))
# one unit per place: the archive's pin where the archive dates it, else the Auqaf match's point
units = pd.concat([ua.assign(src="archive"), uq[~uq.place_id.isin(set(ua.place_id))].assign(src="auqaf")])
units = units.drop_duplicates("place_id").rename(columns={"id": "src_id", "place_id": "unit"})
units["has_archive"] = units.unit.isin(set(ua.place_id)).astype(int)
units["has_auqaf"] = units.unit.isin(set(uq.place_id)).astype(int)
units["archive_hijri"] = units.unit.isin(set(ua.loc[ua.calendar.eq("hijri"), "place_id"])).astype(int)
units["dates_compare"] = units.unit.map(agree).fillna("")
sh = units.rename(columns={"unit": "id"})
w = pd.concat([wa.assign(src="archive"), wq.assign(src="auqaf")])
print(f"units: {len(sh)} (archive-dated {int(sh.has_archive.sum())}, Hijri {int(sh.archive_hijri.sum())}; "
      f"Auqaf-dated {int(sh.has_auqaf.sum())}; both {int((sh.has_archive & sh.has_auqaf).sum())})")

files = sorted(VI.glob("*_avg_rade9_pk.tif")) + sorted(VI.glob("*_avg_rade9*_pk.tif"))
months = {}
for f in dict.fromkeys(files):
    m = re.search(r"npp_(\d{6})_", f.name)
    if m:
        months.setdefault(m.group(1), f)
print(len(months), "monthly composites")

with rasterio.open(next(iter(months.values()))) as r0:
    tf, H, W = r0.transform, r0.height, r0.width
res = tf.a


def masks(lat, lon):
    """Pixel windows and boolean masks for the core and ring around a point (equirectangular distances)."""
    rk = RING_KM[1]
    dlat = rk / 111.32
    dlon = rk / (111.32 * math.cos(math.radians(lat)))
    col0, row0 = ~tf * (lon - dlon, lat + dlat)
    col1, row1 = ~tf * (lon + dlon, lat - dlat)
    c0, r0_, c1, r1 = int(math.floor(col0)), int(math.floor(row0)), int(math.ceil(col1)), int(math.ceil(row1))
    win = Window(c0, r0_, c1 - c0, r1 - r0_)
    cols = np.arange(c0, c1) + 0.5
    rows = np.arange(r0_, r1) + 0.5
    xs = tf.c + cols * tf.a
    ys = tf.f + rows * tf.e
    X, Y = np.meshgrid(xs, ys)
    d = np.hypot((X - lon) * 111.32 * math.cos(math.radians(lat)), (Y - lat) * 111.32)
    core = d <= CORE_KM[1]
    if not core.any():  # the pin's own pixel at least
        core = d == d.min()
    ring = (d >= RING_KM[0]) & (d <= RING_KM[1])
    return win, core, ring


geo = {r.id: masks(r.lat, r.lon) for r in sh.itertuples()}
rows = []
for ym, f in sorted(months.items()):
    cf = Path(str(f).replace("avg_rade9", "n_cf"))
    from contextlib import nullcontext
    with rasterio.open(f) as src, (rasterio.open(cf) if cf.exists() else nullcontext()) as cfs:
        for sid, (win, core, ring) in geo.items():
            a = src.read(1, window=win, boundless=True, fill_value=np.nan).astype(float)
            c = cfs.read(1, window=win, boundless=True, fill_value=0).astype(float) if cfs else None
            for zone, m in (("core", core), ("ring", ring)):
                v = a[m]
                rows.append(dict(id=sid, ym=ym, zone=zone, rad_mean=float(np.nanmean(v)) if np.isfinite(v).any() else np.nan,
                                 cf_mean=float(c[m].mean()) if c is not None else np.nan, n_pix=int(m.sum())))
P = pd.DataFrame(rows)
P["date"] = pd.to_datetime(P.ym, format="%Y%m")

# share of the month's days inside an urs window, per shrine
def urs_share(g):
    out = {}
    for ym in P.ym.unique():
        start = pd.Timestamp(f"{ym[:4]}-{ym[4:]}-01")
        end = start + pd.offsets.MonthEnd(0)
        days = pd.date_range(start, end)
        inside = np.zeros(len(days), bool)
        for s, e in zip(g.window_start, g.window_end):
            inside |= (days >= s) & (days <= e)
        out[ym] = inside.mean()
    return pd.Series(out)


for srcn in ("archive", "auqaf"):
    ws = w[w.src == srcn]
    U = ws.groupby("place_id").apply(urs_share, include_groups=False).stack().rename(f"urs_share_{srcn}").reset_index()
    U.columns = ["id", "ym", f"urs_share_{srcn}"]
    P = P.merge(U, on=["id", "ym"], how="left")
    P[f"urs_share_{srcn}"] = P[f"urs_share_{srcn}"].fillna(0)
P = P.merge(sh[["id", "name", "calendar", "precision", "lat", "lon", "src", "has_archive", "has_auqaf",
                "archive_hijri", "dates_compare"]], on="id")
P["urs_share"] = P.urs_share_archive   # the round-2 measure, kept for continuity
P["urs_any"] = (P.urs_share > 0).astype(int)
P["urs_any_auqaf"] = (P.urs_share_auqaf > 0).astype(int)
P["year"] = P.date.dt.year
P["cal_month"] = P.date.dt.month
P = P.drop(columns="date")
out = R / "stata" / "data" / "urs_panel.csv"
P.to_csv(out, index=False, lineterminator="\n")
ok = (P.groupby(["id", "ym"]).size() == 2).all() and P.urs_share.between(0, 1).all() and P.urs_share_auqaf.between(0, 1).all()
print(f"{P.id.nunique()} shrines x {P.ym.nunique()} months x 2 zones = {len(P)} rows; "
      f"urs months per shrine: {P[P.zone == 'core'].groupby('id').urs_any.sum().describe()[['min', 'mean', 'max']].round(1).to_dict()}")
print("units with an Auqaf Hijri date:", P[P.has_auqaf == 1].id.nunique(), "| archive Hijri:", P[P.archive_hijri == 1].id.nunique())
sys.exit(0 if ok else 1)
