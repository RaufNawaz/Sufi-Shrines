"""Shared loaders and the event statistic for the Urs Shock, Phase 1.

Written from scratch on 7 November 2026; it does not import or trust anything the
cloud session produced except the raw daily CSV it exported from Earth Engine.

Conventions
-----------
* Event day 0 is 18 Sha'ban (Umm al-Qura, hijridate). The Sindh Auqaf calendar gives
  the urs as "18, 19 & 20 Shaban" (pipeline/gis/research/urs/auqaf_urs_calendar.csv,
  row SD-27), so days 0..2 are the three official days.
* A VNP46A2 image is labelled with a UTC date. The Suomi NPP overpass is about 01:30
  local solar time, which at 68 E is about 21:00 UTC on the previous UTC day, so the
  image dated D shows the night that begins on the local evening of D. UNVERIFIED
  against the Black Marble user guide; the +/-1 day shift check covers it either way.
* The headline statistic, for zone z and Urs year y:
      rel_z = log( mean(ntl_z, days 0..2) / median(ntl_z, days -28..-8) )
      stat  = rel_zone - rel_control
  where the control series is the daily mean of whichever control towns are valid
  that night (this is what data/sehwan_viirs_event_windows.csv does; see
  01_reproduce.py for the alternatives tried).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from hijridate import Hijri

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = REPO / "data" / "sehwan_viirs_daily.csv"
OUT = HERE / "results"  # not "out": the repo .gitignore ignores every out/ folder
OUT.mkdir(exist_ok=True)

ZONES = ["sehwan_core_0_1km", "sehwan_ring_1_3km", "sehwan_ring_3_8km"]
CONTROLS = ["ctrl_dadu", "ctrl_moro", "ctrl_mehar", "ctrl_thatta"]
SHORT = {
    "sehwan_core_0_1km": "core 0 to 1 km",
    "sehwan_ring_1_3km": "ring 1 to 3 km",
    "sehwan_ring_3_8km": "ring 3 to 8 km",
}

# Urs cancelled for COVID. In 2021 devotees gathered anyway (press, per the brief).
CANCELLED = {2020, 2021}

# The DNB_Lunar_Irradiance band carries a fill value; anything above this is not a
# physical lunar irradiance (full moon peaks near 160 in this file).
LUNAR_FILL_ABOVE = 1000.0


def load_long(path: Path = DATA) -> pd.DataFrame:
    d = pd.read_csv(path, parse_dates=["date"])
    d.loc[d["lunar"] > LUNAR_FILL_ABOVE, "lunar"] = np.nan
    return d


def wide(d: pd.DataFrame, col: str = "ntl") -> pd.DataFrame:
    """Date x zone table on a complete daily index (missing dates become NaN)."""
    w = d.pivot(index="date", columns="name", values=col)
    full = pd.date_range(w.index.min(), w.index.max(), freq="D")
    return w.reindex(full)


def hijri_to_greg(ah_year: int, month: int, day: int) -> pd.Timestamp:
    g = Hijri(ah_year, month, day).to_gregorian()
    return pd.Timestamp(g.year, g.month, g.day)


def urs_dates(first: pd.Timestamp, last: pd.Timestamp, day: int = 18, month: int = 8) -> dict[int, pd.Timestamp]:
    """Gregorian year -> 18 Sha'ban, for every Urs whose window lies in the data."""
    out: dict[int, pd.Timestamp] = {}
    for ah in range(1430, 1452):
        try:
            g = hijri_to_greg(ah, month, day)
        except Exception:
            continue
        if g - timedelta(days=28) >= first and g + timedelta(days=2) <= last:
            if g.year in out:
                raise RuntimeError(f"two events in {g.year}")
            out[g.year] = g
    return out


@dataclass
class Spec:
    """One way of computing the event statistic."""

    pre: tuple[int, int] = (-28, -8)
    post: tuple[int, int] = (0, 2)
    post_agg: str = "mean"  # mean | median
    controls: list[str] = field(default_factory=lambda: list(CONTROLS))
    control_mode: str = "series_mean"  # series_mean | mean_of_rels
    min_post_valid: int = 1  # minimum valid nights in the post window, zone and control
    min_pre_valid: int = 5


def _agg(x: np.ndarray, how: str) -> float:
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return np.nan
    return float(np.mean(x) if how == "mean" else np.median(x))


def rel(series: pd.Series, t0: pd.Timestamp, spec: Spec) -> float:
    pre = series.loc[t0 + timedelta(days=spec.pre[0]) : t0 + timedelta(days=spec.pre[1])].to_numpy()
    post = series.loc[t0 + timedelta(days=spec.post[0]) : t0 + timedelta(days=spec.post[1])].to_numpy()
    if np.sum(~np.isnan(pre)) < spec.min_pre_valid or np.sum(~np.isnan(post)) < spec.min_post_valid:
        return np.nan
    base = np.nanmedian(pre)
    level = _agg(post, spec.post_agg)
    if not (base > 0 and level > 0):
        return np.nan
    return float(np.log(level / base))


