"""Check 3: robustness of the headline statistic.

Each row changes one thing against the baseline (cloud export, mean of days 0..2
over the median of days -28..-8, control = daily mean of four towns, >= 1 valid night):

  day 0 shifted by -1 and +1;  quality flag 0 only (fresh extraction);  gap filled
  ntl_gf;  each control dropped in turn;  median instead of mean in days 0..2;
  years with fewer than 2 valid nights in days 0..2 excluded;  rings on the
  archive's shrine pin (fresh extraction);  day 0 at the press start date
  (inputs/press_sehwan_urs.csv), with and without flag 1.

For every row the placebo pool is recomputed under the same specification (day 0
more than 30 days from any Urs), and so is the same moon phase placebo.

Writes results/s03_robustness.csv, results/s03_years.csv and results/s03.md.
"""

from __future__ import annotations

import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *  # noqa: E402,F403
from s01_reproduce import PLACEBO_EXCLUDE, moonphase_dates  # noqa: E402


def run(label: str, w: pd.DataFrame, spec: Spec, shift: int = 0, zones=ZONES, events: dict | None = None) -> tuple[list[dict], list[dict]]:
    ev = urs_dates(w.index.min() + pd.Timedelta(days=2), w.index.max() - pd.Timedelta(days=2))
    if events is not None:  # e.g. press dated day 0; the placebo pool excludes around these dates instead
        ev = {y: t for y, t in events.items() if y in ev}
    ev_s = {y: t + pd.Timedelta(days=shift) for y, t in ev.items()}
    mp = [g + pd.Timedelta(days=shift) for _, _, g in moonphase_dates(w.index.min() + pd.Timedelta(days=2), w.index.max() - pd.Timedelta(days=2))]
    rows, yrows = [], []
    for z in zones:
        st = stat_series(w, z, spec)
        vals = {y: st.get(t, np.nan) for y, t in ev_s.items()}
        held = pd.Series({y: v for y, v in vals.items() if y not in CANCELLED}).dropna()
        pool = st[~event_window_mask(st.index, ev_s, PLACEBO_EXCLUDE, PLACEBO_EXCLUDE)].dropna()
        p975 = pool.quantile(0.975)
        moon = st.reindex(mp).dropna()
        rows.append(
            {
                "spec": label,
                "zone": SHORT[z],
                "years": len(held),
                "mean": held.mean(),
                "min": held.min(),
                "positive": int((held > 0).sum()),
                "above p97.5": int((held > p975).sum()),
                "placebo p97.5": p975,
                "moon placebo mean": moon.mean(),
                "mean minus moon": held.mean() - moon.mean(),
                "2020": vals.get(2020, np.nan),
                "2021": vals.get(2021, np.nan),
            }
        )
        for y, v in vals.items():
            yrows.append({"spec": label, "zone": SHORT[z], "year": y, "stat": v})
    return rows, yrows


def main() -> None:
    v1 = wide(load_long(), "ntl")
    v1_gf = wide(load_long(), "ntl_gf")
    v2_q01 = load_v2_wide("ntl_q01", "orig")
    v2_q0 = load_v2_wide("ntl_q0", "orig")
    v2_pin = load_v2_wide("ntl_q01", "pin")
    v2_pin_q0 = load_v2_wide("ntl_q0", "pin")

    specs = [
        ("baseline (cloud export)", v1, Spec(), 0),
        ("day 0 shifted -1", v1, Spec(), -1),
        ("day 0 shifted +1", v1, Spec(), +1),
        ("fresh extraction, flags 0 and 1", v2_q01, Spec(), 0),
        ("fresh extraction, flag 0 only", v2_q0, Spec(), 0),
        ("gap filled ntl_gf", v1_gf, Spec(), 0),
        ("median of days 0..2", v1, Spec(post_agg="median"), 0),
        ("years with >= 2 valid nights", v1, Spec(min_post_valid=2), 0),
        ("rings on archive pin", v2_pin, Spec(), 0),
        ("rings on archive pin, flag 0 only", v2_pin_q0, Spec(), 0),
    ]
    for c in CONTROLS:
        specs.append((f"drop {c.split('_')[1]}", v1, Spec(controls=[x for x in CONTROLS if x != c]), 0))
    specs.append(("controls: mean of each town's log ratio", v1, Spec(control_mode="mean_of_rels"), 0))

    rows, yrows = [], []
    for label, w, spec, shift in specs:
        r, yr = run(label, w, spec, shift)
        rows += r
        yrows += yr
    if (HERE / "inputs" / "press_sehwan_urs.csv").exists():
        for label, w in [("day 0 = press start date", v1), ("day 0 = press start date, flag 0 only", v2_q0)]:
            r, yr = run(label, w, Spec(), 0, events=press_day0())
            rows += r
            yrows += yr
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "s03_robustness.csv", index=False)
    yd = pd.DataFrame(yrows)
    yd.to_csv(OUT / "s03_years.csv", index=False)

    # ephemeral flag: how much of the Urs signal sits on pixels the algorithm calls ephemeral
    d2 = pd.read_csv(V2, parse_dates=["date"])
    ev = urs_dates(d2.date.min(), d2.date.max())
    k = []
    for y, t in ev.items():
        for off in range(-28, 15):
            k.append({"date": t + pd.Timedelta(days=off), "k": off, "year": y})
    kk = pd.DataFrame(k)
    m = d2.merge(kk, on="date")
    m["win"] = np.select([m.k.between(-28, -8), m.k.between(0, 2)], ["pre -28..-8", "Urs 0..2"], "other")
    eph = m[m.win != "other"].groupby(["name", "win"])[["sh_q0", "sh_q1", "sh_q2", "sh_q255"]].mean().reset_index()
    eph = eph[eph.name.str.startswith("orig") | eph.name.str.startswith("gn")]
    eph.to_csv(OUT / "s03_flags.csv", index=False)

    lines = ["## Check 3: robustness", ""]
    for z in ZONES:
        sub = df[df.zone == SHORT[z]].drop(columns=["zone"])
        lines += [f"### {SHORT[z]}", "", md_table(sub, 3), ""]
    lines += ["Share of zone pixels by quality flag, averaged over Urs years (fresh extraction):", "", md_table(eph, 3), ""]
    (OUT / "s03.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
