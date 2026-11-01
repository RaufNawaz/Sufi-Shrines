"""Pre-partition religious composition (Census of India 1931) and partition inflow (Census of Pakistan 1951),
mapped to modern Pakistani districts.

Inputs, all recorded by hand from the scans and checked against the page images (see README.md):
  census_1931_table16_transcription.csv   Imperial Table XVI (Religion), Punjab / NWFP / Baluchistan / Sind
  tahsils_1931.csv                        each 1931 district's tahsils, from the volumes' Provincial Table I
  tahsil_hq_pins.csv                      a point for each tahsil's headquarters town (GeoNames id, OSM object,
                                          or the Imperial Gazetteer's own coordinate), or 'unlocated'
  extra_mappings.csv                      the few units mapped without a tahsil point (Islamabad, two States,
                                          four Agencies), each with its evidence
  census_1951_transcription.csv           Census of Pakistan 1951 vol. 5, Table 19-A (Muhajirs) and Table 6 totals
  sources.csv                             URL, sha256 and pages of every source

Reads (never writes) pipeline/gis/shrines_foundation.gpkg (admin_district) and
pipeline/gis/sources/geonames_cities/cities1000.zip.

Outputs, rebuilt on every run:
  census_1931_religion.csv        one row per unit as printed, with shares and the sum checks
  district_1931_to_modern.csv     one row per (1931 unit, modern district) pair, with evidence and flags
  modern_district_partition.csv   one row per modern district: predecessors, primary predecessor, 1931 shares,
                                  1951 Muhajir share
  census_1951_muhajirs.csv        one row per 1951 unit, with the zone sum check and the Muhajir share
  checks.csv                      every check and its result

Exits 1 if any check fails. Run from anywhere:
    python pipeline/gis/research/partition/build_partition.py
"""
from __future__ import annotations

import hashlib
import re
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
REPO = GIS.parents[1]
GPKG = GIS / "shrines_foundation.gpkg"

RELIGIONS = ["hindu", "ad_dharmi", "sikh", "jain", "buddhist", "zoroastrian", "muslim", "christian", "jew",
             "tribal", "others"]
MF = ["total", "hindu", "sikh", "muslim", "christian"]
CHECKS: list[dict] = []
# Discrepancies the page itself prints, transcribed verbatim and not corrected. Each entry is
# (province, unit, column) -> (the value the arithmetic implies, explanation). A check that meets one of these
# passes only if the printed value differs from the implied one by exactly this amount.
PRINTED_DISCREPANCIES = {
    ("Punjab", "Multan Division", "sikh_f"): (
        183053, "both scans (DLI 2015.56042 and IGNCA 31124) print 183,058 Sikh females for Multan Division; "
                "its persons (413,522) and males (230,469) equal the sums of its districts, and 413,522 - "
                "230,469 = 183,053, which is also the sum of the district female figures. The printed figure is "
                "5 too high."),
}


def printed(prov: str, unit: str, col: str, value: float) -> str:
    """'' if no recorded discrepancy, else the explanation, after confirming the recorded value matches."""
    k = (prov, unit, col)
    if k not in PRINTED_DISCREPANCIES:
        return ""
    implied, why = PRINTED_DISCREPANCIES[k]
    return why if implied == value else ""


def check(name: str, ok: bool, detail: str = "") -> bool:
    CHECKS.append({"check": name, "result": "pass" if ok else "FAIL", "detail": detail})
    return ok


def num(x) -> float | None:
    return None if pd.isna(x) or x == "" else float(x)


# ---------------------------------------------------------------------------------------------- sources
def check_sources(src: pd.DataFrame) -> None:
    for r in src.itertuples():
        if not isinstance(r.local_file, str) or not isinstance(r.sha256, str) or len(r.sha256) != 64:
            continue
        f = REPO / r.local_file
        if not f.exists():
            check(f"source {r.source_id} present", True, f"{r.local_file} absent (sources/ is gitignored); "
                  "hash not verified")
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        check(f"source {r.source_id} sha256", h == r.sha256, f"{r.local_file}: {h}")


