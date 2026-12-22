#!/usr/bin/env python3
"""description_revision_queue.py: the resumable state of the PUBLIC Description REVISION (v2), row by row.

Adil Ahsan, 31 October 2026, relayed by Rauf on 9 November 2026 (in chat): the public descriptions need
more of the key quotations that capture the spiritual heart of the person, need not be this long (the later
sections drag; leaving out facts is fine), and should read as narrative prose an average reader follows.
Rauf: "do not delete the older ones, just transition to the new ones". So v1 (entries/descriptions_public/)
is never touched; v2 is written beside it in entries/descriptions_public_v2/. Brief:
docs/prompts/PUBLIC_DESCRIPTION_REVISION_BRIEF.md.

    python3 pipeline/book_queue/description_revision_queue.py status           # every row and its step
    python3 pipeline/book_queue/description_revision_queue.py next [N]         # rows to work, in order
    python3 pipeline/book_queue/description_revision_queue.py view ID          # what a drafter needs
    python3 pipeline/book_queue/description_revision_queue.py resume ID        # the one next step
    python3 pipeline/book_queue/description_revision_queue.py verdict ID V1|V4|V2|V3 PASS|FAIL ROUND
        record a verifier's result: rewrites that verdict line at the top of the v2 <id>.notes.md, stamped
        with the md5 (first 8 hex) of the file(s) the verifier read. Save the report FIRST, as
        entries/descriptions_public_v2/verify/<id>.<V>.r<ROUND>.txt; the command refuses without it.

Steps of a row (resumed at the first one not satisfied):
  1 draft-en   write entries/descriptions_public_v2/<id>.md and <id>.notes.md
  2 verify-en  V1 English fidelity and V4 English reader, until both PASS on the current English
  3 draft-ur   write <id>.ur.md, only after V1 and V4 have passed
  4 verify-ur  V2 Urdu fidelity and V3 Urdu fluency, until both PASS on the current files
  5 done       all four PASS lines carry the CURRENT files' md5s (check_description_revision.py agrees)
A stale stamp counts as not passed. A verifier that has FAILed MAX_ROUNDS times sends the row to `rauf`.

Scope: the 94 ids of public_description_queue.py (data/review/descriptions_approved.txt with a team version)
that also have a v1 public English. Order: rows under way, then the pilots, then the shortest team version.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import public_description_queue as pq  # noqa: E402  (v1: scope, names, slug, team prose)

REPO = pq.REPO
TEAM_DIR = pq.TEAM_DIR
V1_DIR = pq.PUB_DIR
V2_DIR = os.path.join(REPO, "entries", "descriptions_public_v2")
VERIFY_DIR = os.path.join(V2_DIR, "verify")
PILOTS = ["shah-jamal", "mazar-of-bulleh-shah"]
MAX_ROUNDS = 4
LABELS = {"V1": "V1 English fidelity", "V4": "V4 English reader", "V2": "V2 Urdu fidelity", "V3": "V3 Urdu fluency"}
READS = {"V1": ("en",), "V4": ("en",), "V2": ("en", "ur"), "V3": ("ur",)}
LINE = re.compile(r"^(V[1234]) [A-Za-z ]+: (PASS|FAIL|PENDING)(?: \(round (\d+)\))?((?: (?:en|ur):[0-9a-f]{8})*)\s*$")
HEAD = 14


def p(id_: str, ext: str) -> str:
    return os.path.join(V2_DIR, id_ + ext)


def v1(id_: str, ext: str) -> str:
    return os.path.join(V1_DIR, id_ + ext)


def md5(path: str) -> str:
    if not os.path.exists(path):
        return ""
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]


def current(id_: str) -> dict:
    return {"en": md5(p(id_, ".md")), "ur": md5(p(id_, ".ur.md"))}


def verdicts(id_: str) -> dict:
    out = {k: ("PENDING", 0, {}) for k in LABELS}
    if not os.path.exists(p(id_, ".notes.md")):
        return out
    for line in open(p(id_, ".notes.md"), encoding="utf-8").read().split("\n")[:HEAD]:
        m = LINE.match(line)
        if m:
            stamps = dict(s.split(":") for s in m.group(4).split())
            out[m.group(1)] = (m.group(2), int(m.group(3) or 0), stamps)
    return out


def fresh(v: str, stamps: dict, cur: dict) -> bool:
    return all(stamps.get(k) == cur[k] for k in READS[v])


def _todo(vs: dict, cur: dict, which: tuple) -> list:
    out = []
    for v in which:
        st, rnd, stamps = vs[v]
        if not (st == "PASS" and fresh(v, stamps, cur)):
            out.append("%s round %d (%s)" % (v, rnd + 1, "stale" if st == "PASS" else st.lower()))
    return out


LENGTH_MIN = 0.55  # Rauf, 9 November 2026: "it could be longer"; about 0.6 of v1 (check_description_revision R1)
URDU_REWRITE = "URDU-REWRITE: yes"


def length_ratio(id_: str) -> float:
    """v2 English prose without verse / v1's, measured exactly as check_description_revision.py R1 does."""
    import check_description_revision as cr  # noqa: E402  (late: it imports this module)
    a = len(cr.prose_no_verse(open(p(id_, ".md"), encoding="utf-8").read()))
    b = len(cr.prose_no_verse(open(v1(id_, ".md"), encoding="utf-8").read())) if os.path.exists(v1(id_, ".md")) else 0
    return a / b if b else 1.0


