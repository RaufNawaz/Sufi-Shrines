"""Check 6: does the growth in the effect from 2013 to 2025 track attendance, or is it
just as consistent with more lighting?

Night lights alone cannot tell crowds from lamps. This script lays out every
signature the light data can offer, and joins reported attendance from
inputs/press_sehwan_urs.csv when that file exists:

A. Per year: the statistic, the pre window level (baseline), the Urs level, the
   absolute increment, the 1-3 km ring relative to the core (footprint), the share of
   core and ring pixels flagged "ephemeral" on Urs nights, and how many days the
   brightening lasts (days -5..+7 above the pre median by more than 0.5 log points).
B. Trends against the year, with the Urs day of year beside them, because a Hijri
   date moves about 11 days earlier each year: over 2013..2026 year and season are
   almost the same variable.
C. Reported attendance by year, if the press file has it.

Writes results/s06.md, results/s06_years.csv, results/s06_growth.png.
"""

from __future__ import annotations

import re
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from common import *  # noqa: E402,F403
from s04_inference import season_pools  # noqa: E402
from scipy import stats as sps  # noqa: E402


def main() -> None:
    w = wide(load_long())
    ev = urs_dates(w.index.min(), w.index.max())
    spec = Spec()
    core, ring = ZONES[0], ZONES[1]
    st_core, st_ring = stat_series(w, core, spec), stat_series(w, ring, spec)
    pools = season_pools(st_core, ev)
    d2 = pd.read_csv(V2, parse_dates=["date"]).set_index(["name", "date"])
    rows = []
    for y, t in ev.items():
        pre = w.loc[t - pd.Timedelta(days=28) : t - pd.Timedelta(days=8), core]
        post = w.loc[t : t + pd.Timedelta(days=2), core]
        base = np.nanmedian(pre)
        lvl = np.nanmean(post) if post.notna().any() else np.nan
        span = w.loc[t - pd.Timedelta(days=5) : t + pd.Timedelta(days=7), core]
        lit = np.log(span / base) > 0.5
        eph_c = d2.loc[("orig_core_0_1km", slice(t, t + pd.Timedelta(days=2))), "sh_q1"].mean()
        eph_r = d2.loc[("orig_ring_1_3km", slice(t, t + pd.Timedelta(days=2))), "sh_q1"].mean()
        rows.append(
            {
                "year": y,
                "held": y not in CANCELLED,
                "day0": t.date().isoformat(),
                "day of year": t.dayofyear,
                "stat core": st_core.get(t, np.nan),
                "excess over season median": st_core.get(t, np.nan) - np.median(pools[y]),
                "stat ring 1-3": st_ring.get(t, np.nan),
                "baseline core (nW)": base,
                "Urs level core (nW)": lvl,
                "increment (nW)": lvl - base,
                "ring minus core": st_ring.get(t, np.nan) - st_core.get(t, np.nan),
                "ephemeral share core": eph_c,
                "ephemeral share ring": eph_r,
                "nights lit of valid (-5..+7)": f"{int(lit.sum())}/{int(span.notna().sum())}",
            }
        )
    Y = pd.DataFrame(rows)
    Y.to_csv(OUT / "s06_years.csv", index=False)
    lines = ["## Check 6: growth in the effect", "", "A. Per Urs year (core = 0-1 km; levels in nW/cm2/sr; ephemeral = Mandatory_Quality_Flag 1):", "", md_table(Y, 2), ""]

    H = Y[Y.held & (Y.year >= 2013) & Y["stat core"].notna()]
    rows = []
    for col in ["stat core", "excess over season median", "stat ring 1-3", "baseline core (nW)", "Urs level core (nW)", "increment (nW)", "ring minus core", "ephemeral share core", "ephemeral share ring"]:
        v = H[[col, "year", "day of year"]].dropna()
        lr = sps.linregress(v["year"], v[col])
        rho, p = sps.spearmanr(v["year"], v[col])
        rows.append({"series": col, "n": len(v), "slope per year": lr.slope, "OLS p": lr.pvalue, "Spearman rho": rho, "Spearman p": p})
    T = pd.DataFrame(rows)
    rr = sps.pearsonr(H["year"], H["day of year"])
    lines += [
        "B. Trends over the held years 2013..2026 (2012 has no valid Urs night):",
        "",
        md_table(T, 3),
        "",
        f"Correlation between the year and the Urs day of year over these years: r = {rr[0]:.3f}. Any trend in the year is equally a trend in the season (June 2013 to February 2026), and one shrine cannot separate them; it would take some 33 years for the Urs to cycle the solar year once.",
        "",
    ]

    press = HERE / "inputs" / "press_sehwan_urs.csv"
    if press.exists():
        p = pd.read_csv(press)
        att = p[p["item"].astype(str).str.strip() == "attendance"].copy()
        if len(att):
            att = att[["year", "value", "quote", "publisher", "url"]]
            lines += ["C. Reported attendance (inputs/press_sehwan_urs.csv; UNVERIFIED beyond the cited article):", "", md_table(att), ""]

            def to_millions(s: str) -> float:
                s = str(s).lower().replace(",", "")
                # only a figure stated in millions, lakh or crore counts: bare numbers in this file are
                # tents, buses or a town population, not attendance
                m = re.search(r"(\d+(?:\.\d+)?)\s*(million|lakh|crore)", s)
                if not m:
                    return np.nan
                x, unit = float(m.group(1)), m.group(2)
                return x if unit == "million" else x / 10 if unit == "lakh" else x * 10

            att["millions"] = att["value"].map(to_millions)
            am = att.groupby("year")["millions"].median().dropna()
            j = H.set_index("year").join(am.rename("attendance (m)"), how="inner").dropna(subset=["attendance (m)"])
            if len(j) >= 4:
                rho, pv = sps.spearmanr(j["attendance (m)"], j["stat core"])
                lines += [f"Spearman correlation of reported attendance (median of reports, millions) with the core statistic over {len(j)} years: rho = {rho:.2f}, p = {pv:.2f}.", ""]
            else:
                lines += [f"Only {len(j)} held years have a numeric attendance figure; too few to correlate.", ""]
            att.to_csv(OUT / "s06_attendance.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    axes[0].plot(Y.year, Y["stat core"], "o-", color="#b4451f", label="core")
    axes[0].plot(Y.year, Y["stat ring 1-3"], "s--", color="#3b6ea5", label="ring 1-3 km")
    for yy in CANCELLED:
        axes[0].axvspan(yy - 0.4, yy + 0.4, color="0.9")
    axes[0].set_title("Urs statistic (log ratio, zone minus control)")
    axes[0].legend(fontsize=8)
    axes[1].plot(Y.year, Y["baseline core (nW)"], "o-", color="0.4", label="baseline (pre median)")
    axes[1].plot(Y.year, Y["Urs level core (nW)"], "o-", color="#b4451f", label="Urs nights mean")
    axes[1].set_title("core radiance, nW/cm2/sr")
    axes[1].legend(fontsize=8)
    axes[2].plot(Y.year, Y["day of year"], "o-", color="0.3")
    axes[2].set_title("Urs day of year")
    fig.tight_layout()
    fig.savefig(OUT / "s06_growth.png", dpi=130)

    (OUT / "s06.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
