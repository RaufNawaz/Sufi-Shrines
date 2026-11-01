#!/usr/bin/env bash
# Rebuild the shrines x welfare research from its inputs, in dependency order; stop at the first failure.
# Run from anywhere:  bash pipeline/gis/research/run_all.sh
# Needs: the gis venv (PY), StataNow 19 with reghdfe/ftools/boottest and, since 31 Oct 2026, acreg, psacalc,
# ivreghdfe/ivreg2 and estout from SSC (STATA), and the subagent outputs
# already in research/elections, research/auqaf, research/geography (their own builders re-make them).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-$HOME/.venvs/gis312/Scripts/python}"
STATA="${STATA:-/c/Program Files/StataNow19/StataMP-64.exe}"
export PYTHONIOENCODING=utf-8
# Git Bash rewrites Stata's /e flag into a path unless this is set (Stata then idles with no log).
export MSYS_NO_PATHCONV=1

cd "$HERE"
# Upstream, committed, and rebuilt by hand when their inputs change (each exits 1 on a failed check):
#   python -I pipeline/gis/shrine_sources/verified_db/build_verified_db.py  (then prettier the .geojson)
#     reads research/auqaf's register matches as a source since 31 Oct 2026
#   python pipeline/gis/research/elections/build_elections.py
"$PY" build_exposure.py
"$PY" explore_round1.py
"$PY" explore_round1b.py > round1/tradition_split_print.txt
"$PY" build_analysis_panels.py
"$PY" build_election_units.py
"$PY" build_form47_panel.py
"$PY" build_strict_inputs.py        # every judgment layer removed, for S_strict.do
"$PY" explore_round2.py > /dev/null  # round 2 scan: satellite and election outcomes, new exposures
"$PY" build_hex_history.py > /dev/null   # settlement history (GHSL observed epochs, DMSP 1992), uncapped VIIRS growth
"$PY" urs/export_archive_events.py && (cd "$HERE/../../.." && npx vite-node pipeline/gis/research/urs/export_urs_windows.ts)
"$PY" urs/build_auqaf_urs.py > /dev/null && (cd "$HERE/../../.." && npx vite-node pipeline/gis/research/urs/export_auqaf_urs_windows.ts)
"$PY" partition/build_partition.py > /dev/null   # Census 1931 / 1951, transcribed, 209 checks
"$PY" urs/build_urs_panel.py         # shrine x month VIIRS panel, core vs ring; archive and Auqaf urs dates
"$PY" elections/verify_crosswalk.py > /dev/null   # crosswalk vs aiwan 2023 outlines and Gallup's districts
"$PY" elections/form47/check_form47.py > /dev/null  # Form-47 PDFs: hashes, CSSR PDF = xlsx, tags

cd "$HERE/stata"
for f in A_local_premium B_D_district C_elections F_form47 V_packages S_strict R2_settlement U_urs P_partition; do
    "$STATA" /e do "$f.do"
    # Stata in batch mode exits 0 even on error: read the log
    if grep -qE '^r\([0-9]+\);' "results/$f.log"; then
        echo "Stata failed in $f.do; see stata/results/$f.log" >&2
        exit 1
    fi
done
rm -f ./*.log   # Stata's own copies of the logs; ours are in results/

cd "$HERE"
"$PY" summarize_findings.py
"$PY" spec_curve.py          # adds the robustness block to findings.json
"$PY" build_viewer_research.py
cd "$HERE/../../.." && "$PY" pipeline/gis/viewer/rebuild_from_embedded.py --research pipeline/gis/research/viewer/research_payload.json
echo "research rebuilt"
