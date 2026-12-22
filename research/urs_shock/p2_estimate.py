"""Phase 2 estimation, exactly as PHASE2_PLAN.md specifies.

Inputs: data/urs_shock/viirs_daily_p2.csv (p2_extract.py), inputs/p2_sample.csv and
inputs/p2_controls.csv (p2_sample.py), inputs/p2_day0.csv (p2_day0.py).
Outputs: results/p2_*.md and .csv, results/p2_eventstudy.png.

A  per shrine statistic (Phase 1's), season and moon phase randomisation inference
B  pooled: (i) equal weighted mean of shrine means, joint RI; (ii) stacked daily panel,
   unit x stack and day x stack fixed effects, wild cluster restricted bootstrap by shrine
C  footprint: B(ii) on the 1-3 km and 3-8 km rings
D  robustness rows, one change each
W  the four pre specified welfare characteristics against the per shrine estimates
Q  what flag 1 is on urs nights (cloud mask)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import LUNAR_FILL_ABOVE, Spec, md_table, stat_series  # noqa: E402
from p2_day0 import uq  # noqa: E402

REPO = HERE.parents[1]
DATA = REPO / "data" / "urs_shock" / "viirs_daily_p2.csv"
RES = HERE / "results"
RES.mkdir(exist_ok=True)
RNG = np.random.default_rng(20261107)
LUNAR_BINS = [-np.inf, 1, 10, 30, 60, 100, np.inf]
PHASE1_CTRL = ["ctl|gn1180809", "ctl|gn1170013", "ctl|gn1170584", "ctl|gn1163582"]
WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])


# ---------------------------------------------------------------- data

def load():
    d = pd.read_csv(DATA, parse_dates=["date"])
    d.loc[d["lunar"] > LUNAR_FILL_ABOVE, "lunar"] = np.nan
    full = pd.date_range(d["date"].min(), d["date"].max(), freq="D")
    W = {b: d.pivot(index="date", columns="zone", values=b).reindex(full)
         for b in ["ntl_q0", "ntl_q0c1", "ntl_q01", "ntl_gf", "lunar", "sh_q0", "sh_q1", "sh_q1_clear", "sh_q1_cloudy", "sh_q255"]}
    lun = W["lunar"]
    W["lunar"] = lun.apply(lambda c: c.fillna(lun.mean(axis=1)))
    return W


def events_table():
    s = pd.read_csv(HERE / "inputs" / "p2_sample.csv")
    s = s[s["stratum"] == "town"].set_index("shrine_id")
    c = pd.read_csv(HERE / "inputs" / "p2_controls.csv")
    ctrl = {k: [f"ctl|{x}" for x in g.sort_values("rank")["control"]] for k, g in c.groupby("shrine_id")}
    e = pd.read_csv(HERE / "inputs" / "p2_events.csv", parse_dates=["uq_ref", "press_day0", "pk_day0", "day0"])
    # every date that may carry a festival at a shrine, in any mode, plus the Auqaf date of
    # every Hijri year (dated or not): excluded from lunar fits and from placebo pools
    ALLT.clear()
    for sid, r in s.iterrows():
        ts = set(e.loc[e["shrine_id"] == sid, "day0"])
        for ah in range(1432, 1450):
            u = uq(ah, int(r["month"]), int(r["day_start"]))
            if u is not None:
                ts.add(u)
        ALLT[sid] = sorted(ts)
    return s, ctrl, e


ALLT: dict[str, list[pd.Timestamp]] = {}


@dataclass(frozen=True)
class Cfg:
    band: str = "ntl_q0"
    lunar: bool = True
    mode: str = "auqaf"  # auqaf | press | drop  (p2_day0.py; the conflicts put to Rauf)
    day0: str = "main"  # main | press | pk_calendar
    shift: int = 0
    drop: str | None = None
    post_agg: str = "mean"
    sehwan_phase1_controls: bool = False
    zone: str = "core_0_1km"
    label: str = "main"


def day0_for(e: pd.DataFrame, cfg: Cfg) -> pd.DataFrame:
    x = e[e["mode"] == cfg.mode].copy()
    if cfg.day0 == "press":
        x["d0"] = x["press_day0"]
    elif cfg.day0 == "pk_calendar":
        x["d0"] = x["pk_day0"]
    else:
        x["d0"] = x["day0"]
    x = x[x["d0"].notna() & ~x["held_status"].isin(["cancelled", "curtailed"])]
    x["d0"] = x["d0"] + pd.Timedelta(days=cfg.shift)
    if cfg.drop:
        x = x[x["shrine_id"] != cfg.drop]
    return x


def lunar_adjust(W, band, zones, excl):
    """Per zone: log radiance on lunar bins with year-month FE, fitted outside excl[zone]."""
    out = {}
    ym = W[band].index.to_period("M").astype(str)
    for z in zones:
        x = W[band][z]
        y = np.log(x.where(x > 0))
        lb = pd.Series(pd.cut(W["lunar"][z], LUNAR_BINS, labels=False), index=x.index)
        fit = pd.DataFrame({"y": y, "bin": lb, "ym": ym}, index=x.index)
        if z in excl:
            fit = fit[~excl[z]]
        fit = fit.dropna()
        D = pd.get_dummies(fit["bin"].astype(int), prefix="b").astype(float)
        D = D.drop(columns=["b_0"], errors="ignore")
        Z = pd.concat([fit[["y"]], D], axis=1)
        Zd = Z - Z.groupby(fit["ym"]).transform("mean")
        beta, *_ = np.linalg.lstsq(Zd[D.columns].to_numpy(), Zd["y"].to_numpy(), rcond=None)
        b = {int(c.split("_")[1]): v for c, v in zip(D.columns, beta)}
        b[0] = 0.0
        out[z] = x / np.exp(lb.map(b).fillna(0.0))
    return pd.DataFrame(out)


def zone_frame(W, s, ctrl, e_all, cfg: Cfg, sid: str) -> tuple[pd.DataFrame, str, list[str]]:
    zone = f"{sid}|{cfg.zone}"
    cs = PHASE1_CTRL if (cfg.sehwan_phase1_controls and sid == "SD-27") else ctrl[sid]
    cols = [zone] + cs
    if cfg.lunar:
        n = int(s.loc[sid, "n_days"])
        m = np.zeros(len(W[cfg.band].index), dtype=bool)
        idx = W[cfg.band].index
        for t in ALLT[sid]:
            m |= (idx >= t - pd.Timedelta(days=5)) & (idx <= t + pd.Timedelta(days=n + 9))
        w = lunar_adjust(W, cfg.band, cols, {zone: m})
    else:
        w = W[cfg.band][cols].copy()
    return w, zone, cs


# ---------------------------------------------------------------- A

def per_shrine(W, s, ctrl, e_all, cfg: Cfg, draws: int = 100_000):
    ev = day0_for(e_all, cfg)
    res, nulls_season, nulls_moon = [], {}, {}
    for sid in sorted(ev["shrine_id"].unique()):
        n = int(ev.loc[ev["shrine_id"] == sid, "n_days"].iloc[0])
        w, zone, cs = zone_frame(W, s, ctrl, e_all, cfg, sid)
        spec = Spec(pre=(-28, -8), post=(0, n - 1), post_agg=cfg.post_agg, controls=cs, min_post_valid=1, min_pre_valid=5)
        st = stat_series(w, zone, spec)
        idx = st.index
        allt = ALLT[sid]
        mask = np.zeros(len(idx), dtype=bool)
        for t in allt:
            mask |= (idx >= t - pd.Timedelta(days=35)) & (idx <= t + pd.Timedelta(days=n + 10))
        ok = pd.Series(~mask, index=idx) & st.notna()
        yrs, season, moon = [], [], []
        for r in ev[ev["shrine_id"] == sid].itertuples():
            t0 = r.d0
            if t0 not in st.index or np.isnan(st.loc[t0]):
                continue
            cand = [t0 + pd.Timedelta(days=k) for k in list(range(-60, -30)) + list(range(31, 61))]
            cand = [c for c in cand if c in ok.index and ok.loc[c]]
            off = (r.d0 - pd.Timedelta(days=cfg.shift) - r.uq_ref).days
            mm = []
            for mo in range(1, 13):
                if mo == int(r.hmonth):
                    continue
                for ah in (r.ah - 1, r.ah, r.ah + 1):
                    g = uq(ah, mo, int(r.hday))
                    if g is None:
                        continue
                    g = g + pd.Timedelta(days=off + cfg.shift)
                    if abs((g - t0).days) < 200 and g in ok.index and ok.loc[g]:
                        mm.append(g)
            if len(cand) < 5:
                continue
            yrs.append({"shrine_id": sid, "ah": int(r.ah), "year": t0.year, "day0": t0.date(), "stat": float(st.loc[t0])})
            season.append(st.loc[cand].to_numpy())
            moon.append(st.loc[mm].to_numpy() if mm else np.array([]))
        if not yrs:
            continue
        y = pd.DataFrame(yrs)
        obs = y["stat"].mean()
        nulls_season[sid] = season
        nulls_moon[sid] = moon
        ns = np.mean([RNG.choice(a, size=draws) for a in season], axis=0)
        p_season = (1 + np.sum(ns >= obs)) / (1 + draws)
        mv = [a for a in moon if len(a)]
        if len(mv) >= 3:
            nm = np.mean([RNG.choice(a, size=draws) for a in mv], axis=0)
            p_moon = (1 + np.sum(nm >= obs)) / (1 + draws)
            moon_mean = float(np.mean(np.concatenate(mv)))
        else:
            p_moon, moon_mean = np.nan, np.nan
        res.append({"shrine_id": sid, "years": len(y), "mean": obs, "min": y["stat"].min(),
                    "positive": int((y["stat"] > 0).sum()), "season_null_mean": float(np.mean(np.concatenate(season))),
                    "p_season": p_season, "moon_null_mean": moon_mean, "p_moon": p_moon, "_years": y})
    R = pd.DataFrame(res)
    # pooled, equal weight per shrine, joint season RI
    pooled = R["mean"].mean() if len(R) else np.nan
    if len(R):
        null = np.mean([np.mean([RNG.choice(a, size=draws) for a in nulls_season[sid]], axis=0) for sid in R["shrine_id"]], axis=0)
        p_pooled = (1 + np.sum(null >= pooled)) / (1 + draws)
    else:
        p_pooled = np.nan
    return R, pooled, p_pooled


# ---------------------------------------------------------------- B

def demean2(Y: np.ndarray, iters: int = 200, tol: float = 1e-10) -> np.ndarray:
    """Two-way (rows = units, cols = days) demeaning by alternating projections on observed cells."""
    obs = ~np.isnan(Y)
    Z = np.where(obs, Y, 0.0)
    nr = obs.sum(1, keepdims=True).clip(min=1)
    nc = obs.sum(0, keepdims=True).clip(min=1)
    for _ in range(iters):
        Z0 = Z
        Z = np.where(obs, Z - Z.sum(1, keepdims=True) / nr, 0.0)
        Z = np.where(obs, Z - Z.sum(0, keepdims=True) / nc, 0.0)
        if np.max(np.abs(Z - Z0)) < tol:
            break
    return np.where(obs, Z, np.nan)


def stacked(W, s, ctrl, e_all, cfg: Cfg, eventstudy: bool = False):
    ev = day0_for(e_all, cfg)
    ys, Xs, gs, names = [], [], [], None
    for sid in sorted(ev["shrine_id"].unique()):
        n = int(ev.loc[ev["shrine_id"] == sid, "n_days"].iloc[0])
        w, zone, cs = zone_frame(W, s, ctrl, e_all, cfg, sid)
        L = np.log(w.where(w > 0))
        taus = np.arange(-35, n + 8)
        for r in ev[ev["shrine_id"] == sid].itertuples():
            dates = [r.d0 + pd.Timedelta(days=int(k)) for k in taus]
            if dates[0] < L.index[0] or dates[-1] > L.index[-1]:
                continue
            Y = L.loc[dates, [zone] + cs].to_numpy().T  # units x days
            if np.isnan(Y[0]).all() or np.isnan(Y[1:]).all():
                continue
            if eventstudy:
                ks = list(range(-20, 11))
                regs = {f"d{k}": (taus == k) for k in ks}
            else:
                regs = {"pre": (taus >= -7) & (taus <= -1), "urs": (taus >= 0) & (taus <= n - 1),
                        "after": (taus >= n) & (taus <= n + 7)}
            names = list(regs)
            obs = ~np.isnan(Y)
            Yd = demean2(Y)
            cols = []
            for k in names:
                D = np.zeros_like(Y)
                D[0] = regs[k].astype(float)
                D = np.where(obs, D, np.nan)
                cols.append(demean2(D))
            m = obs.ravel()
            ys.append(Yd.ravel()[m])
            Xs.append(np.column_stack([c.ravel()[m] for c in cols]))
            gs.append(np.full(m.sum(), sid))
    if not ys:
        return None
    y = np.concatenate(ys)
    X = np.vstack(Xs)
    g = np.concatenate(gs)
    return y, X, g, names


def ols_cr1(y, X, g):
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    u = y - X @ b
    G = np.unique(g)
    meat = np.zeros((X.shape[1], X.shape[1]))
    for c in G:
        m = g == c
        sc = X[m].T @ u[m]
        meat += np.outer(sc, sc)
    N, K = X.shape
    if len(G) < 2:  # one cluster: no cluster robust variance exists
        return b, np.full(K, np.nan), u
    V = XtX_inv @ meat @ XtX_inv * (len(G) / (len(G) - 1)) * ((N - 1) / (N - K))
    return b, np.sqrt(np.diag(V)), u


def wild_cluster_restricted(y, X, g, j: int, draws: int = 9_999):
    from scipy import stats

    b, se, _ = ols_cr1(y, X, g)
    t_obs = b[j] / se[j]
    Xr = np.delete(X, j, axis=1)
    br = np.linalg.lstsq(Xr, y, rcond=None)[0] if Xr.shape[1] else np.zeros(0)
    fit_r = Xr @ br if Xr.shape[1] else np.zeros_like(y)
    ur = y - fit_r
    G = np.unique(g)
    gi = np.searchsorted(G, g)
    XtX_inv = np.linalg.pinv(X.T @ X)
    N, K = X.shape
    adj = (len(G) / (len(G) - 1)) * ((N - 1) / (N - K))
    ts = np.empty(draws)
    for i in range(draws):
        wv = RNG.choice(WEBB, size=len(G))[gi]
        ys_ = fit_r + wv * ur
        bs = XtX_inv @ X.T @ ys_
        us = ys_ - X @ bs
        meat = np.zeros((K, K))
        for c in range(len(G)):
            m = gi == c
            sc = X[m].T @ us[m]
            meat += np.outer(sc, sc)
        V = XtX_inv @ meat @ XtX_inv * adj
        ts[i] = bs[j] / np.sqrt(V[j, j])
    p_boot = (1 + np.sum(np.abs(ts) >= abs(t_obs))) / (1 + draws)
    p_t = 2 * stats.t.sf(abs(t_obs), df=len(G) - 1)
    return b[j], se[j], p_t, p_boot, len(G)


# ---------------------------------------------------------------- welfare

def welfare(s: pd.DataFrame) -> pd.DataFrame:
    import geopandas as gpd
    import h3

    gis = REPO / "pipeline" / "gis"
    pts = gpd.GeoDataFrame(s.reset_index()[["shrine_id", "lat", "lon"]],
                           geometry=gpd.points_from_xy(s["lon"], s["lat"]), crs=4326)
    teh = gpd.read_file(gis / "boundaries" / "pk_tehsils.gpkg").to_crs(4326)
    dis = gpd.read_file(gis / "boundaries" / "pk_districts.gpkg").to_crs(4326)
    tc = [c for c in teh.columns if c.endswith("_code") and "tehsil" in c][0]
    dc = [c for c in dis.columns if c.endswith("_code") and "district" in c][0]
    pts = gpd.sjoin(pts, teh[[tc, "geometry"]], how="left", predicate="within").drop(columns="index_right")
    pts = gpd.sjoin(pts, dis[[dc, "geometry"]], how="left", predicate="within").drop(columns="index_right")
    pts = pts.drop_duplicates("shrine_id")
    pts["h3_id"] = [h3.latlng_to_cell(la, lo, 6) for la, lo in zip(pts["lat"], pts["lon"])]
    at = pd.read_csv(gis / "atlas" / "atlas_tehsil.csv").set_index("tehsil_code")
    ad = pd.read_csv(gis / "atlas" / "atlas_district.csv").set_index("district_code")
    grid = gpd.read_file(gis / "shrines_foundation.gpkg", layer="atlas_grid_h3_r6", columns=["h3_id", "rwi_popw"],
                         ignore_geometry=True).set_index("h3_id")
    rows = []
    for r in pts.itertuples():
        t, d_ = getattr(r, tc), getattr(r, dc)
        row = {"shrine_id": r.shrine_id, "tehsil_code": t, "district_code": d_, "h3_id": r.h3_id}
        rv = grid["rwi_popw"].get(r.h3_id, np.nan)
        row["rwi_popw"], row["rwi_popw_unit"] = rv, "hex"
        for v in ["literacy", "electricity"]:
            tv = at[v].get(t, np.nan) if v in at.columns else np.nan
            if pd.notna(tv):
                row[v], row[f"{v}_unit"] = tv, "tehsil"
            else:
                row[v], row[f"{v}_unit"] = ad[v].get(d_, np.nan), "district"
        row["wb_poverty_rate"], row["wb_poverty_rate_unit"] = ad["wb_poverty_rate"].get(d_, np.nan), "district"
        rows.append(row)
    return pd.DataFrame(rows)


def spearman_perm(x, y, draws=100_000):
    from scipy import stats

    m = ~(np.isnan(x) | np.isnan(y))
    x, y = x[m], y[m]
    if len(x) < 4:
        return np.nan, np.nan, len(x)
    rho = stats.spearmanr(x, y).statistic
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    null = np.array([np.corrcoef(rx, RNG.permutation(ry))[0, 1] for _ in range(draws)])
    return rho, (1 + np.sum(np.abs(null) >= abs(rho) - 1e-12)) / (1 + draws), len(x)


# ---------------------------------------------------------------- main

def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    W = load()
    s, ctrl, e_all = events_table()
    L = ["# Phase 2 results", "", "Computed by `p2_estimate.py` as specified in `PHASE2_PLAN.md`. Outcome: log zone mean radiance, "
         "flag 0 only (NASA's high quality), lunar adjusted, unless a row says otherwise.", ""]

    # A
    main_cfg = Cfg()
    R, pooled, p_pooled = per_shrine(W, s, ctrl, e_all, main_cfg)
    years = pd.concat(list(R["_years"]), ignore_index=True)
    years.to_csv(RES / "p2_A_years.csv", index=False)
    A = R.drop(columns="_years").merge(s[["name", "month", "day_start", "n_days"]], left_on="shrine_id", right_index=True)
    A.to_csv(RES / "p2_A_shrines.csv", index=False)
    L += ["## A. Per shrine (core 0 to 1 km minus control mean)", "",
          md_table(A[["shrine_id", "name", "years", "mean", "min", "positive", "season_null_mean", "p_season", "moon_null_mean", "p_moon"]]),
          "", f"**B(i) pooled, equal weight per shrine:** {pooled:.3f} over {len(R)} shrines; joint season restricted RI p = {p_pooled:.2g} "
          "(one sided, brighter; 100,000 draws).", ""]
    wide_years = years.pivot(index="ah", columns="shrine_id", values="stat")
    wide_years.index = wide_years.index.astype(int).astype(str)
    L += ["Per urs, by Hijri year (two urs can fall in one Gregorian year):", "", md_table(wide_years.reset_index()), ""]

    # the dating conflicts, seen from the satellite: each conflict shrine on each set of dates
    conf = pd.read_csv(HERE / "inputs" / "p2_date_conflicts.csv")
    crow = []
    for mode in ["auqaf", "press"]:
        Rm, _, _ = per_shrine(W, s, ctrl, e_all, replace(main_cfg, mode=mode))
        for r in Rm[Rm["shrine_id"].isin(conf["shrine_id"])].itertuples():
            ev = day0_for(e_all, replace(main_cfg, mode=mode))
            ev = ev[ev["shrine_id"] == r.shrine_id]
            crow.append({"shrine_id": r.shrine_id, "dates": "Auqaf calendar" if mode == "auqaf" else "press",
                         "rule": f"{int(ev['hday'].iloc[0])} of month {int(ev['hmonth'].iloc[0])}" if ev["source"].iloc[0] != "press_only" else "press start dates",
                         "urs": r.years, "mean": r.mean, "positive": r.positive, "p_season": r.p_season, "p_moon": r.p_moon})
    L += ["## The dating conflicts, seen from the satellite", "",
          "Each shrine in `inputs/p2_date_conflicts.csv`, estimated on the Auqaf calendar's dates and on the press dates "
          "(A, main measure). Mir Masum Shah has no press dates, so it appears once.", "",
          md_table(pd.DataFrame(crow)), ""]

    # B(ii)
    out = stacked(W, s, ctrl, e_all, main_cfg)
    y, X, g, names = out
    bu, seu, pt, pb, G = wild_cluster_restricted(y, X, g, names.index("urs"))
    b, se, _ = ols_cr1(y, X, g)
    Bt = pd.DataFrame({"term": names, "b": b, "se_CR1": se})
    L += ["## B(ii). Stacked daily panel", "",
          f"{len(y):,} zone-nights, {G} shrine clusters. Core × urs: **{bu:.3f}** (CR1 se {seu:.3f}); p, t(G−1) = {pt:.2g}; "
          f"p, wild cluster restricted bootstrap (Webb, 9,999) = {pb:.2g}.", "", md_table(Bt), ""]

    # event study figure
    es = stacked(W, s, ctrl, e_all, main_cfg, eventstudy=True)
    eb, ese, _ = ols_cr1(*es[:3])
    ES = pd.DataFrame({"k": [int(n[1:]) for n in es[3]], "b": eb, "se": ese})
    ES.to_csv(RES / "p2_eventstudy.csv", index=False)
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(8, 4.2))
        ax.axhline(0, color="0.6", lw=0.8)
        ax.axvspan(-0.5, 2.5, color="#e8d9b5", alpha=0.6, lw=0)
        ax.errorbar(ES["k"], ES["b"], yerr=1.96 * ES["se"], fmt="o", ms=3.5, color="#3b4a6b", ecolor="#9aa6c2", capsize=0)
        ax.set_xlabel("day relative to urs day 0 (reference: days −35 to −21)")
        ax.set_ylabel("log radiance, core minus controls")
        ax.set_title(f"Urs nights at {G} shrine towns, flag 0 radiance, lunar adjusted (95% CI, CR1 by shrine)", fontsize=9)
        fig.tight_layout()
        fig.savefig(RES / "p2_eventstudy.png", dpi=160)
    except Exception as ex:  # figure is a convenience
        L += [f"(figure not drawn: {ex})", ""]

    # C footprint
    rows = []
    for z in ["core_0_1km", "ring_1_3km", "ring_3_8km"]:
        o = stacked(W, s, ctrl, e_all, replace(main_cfg, zone=z))
        bb, ss_, uu = ols_cr1(*o[:3])
        j = o[3].index("urs")
        from scipy import stats

        rows.append({"zone": z, "b_urs": bb[j], "se": ss_[j], "p_t(G-1)": 2 * stats.t.sf(abs(bb[j] / ss_[j]), len(np.unique(o[2])) - 1)})
    L += ["## C. Footprint (B(ii) by zone)", "", md_table(pd.DataFrame(rows)), ""]

    # D robustness
    shrines = sorted(s.index)
    cfgs = [main_cfg, replace(main_cfg, mode="press", label="conflicts: press governs"),
            replace(main_cfg, mode="drop", label="conflicts: shrines dropped"), replace(main_cfg, shift=-1, label="day 0 −1"), replace(main_cfg, shift=1, label="day 0 +1"),
            replace(main_cfg, day0="press", label="press dates only"), replace(main_cfg, day0="pk_calendar", label="Auqaf on Pakistan's calendar only"),
            replace(main_cfg, band="ntl_q0c1", label="flag 0 + clear-sky flag 1"), replace(main_cfg, band="ntl_q01", label="flags 0 and 1 (Phase 1 measure)"),
            replace(main_cfg, lunar=False, label="no lunar adjustment"), replace(main_cfg, post_agg="median", label="median of urs nights"),
            replace(main_cfg, sehwan_phase1_controls=True, label="Sehwan with Phase 1 controls")]
    cfgs += [replace(main_cfg, drop=x, label=f"drop {x}") for x in shrines]
    rows = []
    for c in cfgs:
        Rc, pc, ppc = per_shrine(W, s, ctrl, e_all, c, draws=20_000)
        o = stacked(W, s, ctrl, e_all, c)
        if o is None:
            rows.append({"specification": c.label, "shrines": len(Rc)})
            continue
        bb, ss_, _ = ols_cr1(*o[:3])
        j = o[3].index("urs")
        from scipy import stats

        rows.append({"specification": c.label, "shrines": len(Rc), "shrine-years": int(Rc["years"].sum()) if len(Rc) else 0,
                     "A pooled": pc, "A RI p": ppc, "B urs": bb[j], "B se": ss_[j],
                     "B p t(G-1)": 2 * stats.t.sf(abs(bb[j] / ss_[j]), len(np.unique(o[2])) - 1) if len(np.unique(o[2])) > 1 else np.nan,
                     "shrines positive": int((Rc["mean"] > 0).sum()) if len(Rc) else 0})
    D = pd.DataFrame(rows)
    D.to_csv(RES / "p2_D_robustness.csv", index=False)
    L += ["## D. Robustness (one change per row; RI 20,000 draws)", "", md_table(D), ""]

    # Q flag 1 on urs nights
    ev = day0_for(e_all, main_cfg)
    q = []
    for sid in sorted(ev["shrine_id"].unique()):
        n = int(ev.loc[ev["shrine_id"] == sid, "n_days"].iloc[0])
        z = f"{sid}|core_0_1km"
        for lab, (a, b_) in {"reference −28..−8": (-28, -8), "urs nights": (0, n - 1)}.items():
            dts = [r.d0 + pd.Timedelta(days=k) for r in ev[ev["shrine_id"] == sid].itertuples() for k in range(a, b_ + 1)]
            dts = [d_ for d_ in dts if d_ in W["sh_q1"].index]
            q.append({"shrine_id": sid, "window": lab, "flag 1 share": W["sh_q1"].loc[dts, z].mean(),
                      "flag 1 and clear": W["sh_q1_clear"].loc[dts, z].mean(), "flag 1 and cloudy": W["sh_q1_cloudy"].loc[dts, z].mean(),
                      "no retrieval": W["sh_q255"].loc[dts, z].mean()})
    Q = pd.DataFrame(q)
    Q.to_csv(RES / "p2_Q_flag1.csv", index=False)
    L += ["## Q. What flag 1 is on urs nights (core, mean share of pixels)", "", md_table(Q), ""]

    # W welfare
    wf = welfare(s)
    wf.to_csv(RES / "p2_W_welfare_values.csv", index=False)
    j = A[["shrine_id", "mean"]].merge(wf, on="shrine_id")
    wr = []
    for v in ["rwi_popw", "electricity", "literacy", "wb_poverty_rate"]:
        rho, p, nn = spearman_perm(j["mean"].to_numpy(float), j[v].to_numpy(float))
        wr.append({"characteristic": v, "unit": j[f"{v}_unit"].mode().iat[0] if f"{v}_unit" in j else "", "n": nn, "spearman rho": rho, "permutation p": p})
    L += ["## W. Welfare characteristics against the per shrine estimate (descriptive, pre specified)", "",
          md_table(pd.DataFrame(wr)), "", md_table(j[["shrine_id", "mean", "rwi_popw", "electricity", "literacy", "wb_poverty_rate"]]), ""]

    (RES / "p2_results.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