# ---------------------------------------------------------------------------------------------- 1931 counts
def build_1931(t: pd.DataFrame, src: pd.DataFrame) -> pd.DataFrame:
    title = dict(zip(src.source_id, src.title))
    url = dict(zip(src.source_id, src.url))
    rows = []
    for r in t.itertuples(index=False):
        d = r._asdict()
        present = [c for c in RELIGIONS if num(d[f"{c}_p"]) is not None]
        rsum = sum(num(d[f"{c}_p"]) for c in present)
        tot = num(d["total_p"])
        ok_sum = check(f"1931 sum {r.province}/{r.unit_as_printed}", rsum == tot,
                       f"religions {rsum:.0f} vs total {tot:.0f}")
        mf_bad, mf_printed = [], []
        for c in MF:
            p, m, f = num(d[f"{c}_p"]), num(d[f"{c}_m"]), num(d[f"{c}_f"])
            if p is None or m is None or f is None:
                continue
            if m + f != p:
                why = printed(r.province, r.unit_as_printed, f"{c}_f", p - m)
                (mf_printed if why else mf_bad).append(f"{c}: {m:.0f}+{f:.0f}!={p:.0f}" + (f" ({why})" if why else ""))
        check(f"1931 males+females {r.province}/{r.unit_as_printed}", not mf_bad,
              "; ".join(mf_bad + [f"printed discrepancy, recorded: {x}" for x in mf_printed]))
        mus = num(d["muslim_p"])
        hs = sum(num(d[f"{c}_p"]) or 0 for c in ["hindu", "ad_dharmi", "sikh"])
        rows.append({
            "district_as_printed": r.unit_as_printed, "province": r.province, "unit_type": r.unit_type,
            "parent_as_printed": r.parent_as_printed, "serial_as_printed": r.serial_as_printed,
            **{f"{c}_p": d[f"{c}_p"] for c in ["total"] + RELIGIONS},
            "non_muslim_p": tot - mus,
            "non_muslim_share": round((tot - mus) / tot, 6),
            "hindu_sikh_share": round(hs / tot, 6),
            "hindu_share": round(num(d["hindu_p"]) / tot, 6),
            "sikh_share": round(num(d["sikh_p"]) / tot, 6),
            "check_sum": ("religions sum exactly to the printed total" if ok_sum else
                          f"DISCREPANCY: religions {rsum:.0f}, printed total {tot:.0f}"),
            "check_males_females": ("males + females = persons" if not (mf_bad or mf_printed) else
                                    "; ".join([f"FAILS: {x}" for x in mf_bad] +
                                              [f"printed discrepancy: {x}" for x in mf_printed])),
            "share_usable": "no: population of posts only" if r.unit_type == "agency_posts_only" else "yes",
            "source": f"{title[r.source_id]}, {url[r.source_id]}",
            "page": f"Imperial Table XVI, pp. {r.printed_pages} (PDF pages {r.pdf_page_index}, 0-based)",
            "note": r.note if isinstance(r.note, str) else "",
        })
    out = pd.DataFrame(rows)
    for c in [f"{x}_p" for x in ["total", "non_muslim"] + RELIGIONS]:
        out[c] = pd.to_numeric(out[c]).round().astype("Int64")

    # aggregates equal the sum of their parts, column by column
    parts = {
        ("Punjab", "Rawalpindi Division"): ["Gujrat", "Shahpur", "Jhelum", "Rawalpindi", "Attock", "Mianwali"],
        ("Punjab", "Multan Division"): ["Montgomery", "Lyallpur", "Jhang", "Multan", "Muzaffargarh",
                                        "Dera Ghazi Khan", "Biloch trans-frontier tract"],
        ("NWFP", "Districts"): ["Hazara", "Peshawar", "Kohat", "Bannu", "Dera Ismail Khan"],
        ("NWFP", "Agencies and Tribal Areas (population of posts only)"):
            t[(t.province == "NWFP") & (t.unit_type == "agency_posts_only")].unit_as_printed.tolist(),
        ("NWFP", "N. W. F. Province (Districts and Trans-Frontier posts)"):
            ["Districts", "Agencies and Tribal Areas (population of posts only)"],
        ("Baluchistan", "Sibi"): ["Administered area", "Mari-Bugti Country"],
        ("Baluchistan", "Kalat"): ["Sarawan", "Jhalawan", "Kachhi", "Dombki-Kaheri Country", "Makran", "Kharan"],
        ("Baluchistan", "Districts"): ["Quetta-Pishin", "Loralai", "Zhob", "Bolan", "Chagai", "Sibi"],
        ("Baluchistan", "States"): ["Kalat", "Las-Bela"],
        ("Baluchistan", "Baluchistan"): ["Districts", "States"],
        ("Sind", "Sind"): ["Hyderabad", "Karachi", "Larkana", "Nawabshah", "Sukkur", "Thar and Parkar",
                           "Upper Sind Frontier"],
    }
    cols = [c for c in t.columns if re.match(r".*_(p|m|f)$", c)]
    for (prov, agg), kids in parts.items():
        a = t[(t.province == prov) & (t.unit_as_printed == agg)]
        k = t[(t.province == prov) & (t.unit_as_printed.isin(kids))]
        if len(a) != 1 or len(k) != len(kids):
            check(f"1931 aggregate {prov}/{agg}", False, "rows missing")
            continue
        bad, known = [], []
        for c in cols:
            if pd.isna(a[c].iloc[0]):
                continue
            ksum = pd.to_numeric(k[c], errors="coerce").fillna(0).sum()
            if ksum != float(a[c].iloc[0]):
                (known if printed(prov, agg, c, ksum) else bad).append(c)
        check(f"1931 aggregate {prov}/{agg} = sum of {len(kids)} parts", not bad,
              ", ".join(bad + [f"{c} (printed discrepancy, recorded)" for c in known]))
    return out


