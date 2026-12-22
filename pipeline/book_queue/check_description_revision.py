#!/usr/bin/env python3
"""check_description_revision.py: refuse a v2 public Description that breaks Adil's 31 October 2026
feedback, RULE 2, or the v1 rules that still hold.

Adil Ahsan (31 October 2026, relayed by Rauf on 9 November): more of the key quotations that capture the
spiritual heart, shorter (the later sections drag; leaving out facts is fine), narrative prose an average
reader follows. Rauf: keep the old versions, transition to the new; no fixed length target, never longer
than v1. Brief: docs/prompts/PUBLIC_DESCRIPTION_REVISION_BRIEF.md. This is its instrument (RULE 4).

    python3 pipeline/book_queue/check_description_revision.py ID [ID ...] [--english-only | --no-verdicts] [--quiet]

Reads entries/descriptions/<id>.md (team version), entries/descriptions_public/<id>.md (v1, the starting
point) and entries/descriptions_public_v2/<id>.md, .ur.md, .notes.md.

Every check of check_public_description.py runs on the v2 files (F1-F6, P1-P5, B1, U1-U9), except:
  L1      replaced by R1
  Q1, Q2  re-run with the pool widened to team version + v1 public (verse originals v1 carries)
  V       replaced by the four verdict lines below
and these are added:
  R1  v2 English prose without verse paragraphs: at most 1.00 and at least 0.55 of v1's (about 0.6: Rauf, 9 November 2026)
  R2  two to six "## " sections before "## Bibliography"
  R3  at least one quotation when the team version has one; at most eight (verse paragraphs plus quoted
      runs of six or more words)
  R4  no prose paragraph over 1,000 characters
  R5  no prose sentence with eight or more commas (a catalogue)
  V   "V1 English fidelity", "V4 English reader", "V2 Urdu fidelity", "V3 Urdu fluency" all PASS, stamped
      with the CURRENT files' md5s (description_revision_queue.py verdict), each report saved in verify/
"""
from __future__ import annotations

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import check_description_draft as cdd  # noqa: E402
import check_public_description as cpd  # noqa: E402
import description_revision_queue as rq  # noqa: E402

R1_MAX, R1_MIN = 1.00, 0.55  # Rauf, 9 November 2026: "it could be longer", about 0.6 of v1
SECTIONS_MIN, SECTIONS_MAX = 2, 6
QUOTES_MAX = 8
PARA_MAX = 1000
COMMAS_MAX = 7
QUOTE_RUN = re.compile(r'"([^"]*)"')


def read(path: str) -> str:
    return open(path, encoding="utf-8").read().strip("\n") if os.path.exists(path) else ""


def prose_no_verse(text: str) -> str:
    body = cpd.prose_of(text)
    return "\n\n".join(p for p in cdd.paragraphs(body) if not cdd.is_verse(p))


def quote_count(text: str) -> int:
    body = cpd.prose_of(text)
    verse = sum(1 for p in cdd.paragraphs(body) if cdd.is_verse(p))
    runs = sum(1 for m in QUOTE_RUN.finditer(cdd.norm(body)) if len(m.group(1).split()) >= 6)
    return verse + runs


def prose_paras(text: str) -> list:
    """Prose paragraphs of the body: not verse, not a heading, not an italic rendering line."""
    out = []
    for p in cdd.paragraphs(cpd.prose_of(text)):
        s = p.strip()
        if not s or s.startswith("#") or s.startswith("*") or cdd.is_verse(p):
            continue
        out.append(s)
    return out


