"""How far today's OSM and GeoNames pulls differ from the committed shrine_sources/external_sites.csv.

external_sites.csv was built on 16 October 2026 (commit f649acc6) from sources/shrine_dbs/osm_overpass.json and
PK.txt, neither of which is on disk any more. On 1 November 2026 the same Overpass query (shrine_sources/overpass.ql,
exactly as shrine_sources/fetch_shrine_sources.sh posts it) and today's GeoNames dump were saved to
sources/shrine_dbs/refetch_2026-11-01/. This reads both with build_external_sites.py's own loaders (load_osm,
load_geonames; module SRC pointed at the new folder, nothing written by that module) and compares them with the
committed file. Wikidata is not compared: its raw files are on disk and recorded.

Tradition, for the counts, uses the rules the district counts use for these two fields: OSM `religion`
(islamic = muslim; blank = untagged) and GeoNames kind via build_district_counts.py's GEONAMES_TRAD (read out
of that file, not copied).

Writes, beside this script:
  external_sites_drift_2026-11-01.csv          counts by source x tradition x kind, committed vs today
  external_sites_drift_ids_2026-11-01.csv      every source_id added or removed, and those whose name or point moved
Changes nothing else.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GIS = HERE.parents[1]
SS = GIS / "shrine_sources"
NEW = GIS / "sources/shrine_dbs/refetch_2026-11-01"
sys.path.insert(0, str(SS))
import build_external_sites as bes  # noqa: E402

bes.SRC = NEW
src = (SS / "district_counts/build_district_counts.py").read_text(encoding="utf-8")
GEONAMES_TRAD = ast.literal_eval(re.search(r"^GEONAMES_TRAD = (\{.*?\})$", src, flags=re.M).group(1))


def trad(df):
    rel = df.religion.fillna("").replace({"islamic": "muslim", "": "untagged"})
    return np.where(df.source == "osm", rel, df.kind.map(GEONAMES_TRAD).fillna("unknown"))


old = pd.read_csv(SS / "external_sites.csv", dtype={"source_id": str})
old = old[old.source.isin(["osm", "geonames"])].copy()
osm, ts = bes.load_osm()
gn = bes.load_geonames()
new = pd.concat([osm, gn], ignore_index=True)
new["source_id"] = new.source_id.astype(str)
for d in (old, new):
    d["tradition"] = trad(d)

cnt = (old.groupby(["source", "tradition", "kind"]).size().rename("committed").to_frame()
       .join(new.groupby(["source", "tradition", "kind"]).size().rename("today"), how="outer").fillna(0).astype(int))
cnt["change"] = cnt.today - cnt.committed
tot = (old.groupby(["source", "tradition"]).size().rename("committed").to_frame()
       .join(new.groupby(["source", "tradition"]).size().rename("today"), how="outer").fillna(0).astype(int))
tot["change"] = tot.today - tot.committed
out = pd.concat([cnt.reset_index(), tot.reset_index().assign(kind="(all kinds)")], ignore_index=True)
out.sort_values(["source", "tradition", "kind"]).to_csv(HERE / "external_sites_drift_2026-11-01.csv", index=False,
                                                         lineterminator="\n")

o = old.set_index(["source", "source_id"])
n = new.set_index(["source", "source_id"])
added = n.index.difference(o.index)
removed = o.index.difference(n.index)
both = o.index.intersection(n.index)
oo, nn = o.loc[both], n.loc[both]
renamed = both[(oo.name.fillna("") != nn.name.fillna("")).to_numpy()]
dist_m = 6371008.8 * np.hypot(np.radians(nn.lat.astype(float) - oo.lat.astype(float)),
                              np.radians(nn.lon.astype(float) - oo.lon.astype(float))
                              * np.cos(np.radians(oo.lat.astype(float))))
moved = both[(dist_m > 1).to_numpy()]
rows = []
for change, idx, frame in [("added", added, n), ("removed", removed, o)]:
    for k in idx:
        r = frame.loc[k]
        rows.append({"change": change, "source": k[0], "source_id": k[1], "name": r["name"], "kind": r["kind"],
                     "tradition": r["tradition"], "lat": r["lat"], "lon": r["lon"], "detail": ""})
for change, idx in [("renamed", renamed), ("point_moved_gt_1m", moved)]:
    for k in idx:
        rows.append({"change": change, "source": k[0], "source_id": k[1], "name": n.loc[k, "name"],
                     "kind": n.loc[k, "kind"], "tradition": n.loc[k, "tradition"], "lat": n.loc[k, "lat"],
                     "lon": n.loc[k, "lon"],
                     "detail": f"was '{o.loc[k, 'name']}'" if change == "renamed" else f"{dist_m.loc[k]:.0f} m"})
pd.DataFrame(rows).to_csv(HERE / "external_sites_drift_ids_2026-11-01.csv", index=False, lineterminator="\n")

print(f"OSM base today: {ts}")
for s in ["osm", "geonames"]:
    print(f"{s}: committed {int((old.source == s).sum())}, today {int((new.source == s).sum())}, "
          f"added {sum(k[0] == s for k in added)}, removed {sum(k[0] == s for k in removed)}, "
          f"renamed {sum(k[0] == s for k in renamed)}, moved >1 m {sum(k[0] == s for k in moved)}")
print(tot.to_string())