def urdu_present(id_: str) -> bool:
    """The Urdu counts as written only when no notes line asks for it to be rewritten (a lengthened English)."""
    if not os.path.exists(p(id_, ".ur.md")):
        return False
    notes = p(id_, ".notes.md")
    return not (os.path.exists(notes) and URDU_REWRITE in open(notes, encoding="utf-8").read().split("\n"))


def state(id_: str) -> tuple:
    if not os.path.exists(p(id_, ".md")):
        return "draft-en", "revise the v1 public English (Adil's three points)"
    r = length_ratio(id_)
    if r < LENGTH_MIN:
        return "draft-en", "lengthen: %.2f of v1, under %.2f (Rauf, 9 November 2026: about 0.6 of v1)" % (r, LENGTH_MIN)
    cur, vs = current(id_), verdicts(id_)
    for v in LABELS:
        st, rnd, _ = vs[v]
        if st == "FAIL" and rnd >= MAX_ROUNDS:
            return "rauf", "%s failed %d rounds: list the row for Rauf" % (v, rnd)
    todo = _todo(vs, cur, ("V1", "V4"))
    if todo:
        return "verify-en", "; ".join(todo)
    if not urdu_present(id_):
        return "draft-ur", "V1 and V4 passed: write the Urdu"
    todo = _todo(vs, cur, ("V2", "V3"))
    if todo:
        return "verify-ur", "; ".join(todo)
    return "done", "all four verifiers passed the current files"


def set_verdict(id_: str, v: str, status: str, rnd: int) -> int:
    report = os.path.join(VERIFY_DIR, "%s.%s.r%d.txt" % (id_, v, rnd))
    if not os.path.exists(report) or not open(report, encoding="utf-8").read().strip():
        print("refused: save the verifier's report first at %s" % os.path.relpath(report, REPO))
        return 1
    cur = current(id_)
    if any(not cur[k] for k in READS[v]):
        print("refused: %s reads %s and a file is missing" % (v, "+".join(READS[v])))
        return 1
    vs = verdicts(id_)
    vs[v] = (status, rnd, {k: cur[k] for k in READS[v]})
    block = []
    for k, label in LABELS.items():
        st, r, stamps = vs[k]
        block.append("%s: %s%s%s" % (label, st, " (round %d)" % r if r else "",
                                       "".join(" %s:%s" % (s, stamps[s]) for s in ("en", "ur") if s in stamps)))
    path = p(id_, ".notes.md")
    body = open(path, encoding="utf-8").read().split("\n") if os.path.exists(path) else []
    body = [l for i, l in enumerate(body) if not (i < HEAD and LINE.match(l))]
    while body and not body[0].strip():
        body.pop(0)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(block + [""] + body).rstrip("\n") + "\n")
    print(block[list(LABELS).index(v)])
    return 0


def v1_prose(id_: str) -> int:
    if not os.path.exists(v1(id_, ".md")):
        return 0
    return len(open(v1(id_, ".md"), encoding="utf-8").read().split("\n## Bibliography")[0])


def ids() -> list:
    return [i for i in pq.ids() if os.path.exists(v1(i, ".md"))]


def order(all_ids: list) -> list:
    """Rows under way first, then the pilots, then the rest shortest team version first (pq.ids order)."""
    st = {i: state(i)[0] for i in all_ids}
    under = [i for i in all_ids if st[i] in ("verify-en", "draft-ur", "verify-ur")]
    lengthen = [i for i in all_ids if st[i] == "draft-en" and os.path.exists(p(i, ".md"))]
    under += [i for i in PILOTS if i in lengthen] + [i for i in lengthen if i not in PILOTS]  # lengthen first, pilots first
    new = [i for i in all_ids if st[i] == "draft-en" and not os.path.exists(p(i, ".md"))]
    new = [i for i in PILOTS if i in new] + [i for i in new if i not in PILOTS]
    return under + new


def main() -> int:
    a = sys.argv[1:]
    cmd = a[0] if a else "status"
    if cmd == "verdict" and len(a) == 5 and a[2] in LABELS and a[3] in ("PASS", "FAIL"):
        return set_verdict(a[1], a[2], a[3], int(a[4]))
    if cmd == "resume" and len(a) == 2:
        print("%s  %s: %s" % ((a[1],) + state(a[1])))
        return 0
    all_ids = ids()
    if cmd == "status":
        counts = {}
        for i in all_ids:
            step, detail = state(i)
            counts[step] = counts.get(step, 0) + 1
            print("%-10s %7d  %-58s %s" % (step, v1_prose(i), i, detail))
        print("rows %d: %s" % (len(all_ids), ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
        return 0
    if cmd == "next":
        n = int(a[1]) if len(a) > 1 else 3
        for i in order(all_ids)[:n]:
            print("%s  %s: %s" % ((i,) + state(i)))
        return 0
    if cmd == "view" and len(a) == 2:
        i = a[1]
        nm = pq.names().get(i, "")
        slug = pq.uq.slugify(nm) if nm else "?"
        print("id            %s" % i)
        print("Name          %s" % nm)
        print("step          %s: %s" % state(i))
        print("team version  entries/descriptions/%s.md (%d prose chars): the ONLY source of facts and quotations"
              % (i, pq.team_prose(i)))
        print("v1 public     entries/descriptions_public/%s.md (%d prose chars), .ur.md, .notes.md: the starting point"
              % (i, v1_prose(i)))
        print("length        about 0.6 of v1: prose without verse 0.55 to 1.00 of v1's (R1; Rauf, 9 November 2026)")
        print("Urdu slug     %s  (at import, if Rauf switches: urdu-i18n/content/%s.md)" % (slug, slug))
        print("write         entries/descriptions_public_v2/%s.md, .ur.md, .notes.md; reports in verify/" % i)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
