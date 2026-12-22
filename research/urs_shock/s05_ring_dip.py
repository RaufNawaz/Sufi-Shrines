"""Check 5: the 3-8 km ring's dip on days -8..-3, moonlight, and Shab e Barat.

Day k is counted in Gregorian days from the 18th of a Hijri month (Umm al-Qura), so
days -8..-3 are the 10th to the 15th: the nights either side of full moon, when the
moon is up at the 01:30 overpass. Shab e Barat (15 Sha'ban) is day -3.

A. Event time profile, days -28..+14, of the ring, the control mean and their
   difference, each relative to its own median of days -28..-8. Sha'ban against the
   same profile around the 18th of every other Hijri month.
B. Lunar irradiance by event day (the DNB_Lunar_Irradiance band; 0.5 = moon down).
C. Regression of log radiance on lunar irradiance bins, year-by-calendar-month fixed
   effects, every night, per zone. Then the Urs statistic and the dip recomputed on
   lunar adjusted radiance.
D. Only nights with the moon down (lunar <= 1), and how many such nights exist on
   each event day.
E. Shab e Barat: each zone's day -3 (15th) in Sha'ban against the 15th of the other
   months, relative to the same pre window.

Writes results/s05.md, results/s05_profiles.csv, results/s05_profile.png.
"""

from __future__ import annotations

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F403
from s04_inference import season_pools  # noqa: E402

KS = list(range(-28, 15))
LUNAR_BINS = [-np.inf, 1, 10, 30, 60, 100, np.inf]


def centres(first, last) -> list[tuple[int, int, pd.Timestamp]]:
    out = []
    for ah in range(1430, 1452):
        for mo in range(1, 13):
            try:
                g = hijri_to_greg(ah, mo, 18)
            except Exception:
                continue
            if g - pd.Timedelta(days=28) >= first and g + pd.Timedelta(days=14) <= last:
                out.append((ah, mo, g))
    return out


def profile(x: pd.Series, t: pd.Timestamp) -> np.ndarray:
    base = np.nanmedian(x.loc[t - pd.Timedelta(days=28) : t - pd.Timedelta(days=8)].to_numpy())
    v = x.reindex([t + pd.Timedelta(days=k) for k in KS]).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.log(v / base)
    return np.where(np.isfinite(r), r, np.nan)  # a zero radiance night is missing, not -inf


def profiles(w: pd.DataFrame, cen) -> pd.DataFrame:
    c = control_series(w, CONTROLS)
    series = {SHORT[z]: w[z] for z in ZONES} | {"control mean": c} | {k: w[k] for k in CONTROLS} | {"lunar": None}
    rows = []
    for ah, mo, t in cen:
        for name, x in series.items():
            if name == "lunar":
                v = w["lunar"].reindex([t + pd.Timedelta(days=k) for k in KS]).to_numpy()
            else:
                v = profile(x, t)
            for k, val in zip(KS, v):
                rows.append({"ah": ah, "month": mo, "t0": t, "k": k, "series": name, "v": val})
    return pd.DataFrame(rows)