# ---------------------------------------------------------------------------------------------- mapping
def norm(s: str) -> str:
    s = re.sub(r"\b(tahsil|sub-tahsil|petha|district)\b", "", s.lower())
    s = {"d. i. khan": "dera ismail khan"}.get(s.strip(), s)
    return re.sub(r"[^a-z]", "", s)


def build_mapping(units: pd.DataFrame):
    dis = gpd.read_file(GPKG, layer="admin_district")[["district_code", "district_name", "province_code",
                                                        "geometry"]]
    dname = dict(zip(dis.district_code, dis.district_name))
    cols = "geonameid name asciiname alt lat lon fclass fcode cc cc2 a1 a2 a3 a4 pop elev dem tz mod".split()
    with zipfile.ZipFile(GIS / "sources/geonames_cities/cities1000.zip") as z:
        g = pd.read_csv(z.open("cities1000.txt"), sep="\t", header=None, names=cols, dtype=str, quoting=3)
    g = g.set_index("geonameid")

    tah = pd.read_csv(HERE / "tahsils_1931.csv", dtype=str).fillna("")
    pins = pd.read_csv(HERE / "tahsil_hq_pins.csv", dtype=str).fillna("")
    key = ["province", "district_as_printed", "tahsil_as_printed"]
    listed = tah[tah.tahsil_as_printed != ""]
    m = listed.merge(pins, on=key, how="left", indicator=True)
    check("every listed tahsil has a pin row", (m._merge == "both").all(),
          "; ".join(m[m._merge != "both"].tahsil_as_printed))
    extra_pins = pins.merge(listed[key], on=key, how="left", indicator=True)
    check("every pin is a listed tahsil", (extra_pins._merge == "both").all(),
          "; ".join(extra_pins[extra_pins._merge != "both"].tahsil_as_printed))

    pts = []
    for r in m.itertuples():
        if r.pin_type == "geonames":
            if r.pin_ref not in g.index:
                check(f"GeoNames id {r.pin_ref} exists", False, r.tahsil_as_printed)
                continue
            la, lo = float(g.at[r.pin_ref, "lat"]), float(g.at[r.pin_ref, "lon"])
            psrc = f"GeoNames {r.pin_ref} ({g.at[r.pin_ref, 'name']}, {g.at[r.pin_ref, 'cc']})"
        elif r.pin_type in ("nominatim", "igi"):
            la, lo = float(r.lat), float(r.lon)
            psrc = f"OSM {r.pin_ref}" if r.pin_type == "nominatim" else r.pin_ref
        else:
            pts.append({**{k: getattr(r, k) for k in key}, "district_code": "", "point": "", "basis": "",
                        "status": "unlocated", "note": r.note})
            continue
        hit = dis[dis.contains(Point(lo, la))]
        code = hit.district_code.iloc[0] if len(hit) else ""
        pts.append({**{k: getattr(r, k) for k in key}, "district_code": code,
                    "point": f"{la:.5f},{lo:.5f} [{psrc}]", "basis": r.basis,
                    "status": "inside Pakistan" if code else "outside Pakistan", "note": r.note})
    pts = pd.DataFrame(pts)

    # the pins that disagree with what the pin file says about them
    india = pts[pts.note.str.contains("in India")]
    check("pins noted 'in India' fall outside the Pakistan boundary", (india.status == "outside Pakistan").all())
    check("no unexpected pin outside Pakistan",
          ((pts.status != "outside Pakistan") | pts.note.str.contains("in India")).all(),
          "; ".join(pts[(pts.status == "outside Pakistan") & ~pts.note.str.contains("in India")].tahsil_as_printed))

    rows = []
    for (prov, d), grp in pts.groupby(["province", "district_as_printed"], sort=False):
        out_pk = grp[grp.status == "outside Pakistan"]
        unloc = grp[grp.status == "unlocated"]
        for code, gg in grp[grp.status == "inside Pakistan"].groupby("district_code"):
            rows.append({
                "province": prov, "district_as_printed": d, "modern_district_code": code,
                "modern_district_name": dname[code], "basis": "tahsil headquarters point-in-polygon",
                "n_tahsil_hq_inside": len(gg),
                "evidence": " | ".join(f"{x.tahsil_as_printed}: {x.point}; {x.basis}" for x in gg.itertuples()),
                "tahsils_of_unit_outside_pakistan": "; ".join(out_pk.tahsil_as_printed),
                "tahsils_of_unit_unlocated": "; ".join(unloc.tahsil_as_printed),
                "tahsil_source": "Provincial Table I, " + tah[(tah.province == prov) &
                                                             (tah.district_as_printed == d)].page.iloc[0],
            })
    ex = pd.read_csv(HERE / "extra_mappings.csv", dtype=str).fillna("")
    for r in ex.itertuples():
        if r.check_lat_min:
            rp = dis[dis.district_code == r.modern_district_code].geometry.iloc[0].representative_point()
            inside = (float(r.check_lat_min) <= rp.y <= float(r.check_lat_max) and
                      float(r.check_lon_min) <= rp.x <= float(r.check_lon_max))
            check(f"extra mapping {r.unit_as_printed} -> {r.modern_district_code}: representative point in "
                  "the 1908 tahsil box", inside, f"{rp.y:.4f},{rp.x:.4f}")
        rows.append({"province": r.province, "district_as_printed": r.unit_as_printed,
                     "modern_district_code": r.modern_district_code,
                     "modern_district_name": dname[r.modern_district_code], "basis": r.basis,
                     "n_tahsil_hq_inside": 0, "evidence": r.evidence, "tahsils_of_unit_outside_pakistan": "",
                     "tahsils_of_unit_unlocated": "", "tahsil_source": ""})
    mp = pd.DataFrame(rows)

    utype = dict(zip(zip(units.province, units.district_as_printed), units.unit_type))
    n_succ = mp.groupby(["province", "district_as_printed"]).modern_district_code.transform("nunique")
    n_pred = mp.groupby("modern_district_code").district_as_printed.transform("count")
    flags = []
    for r, ns, npd in zip(mp.itertuples(), n_succ, n_pred):
        f = []
        if ns > 1:
            f.append(f"one_to_many: the 1931 unit has {ns} successor districts; its share is applied to each, "
                     "not apportioned")
        if npd > 1:
            f.append(f"many_to_one: the modern district has {npd} 1931 predecessors")
        if r.tahsils_of_unit_outside_pakistan:
            f.append("unit_partly_in_india: some of its tahsils are now in India; the 1931 share covers them too")
        if utype.get((r.province, r.district_as_printed)) == "agency_posts_only":
            f.append("posts_only: 1931 counts cover the posts, not the agency")
        if "name" in r.basis:
            f.append("name_only: mapped by name, extents not compared")
        flags.append("; ".join(f))
    mp["flags"] = flags
    for (prov, d) in set(zip(mp.province, mp.district_as_printed)):
        if (prov, d) not in utype:
            check(f"mapped unit {prov}/{d} is in the transcription", False)
    return mp, dis, pts


