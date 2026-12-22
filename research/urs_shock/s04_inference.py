"""Check 4: inference with one treated unit.

A. Season restricted randomisation inference. For each Urs year, the placebo pool is
   every day 0 within +/-60 days of that year's Urs, excluding days within 30 of it
   (whose windows would share nights with the real one): offsets 31..60 either side.
   Per year p = (1 + #placebos >= observed) / (1 + #placebos). The pooled test
   statistic is the mean over held years; its null draws one placebo per year from
   each year's own pool (200,000 draws).
B. Same moon phase randomisation inference: the null pool is the 18th of every other
   Hijri month (moonlight at the overpass is then the same as on 18 Sha'ban). Mean
   over 12 draws without replacement, 200,000 draws.
C. Exact sign test on the year level excess over each year's own season placebo
   median (under the null each year is above its median with probability 1/2).
D. Wild cluster bootstrap, clusters = Urs years. Daily panel of
   log(zone) - log(control) on days -28..-8 and 0..2, year fixed effects, a dummy for
   days 0..2. Restricted (null imposed) wild cluster bootstrap with Webb six point
   weights, 99,999 draws, plus CR1 and the t(G-1) reference.

Writes results/s04.md, results/s04_years.csv.
"""

from __future__ import annotations

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *  # noqa: E402,F403
from s01_reproduce import moonphase_dates  # noqa: E402
from scipy import stats as sps  # noqa: E402

RNG = np.random.default_rng(20261107)
NDRAW = 200_000


def season_pools(st: pd.Series, ev: dict[int, pd.Timestamp], lo: int = 31, hi: int = 60) -> dict[int, np.ndarray]:
    out = {}
    for y, t in ev.items():
        offs = [o for o in range(-hi, hi + 1) if abs(o) >= lo]
        out[y] = st.reindex([t + pd.Timedelta(days=o) for o in offs]).dropna().to_numpy()
    return out


def webb_weights(n: int, size: int) -> np.ndarray:
    vals = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
    return RNG.choice(vals, size=(size, n))


def wild_cluster(df: pd.DataFrame, B: int = 99_999) -> dict:
    """y on post dummy with cluster (year) fixed effects; WCR bootstrap of the t statistic."""
    g = df["year"].to_numpy()
    y = df["y"].to_numpy(float)
    x = df["post"].to_numpy(float)
    # within transformation by year
    yd = y - pd.Series(y).groupby(g).transform("mean").to_numpy()
    xd = x - pd.Series(x).groupby(g).transform("mean").to_numpy()
    groups = np.unique(g)
    G = len(groups)
    idx = [np.where(g == k)[0] for k in groups]

    def tstat(yv):
        b = (xd @ yv) / (xd @ xd)
        u = yv - b * xd
        s = np.array([xd[i] @ u[i] for i in idx])
        n, k = len(yv), 1 + G
        cr1 = (G / (G - 1)) * ((n - 1) / (n - k))
        se = np.sqrt(cr1 * (s @ s)) / (xd @ xd)
        return b, se, b / se

    b, se, t = tstat(yd)
    # restricted residuals: under H0 b = 0 the fitted demeaned model is zero
    u0 = yd.copy()
    W = webb_weights(G, B)
    ts = np.empty(B)
    for j in range(B):
        wv = np.empty_like(u0)
        for gi, i in enumerate(idx):
            wv[i] = W[j, gi]
        ts[j] = tstat(u0 * wv)[2]
    p_boot = (1 + np.sum(np.abs(ts) >= abs(t))) / (B + 1)
    p_t = 2 * sps.t.sf(abs(t), G - 1)
    return {"b": b, "se_cr1": se, "t": t, "G": G, "p_t(G-1)": p_t, "p_wcr_webb": p_boot, "ratio exp(b)": float(np.exp(b))}


def daily_panel(w: pd.DataFrame, zone: str, ev: dict[int, pd.Timestamp]) -> pd.DataFrame:
    c = control_series(w, CONTROLS)
    rows = []
    for y, t in ev.items():
        for k in list(range(-28, -7)) + [0, 1, 2]:
            dte = t + pd.Timedelta(days=k)
            z, cc = w[zone].get(dte, np.nan), c.get(dte, np.nan)
            if z > 0 and cc > 0:
                rows.append({"year": y, "k": k, "post": int(k >= 0), "y": np.log(z) - np.log(cc)})
    df = pd.DataFrame(rows)
    # drop years with no post night (no within-year contrast)
    ok = df.groupby("year")["post"].transform("max") == 1
    return df[ok]


