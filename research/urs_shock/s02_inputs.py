"""Check 2: the inputs.

(a) the shrine coordinate against data/shrines.csv;
(b) each control centre against GeoNames, OpenStreetMap and Wikidata, and the cloud
    export's control series against a fresh extraction at the GeoNames centres;
(c) urs in the control towns within +/-30 days of 18 Sha'ban (Sindh Auqaf calendar);
(d) the Umm al-Qura day 0 against press dates, when inputs/press_sehwan_urs.csv exists;
(e) what moving the Sehwan rings onto the shrine pin does to the statistic.

Writes results/s02.md and results/s02_*.csv.
"""

from __future__ import annotations

import csv
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import *  # noqa: E402,F403
from pyproj import Geod  # noqa: E402

GEOD = Geod(ellps="WGS84")
INPUTS = HERE / "inputs"


def dist_m(lat1, lon1, lat2, lon2) -> float:
    return float(GEOD.inv(lon1, lat1, lon2, lat2)[2])


def main() -> None:
    lines = ["## Check 2: inputs", ""]
    tc = pd.read_csv(INPUTS / "town_centres.csv")

    # (a) shrine coordinate
    shr = next(r for r in csv.DictReader(open(REPO / "data" / "shrines.csv", encoding="utf-8")) if r["id"] == "lal-shahbaz-qalandar")
    pin = (float(shr["Latitude"]), float(shr["Longitude"]))
    cloud = (26.4247, 67.8611)
    rows = []
    for _, r in tc[tc.place.str.startswith("sehwan")].iterrows():
        rows.append({"point": f"{r.place} ({r.source})", "lat, lon": f"{r.lat:.6f}, {r.lon:.6f}", "m to archive pin": dist_m(r.lat, r.lon, *pin), "m to cloud point": dist_m(r.lat, r.lon, *cloud)})
    a = pd.DataFrame(rows)
    a.to_csv(OUT / "s02_shrine_points.csv", index=False)
    lines += ["(a) Shrine coordinate. Archive pin: " + f"{pin[0]}, {pin[1]}.", "", md_table(a, 0), ""]

    # (b) control centres: agreement between sources, and with the cloud export
    rows = []
    for town in ["dadu", "moro", "mehar", "thatta"]:
        t = tc[(tc.place == town) & tc.lat.notna()]
        gn = t[t.source == "GeoNames"].iloc[0]
        others = t[t.source != "GeoNames"]
        dmax = max(dist_m(gn.lat, gn.lon, o.lat, o.lon) for _, o in others.iterrows())
        rows.append({"town": town, "GeoNames": f"{gn.lat:.5f}, {gn.lon:.5f}", "sources": len(t), "max m from GeoNames": dmax})
    b = pd.DataFrame(rows)

    v1 = load_long()
    v2 = pd.read_csv(V2)
    comp = []
    for c in CONTROLS:
        x = v1[v1.name == c].set_index("date")["ntl"]
        x.index = x.index.strftime("%Y-%m-%d")
        y = v2[v2.name == "gn_" + c.split("_")[1]].set_index("date")["ntl_q01"]
        j = pd.concat([x.rename("v1"), y.rename("v2")], axis=1, join="inner").dropna()
        comp.append({"corr": j.v1.corr(j.v2), "mean v1": j.v1.mean(), "mean v2": j.v2.mean(), "median abs log diff": float(np.median(np.abs(np.log(j.v1.clip(lower=0.01) / j.v2.clip(lower=0.01)))))})
    b = pd.concat([b, pd.DataFrame(comp)], axis=1)
    for z in ZONES:  # the Sehwan rings must reproduce exactly
        x = v1[v1.name == z].set_index("date")["ntl"]
        x.index = x.index.strftime("%Y-%m-%d")
        y = v2[v2.name == "orig_" + z.split("sehwan_")[1]].set_index("date")["ntl_q01"]
        j = pd.concat([x, y], axis=1, join="inner").dropna()
        exact = np.mean(np.abs(j.iloc[:, 0] - j.iloc[:, 1]) < 1e-6)
        lines.append(f"Reproduction of the cloud export, {SHORT[z]}: {exact:.1%} of {len(j)} valid nights identical to 1e-6.")
    lines += ["", "(b) Control centres. Cloud export's control series (v1, centres unrecorded) against 2 km buffers at GeoNames (v2):", "", md_table(b, 4), ""]
    b.to_csv(OUT / "s02_controls.csv", index=False)

    # (c) Auqaf calendar entries in or near the control towns
    cal = pd.read_csv(REPO / "pipeline/gis/research/urs/auqaf_urs_calendar.csv")
    s = cal[cal.province == "Sindh"]
    pat = "Dadu|Moro|Mehar|Thatta|Makli|Naushahro|Feroze"
    hit = s[s.location_as_written.fillna("").str.contains(pat, case=False) | s.name_as_written.fillna("").str.contains(pat, case=False)]
    # day offset from 18 Sha'ban, for Hijri day dates, using AH 1446 as the reference year
    t0 = hijri_to_greg(1446, 8, 18)
    month_no = {"MOHARAM-UL-HARAM": 1, "SAFAR": 2, "RIBIUL AWAL": 3, "RABIUS SANI": 4, "JAMADIUL AWAL": 5, "JAMADIUS SANI": 6, "RAJAB": 7, "SHABAN": 8, "RAMADAN": 9, "SHAWAL": 10, "ZULQAD": 11, "ZULHAJ": 12}
    rows = []
    for _, r in hit.iterrows():
        mo = month_no.get(r.section_heading)
        days = [int(x) for x in __import__("re").findall(r"\d+", str(r.date_as_written))]
        offs = []
        for dd in days:
            try:
                offs.append((hijri_to_greg(1446, mo, dd) - t0).days)
            except Exception:
                pass
        rows.append({"entry": r.entry_id, "shrine": r.name_as_written, "location": r.location_as_written, "date": r.date_as_written, "days from 18 Sha'ban": ", ".join(map(str, offs)) if offs else "n/a", "within 30": any(abs(o) <= 30 for o in offs)})
    c = pd.DataFrame(rows)
    c.to_csv(OUT / "s02_control_urs.csv", index=False)
    lines += ["(c) Sindh Auqaf urs calendar entries naming a control town (pipeline/gis/research/urs/auqaf_urs_calendar.csv):", "", md_table(c), ""]

    # (d) Umm al-Qura day 0 against the press
    ev = urs_dates(pd.Timestamp("2012-01-01"), pd.Timestamp("2026-12-31"))
    press = INPUTS / "press_sehwan_urs.csv"
    rows = [{"year": y, "18 Sha'ban (Umm al-Qura)": t.date().isoformat()} for y, t in ev.items()]
    d = pd.DataFrame(rows)
    if press.exists():
        p = pd.read_csv(press)
        p = p[p["item"].astype(str).str.strip() == "start_date"]
        agg = p.groupby("year")["value"].apply(lambda s: " | ".join(map(str, s))).rename("press start date(s)")
        # first ISO date among the year's start_date rows, in file order (the agent put the start before any "ended" row)
        first_iso = p.groupby("year")["value"].apply(lambda s: next((m.group(0) for v in s for m in [__import__("re").search(r"\d{4}-\d{2}-\d{2}", str(v))] if m), None)).rename("press start")
        d = d.merge(first_iso, left_on="year", right_index=True, how="left")
        d["press minus Umm al Qura (days)"] = (pd.to_datetime(d["press start"]) - pd.to_datetime(d["18 Sha'ban (Umm al-Qura)"])).dt.days
        d = d.merge(agg, left_on="year", right_index=True, how="left").fillna("")
    d.to_csv(OUT / "s02_dates.csv", index=False)
    lines += ["(d) Day 0 against the press:", "", md_table(d), ""]

    # (e) rings on the shrine pin
    spec = Spec()
    out = []
    for lab, ws in [("cloud point (v2 orig)", load_v2_wide("ntl_q01", "orig")), ("archive pin (v2 pin)", load_v2_wide("ntl_q01", "pin"))]:
        evs = urs_dates(ws.index.min(), ws.index.max())
        for z in ZONES:
            st = stat_series(ws, z, spec)
            v = pd.Series({y: st.get(t, np.nan) for y, t in evs.items() if y not in CANCELLED}).dropna()
            out.append({"centre": lab, "zone": SHORT[z], "years": len(v), "mean": v.mean(), "min": v.min(), "positive": int((v > 0).sum())})
    e = pd.DataFrame(out)
    e.to_csv(OUT / "s02_pin.csv", index=False)
    lines += ["(e) Sehwan rings centred on the cloud point against the archive pin (controls at GeoNames in both):", "", md_table(e, 3), ""]

    (OUT / "s02.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
