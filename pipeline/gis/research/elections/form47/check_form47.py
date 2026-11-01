"""Re-verify the Form-47 provenance tables. Exits 1 on any failure (RULE 4).

Checks:
1. Every retrieved PDF in form47_pdf_index.csv exists and still has the recorded bytes, sha256 and page count;
   the CSSR PDF also matches the hash in sources.tsv.
2. Adaad's published hashes of aiwan's copies (NA-59, NA-186, NA-236) equal the ECP portal files.
3. The CSSR PDF vs xlsx comparison, re-run from the files, equals cssr_pdf_vs_xlsx.csv, and every cell agrees.
4. The tag table: unique tag ids; every source_document is in the index; every aiwan value equals
   na_2024_form47_official.csv and every CSSR value equals the xlsx; every aiwan seat with a value has a retrieved
   ECP PDF; agrees_with_other_source is recomputed; every seat and field of aiwan's extraction is tagged.
5. The spot check: every scan-checked seat's file hash equals the index.
6. The seats the ECP portal no longer serves are exactly the seats aiwan had no form for.

Run: python -I check_form47.py
"""
import csv
import sys

from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # run with python -I
import build_form47_db as B
import form47_lib as L

fails = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    index = read(B.OUT_INDEX)
    ids = [r["doc_id"] for r in index]
    check(len(ids) == len(set(ids)), f"index: {len(ids)} doc ids, all unique")

    # 1. hashes
    bad = []
    for r in index:
        if r["status"] != "retrieved":
            continue
        p = L.GIS / r["local_path"]
        if not p.exists():
            bad.append(f"{r['doc_id']} missing at {r['local_path']}")
            continue
        if str(p.stat().st_size) != r["bytes"] or L.sha256(p) != r["sha256"] or str(L.pdf_pages(p)) != r["pages"]:
            bad.append(f"{r['doc_id']} bytes/sha256/pages changed")
    n_ret = sum(r["status"] == "retrieved" for r in index)
    check(not bad, f"{n_ret} retrieved PDFs re-hashed" + (": " + "; ".join(bad[:10]) if bad else ""))
    check(L.sha256(L.CSSR_PDF) == L.CSSR_PDF_SHA256, "CSSR PDF sha256 equals the recorded 96d051ea...")
    src = {r["file"]: r for r in csv.DictReader(open(L.ELEC / "sources.tsv", encoding="utf-8"), delimiter="\t")}
    rel = str(L.CSSR_PDF.relative_to(L.GIS)).replace("\\", "/")
    check(rel in src and src[rel]["sha256"] == L.CSSR_PDF_SHA256 and src[rel]["url"] == L.CSSR_PDF_URL,
          "sources.tsv carries the CSSR PDF with its URL and hash")

    # 2. aiwan's archived copies
    f47 = {r["seat"]: r for r in index if r["document"] == "ECP Form 47" and r["status"] == "retrieved"}
    for seat, h in B.AIWAN_ARCHIVED_SHA256.items():
        check(seat in f47 and f47[seat]["sha256"] == h,
              f"{seat}: ECP portal file equals the hash Adaad published for aiwan's copy")

    # 3. CSSR PDF vs xlsx
    fresh = L.compare_cssr()
    stored = read(B.OUT_CMP)
    norm = lambda rows: [{k: str(v) for k, v in r.items()} for r in rows]  # noqa: E731
    check(norm(fresh) == stored, f"cssr_pdf_vs_xlsx.csv reproduces from the files ({len(stored)} cells)")
    dis = [f"{r['seat']} {r['field']}" for r in fresh if r["agree"] != "yes"]
    check(not dis, "CSSR PDF and xlsx agree in every cell" + (": " + ", ".join(dis[:20]) if dis else ""))
    check(len({r["seat"] for r in fresh}) == 266, "CSSR comparison covers 266 seats")

    # 4. tags
    tags = read(B.OUT_TAGS)
    tids = [t["tag_id"] for t in tags]
    check(len(tids) == len(set(tids)), f"tags: {len(tids)} tag ids, all unique")
    docs = set(ids)
    orphan = [t["tag_id"] for t in tags if t["source_document"] not in docs]
    check(not orphan, "every tag's source_document is in the index" + (": " + ", ".join(orphan[:10]) if orphan else ""))
    aiwan = pd.read_csv(L.AIWAN_F47).set_index("na")
    X = {r["seat"]: r for r in L.read_cssr_xlsx()}
    wrong, agree_bad = [], []
    by = {}
    for t in tags:
        by[(t["seat"], t["field"], t["tag_id"].rsplit("|", 1)[1])] = t
    for t in tags:
        seat, field, src = t["seat"], t["field"], t["tag_id"].rsplit("|", 1)[1]
        if src == "aiwan":
            want = aiwan.at[seat, B.AIWAN_COLS[field]]
        else:
            want = X[seat][field]
        if str(t["value"]) != (str(int(want)) if isinstance(want, float) and want.is_integer() else str(want)):
            wrong.append(t["tag_id"])
        other = by.get((seat, field, "cssr" if src == "aiwan" else "aiwan"))
        a, b = B.num(t["value"]), B.num(other["value"]) if other else None
        exp = ("yes" if a == b else "no") if (other and a is not None and b is not None) else "only one source"
        if t["agrees_with_other_source"] != exp:
            agree_bad.append(t["tag_id"])
    check(not wrong, "every tagged value equals its source file" + (": " + ", ".join(wrong[:10]) if wrong else ""))
    check(not agree_bad, "agrees_with_other_source recomputes" + (": " + ", ".join(agree_bad[:10]) if agree_bad else ""))
    no_pdf = [t["tag_id"] for t in tags if t["extracted_by"] == "aiwan vision extraction" and t["seat"] not in f47]
    check(not no_pdf, "every aiwan value points at a retrieved ECP PDF" + (": " + ", ".join(no_pdf[:10]) if no_pdf else ""))
    missing = [f"{s} {f}" for s in aiwan.index for f in B.TAG_FIELDS
               if pd.notna(aiwan.at[s, B.AIWAN_COLS[f]]) and (s, f, "aiwan") not in by]
    check(not missing, f"every aiwan value of the {len(B.TAG_FIELDS)} fields is tagged"
          + (": " + ", ".join(missing[:10]) if missing else ""))
    missing = [f"{s} {f}" for s in X for f in B.CSSR_TAG_FIELDS if X[s][f] is not None and (s, f, "cssr") not in by]
    check(not missing, "every CSSR value of the 5 fields is tagged" + (": " + ", ".join(missing[:10]) if missing else ""))

    # 5. spot check
    if B.OUT_SPOT.exists():
        spot = read(B.OUT_SPOT)
        badh = sorted({r["seat"] for r in spot if f47.get(r["seat"], {}).get("sha256") != r["sha256"]})
        check(not badh, f"spot check: {len({r['seat'] for r in spot})} seats, file hashes equal the index"
              + (": " + ", ".join(badh) if badh else ""))
        need = {"NA-79", "NA-81", "NA-154", "NA-251", "NA-261", "NA-204"}
        check(need <= {r["seat"] for r in spot}, "spot check includes the five reversals and NA-204")

    # 6. the gaps
    gone = {r["seat"] for r in index if r["document"] == "ECP Form 47" and r["status"] != "retrieved"} - set(f47)
    check(gone == set(X) - set(aiwan.index),
          f"seats with no ECP PDF ({', '.join(sorted(gone, key=B.seat_key))}) are exactly the seats aiwan lacks")

    print(f"\n{len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
