"""Phase 3, Study N: does daytime NO2 rise at the shrine during the urs? Exactly as PHASE3_PLAN.md specifies.

Inputs: data/urs_shock/s5p_no2_daily.csv (p3_no2_extract.py); Phase 2's inputs/p2_sample.csv, p2_controls.csv,
p2_events.csv. Levels in umol/m2 (NO2 columns can be zero or negative), no lunar adjustment.

NA  per shrine: mean on urs days minus median of days -28..-8, shrine minus control mean; season RI
NB  pooled: (i) equal weighted mean of shrine means, joint RI (its null SD is the power scale);
    (ii) stacked daily panel in levels, unit x stack and day x stack FE, CR1 by shrine, t(G-1), wild cluster
    restricted bootstrap
    event study figure
ND  robustness rows; the conflict modes
NL  Phase 2 light estimate against the NO2 estimate, across shrines

Writes results/p3_no2.md, p3_no2_shrines.csv, p3_no2_years.csv, p3_no2_robustness.csv, p3_no2_eventstudy.{csv,png}.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import md_table  # noqa: E402
from p2_estimate import ALLT, demean2, events_table, ols_cr1, wild_cluster_restricted  # noqa: E402

REPO = HERE.parents[1]
DATA = REPO / "data" / "urs_shock" / "s5p_no2_daily.csv"
RES = HERE / "results"
RNG = np.random.default_rng(20261108)
FIRST = pd.Timestamp("2018-07-10")


@dataclass(frozen=True)
class Cfg:
    band: str = "no2_cf30"
    radius: str = "r5"
    mode: str = "auqaf"
    shift: int = 0
    drop: str | None = None
    window: str = "urs"  # urs: days 0..n-1 | week: days -3..n+1
    label: str = "main"


def load() -> dict[str, pd.DataFrame]:
    d = pd.read_csv(DATA, parse_dates=["date"])
    full = pd.date_range(d["date"].min(), d["date"].max(), freq="D")
    return {b: (d.pivot(index="date", columns="zone", values=b) * 1e6).reindex(full) for b in ["no2_cf30", "no2_all"]}


def events(e: pd.DataFrame, cfg: Cfg) -> pd.DataFrame:
    x = e[(e["mode"] == cfg.mode) & e["day0"].notna() & ~e["held_status"].isin(["cancelled", "curtailed"])].copy()
    x["d0"] = x["day0"] + pd.Timedelta(days=cfg.shift)
    x = x[x["d0"] - pd.Timedelta(days=35) >= FIRST]
    if cfg.drop:
        x = x[x["shrine_id"] != cfg.drop]
    return x


def post_window(n: int, cfg: Cfg) -> tuple[int, int]:
    return (0, n - 1) if cfg.window == "urs" else (-3, n + 1)


def stat_all(z: np.ndarray, c: np.ndarray, a: int, b: int) -> np.ndarray:
    """Statistic with every date as candidate day 0: (post mean - ref median) shrine minus control mean."""
    T = len(z)
    out = np.full(T, np.nan)
    for i in range(28, T - max(b, 0) - 1):
        zp, cp = z[i + a:i + b + 1], c[i + a:i + b + 1]
        zr, cr = z[i - 28:i - 7], c[i - 28:i - 7]
        if np.sum(~np.isnan(zp)) < 1 or np.sum(~np.isnan(cp)) < 1 or np.sum(~np.isnan(zr)) < 5 or np.sum(~np.isnan(cr)) < 5:
            continue
        out[i] = (np.nanmean(zp) - np.nanmedian(zr)) - (np.nanmean(cp) - np.nanmedian(cr))
    return out


def frame(W, ctrl, sid: str, cfg: Cfg):
    w = W[cfg.band]
    zone = f"{sid}|{cfg.radius}"
    cs = [f"{c}|{cfg.radius}" for c in ctrl[sid]]
    return w, zone, cs


def per_shrine(W, s, ctrl, e_all, cfg: Cfg, draws: int = 100_000):
    ev = events(e_all, cfg)
    res, nulls, years = [], {}, []
    for sid in sorted(ev["shrine_id"].unique()):
        n = int(s.loc[sid, "n_days"])
        a, b = post_window(n, cfg)
        w, zone, cs = frame(W, ctrl, sid, cfg)
        cm = w[cs].mean(axis=1, skipna=True).where(w[cs].notna().sum(axis=1) >= 2)
        st = pd.Series(stat_all(w[zone].to_numpy(), cm.to_numpy(), a, b), index=w.index)
        idx = st.index
        mask = np.zeros(len(idx), dtype=bool)
        for t in ALLT[sid]:
            mask |= (idx >= t - pd.Timedelta(days=35)) & (idx <= t + pd.Timedelta(days=n + 10))
        ok = pd.Series(~mask, index=idx) & st.notna()
        ys, season = [], []
        for r in ev[ev["shrine_id"] == sid].itertuples():
            t0 = r.d0
            if t0 not in st.index or np.isnan(st.loc[t0]):
                continue
            cand = [t0 + pd.Timedelta(days=k) for k in list(range(-60, -30)) + list(range(31, 61))]
            cand = [c_ for c_ in cand if c_ in ok.index and ok.loc[c_]]
            if len(cand) < 5:
                continue
            ref = np.nanmean(w[zone].loc[t0 - pd.Timedelta(days=28):t0 - pd.Timedelta(days=8)])
            ys.append({"shrine_id": sid, "ah": int(r.ah), "day0": t0.date(), "stat": float(st.loc[t0]), "ref_mean": ref})
            season.append(st.loc[cand].to_numpy())
        if not ys:
            continue
        y = pd.DataFrame(ys)
        years.append(y)
        obs = y["stat"].mean()
        nulls[sid] = season
        ns = np.mean([RNG.choice(x, size=draws) for x in season], axis=0)
        res.append({"shrine_id": sid, "years": len(y), "mean": obs, "pct_of_ref": 100 * obs / y["ref_mean"].mean(),
                    "positive": int((y["stat"] > 0).sum()), "ref_mean": y["ref_mean"].mean(),
                    "p_season": (1 + np.sum(ns >= obs)) / (1 + draws)})
    R = pd.DataFrame(res)
    if not len(R):
        return R, np.nan, np.nan, np.nan, pd.DataFrame()
    pooled = R["mean"].mean()
    null = np.mean([np.mean([RNG.choice(x, size=draws) for x in nulls[sid]], axis=0) for sid in R["shrine_id"]], axis=0)
    return R, pooled, (1 + np.sum(null >= pooled)) / (1 + draws), float(np.std(null)), pd.concat(years, ignore_index=True)


def stacked(W, s, ctrl, e_all, cfg: Cfg, eventstudy: bool = False):
    ev = events(e_all, cfg)
    ys, Xs, gs, names = [], [], [], None
    for sid in sorted(ev["shrine_id"].unique()):
        n = int(s.loc[sid, "n_days"])
        a, b = post_window(n, cfg)
        w, zone, cs = frame(W, ctrl, sid, cfg)
        taus = np.arange(-35, n + 8)
        for r in ev[ev["shrine_id"] == sid].itertuples():
            dates = [r.d0 + pd.Timedelta(days=int(k)) for k in taus]
            if dates[0] < w.index[0] or dates[-1] > w.index[-1]:
                continue
            Y = w.loc[dates, [zone] + cs].to_numpy().T
            if np.isnan(Y[0]).all() or np.isnan(Y[1:]).all():
                continue
            if eventstudy:
                regs = {f"d{k}": (taus == k) for k in range(-20, 11)}
            else:
                regs = {"pre": (taus >= -7) & (taus < a), "urs": (taus >= a) & (taus <= b), "after": (taus > b) & (taus <= n + 7)}
            names = list(regs)
            obs = ~np.isnan(Y)
            cols = []
            for k in names:
                D = np.zeros_like(Y)
                D[0] = regs[k].astype(float)
                cols.append(demean2(np.where(obs, D, np.nan)))
            m = obs.ravel()
            ys.append(demean2(Y).ravel()[m])
            Xs.append(np.column_stack([c.ravel()[m] for c in cols]))
            gs.append(np.full(m.sum(), sid))
    if not ys:
        return None
    return np.concatenate(ys), np.vstack(Xs), np.concatenate(gs), names


def panel(W, s, ctrl, e, cfg: Cfg, boot: bool):
    st = stacked(W, s, ctrl, e, cfg)
    if st is None:
        return {}
    y, X, g, names = st
    j = names.index("urs")
    G = len(np.unique(g))
    if boot and G >= 2:
        b, se, p_t, p_boot, G = wild_cluster_restricted(y, X, g, j)
    else:
        bb, ss, _ = ols_cr1(y, X, g)
        b, se = bb[j], ss[j]
        p_t = 2 * stats.t.sf(abs(b / se), G - 1) if G >= 2 and se > 0 else np.nan
        p_boot = np.nan
    return {"panel_b": b, "panel_se": se, "panel_p_t": p_t, "panel_p_boot": p_boot, "clusters": G}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    W = load()
    s, ctrl, e = events_table()
    main_cfg = Cfg()
    checks: list[tuple[str, bool]] = []

    R, pooled, p_pooled, null_sd, Y = per_shrine(W, s, ctrl, e, main_cfg)
    pb = panel(W, s, ctrl, e, main_cfg, boot=True)
    R.to_csv(RES / "p3_no2_shrines.csv", index=False)
    Y.to_csv(RES / "p3_no2_years.csv", index=False)
    checks.append(("every shrine has NO2 urs", len(R) == 10))

    # scale: the urban-rural NO2 gap, shrine zone minus its control mean, all days
    gaps = []
    for sid in s.index:
        w, zone, cs = frame(W, ctrl, sid, main_cfg)
        gaps.append({"shrine_id": sid, "shrine_mean": w[zone].mean(), "control_mean": w[cs].mean(axis=1).mean(),
                     "valid_days_share": w[zone].notna().mean()})
    gaps = pd.DataFrame(gaps).assign(gap=lambda d: d["shrine_mean"] - d["control_mean"])

    # event study
    es = stacked(W, s, ctrl, e, main_cfg, eventstudy=True)
    y, X, g, names = es
    keep = [i for i, nme in enumerate(names) if not (-35 <= int(nme[1:]) <= -21)]
    bb, ss, _ = ols_cr1(y, X[:, keep], g)
    ES = pd.DataFrame({"k": [int(names[i][1:]) for i in keep], "b": bb, "se": ss})
    ES.to_csv(RES / "p3_no2_eventstudy.csv", index=False)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.axhline(0, color="#888", lw=0.8)
    ax.axvspan(-0.5, 2.5, color="#e8d9b5", alpha=0.6, label="urs (days 0 to 2 at most shrines)")
    ax.errorbar(ES["k"], ES["b"], yerr=1.96 * ES["se"], fmt="o", ms=3, color="#7a4b1f", ecolor="#c7a77f", capsize=0)
    ax.set_xlabel("days from urs day 0")
    ax.set_ylabel("NO2, umol/m2, shrine minus controls")
    ax.set_title("Tropospheric NO2 at ten shrines around the urs (reference days -35 to -21)")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(RES / "p3_no2_eventstudy.png", dpi=150)

    # robustness
    rows = []
    variants = [main_cfg, replace(main_cfg, band="no2_all", label="no cloud filter"),
                replace(main_cfg, radius="r10", label="10 km zones"),
                replace(main_cfg, shift=-1, label="day 0 - 1"), replace(main_cfg, shift=1, label="day 0 + 1"),
                replace(main_cfg, window="week", label="urs week (-3..n+1)"),
                replace(main_cfg, mode="press", label="conflicts: press governs"),
                replace(main_cfg, mode="drop", label="conflicts: dropped")]
    variants += [replace(main_cfg, drop=sid, label=f"without {sid}") for sid in s.index]
    for v in variants:
        if v.label == "main":
            Rv, pv, ppv, sdv, pbv = R, pooled, p_pooled, null_sd, pb
        else:
            Rv, pv, ppv, sdv, _ = per_shrine(W, s, ctrl, e, v, draws=20_000)
            pbv = panel(W, s, ctrl, e, v, boot=v.label.startswith("conflicts"))
        rows.append({"row": v.label, "shrines": len(Rv), "urs": int(Rv["years"].sum()) if len(Rv) else 0,
                     "pooled_A": pv, "p_RI": ppv, "RI_null_sd": sdv, **pbv})
    D = pd.DataFrame(rows)
    D.to_csv(RES / "p3_no2_robustness.csv", index=False)

    # light against NO2
    p2 = pd.read_csv(RES / "p2_A_shrines.csv")[["shrine_id", "mean"]].rename(columns={"mean": "light_p2"})
    L = R[["shrine_id", "mean", "pct_of_ref"]].rename(columns={"mean": "no2"}).merge(p2, on="shrine_id")
    rho = stats.spearmanr(L["light_p2"], L["no2"]) if len(L) > 4 else None

    lines = ["# Phase 3, Study N: tropospheric NO2 around the urs", "",
             "Sentinel-5P TROPOMI L3 (Earth Engine), cloud_fraction <= 0.3, 5 km zones round the Phase 2 shrines and "
             "controls, umol/m2, mode `auqaf` (the pre specified day 0 rule). Urs from 2018 on.", "",
             "## NA. Per shrine", "",
             md_table(R.drop(columns=[], errors="ignore")), "",
             "## NB. Pooled", "",
             f"Equal weighted mean of shrine means: **{pooled:.3f} umol/m2** (joint season RI p = {p_pooled:.4g}; "
             f"the null's standard deviation, the scale this design can see, is {null_sd:.3f}).", "",
             f"Stacked panel, shrine x urs: **{pb.get('panel_b', np.nan):.3f}** (CR1 se {pb.get('panel_se', np.nan):.3f}; "
             f"t(G-1) p {pb.get('panel_p_t', np.nan):.3f}; wild cluster restricted bootstrap p {pb.get('panel_p_boot', np.nan):.3f}; "
             f"G = {pb.get('clusters', 0)}).", "",
             "Scale: the shrine town against its controls on all days (the urban-rural NO2 gap), and how often a day "
             "has a valid retrieval:", "", md_table(gaps), "",
             f"Median gap {gaps['gap'].median():.3f} umol/m2; median shrine mean {gaps['shrine_mean'].median():.3f}.", "",
             "Event study (reference days -35 to -21) in `p3_no2_eventstudy.csv` and `.png`.", "",
             "## ND. Robustness", "", md_table(D), "",
             "## NL. Light against NO2, across shrines (descriptive)", "", md_table(L), "",
             (f"Spearman rho {rho.statistic:.3f}, p {rho.pvalue:.3f}, n {len(L)}" if rho else "too few"), ""]
    lines += [("PASS " if ok else "FAIL ") + n for n, ok in checks]
    (RES / "p3_no2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if not all(ok for _, ok in checks):
        sys.exit(1)


if __name__ == "__main__":
    main()
