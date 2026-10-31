#!/usr/bin/env bash
# Rebuild the shrines x welfare research from its inputs, in dependency order; stop at the first failure.
# Run from anywhere:  bash pipeline/gis/research/run_all.sh
# Needs: the gis venv (PY), StataNow 19 with reghdfe/ftools/boottest (STATA), and the subagent outputs
# already in research/elections, research/auqaf, research/geography (their own builders re-make them).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-$HOME/.venvs/gis312/Scripts/python}"
STATA="${STATA:-/c/Program Files/StataNow19/StataMP-64.exe}"
export PYTHONIOENCODING=utf-8
# Git Bash rewrites Stata's /e flag into a path unless this is set (Stata then idles with no log).
export MSYS_NO_PATHCONV=1

cd "$HERE"
"$PY" build_exposure.py
"$PY" explore_round1.py
"$PY" explore_round1b.py > round1/tradition_split_print.txt
"$PY" build_analysis_panels.py
"$PY" build_election_units.py

cd "$HERE/stata"
for f in A_local_premium B_D_district C_elections; do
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
