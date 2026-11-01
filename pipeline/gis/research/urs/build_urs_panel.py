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

w = pd.read_csv(HERE / "urs_windows.csv", parse_dates=["window_start", "window_end"])
arc = pd.read_csv(ROOT / "data" / "shrines.csv", dtype=str).set_index("id")
sh = w.drop_duplicates("id")[["id", "name", "calendar", "precision"]].copy()
sh["lat"] = pd.to_numeric(sh.id.map(arc.Latitude), errors="coerce")
sh["lon"] = pd.to_numeric(sh.id.map(arc.Longitude), errors="coerce")
miss = sh[sh.lat.isna()]
if len(miss):
    print("no pin, dropped:", ", ".join(miss.id))
sh = sh.dropna(subset=["lat", "lon"])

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


U = w.groupby("id").apply(urs_share, include_groups=False).stack().rename("urs_share").reset_index()
U.columns = ["id", "ym", "urs_share"]
P = P.merge(U, on=["id", "ym"], how="left").merge(sh[["id", "name", "calendar", "precision", "lat", "lon"]], on="id")
P["urs_any"] = (P.urs_share > 0).astype(int)
P["year"] = P.date.dt.year
P["cal_month"] = P.date.dt.month
P = P.drop(columns="date")
out = R / "stata" / "data" / "urs_panel.csv"
P.to_csv(out, index=False, lineterminator="\n")
ok = (P.groupby(["id", "ym"]).size() == 2).all() and P.urs_share.between(0, 1).all()
print(f"{P.id.nunique()} shrines x {P.ym.nunique()} months x 2 zones = {len(P)} rows; "
      f"urs months per shrine: {P[P.zone == 'core'].groupby('id').urs_any.sum().describe()[['min', 'mean', 'max']].round(1).to_dict()}")
print("Hijri-dated shrines:", P[P.calendar == "hijri"].id.nunique())
sys.exit(0 if ok else 1)
