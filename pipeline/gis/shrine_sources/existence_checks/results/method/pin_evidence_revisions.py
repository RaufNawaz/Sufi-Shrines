"""Pin every web_confirmed place's evidence to a permanent revision, so the confirmation can be re-checked forever.

Rauf, 31 October 2026: the web confirmations are acceptable "as long as recorded well and can be reproduced". The
existence check stored each confirmation's URL and a word-for-word quote (verified against the gathered results).
Wikipedia, Commons and Wikidata pages change, so a bare URL can drift. This script asks each wiki's public API for
the page's current revision id and writes a permanent link (`?oldid=` / `Special:EntityPage?oldid=`) beside it,
plus whether the quote is still in the page's title or text today. Nothing is changed in the database.

Reads ../existence_results.csv and the verified database; writes ../evidence_permalinks.csv. Polite: one request
at a time, a user-agent naming the project, a pause between requests. Exits 1 if a confirmation in the final set
has no evidence URL at all.

Usage (from the repo root):
  python -I pipeline/gis/shrine_sources/existence_checks/results/method/pin_evidence_revisions.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent
VDB = HERE.parents[2] / "verified_db" / "shrines_verified.csv"
UA = "ShrinesOfPakistan-research/1.0 (provenance check; https://raufnawaz.github.io/Sufi-Shrines/)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def norm(s):
    """Lower case with all whitespace and underscores removed: rendering inserts and drops spaces around markup."""
    return re.sub(r"[_\s]+", "", s or "").lower()


def pin(url, quote):
    u = urllib.parse.urlparse(url)
    host = u.netloc
    title = urllib.parse.unquote(u.path.split("/wiki/", 1)[-1]) if "/wiki/" in u.path else ""
    if not title:
        return dict(revid="", permalink="", quote_found_today="", parts_found="", note="not a wiki page URL")
    if host.endswith("wikidata.org"):
        api = "https://www.wikidata.org/w/api.php"
    else:
        api = f"https://{host}/w/api.php"
    q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "ids|timestamp|content",
                                "rvslots": "main", "titles": title, "format": "json", "formatversion": "2",
                                "redirects": "1"})
    data = get(f"{api}?{q}")
    pages = data.get("query", {}).get("pages", [])
    if not pages or "missing" in pages[0]:
        return dict(revid="", permalink="", quote_found_today="none", parts_found="", note="page missing today")
    p = pages[0]
    rev = p["revisions"][0]
    # The quotes come from search snippets, i.e. rendered text, so compare with the revision as rendered (the
    # parser's HTML with tags removed and file links decoded), not with the raw wikitext.
    time.sleep(0.5)
    html = get(f"{api}?" + urllib.parse.urlencode({"action": "parse", "oldid": rev["revid"], "prop": "text",
                                                    "format": "json", "formatversion": "2"}))
    raw = html.get("parse", {}).get("text", "")
    text = urllib.parse.unquote(re.sub(r"<[^>]+>", "", raw) + " " + " ".join(re.findall(r'href="([^"]+)"', raw)))
    text = re.sub(r"&#?\w+;", " ", text) + " " + rev.get("slots", {}).get("main", {}).get("content", "")
    parts = [x for x in quote.split(" | ") if norm(x)]
    hits = [norm(x) in norm(p["title"]) or norm(x) in norm(text) for x in parts]
    found = "all" if hits and all(hits) else ("some" if any(hits) else "none")
    perma = f"https://{host}/w/index.php?title={urllib.parse.quote(p['title'].replace(' ', '_'))}&oldid={rev['revid']}"
    return dict(revid=rev["revid"], permalink=perma, quote_found_today=found,
                parts_found="; ".join(x for x, h in zip(parts, hits) if h),
                note=f"revision of {rev['timestamp']}")


def main():
    vdb = {r["place_id"]: r for r in csv.DictReader(open(VDB, encoding="utf-8"))}
    rows, missing = [], []
    for r in csv.DictReader(open(RES / "existence_results.csv", encoding="utf-8")):
        if r["verdict"] != "confirmed":
            continue
        v = vdb.get(r["place_id"], {})
        if v.get("tier") != "web_confirmed":
            continue
        urls = [x for x in r["evidence_urls"].split("; ") if x]
        if not urls:
            if v.get("in_final") == "yes":
                missing.append(r["place_id"])
            continue
        for url in urls:
            try:
                out = pin(url, r["evidence_quotes"])
            except Exception as e:  # recorded, never hidden
                out = dict(revid="", permalink="", quote_found_today="", parts_found="", note=f"API error: {e}")
            rows.append(dict(place_id=r["place_id"], name=v.get("name", ""), in_final=v.get("in_final", ""),
                             evidence_url=url, evidence_quote=r["evidence_quotes"], model=r["model"],
                             run_date=r["run_date"], pinned_on=str(date.today()), **out))
            time.sleep(0.5)
    # A quote of several parts draws each part from a different URL: judge the place across all its URLs.
    by_place = {}
    for x in rows:
        by_place.setdefault(x["place_id"], []).append(x)
    for pid, xs in by_place.items():
        parts = [q for q in xs[0]["evidence_quote"].split(" | ") if norm(q)]
        got = {q for x in xs for q in (x.get("parts_found") or "").split("; ") if q}
        verdict = "every part found" if parts and all(q in got for q in parts) else (
            "some parts found" if got else "not found today")
        for x in xs:
            x["place_quote_today"] = verdict
    with open(RES / "evidence_permalinks.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print("places:", dict(Counter(xs[0]["place_quote_today"] for xs in by_place.values())))
    print(len(rows), "evidence URLs;", dict(Counter(x["quote_found_today"] for x in rows)),
          "pinned:", sum(1 for x in rows if x["revid"]))
    if missing:
        print("confirmed places in the final set with no evidence URL:", missing)
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