def control_series(w: pd.DataFrame, controls: list[str]) -> pd.Series:
    return w[controls].mean(axis=1, skipna=True)


def event_stat(w: pd.DataFrame, zone: str, t0: pd.Timestamp, spec: Spec) -> float:
    rz = rel(w[zone], t0, spec)
    if spec.control_mode == "series_mean":
        rc = rel(control_series(w, spec.controls), t0, spec)
    else:
        rc = np.nanmean([rel(w[c], t0, spec) for c in spec.controls])
    return rz - rc


def stats_for_dates(w: pd.DataFrame, zone: str, dates, spec: Spec) -> np.ndarray:
    """Vectorised-enough loop over many candidate event dates (placebos)."""
    cs = control_series(w, spec.controls)
    out = np.empty(len(dates))
    for i, t0 in enumerate(dates):
        rz = rel(w[zone], t0, spec)
        if spec.control_mode == "series_mean":
            rc = rel(cs, t0, spec)
        else:
            rc = np.nanmean([rel(w[c], t0, spec) for c in spec.controls])
        out[i] = rz - rc
    return out


def rel_series(x: pd.Series, spec: Spec) -> pd.Series:
    """rel(t) for every date t at once. x must sit on a complete daily index."""
    a, b = spec.pre
    npre = b - a + 1
    pre_med = x.rolling(npre, min_periods=spec.min_pre_valid).median().shift(-b)
    c, e = spec.post
    npost = e - c + 1
    roll = x.rolling(npost, min_periods=spec.min_post_valid)
    post = (roll.mean() if spec.post_agg == "mean" else roll.median()).shift(-e)
    r = np.log(post / pre_med)
    return r.where((post > 0) & (pre_med > 0))


def stat_series(w: pd.DataFrame, zone: str, spec: Spec) -> pd.Series:
    """Event statistic with every date as a candidate day 0."""
    rz = rel_series(w[zone], spec)
    if spec.control_mode == "series_mean":
        rc = rel_series(control_series(w, spec.controls), spec)
    else:
        rc = pd.concat([rel_series(w[c], spec) for c in spec.controls], axis=1).mean(axis=1)
    return rz - rc


V2 = REPO / "data" / "urs_shock" / "viirs_daily_v2.csv"


def load_v2_wide(col: str, sehwan: str = "orig") -> pd.DataFrame:
    """Wide table from the 7 Nov re-extraction, renamed to the v1 zone names.

    sehwan='orig' takes the rings around the cloud session's point, 'pin' the rings
    around the archive's shrine pin. Controls are always the GeoNames centres.
    """
    d = pd.read_csv(V2, parse_dates=["date"])
    d.loc[d["lunar"] > LUNAR_FILL_ABOVE, "lunar"] = np.nan
    ren = {f"{sehwan}_{z.split('sehwan_')[1]}": z for z in ZONES}
    ren.update({f"gn_{c.split('ctrl_')[1]}": c for c in CONTROLS})
    d = d[d["name"].isin(ren)].assign(name=lambda t: t["name"].map(ren))
    return wide(d, col)


def event_window_mask(index: pd.DatetimeIndex, events: dict[int, pd.Timestamp], before: int = 35, after: int = 10) -> np.ndarray:
    """True for dates whose own windows would overlap any real Urs window."""
    m = np.zeros(len(index), dtype=bool)
    for t in events.values():
        m |= (index >= t - timedelta(days=before)) & (index <= t + timedelta(days=after))
    return m


def fmt(x: float, nd: int = 3) -> str:
    return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}"


def md_table(df: pd.DataFrame, floatfmt: int = 3) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append(fmt(float(v), floatfmt))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)




def press_day0() -> dict[int, pd.Timestamp]:
    """Day 0 from the press: the first ISO date among each year's start_date rows in
    inputs/press_sehwan_urs.csv (file order puts the start before any "ended" row).
    The same rule s02 reports beside the Umm al-Qura date."""
    import re

    p = pd.read_csv(HERE / "inputs" / "press_sehwan_urs.csv")
    p = p[p["item"].astype(str).str.strip() == "start_date"]
    out = {}
    for y, s in p.groupby("year")["value"]:
        for v in s:
            m = re.search(r"\d{4}-\d{2}-\d{2}", str(v))
            if m:
                out[int(y)] = pd.Timestamp(m.group(0))
                break
    return out


__all__ = [n for n in dir() if not n.startswith("_")]
_ = date  # keep the import for callers that build dates
