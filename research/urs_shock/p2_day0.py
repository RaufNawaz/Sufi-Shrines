"""Phase 2: day 0 per shrine and urs, from sourced dates only (decision 3).

Base rule (PHASE2_PLAN.md):
  1. press: start dates in inputs/press_phase2_*.csv (Sehwan: common.press_day0(), the
     rule Phase 1 verified on inputs/press_sehwan_urs.csv), matched to the Hijri year whose
     Auqaf date (Umm al-Qura) lies within 3 days (15 in the plan; deviation 1). Several sources: the modal date; a tie
     goes to the earlier date and is flagged.
  2. pk_calendar: the Auqaf Hijri day counted from the first of the month as announced in
     Pakistan (inputs/pk_month_starts_*.csv); modal pk_day1 where sources differ.
  3. neither: no event.
Umm al-Qura (hijridate) only matches press reports to Hijri years and anchors placebo
dates; it never dates an event.

Where press and the Auqaf calendar disagree (inputs/p2_date_conflicts.csv, found
7 Nov 2026 and put to Rauf in the chat), three event sets are written:
  auqaf  the Auqaf calendar governs: the base rule as pre specified (press reports far
         from the Auqaf date are simply unmatched).
  press  the press governs: for a shrine whose press dates contradict the Auqaf date, the
         press start dates themselves are the events; for one whose press states another
         Hijri day, the base rule on that day; a shrine whose attribution is in doubt is
         left out.
  drop   every shrine in the conflicts file is left out.
Shrines not in the conflicts file are identical in all three.

Writes inputs/p2_events.csv (one row per mode and event), inputs/p2_press_clusters.csv,
results/p2_day0.md. Exits 1 on a failed check.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
from hijridate import Gregorian, Hijri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import md_table, press_day0  # noqa: E402

FIRST, LAST = pd.Timestamp("2012-01-19"), pd.Timestamp("2026-11-02")
PRE, POST = 35, 10
MATCH_DAYS = 3  # was 15 in PHASE2_PLAN.md; see its Deviations section
CLUSTER_DAYS = 5
ISO = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})")


def uq(ah: int, month: int, day: int) -> pd.Timestamp | None:
    try:
        g = Hijri(ah, month, day).to_gregorian()
    except Exception:
        return None
    return pd.Timestamp(g.year, g.month, g.day)


def to_hijri(t: pd.Timestamp) -> tuple[int, int, int]:
    h = Gregorian(t.year, t.month, t.day).to_hijri()
    return h.year, h.month, h.day


def modal(dates):
    if not dates:
        return None, 0, 0, False
    s = pd.Series(dates).value_counts()
    top = s[s == s.max()].index.sort_values()
    return top[0], len(dates), s.size, len(top) > 1


def load_glob(pattern: str) -> pd.DataFrame:
    fs = sorted((HERE / "inputs").glob(pattern))
    if not fs:
        return pd.DataFrame()
    return pd.concat([pd.read_csv(f, dtype=str).assign(_file=f.name) for f in fs], ignore_index=True)


def in_record(t: pd.Timestamp) -> bool:
    return t - pd.Timedelta(days=PRE) >= FIRST and t + pd.Timedelta(days=POST) <= LAST


def main() -> None:
    sample = pd.read_csv(HERE / "inputs" / "p2_sample.csv")
    sample = sample[sample["stratum"] == "town"].set_index("shrine_id")
    press = load_glob("press_phase2_*.csv")
    pk = load_glob("pk_month_starts_*.csv")
    conf = pd.read_csv(HERE / "inputs" / "p2_date_conflicts.csv", dtype=str).set_index("shrine_id")
    checks: list[tuple[str, bool, str]] = []

    pstart: dict[str, list[pd.Timestamp]] = {}
    held: dict[tuple[str, int], str] = {}
    for r in press.itertuples() if len(press) else []:
        if r.item == "start_date":
            m = ISO.match(str(r.value))
            if m:
                pstart.setdefault(r.shrine_id, []).append(pd.Timestamp(m.group(1)))
        elif r.item == "held_status":
            v = str(r.value).strip().lower().split()[0] if str(r.value).strip() else ""
            k = (r.shrine_id, int(r.year))
            if v in {"cancelled", "curtailed"} or k not in held:
                held[k] = v
    pstart.setdefault("SD-27", []).extend(press_day0().values())
    for y in (2020, 2021):  # Phase 1: common.CANCELLED, from the Sehwan press file
        held[("SD-27", y)] = "cancelled"

    pkd: dict[tuple[int, int], list[pd.Timestamp]] = {}
    for r in pk.itertuples() if len(pk) else []:
        if isinstance(r.pk_day1, str) and ISO.match(r.pk_day1):
            pkd.setdefault((int(r.ah_year), int(r.month)), []).append(pd.Timestamp(r.pk_day1.strip()))

    # press clusters: start dates within 5 days of each other are one event
    clusters = []
    for sid, ds in pstart.items():
        ds = sorted(ds)
        cur = [ds[0]]
        for d_ in ds[1:]:
            if (d_ - cur[-1]).days <= CLUSTER_DAYS:
                cur.append(d_)
            else:
                clusters.append((sid, cur))
                cur = [d_]
        clusters.append((sid, cur))
    C = []
    for sid, ds in clusters:
        d0, n, nd, tie = modal(ds)
        C.append({"shrine_id": sid, "press_day0": d0, "n_sources": n, "n_distinct": nd, "tie": tie})
    C = pd.DataFrame(C)

    def base_events(sid: str, month: int, day_start: int, n_days: int, source_tag: str):
        out = []
        cl = C[C["shrine_id"] == sid]
        for ah in range(1432, 1450):
            u = uq(ah, month, day_start)
            if u is None or not in_record(u):
                continue
            near = cl[(cl["press_day0"] - u).abs() <= pd.Timedelta(days=MATCH_DAYS)]
            p0 = near.sort_values("n_sources", ascending=False)["press_day0"].iloc[0] if len(near) else None
            k0, kn, kd, kt = modal(pkd.get((ah, month), []))
            kday0 = k0 + pd.Timedelta(days=day_start - 1) if k0 is not None else None
            d0, src = (p0, "press") if p0 is not None else ((kday0, "pk_calendar") if kday0 is not None else (None, "none"))
            yr = (d0 or u).year
            out.append({"shrine_id": sid, "ah": ah, "hmonth": month, "hday": day_start, "n_days": n_days,
                        "uq_ref": u, "press_day0": p0, "pk_day0": kday0, "pk_n": kn, "pk_distinct": kd,
                        "day0": d0, "source": src + source_tag, "year": yr, "held_status": held.get((sid, yr), "")})
        return out

    rows = []
    for sid, s in sample.iterrows():
        base = base_events(sid, int(s["month"]), int(s["day_start"]), int(s["n_days"]), "")
        kind = conf["kind"].get(sid) if sid in conf.index else None
        rows += [dict(r, mode="auqaf") for r in base]
        if kind is None:
            rows += [dict(r, mode="press") for r in base] + [dict(r, mode="drop") for r in base]
            continue
        if kind == "press_contradicts_date":
            for c in C[C["shrine_id"] == sid].itertuples():
                if not in_record(c.press_day0):
                    continue
                ah, hm, hd = to_hijri(c.press_day0)
                rows.append({"mode": "press", "shrine_id": sid, "ah": ah, "hmonth": hm, "hday": hd,
                             "n_days": int(s["n_days"]), "uq_ref": c.press_day0, "press_day0": c.press_day0,
                             "pk_day0": None, "pk_n": 0, "pk_distinct": 0, "day0": c.press_day0,
                             "source": "press_only", "year": c.press_day0.year,
                             "held_status": held.get((sid, c.press_day0.year), "")})
        elif kind == "press_states_other_hijri_day":
            m_, a_, b_ = int(conf.loc[sid, "press_month"]), int(conf.loc[sid, "press_day_start"]), int(conf.loc[sid, "press_day_end"])
            rows += [dict(r, mode="press") for r in base_events(sid, m_, a_, b_ - a_ + 1, "_press_hijri_day")]
        # attribution_doubt: left out under press; every kind left out under drop

    E = pd.DataFrame(rows)
    E = E[E["day0"].notna()].copy()
    E["offset_vs_uq"] = (pd.to_datetime(E["day0"]) - pd.to_datetime(E["uq_ref"])).dt.days
    E["press_minus_pk"] = (pd.to_datetime(E["press_day0"]) - pd.to_datetime(E["pk_day0"])).dt.days
    cols = ["mode", "shrine_id", "ah", "hmonth", "hday", "n_days", "year", "day0", "source", "uq_ref", "offset_vs_uq",
            "press_day0", "pk_day0", "press_minus_pk", "pk_n", "pk_distinct", "held_status"]
    E = E[cols].sort_values(["mode", "shrine_id", "day0"]).reset_index(drop=True)
    E.to_csv(HERE / "inputs" / "p2_events.csv", index=False)

    # which press clusters the Auqaf date explains
    au = E[E["mode"] == "auqaf"]
    C["matched_to_auqaf"] = [bool(((pd.to_datetime(au.loc[au["shrine_id"] == r.shrine_id, "uq_ref"]) - r.press_day0).abs()
                                   <= pd.Timedelta(days=MATCH_DAYS)).any()) for r in C.itertuples()]
    C["in_record"] = [in_record(t) for t in C["press_day0"]]
    C.to_csv(HERE / "inputs" / "p2_press_clusters.csv", index=False)

    for mode, g in E.groupby("mode"):
        checks.append((f"{mode}: no shrine dated twice within 30 days",
                       not any((g[g.shrine_id == sid]["day0"].sort_values().diff().dt.days < 30).any() for sid in g["shrine_id"].unique()), ""))

    cov = au.groupby("shrine_id").agg(
        events=("day0", "size"), press=("source", lambda x: int((x == "press").sum())),
        pk_calendar=("source", lambda x: int((x == "pk_calendar").sum())),
        both=("press_minus_pk", lambda x: int(x.notna().sum())), agree=("press_minus_pk", lambda x: int((x == 0).sum())),
        cancelled=("held_status", lambda x: int(x.isin(["cancelled", "curtailed"]).sum())),
    ).reindex(sample.index).fillna(0).astype(int).reset_index()
    un = C.groupby("shrine_id").agg(press_clusters=("press_day0", "size"), unmatched=("matched_to_auqaf", lambda x: int((~x & C.loc[x.index, "in_record"]).sum())))
    cov = cov.merge(un, left_on="shrine_id", right_index=True, how="left").fillna(0)
    by_mode = E.groupby(["mode", "shrine_id"]).size().unstack(0).reindex(sample.index).fillna(0).astype(int).reset_index()
    agree = au["press_minus_pk"].dropna().astype(int).value_counts().sort_index()
    lines = ["# Phase 2 day 0", "",
             "Events per shrine under the Auqaf-governs rule (the pre specified base rule). `unmatched` counts press "
             "start dates more than 3 days from every Auqaf date (inputs/p2_press_clusters.csv):", "",
             md_table(cov), "", "Events per shrine under each mode (auqaf / press / drop; see the docstring):", "",
             md_table(by_mode), "", "Press minus Auqaf-on-Pakistan's-calendar, days, where both exist:", "",
             md_table(agree.rename_axis("days").reset_index(name="events")) if len(agree) else "(none yet)", ""]
    far = E[(E["mode"] == "auqaf") & (E["offset_vs_uq"].abs() > 3)]
    lines += [f"WARN {r.shrine_id} {r.year}: day 0 {r.offset_vs_uq:+d} days from Umm al-Qura ({r.source})" for r in far.itertuples()]
    lines += [("PASS " if ok else "FAIL ") + n + (f" ({note})" if note else "") for n, ok, note in checks]
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "p2_day0.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if not all(ok for _, ok, _ in checks):
        sys.exit(1)


if __name__ == "__main__":
    main()