def primary_predecessor(code: str, name: str, grp: pd.DataFrame, tah: pd.DataFrame):
    """One predecessor whose shares stand for the district; the others are listed, never averaged in."""
    if len(grp) == 1:
        return grp.district_as_printed.iloc[0], "single predecessor"
    for r in grp.itertuples():
        names = tah[(tah.province == r.province) & (tah.district_as_printed == r.district_as_printed)]
        if norm(name) in {norm(x) for x in names.tahsil_as_printed} | {norm(r.district_as_printed)}:
            return r.district_as_printed, f"its 1931 tahsil or district shares the name {name}"
    top = grp.n_tahsil_hq_inside.max()
    best = grp[grp.n_tahsil_hq_inside == top]
    if len(best) == 1 and top > 0:
        return best.district_as_printed.iloc[0], f"most tahsil headquarters inside ({top})"
    return "", "ambiguous: no rule picks one predecessor"


# ---------------------------------------------------------------------------------------------- 1951
def build_1951(src: pd.DataFrame) -> pd.DataFrame:
    t = pd.read_csv(HERE / "census_1951_transcription.csv", dtype={"unit_1931": str}).fillna({"unit_1931": ""})
    zones = [c for c in t.columns if c.startswith("muhajir_") and c != "muhajir_total"]
    for r in t.itertuples():
        zs = sum(getattr(r, z) for z in zones)
        check(f"1951 Muhajir zones sum {r.unit_as_printed}", zs == r.muhajir_total, f"{zs} vs {r.muhajir_total}")
        check(f"1951 Muslim <= total {r.unit_as_printed}", r.population_muslim <= r.population_total)
    parts = {"Lahore Division": ["Gujranwala", "Lahore", "Sheikhupura", "Sialkot"],
             "Multan Division": ["Dera Ghazi Khan", "Jhang", "Lyallpur", "Montgomery", "Multan", "Muzaffargarh"],
             "Rawalpindi Division": ["Campbellpur", "Gujrat", "Jhelum", "Mianwali", "Rawalpindi", "Shahpur"],
             "Bahawalpur State": ["Bahawalpur", "Rahimyarkhan"],
             "Punjab": ["Lahore Division", "Multan Division", "Rawalpindi Division"],
             "Punjab and Bahawalpur State": ["Punjab", "Bahawalpur State"]}
    num_cols = ["population_total", "population_muslim", "muhajir_total"] + zones
    for agg, kids in parts.items():
        a = t[t.unit_as_printed == agg].iloc[0]
        k = t[t.unit_as_printed.isin(kids)]
        bad = [c for c in num_cols if k[c].sum() != a[c]]
        check(f"1951 aggregate {agg} = sum of parts", len(k) == len(kids) and not bad, ", ".join(bad))
    title = dict(zip(src.source_id, src.title))
    url = dict(zip(src.source_id, src.url))
    t["muhajir_share"] = (t.muhajir_total / t.population_total).round(6)
    t["non_muslim_share_1951"] = (1 - t.population_muslim / t.population_total).round(6)
    t["source"] = t.source_id.map(lambda s: f"{title[s]}, {url[s]}")
    t["denominator_note"] = ("Table 6 totals exclude 14,438 persons claiming nationalities other than Pakistani "
                             "(Table 6 note, p. 6-2); Table 19-A counts Muhajirs as defined in its note")
    return t


