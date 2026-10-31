"""A stable panel unit for the National Assembly elections, with shrine exposure attached.

elections/elections_district_panel.csv keys each election to a `district_group`: a district, or several
joined with '+' where seats crossed district lines or a parent district later split. The groups differ
from one election to the next, so a unit fixed effect needs one partition that holds for every year
used. This script takes the union (union-find) of every group from FIRST_YEAR on, re-aggregates each
election onto it, and attaches shrine exposure and controls summed over the member districts.

Votes are rebuilt from shares x valid votes, summed, and divided again; seats are summed. Turnout is
votes cast over registered voters where both exist. Nothing is imputed: a unit-year with no valid
votes keeps empty vote shares.

Note: until 31 Oct 2026 the panel wrote "NA" for National Assembly, which pandas reads as missing
unless keep_default_na=False; it now writes "national". Both are accepted.

Writes research/stata/data/elections_units.csv and elections_unit_members.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import warnings

import numpy as np
import pandas as pd

warnings.simplefilter("ignore", pd.errors.PerformanceWarning)
R = Path(__file__).resolve().parent
FIRST_YEAR = 1993  # 58 stable units; 1988 gives 50, 2002 gives 80 but no pre-period before the 2002 BA rule
OUT = R / "stata" / "data"

e = pd.read_csv(R / "elections/elections_district_panel.csv", keep_default_na=False, na_values=[""])
NATIONAL = {"NA", "national"}  # the builder wrote "NA" until 31 Oct 2026, then "national"
e = e[e.assembly.isin(NATIONAL) & (e.year >= FIRST_YEAR)].copy()
if e.empty:
    sys.exit("no National Assembly rows: has the assembly coding changed again?")

parent: dict[str, str] = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[max(ra, rb)] = min(ra, rb)


for g in e.district_group.dropna():
    m = g.split("+")
    for x in m[1:]:
        union(m[0], x)
    find(m[0])
dist = pd.read_csv(R / "stata/data/district.csv", dtype={"district_code": str})
for d in dist.district_code:
    find(d)
members = pd.DataFrame({"district_code": list(parent)})
members["root"] = members.district_code.map(find)
unit_name = members.groupby("root").district_code.apply(lambda s: "+".join(sorted(s)))
members["unit"] = members.root.map(unit_name)
e["unit"] = e.district_group.map(lambda g: unit_name[find(g.split("+")[0])])

VS = [c for c in e.columns if c.startswith("vs_")]
SEATS = [c for c in e.columns if c.startswith("seats_")]
for c in VS:
    e["v__" + c] = e[c] * e["valid_votes"]
e["cast_ok"] = np.where(e.registered_voters.notna() & e.votes_cast.notna(), e.votes_cast, np.nan)
e["reg_ok"] = np.where(e.registered_voters.notna() & e.votes_cast.notna(), e.registered_voters, np.nan)
agg = {c: "sum" for c in ["valid_votes", "n_seats", "n_seats_winner_known", "n_seats_winner_named", "cast_ok",
                          "reg_ok"] + SEATS + ["v__" + c for c in VS]}
agg.update({"province_code": "first", "group_uncertain": "max", "enp_votes": "mean", "margin_mean": "mean"})
p = e.groupby(["unit", "year"]).agg(agg).reset_index()
for c in VS:
    p[c] = np.where(p.valid_votes > 0, p["v__" + c] / p.valid_votes.replace(0, np.nan), np.nan)
p["turnout"] = p.cast_ok / p.reg_ok.replace(0, np.nan)
for c in SEATS:
    base = "n_seats_winner_named" if "title" in c else "n_seats_winner_known"
    p[c.replace("seats_", "ss_", 1)] = p[c] / p[base].replace(0, np.nan)
p = p.drop(columns=[c for c in p.columns if c.startswith("v__")] + ["cast_ok", "reg_ok"])

# exposure and controls, summed over member districts
cnt = [c for c in dist.columns if c.startswith("n_") and pd.api.types.is_numeric_dtype(dist[c])]
dd = dist.merge(members[["district_code", "unit"]], on="district_code")
dd["urban_pop"] = dd.urban_share * dd.pop_used / 100
dd["lit_pop"] = dd.literacy * dd.pop_used / 100
ex = dd.groupby("unit").agg({**{c: "sum" for c in cnt}, "pop_used": "sum", "area_km2": "sum",
                             "urban_pop": lambda s: s.sum(min_count=1), "lit_pop": lambda s: s.sum(min_count=1)})
ex["urban_share"] = ex.urban_pop / ex.pop_used * 100
ex["literacy"] = ex.lit_pop / ex.pop_used * 100
ex["n_member_districts"] = dd.groupby("unit").size()
ex = ex.drop(columns=["urban_pop", "lit_pop"]).reset_index()
p = p.merge(ex, on="unit", how="left")
p = p.rename(columns={c: c[:32] for c in p.columns})
p = p.loc[:, ~p.columns.duplicated()]

ok = True
s = p[[c for c in p.columns if c.startswith("vs_") and c in {"vs_" + g for g in
     ["ppp", "pda", "pmln", "iji", "pmlq", "pmlf", "pml_other", "pti", "mqm", "anp", "ji", "deobandi", "barelvi",
      "mma", "other_religious", "pna", "independent", "other"]}]].sum(axis=1)
bad = ((s - 1).abs() > 1e-4) & p.valid_votes.gt(0)  # source shares are rounded to ~1e-6
print(f"exclusive vote shares sum to 1: {(~bad).sum()} of {p.valid_votes.gt(0).sum()} unit-years")
ok &= bad.sum() == 0
ok &= p.unit.notna().all() and len(p) > 0
print(f"{p.unit.nunique()} stable units over {p.year.nunique()} elections ({sorted(p.year.unique())});",
      f"{(ex.n_member_districts > 1).sum()} units join several districts")
OUT.mkdir(parents=True, exist_ok=True)
p.to_csv(OUT / "elections_units.csv", index=False, lineterminator="\n")
members.to_csv(OUT / "elections_unit_members.csv", index=False, lineterminator="\n")
sys.exit(0 if ok else 1)