def check_english(id_: str, team: str, v1pub: str, pub: str) -> list:
    errs = [e for e in cpd.check_english(id_, team, pub) if not e.startswith(("L1", "Q1", "Q2"))]
    pool = cdd.norm(team + "\n\n" + v1pub)
    body = cpd.prose_of(pub)
    for seg in cdd.arabic_runs(body):
        if seg not in pool:
            errs.append("Q1 Arabic-script run in neither the team version nor v1: %r" % seg[:120])
    for m in QUOTE_RUN.finditer(cdd.norm(body)):
        q = m.group(1).strip(" ,.;:")
        if len(q.split()) >= 6 and cdd.LATIN.search(q) and not cdd.ARABIC.search(q) and q not in pool:
            errs.append("Q2 English quotation in neither the team version nor v1: %r" % q[:120])
    a, b = len(prose_no_verse(pub)), len(prose_no_verse(v1pub))
    r = a / max(1, b)
    if not R1_MIN <= r <= R1_MAX:
        errs.append("R1 prose without verse is %.2f of v1 (%d vs %d chars); allowed %.2f to %.2f"
                    % (r, a, b, R1_MIN, R1_MAX))
    n = len(re.findall(r"(?m)^## ", body))
    if not SECTIONS_MIN <= n <= SECTIONS_MAX:
        errs.append("R2 %d sections before the bibliography; allowed %d to %d" % (n, SECTIONS_MIN, SECTIONS_MAX))
    q, tq = quote_count(pub), quote_count(team)
    if tq and not q:
        errs.append("R3 no quotation, though the team version has %d" % tq)
    if q > QUOTES_MAX:
        errs.append("R3 %d quotations; at most %d (choose the ones that capture the spiritual heart)" % (q, QUOTES_MAX))
    for s in prose_paras(pub):
        if len(s) > PARA_MAX:
            errs.append("R4 paragraph of %d chars (max %d): %r" % (len(s), PARA_MAX, s[:80]))
        for sent in re.split(r"(?<=[.!?])\s+", s):
            if sent.count(",") > COMMAS_MAX:
                errs.append("R5 catalogue sentence (%d commas): %r" % (sent.count(","), sent[:100]))
    return errs


def check_verdicts(id_: str) -> list:
    errs = []
    cur, vs = rq.current(id_), rq.verdicts(id_)
    for v, label in rq.LABELS.items():
        st, rnd, stamps = vs[v]
        if st != "PASS":
            errs.append("V %s is %s%s (v2 notes file, first lines)" % (label, st, " (round %d)" % rnd if rnd else ""))
        elif not rq.fresh(v, stamps, cur):
            errs.append("V %s PASS (round %d) is STALE: the file it read has changed; run %s again" % (label, rnd, v))
        elif not os.path.exists(os.path.join(rq.VERIFY_DIR, "%s.%s.r%d.txt" % (id_, v, rnd))):
            errs.append("V %s PASS (round %d) has no saved report at verify/%s.%s.r%d.txt" % (label, rnd, id_, v, rnd))
    return errs


def check(id_: str, english_only: bool = False, quiet: bool = False, verdicts: bool = True) -> list:
    team = read(os.path.join(rq.TEAM_DIR, id_ + ".md"))
    v1pub = read(rq.v1(id_, ".md"))
    pub = read(rq.p(id_, ".md"))
    if not team:
        return ["no team version at entries/descriptions/%s.md" % id_]
    if not v1pub:
        return ["no v1 public version at entries/descriptions_public/%s.md" % id_]
    if not pub:
        return ["no v2 public version at entries/descriptions_public_v2/%s.md" % id_]
    errs = check_english(id_, team, v1pub, pub)
    ur = read(rq.p(id_, ".ur.md"))
    if not english_only:
        errs += [e.replace("descriptions_public/", "descriptions_public_v2/") for e in cpd.check_urdu(id_, pub, ur)]
        if verdicts:
            errs += check_verdicts(id_)
    if not quiet:
        a, b = len(prose_no_verse(pub)), len(prose_no_verse(v1pub))
        print("%s  %s  v1 %d -> v2 %d prose chars without verse (%.2f), %d quotations%s"
              % ("FAIL" if errs else "ok  ", id_, b, a, a / max(1, b), quote_count(pub),
                 "" if english_only else ", Urdu %d chars (%.2f)" % (len(ur), len(ur) / max(1, len(cpd.prose_of(pub))))))
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--english-only", action="store_true")
    ap.add_argument("--no-verdicts", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    bad = 0
    for i in a.ids:
        errs = check(i, a.english_only, a.quiet, not a.no_verdicts)
        for e in errs:
            print("   " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