def lunar_adjust(w: pd.DataFrame, cols: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """log x = year-month FE + lunar bin effects; return x / exp(bin effect) and the effects."""
    adj = w.copy()
    eff = []
    lb = pd.cut(w["lunar"], LUNAR_BINS, labels=False)
    ym = w.index.to_period("M").astype(str)
    for col in cols:
        y = np.log(w[col].where(w[col] > 0))
        df = pd.DataFrame({"y": y, "bin": lb, "ym": ym}).dropna()
        # within year-month demeaning, then OLS on bin dummies (bin 0 = moon down is the base)
        D = pd.get_dummies(df["bin"].astype(int), prefix="b", drop_first=True).astype(float)
        Z = pd.concat([df[["y"]], D], axis=1)
        Zd = Z - Z.groupby(df["ym"]).transform("mean")
        beta, *_ = np.linalg.lstsq(Zd[D.columns].to_numpy(), Zd["y"].to_numpy(), rcond=None)
        b = dict(zip([int(c.split("_")[1]) for c in D.columns], beta))
        b[0] = 0.0
        shift = lb.map(b)
        adj[col] = w[col] / np.exp(shift.fillna(0.0))
        for k_, v in sorted(b.items()):
            eff.append({"series": col, "lunar bin": f"{LUNAR_BINS[k_]}..{LUNAR_BINS[k_ + 1]}", "log effect": v})
    return adj, pd.DataFrame(eff)


def main() -> None:
    d = load_long()
    w = wide(d)
    lun = wide(d, "lunar")
    w["lunar"] = lun[ZONES[0]].fillna(lun.mean(axis=1))
    cen = centres(w.index.min(), w.index.max())
    P = profiles(w, cen)
    P["shaban"] = P["month"] == 8
    held_t0 = {t for ah, mo, t in cen if mo == 8 and t.year not in CANCELLED}
    P["group"] = np.where(P["t0"].isin(held_t0), "Sha'ban, held", np.where(P["shaban"], "Sha'ban, cancelled", "other months"))
    prof = P.groupby(["group", "series", "k"])["v"].mean().unstack("k")
    prof.to_csv(OUT / "s05_profiles.csv")
    lines = ["## Check 5: the 3-8 km ring's dip", ""]

    # A. the dip: Sha'ban against other months, days -8..-3
    def window_mean(g, s, a, b):
        return float(prof.loc[(g, s), a:b].mean())

    rows = []
    for s in ["core 0 to 1 km", "ring 1 to 3 km", "ring 3 to 8 km", "control mean"] + CONTROLS:
        rows.append(
            {
                "series": s,
                "Sha'ban held, days -8..-3": window_mean("Sha'ban, held", s, -8, -3),
                "other months, days -8..-3": window_mean("other months", s, -8, -3),
                "Sha'ban held, days 0..2": window_mean("Sha'ban, held", s, 0, 2),
                "other months, days 0..2": window_mean("other months", s, 0, 2),
            }
        )
    A = pd.DataFrame(rows)
    A["dip minus other months"] = A["Sha'ban held, days -8..-3"] - A["other months, days -8..-3"]
    lines += ["A. Mean log radiance relative to each event's own median of days -28..-8 (Sha'ban: 12 held Urs years; other months: the 18th of every other Hijri month):", "", md_table(A, 3), ""]

    # B. lunar by event day
    lk = P[(P.series == "lunar")].groupby("k")["v"].mean()
    B = pd.DataFrame({"k": list(lk.index), "mean lunar irradiance": lk.values, "share of nights moon down (<=1)": P[P.series == "lunar"].groupby("k")["v"].apply(lambda s: float(np.mean(s <= 1))).values})
    sel = B[B.k.isin([-28, -24, -20, -16, -12, -10, -8, -6, -4, -3, -2, 0, 1, 2, 4, 8, 12])]
    lines += ["B. Lunar irradiance by event day (all months):", "", md_table(sel, 2), ""]

    # C. lunar regression and adjusted statistic
    cols = ZONES + CONTROLS
    wa, eff = lunar_adjust(w, cols)
    effw = eff.pivot(index="lunar bin", columns="series", values="log effect")
    effw = effw.reindex([f"{LUNAR_BINS[i]}..{LUNAR_BINS[i + 1]}" for i in range(len(LUNAR_BINS) - 1)])
    effw = effw.rename(columns=SHORT).reset_index()
    lines += ["C. Effect of lunar irradiance on log radiance (base: moon down, lunar <= 1), year-by-month fixed effects, all nights:", "", md_table(effw, 3), ""]
    ev = urs_dates(w.index.min(), w.index.max())
    rows = []
    for lab, ww in [("raw", w), ("lunar adjusted", wa)]:
        Pa = profiles(ww, cen) if lab != "raw" else P
        Pa = Pa.assign(group=np.where(Pa["t0"].isin(held_t0), "held", np.where(Pa["month"] == 8, "cancelled", "other")))
        for z in ZONES:
            st = stat_series(ww, z, Spec())
            held = pd.Series({y: st.get(t, np.nan) for y, t in ev.items() if y not in CANCELLED}).dropna()
            moon = st.reindex([t for _, mo, t in cen if mo != 8]).dropna()
            pools = season_pools(st, ev)
            draws = np.column_stack([np.random.default_rng(1).choice(pools[y], 50_000) for y in held.index]).mean(axis=1)
            pr = Pa[(Pa.series == SHORT[z]) & (Pa.group == "held")].groupby("k")["v"].mean()
            pc = Pa[(Pa.series == "control mean") & (Pa.group == "held")].groupby("k")["v"].mean()
            rows.append(
                {
                    "radiance": lab,
                    "zone": SHORT[z],
                    "Urs stat mean": held.mean(),
                    "moon placebo mean": moon.mean(),
                    "season RI p": (1 + np.sum(draws >= held.mean())) / (1 + len(draws)),
                    "zone minus control, days -8..-3": float((pr - pc).loc[-8:-3].mean()),
                }
            )
    Cst = pd.DataFrame(rows)
    lines += ["Urs statistic and the dip on raw and lunar adjusted radiance:", "", md_table(Cst, 3), ""]

    # D. moon down nights only
    wm = w.copy()
    for col in cols:
        wm.loc[wm["lunar"] > 1, col] = np.nan
    Pm = profiles(wm, cen)
    Pm = Pm[Pm.t0.isin(held_t0)]
    cnt = Pm[Pm.series == "ring 3 to 8 km"].groupby("k")["v"].apply(lambda s: int(s.notna().sum()))
    Dm = pd.DataFrame({"k": cnt.index, "Urs years with a moon down valid night (ring 3-8)": cnt.values})
    lines += ["D. Moon down nights only: how many of the 12 held Urs years have a valid moon down night on each event day:", "", md_table(Dm[Dm.k.isin([-20, -14, -10, -9, -8, -6, -4, -3, -2, -1, 0, 1, 2, 4, 6, 8])]), ""]

    # E. Shab e Barat: day -3 in Sha'ban against day -3 in other months, for every year incl. cancelled
    rows = []
    sb = P[(P.k == -3)]
    for s in ["control mean"] + CONTROLS + ["core 0 to 1 km", "ring 1 to 3 km", "ring 3 to 8 km"]:
        a = sb[(sb.series == s) & sb.shaban]["v"].replace([np.inf, -np.inf], np.nan).dropna()
        b = sb[(sb.series == s) & ~sb.shaban]["v"].replace([np.inf, -np.inf], np.nan).dropna()
        rows.append({"series": s, "15 Sha'ban mean": a.mean(), "n": len(a), "15th, other months mean": b.mean(), "n other": len(b), "difference": a.mean() - b.mean(), "Welch p": float(__import__("scipy.stats", fromlist=["ttest_ind"]).ttest_ind(a, b, equal_var=False).pvalue) if len(a) > 2 else np.nan})
    E = pd.DataFrame(rows)
    lines += ["E. Shab e Barat (15 Sha'ban, day -3), log radiance relative to days -28..-8, against the 15th of the other months (all years):", "", md_table(E, 3), ""]

    # figure
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=False)
    for ax, s in zip(axes, ["ring 3 to 8 km", "control mean"]):
        for g, c in [("Sha'ban, held", "#b4451f"), ("other months", "#3b6ea5")]:
            y = prof.loc[(g, s)]
            ax.plot(y.index, y.values, color=c, label=g)
        ax.axvspan(-8, -3, color="0.85", zorder=0)
        ax.axvline(0, color="0.3", lw=0.8)
        ax.set_title(s)
        ax.set_xlabel("days from the 18th of the Hijri month")
    axes[0].set_ylabel("log radiance relative to median of days -28..-8")
    ax2 = axes[0].twinx()
    ax2.plot(lk.index, lk.values, color="0.5", ls=":", label="lunar irradiance")
    ax2.set_ylabel("lunar irradiance (dotted)")
    axes[0].legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "s05_profile.png", dpi=130)

    (OUT / "s05.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
