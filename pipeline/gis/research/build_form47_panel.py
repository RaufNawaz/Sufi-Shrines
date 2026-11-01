"""2024 National Assembly: Form 47 (the result of record) against the revised count (the post-change result).

Rauf, 31 October 2026: "form 47 is verified so use that as an actual and then the new results as the post change
results; see if that is in any way related to shrines". Form 47 is the returning officer's provisional
consolidation on election night (8-9 February 2024). The revised count is ElectionPakistani's later figures,
which include recounts and Form-49 consolidations. Form 47 gives only the winner's and runner-up's votes (aiwan's
extraction of the scanned forms in 254 seats, CSSR's compilation in 265), so the change is measured on those two.

One row per seat with Form-47 figures (265; NA-8 Bajaur has none). Per seat:
  w47_*, r47_*      the Form-47 winner and runner-up: votes on Form 47, votes in the revised count, party group,
                    PTI backing, strict spiritual title (Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada, Gaddi Nashin)
  valid_f47         valid votes on Form 47 (aiwan; else CSSR polled minus rejected)
  d_w, d_r          (revised - Form 47) votes of the winner / runner-up, per 100 Form-47 valid votes
  d_margin          d_w - d_r: how far the revision moved the margin, + toward the Form-47 winner
  reversal          the Form-47 winner is not first in the revised count (5 seats)
  d_pti             in seats where exactly one of the top two is PTI-backed, the revision's net move toward that
                    candidate, per 100 valid votes (+ = toward PTI)
  shrine exposure   summed over the seat's district_group from stata/data/district.csv: main set (archive + DOAM,
                    every tradition and Muslim only), Auqaf-administered places, saints' shrines, OSM and GeoNames
                    Muslim counts for the source check, and population
Also writes the candidate-level stack (the top two of each seat) for the within-seat test.

label_conflict marks a seat where the revised count gives another candidate exactly the votes Form 47 gives
the winner or runner-up (a name swap in one source); f47_flags carries aiwan's own flags (illegible fields,
arithmetic that does not add up on the form); clean = neither.

Writes stata/data/form47_seats.csv and stata/data/form47_top2.csv. Exits 1 if a check fails (RULE 4).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parent
GIS = R.parent
E = R / "elections"
OUT = R / "stata" / "data"
F47 = GIS / "sources" / "elections" / "aiwan" / "data__results_2024__na_2024_form47_official.csv"

cand = pd.read_csv(E / "elections_candidates.csv", low_memory=False)
cand = cand[(cand.year == 2024) & (cand.assembly == "national")].copy()
panel = pd.read_csv(E / "elections_district_panel.csv")
dist = pd.read_csv(OUT / "district.csv", dtype={"district_code": str})
f47 = pd.read_csv(F47).set_index("na")

fails = []


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        fails.append(name)


# ---- seat rows from the top two of Form 47
top = cand[cand.form47_role.isin(["winner", "runner_up"])].copy()
top["title_strict"] = top.title_strict.fillna(0)
top["pti_backed"] = top.pti_backed.fillna(0)
w = top[top.form47_role == "winner"].set_index("constituency_number")
r = top[top.form47_role == "runner_up"].set_index("constituency_number")
seats = sorted(w.index, key=lambda s: int(s.split("-")[1]))
check("one Form-47 winner and runner-up per seat", w.index.is_unique and r.index.is_unique and set(w.index) == set(r.index),
      f"{len(w)} seats")

valid_rev = cand.groupby("constituency_number").votes.sum()
cons = panel[(panel.year == 2024) & (panel.assembly == "national")] if "constituency_number" in panel else None

S = pd.DataFrame(index=pd.Index(seats, name="seat"))
S["province"] = w.province
S["district_group"] = w.district_group
for p, d in (("w47", w), ("r47", r)):
    S[f"{p}_votes"] = d.votes_form47
    S[f"{p}_votes_rev"] = d.votes
    S[f"{p}_party"] = d.party_group
    S[f"{p}_pti"] = d.pti_backed.astype(int)
    S[f"{p}_title"] = d.title_strict.astype(int)
    S[f"{p}_name"] = d.candidate_name
S["w47_won_revised"] = w.won_revised.astype(bool)
# A label conflict: another candidate of the seat has, in the revised count, exactly the Form-47 votes the form
# gives this role (NA-204: Form 47 gives the runner-up's 87,501 to Mahreen Razzaq Bhutto, the revised count gives
# 87,501 to another candidate and 487 to her). One source has swapped names; which, this data cannot say.
conf = []
for d in (w, r):
    for na, row in d.iterrows():
        others = cand[(cand.constituency_number == na) & (cand.candidate_name != row.candidate_name)]
        if (others.votes == row.votes_form47).any() and row.votes != row.votes_form47:
            conf.append(na)
S["label_conflict"] = S.index.isin(conf).astype(int)
S["f47_flags"] = f47["flags"].reindex(S.index).fillna("")
S["clean"] = ((S.label_conflict == 0) & (S.f47_flags == "")).astype(int)
S["reversal"] = (~S.w47_won_revised).astype(int)
# Valid votes on Form 47: aiwan's form where it was read, else CSSR's polled minus rejected (same form)
cssr = pd.read_excel(GIS / "sources" / "elections" / "cssr_form47_2024" / "cssr_form47_2024.xlsx", header=None)
cssr = cssr[cssr[1].astype(str).str.match(r"\s*NA\s*-?\s*\d+")].copy()
cssr["seat"] = "NA-" + cssr[1].astype(str).str.extract(r"(\d+)")[0]
cssr = cssr.set_index("seat")
num = lambda s: pd.to_numeric(s, errors="coerce")
S["registered"] = num(cssr[3]).reindex(S.index)
S["polled_f47"] = num(cssr[6]).reindex(S.index)
S["rejected_f47"] = num(cssr[11]).reindex(S.index)
S["valid_f47"] = f47.valid_votes.reindex(S.index)
S["valid_source"] = np.where(S.valid_f47.notna(), "aiwan Form 47", "CSSR polled - rejected")
S["valid_f47"] = S.valid_f47.fillna(S.polled_f47 - S.rejected_f47)
S["valid_rev"] = valid_rev.reindex(S.index)
S["turnout_f47"] = S.polled_f47 / S.registered
S["margin_f47"] = 100 * (S.w47_votes - S.r47_votes) / S.valid_f47
S["d_w"] = 100 * (S.w47_votes_rev - S.w47_votes) / S.valid_f47
S["d_r"] = 100 * (S.r47_votes_rev - S.r47_votes) / S.valid_f47
S["d_margin"] = S.d_w - S.d_r
S["abs_d_margin"] = S.d_margin.abs()
S["changed"] = ((S.w47_votes_rev != S.w47_votes) | (S.r47_votes_rev != S.r47_votes)).astype(int)
S["d_valid"] = 100 * (S.valid_rev - S.valid_f47) / S.valid_f47
one_pti = (S.w47_pti + S.r47_pti) == 1
S["pti_contest"] = one_pti.astype(int)
S["d_pti"] = np.where(one_pti, np.where(S.w47_pti == 1, S.d_margin, -S.d_margin), np.nan)
S["title_in_top2"] = ((S.w47_title + S.r47_title) > 0).astype(int)
S["title_contest"] = ((S.w47_title + S.r47_title) == 1).astype(int)
S["d_title"] = np.where(S.title_contest == 1, np.where(S.w47_title == 1, S.d_margin, -S.d_margin), np.nan)
ttl = cand.groupby("constituency_number").title_strict.max().fillna(0)
S["title_any_cand"] = ttl.reindex(S.index).fillna(0).astype(int)

check("Form-47 valid votes present for every seat", S.valid_f47.notna().all(), f"{int(S.valid_f47.isna().sum())} missing")
check("Form-47 winner's votes >= runner-up's", bool((S.w47_votes >= S.r47_votes).all()),
      ", ".join(S.index[S.w47_votes < S.r47_votes]))
check("five reversals, as aiwan documents", sorted(S.index[S.reversal == 1], key=lambda s: int(s[3:])) ==
      ["NA-79", "NA-81", "NA-154", "NA-251", "NA-261"], ", ".join(S.index[S.reversal == 1]))

# ---- shrine exposure over the seat's district group
EXP = ["n_main", "n_main_muslim", "n_main_saint", "n_main_hindu", "n_auqaf", "n_auqaf_any", "n_prominent",
       "n_osm_muslim_t", "n_geonames_muslim_t", "n_archive_muslim_t", "n_doam_muslim_t", "n_osm_mosque",
       "pop_used", "area_km2", "urban_share"]
EXP = [c for c in EXP if c in dist.columns]
D = dist.set_index("district_code")[EXP]
rows = []
for s, g in S.district_group.items():
    codes = [c for c in str(g).split("+") if c in D.index]
    sub = D.loc[codes]
    row = {c: sub[c].sum(min_count=1) for c in EXP if c != "urban_share"}
    row["urban_share"] = np.average(sub.urban_share, weights=sub.pop_used) if len(sub) and sub.pop_used.sum() > 0 else np.nan
    row["n_districts"] = len(codes)
    row["seat"] = s
    rows.append(row)
X = pd.DataFrame(rows).set_index("seat")
check("every seat's district group found in district.csv", bool((X.n_districts > 0).all()),
      ", ".join(X.index[X.n_districts == 0]))
S = S.join(X)
seats_in_group = S.groupby("district_group").size()
S["seats_in_group"] = S.district_group.map(seats_in_group)

# ---- document tags: every Form-47 number names the PDF it was read from (elections/form47/, 31 Oct 2026) ----
FD = E / "form47"
if (FD / "form47_pdf_index.csv").exists():
    idx = pd.read_csv(FD / "form47_pdf_index.csv", dtype=str).fillna("")
    pdf = idx[idx.document.eq("ECP Form 47") & idx.status.eq("retrieved")].set_index("seat")
    S["f47_doc"] = [f"F47-{s}" if s in pdf.index else "" for s in S.index]
    S["f47_sha256"] = pdf.sha256.reindex(S.index).fillna("").values
    S["f47_source_url"] = pdf.source_url.reindex(S.index).fillna("").values
    S["cssr_doc"] = "CSSR-2024"
    tags = pd.read_csv(FD / "form47_values_tagged.csv", dtype=str).fillna("")
    cpage = tags[tags.source_document.eq("CSSR-2024")].groupby("seat").page.first()
    S["cssr_page"] = cpage.reindex(S.index).fillna("").values
    ag = tags[tags.field.isin(["winner_votes", "runner_up_votes"]) & tags.extracted_by.str.startswith("aiwan")]
    agree = ag.groupby("seat").agrees_with_other_source.apply(lambda s: "yes" if (s == "yes").all() else
                                                               ("only one source" if (s == "only one source").all() else "no"))
    S["f47_values_agree"] = agree.reindex(S.index).fillna("only one source").values
    sc = pd.read_csv(FD / "spot_check.csv", dtype=str)
    S["f47_scan_checked"] = S.index.isin(set(sc.seat)).astype(int)
    S["w47_votes_source"] = np.where(S.f47_doc != "", "aiwan extraction of " + S.f47_doc + " (scan-checked where f47_scan_checked)",
                                     "CSSR-2024 typed compilation (no form retrievable)")
    check("every seat with a Form-47 PDF has its sha256", bool((S.loc[S.f47_doc != "", "f47_sha256"] != "").all()))
    print("Form-47 PDFs behind the seats:", int((S.f47_doc != "").sum()), "of", len(S), "| scan-checked:",
          int(S.f47_scan_checked.sum()), "| aiwan and CSSR agree on both votes:", int((S.f47_values_agree == "yes").sum()))

S.reset_index().to_csv(OUT / "form47_seats.csv", index=False, lineterminator="\n")

# ---- top-two stack for the within-seat test
T = []
for p, role in (("w47", "winner"), ("r47", "runner_up")):
    t = pd.DataFrame({"seat": S.index, "role": role, "f47_winner": int(p == "w47"),
                      "votes_f47": S[f"{p}_votes"].values, "votes_rev": S[f"{p}_votes_rev"].values,
                      "pti": S[f"{p}_pti"].values, "title": S[f"{p}_title"].values, "party": S[f"{p}_party"].values,
                      "valid_f47": S.valid_f47.values, "district_group": S.district_group.values,
                      "province": S.province.values})
    T.append(t)
T = pd.concat(T, ignore_index=True)
T["d_votes"] = 100 * (T.votes_rev - T.votes_f47) / T.valid_f47
T["pmln"] = (T.party == "pmln").astype(int)
T["ppp"] = (T.party == "ppp").astype(int)
T.to_csv(OUT / "form47_top2.csv", index=False, lineterminator="\n")

print("label conflicts:", ", ".join(S.index[S.label_conflict == 1]), "| aiwan-flagged:", int((S.f47_flags != "").sum()),
      "| clean:", int(S.clean.sum()))
print(f"\n{len(S)} seats; changed {int(S.changed.sum())}; reversals {int(S.reversal.sum())}; "
      f"title in top two {int(S.title_in_top2.sum())}; PTI-vs-other contests {int(S.pti_contest.sum())}")
print(S[["d_w", "d_r", "d_margin", "d_valid", "d_pti", "d_title"]].describe().round(3).to_string())
print(S.loc[S.reversal == 1, ["district_group", "w47_name", "w47_party", "w47_votes", "w47_votes_rev", "r47_name",
                               "r47_party", "r47_votes", "r47_votes_rev", "n_main_muslim", "n_auqaf"]].to_string())
sys.exit(1 if fails else 0)
