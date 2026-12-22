"""Check 1: reproduce the cloud session's headline numbers from data/sehwan_viirs_daily.csv.

Claimed (7 Nov 2026): core mean over the 12 held years = 1.07; positive in all 12;
11 of 12 above the 97.5th percentile of 4,048 placebo dates; 2020 = 0.34, 2021 = 0.15;
the same moon phase placebo (18th of the other Hijri months) averages -0.02.

Writes results/s01_years.csv, results/s01_moonphase.csv and results/s01.md.
"""

from __future__ import annotations

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *  # noqa: E402,F403

PLACEBO_EXCLUDE = 30  # a placebo day 0 within 30 days of any Urs would share nights with its windows


def placebo_pool(st: pd.Series, events: dict[int, pd.Timestamp]) -> pd.Series:
    m = event_window_mask(st.index, events, PLACEBO_EXCLUDE, PLACEBO_EXCLUDE)
    return st[~m].dropna()


def moonphase_dates(first, last, skip_month: int = 8) -> list[tuple[int, int, pd.Timestamp]]:
    out = []
    for ah in range(1430, 1452):
        for mo in range(1, 13):
            if mo == skip_month:
                continue
            try:
                g = hijri_to_greg(ah, mo, 18)
            except Exception:
                continue
            if g - pd.Timedelta(days=28) >= first and g + pd.Timedelta(days=2) <= last:
                out.append((ah, mo, g))
    return out


def main() -> None:
    w = wide(load_long())
    ev = urs_dates(w.index.min(), w.index.max())
    spec = Spec()
    lines = ["## Check 1: reproduction", ""]

    # reference loop implementation against the vectorised one, on the real dates
    ss = {z: stat_series(w, z, spec) for z in ZONES}
    for z in ZONES:
        loop = np.array([event_stat(w, z, t, spec) for t in ev.values()])
        vec = ss[z].reindex(list(ev.values())).to_numpy()
        assert np.allclose(loop, vec, equal_nan=True), z

    rows = []
    for y, t in ev.items():
        r = {"year": y, "day0": t.date().isoformat(), "held": y not in CANCELLED}
        r["valid_nights_0_2"] = int(w.loc[t : t + pd.Timedelta(days=2), ZONES[0]].notna().sum())
        r["valid_nights_pre"] = int(w.loc[t - pd.Timedelta(days=28) : t - pd.Timedelta(days=8), ZONES[0]].notna().sum())
        for z in ZONES:
            r[SHORT[z]] = float(ss[z].get(t, np.nan))
        rows.append(r)
    yrs = pd.DataFrame(rows)
    yrs.to_csv(OUT / "s01_years.csv", index=False)

    pool = {z: placebo_pool(ss[z], ev) for z in ZONES}
    held = yrs[yrs.held & yrs[SHORT[ZONES[0]]].notna()]
    summ = []
    for z in ZONES:
        v = held[SHORT[z]]
        p975 = pool[z].quantile(0.975)
        summ.append(
            {
                "zone": SHORT[z],
                "held years": len(v),
                "mean": v.mean(),
                "ratio exp(mean)": float(np.exp(v.mean())),
                "positive": int((v > 0).sum()),
                "placebo n": len(pool[z]),
                "placebo p97.5": p975,
                "years above p97.5": int((v > p975).sum()),
                "2020": float(yrs.loc[yrs.year == 2020, SHORT[z]].iloc[0]),
                "2021": float(yrs.loc[yrs.year == 2021, SHORT[z]].iloc[0]),
            }
        )
    summ = pd.DataFrame(summ)

    mp = moonphase_dates(w.index.min(), w.index.max())
    mrows = [{"ah": ah, "month": mo, "day0": g.date().isoformat(), **{SHORT[z]: float(ss[z].get(g, np.nan)) for z in ZONES}} for ah, mo, g in mp]
    mdf = pd.DataFrame(mrows)
    mdf.to_csv(OUT / "s01_moonphase.csv", index=False)

    claimed = pd.DataFrame(
        [
            ["core mean, 12 held years", "1.07", fmt(summ.loc[0, "mean"], 3)],
            ["held years with a value", "12", str(summ.loc[0, "held years"])],
            ["positive", "12 of 12", f"{summ.loc[0, 'positive']} of {summ.loc[0, 'held years']}"],
            ["placebo dates", "4,048", f"{summ.loc[0, 'placebo n']:,} (rule: day 0 more than {PLACEBO_EXCLUDE} days from any Urs)"],
            ["years above placebo p97.5", "11 of 12", f"{summ.loc[0, 'years above p97.5']} of {summ.loc[0, 'held years']}"],
            ["2020", "0.34", fmt(summ.loc[0, "2020"], 2)],
            ["2021", "0.15", fmt(summ.loc[0, "2021"], 2)],
            ["same moon phase placebo mean", "-0.02", f"{fmt(mdf[SHORT[ZONES[0]]].mean(), 3)} (n = {mdf[SHORT[ZONES[0]]].notna().sum()})"],
        ],
        columns=["quantity", "claimed", "reproduced"],
    )
    lines += [md_table(claimed), "", "Per year (statistic by zone; valid nights are core pixels' nights with any valid retrieval):", ""]
    lines += [md_table(yrs, 2), "", "By zone:", "", md_table(summ, 3), ""]
    mm = mdf[[SHORT[z] for z in ZONES]].agg(["mean", "median", "std", "count"]).T.reset_index().rename(columns={"index": "zone"})
    lines += ["Same moon phase placebo (18th of each non Sha'ban Hijri month):", "", md_table(mm, 3), ""]
    (OUT / "s01.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