def main() -> None:
    w = wide(load_long())
    ev_all = urs_dates(w.index.min(), w.index.max())
    spec = Spec()
    lines = ["## Check 4: inference", ""]
    summary, yrows = [], []
    for z in ZONES:
        st = stat_series(w, z, spec)
        obs = {y: st.get(t, np.nan) for y, t in ev_all.items()}
        held = {y: v for y, v in obs.items() if y not in CANCELLED and not np.isnan(v)}
        pools = season_pools(st, ev_all)
        # A. per year and pooled
        for y, v in obs.items():
            p = pools[y]
            yrows.append(
                {
                    "zone": SHORT[z],
                    "year": y,
                    "stat": v,
                    "season placebos": len(p),
                    "placebo median": float(np.median(p)) if len(p) else np.nan,
                    "p (season RI)": (1 + np.sum(p >= v)) / (1 + len(p)) if not np.isnan(v) else np.nan,
                }
            )
        ys = sorted(held)
        draws = np.column_stack([RNG.choice(pools[y], NDRAW) for y in ys]).mean(axis=1)
        obs_mean = np.mean([held[y] for y in ys])
        p_season = (1 + np.sum(draws >= obs_mean)) / (1 + NDRAW)
        # B. same moon phase pool
        mp = [g for _, _, g in moonphase_dates(w.index.min(), w.index.max())]
        mpool = st.reindex(mp).dropna().to_numpy()
        md = np.array([RNG.choice(mpool, len(ys), replace=False).mean() for _ in range(NDRAW // 4)])
        p_moon = (1 + np.sum(md >= obs_mean)) / (1 + len(md))
        # C. sign test on excess over own season median
        exc = np.array([held[y] - np.median(pools[y]) for y in ys])
        npos = int(np.sum(exc > 0))
        p_sign = sps.binomtest(npos, len(exc), 0.5, alternative="greater").pvalue
        # D. wild cluster bootstrap
        heldev = {y: ev_all[y] for y in ys}
        wc = wild_cluster(daily_panel(w, z, heldev))
        summary.append(
            {
                "zone": SHORT[z],
                "years": len(ys),
                "mean stat": obs_mean,
                "A: season RI p (pooled mean)": p_season,
                "A: null mean": draws.mean(),
                "A: years p<0.05": int(sum(1 for r in yrows if r["zone"] == SHORT[z] and r["year"] in held and r["p (season RI)"] < 0.05)),
                "A: smallest attainable p per year": 1 / 61,
                "B: moon phase RI p": p_moon,
                "B: null mean": md.mean(),
                "C: years above own season median": f"{npos} of {len(exc)}",
                "C: sign test p": p_sign,
                "D: b (log points)": wc["b"],
                "D: CR1 se": wc["se_cr1"],
                "D: p, t(G-1)": wc["p_t(G-1)"],
                "D: p, WCR Webb": wc["p_wcr_webb"],
            }
        )
    def pfmt(v):
        return f"{v:.2g}" if isinstance(v, (float, np.floating)) and v < 0.001 else v

    s = pd.DataFrame(summary).set_index("zone")
    for col in s.columns:
        if " p" in col or col.endswith("p"):
            s[col] = s[col].map(lambda v: pfmt(v) if not isinstance(v, str) else v).astype(object)
    s = s.T.reset_index().rename(columns={"index": "test"})
    yd = pd.DataFrame(yrows)
    yd["year"] = yd["year"].astype(int).astype(str)
    yd["season placebos"] = yd["season placebos"].astype(int).astype(str)
    yd.to_csv(OUT / "s04_years.csv", index=False)

    # E. decomposition: how much of the difference is Sehwan brightening and how much
    # the control towns dimming? Each series' own log ratio, season restricted RI.
    dec = []
    for name, x in [(SHORT[z], w[z]) for z in ZONES] + [("control mean", control_series(w, CONTROLS))] + [(c, w[c]) for c in CONTROLS]:
        r = rel_series(x, spec)
        held = {y: r.get(t, np.nan) for y, t in ev_all.items() if y not in CANCELLED}
        held = {y: v for y, v in held.items() if not np.isnan(v)}
        pools = season_pools(r, ev_all)
        ys = sorted(held)
        draws = np.column_stack([RNG.choice(pools[y], NDRAW // 4) for y in ys]).mean(axis=1)
        om = float(np.mean([held[y] for y in ys]))
        dec.append(
            {
                "series": name,
                "years": len(ys),
                "own log ratio, mean": om,
                "season null mean": draws.mean(),
                "excess over null": om - draws.mean(),
                "p upper (brighter)": (1 + np.sum(draws >= om)) / (1 + len(draws)),
                "p lower (darker)": (1 + np.sum(draws <= om)) / (1 + len(draws)),
            }
        )
    dec = pd.DataFrame(dec)
    dec.to_csv(OUT / "s04_decomposition.csv", index=False)
    lines += ["E. Each series on its own (no differencing): log(mean days 0..2 / median days -28..-8), against its own season restricted null:", "", md_table(dec, 3), ""]
    lines[2:2] = [md_table(s, 4), "", "Per year, season restricted RI (core):", "", md_table(yd[yd.zone == SHORT[ZONES[0]]].drop(columns="zone"), 3), ""]
    (OUT / "s04.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
