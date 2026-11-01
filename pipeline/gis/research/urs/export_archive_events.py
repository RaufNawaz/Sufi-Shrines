"""Write archive_events.json: every archive row whose Events text is non-empty (id, name, events, verbatim).

Input to export_urs_windows.ts, which parses the urs dates with the site's own parser. From data/shrines.csv.
Run from the repo root: python pipeline/gis/research/urs/export_archive_events.py
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
d = pd.read_csv(ROOT / "data" / "shrines.csv", dtype=str).fillna("")
d = d[d.Events.str.strip() != ""]
with open(HERE / "archive_events.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump([dict(id=r.id, name=r.Name, events=r.Events) for r in d.itertuples()], fh, ensure_ascii=False, indent=0)
    fh.write("\n")
print(len(d), "archive rows with an Events text")