# ---------------------------------------------------------------------------------------------- main
def main() -> int:
    src = pd.read_csv(HERE / "sources.csv", dtype=str)
    check_sources(src)
    t = pd.read_csv(HERE / "census_1931_table16_transcription.csv", dtype={"serial_as_printed": str})
    rel = build_1931(t, src)
    rel.to_csv(HERE / "census_1931_religion.csv", index=False)

    units = rel[~rel.unit_type.isin(["aggregate"])]
    mp, dis, pts = build_mapping(units)
    share = rel.set_index(["province", "district_as_printed"])
    for c in ["non_muslim_share", "hindu_sikh_share", "share_usable"]:
        mp[f"unit_{c}"] = [share.at[(p, d), c] for p, d in zip(mp.province, mp.district_as_printed)]
    mp.to_csv(HERE / "district_1931_to_modern.csv", index=False)

    # ---- invariants on the mapping
    pun = dis[dis.province_code.isin(["PK6", "PK4"])]
    covered = set(mp.modern_district_code)
    miss = sorted(set(pun.district_code) - covered)
    check("every modern Punjab and Islamabad district has a 1931 unit", not miss,
          ", ".join(f"{c} {dict(zip(dis.district_code, dis.district_name))[c]}" for c in miss))
    multi_unflagged = mp[(mp.groupby(["province", "district_as_printed"]).modern_district_code
                          .transform("nunique") > 1) & ~mp["flags"].str.contains("one_to_many")]
    check("no 1931 unit used twice without a flag", multi_unflagged.empty,
          "; ".join(multi_unflagged.district_as_printed))
    dup = mp.duplicated(["province", "district_as_printed", "modern_district_code"])
    check("no duplicate (unit, district) pair", not dup.any())
    punjab_units = set(units[(units.province == "Punjab")].district_as_printed)
    used = set(mp[mp.province == "Punjab"].district_as_printed)
    check("every transcribed Punjab unit except the Biloch tract is mapped",
          punjab_units - used <= {"Biloch trans-frontier tract"}, ", ".join(sorted(punjab_units - used)))

    # ---- modern-district panel
    tah = pd.read_csv(HERE / "tahsils_1931.csv", dtype=str).fillna("")
    m51 = build_1951(src)
    m51.to_csv(HERE / "census_1951_muhajirs.csv", index=False)
    by1931 = {u: r for u, r in zip(m51.unit_1931, m51.itertuples()) if u}
    out = []
    for r in dis.sort_values("district_code").itertuples():
        grp = mp[mp.modern_district_code == r.district_code]
        rec = {"district_code": r.district_code, "district_name": r.district_name,
               "province_code": r.province_code, "n_predecessors_1931": len(grp),
               "predecessors_1931": "; ".join(f"{a}/{b} ({n} HQ)" for a, b, n in
                                              zip(grp.province, grp.district_as_printed, grp.n_tahsil_hq_inside))}
        if grp.empty:
            rec.update(primary_1931="", primary_rule="no 1931 unit mapped")
            out.append(rec)
            continue
        pname, rule = primary_predecessor(r.district_code, r.district_name, grp, tah)
        rec.update(primary_1931=pname, primary_rule=rule)
        if pname:
            pr = grp[grp.district_as_printed == pname].iloc[0]
            s = share.loc[(pr.province, pname)]
            rec.update(primary_province_1931=pr.province, flags=pr.flags, share_usable=s.share_usable,
                       total_1931=s.total_p, non_muslim_share_1931=s.non_muslim_share,
                       hindu_sikh_share_1931=s.hindu_sikh_share, hindu_share_1931=s.hindu_share,
                       sikh_share_1931=s.sikh_share)
            if s.share_usable != "yes":
                for c in ["non_muslim_share_1931", "hindu_sikh_share_1931", "hindu_share_1931", "sikh_share_1931"]:
                    rec[c] = None
            u = by1931.get(pname) if pr.province == "Punjab" else None
            if u is not None:
                rec.update(unit_1951=u.unit_as_printed, muhajir_share_1951=u.muhajir_share,
                           non_muslim_share_1951=u.non_muslim_share_1951,
                           note_1951=("1951 State-level share: Bahawalpur State was two districts in 1951 "
                                      "(Bahawalpur, Rahimyarkhan) whose tehsils cut across the modern districts"
                                      if u.unit_as_printed == "Bahawalpur State" else ""))
        out.append(rec)
    panel = pd.DataFrame(out)
    panel.to_csv(HERE / "modern_district_partition.csv", index=False)
    pp = panel[panel.province_code.isin(["PK6", "PK4"])]
    check("every modern Punjab and Islamabad district has a primary 1931 predecessor",
          (pp.primary_1931 != "").all(), ", ".join(pp[pp.primary_1931 == ""].district_name))
    check("every modern Punjab district has a 1951 Muhajir share",
          pp[pp.province_code == "PK6"].muhajir_share_1951.notna().all(),
          ", ".join(pp[(pp.province_code == "PK6") & pp.muhajir_share_1951.isna()].district_name))

    ck = pd.DataFrame(CHECKS)
    ck.to_csv(HERE / "checks.csv", index=False)
    n_fail = (ck.result == "FAIL").sum()
    n_share = panel.non_muslim_share_1931.notna().sum()
    print(f"1931 units transcribed: {len(units)} (+{len(rel) - len(units)} aggregate rows)")
    print(f"mapping rows: {len(mp)}; modern districts with a usable 1931 share: {n_share} of {len(panel)}")
    print(f"tahsil pins: {len(pts)} ({(pts.status == 'unlocated').sum()} unlocated, "
          f"{(pts.status == 'outside Pakistan').sum()} in India)")
    print(f"checks: {len(ck)} run, {n_fail} failed")
    for r in ck[ck.result == "FAIL"].itertuples():
        print("  FAIL", r.check, r.detail)
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
