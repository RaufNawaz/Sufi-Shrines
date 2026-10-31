# Shrines × welfare econometrics: run status (resume file)

_Started 31 October 2026, branch `research/shrines-econometrics`. Rauf is away; this file is how a
resumed session (after a usage cut-off) picks up. Update the checklist as steps finish._

## Rauf's answers (31 Oct 2026, in chat)

- Explore first, then test what holds, then build causal designs. Auqaf DiD was only an example.
- Elections: yes, download public results and commit derived tables.
- Exposure: **main = archive pinned sites (169) + DOAM, every tradition**; archive alone, DOAM alone,
  OSM, GeoNames, Wikidata, colonial gazetteer = robustness.
- Output: a "Research findings" panel in `pipeline/gis/viewer`; code in `pipeline/gis/research/`,
  write-up in `docs/research/`; commit on this branch, **no push, no deploy**.

## Pipeline (all in `pipeline/gis/research/`, Python `~/.venvs/gis312/Scripts/python`)

| Step | Script / dir | Status |
|---|---|---|
| 1. Exposure panel (district, tehsil) | `build_exposure.py` → `exposure/` | done |
| 2. Round-1 scan, BH + source concordance | `explore_round1.py`, `explore_round1b.py` → `round1/` | done |
| 3a. Elections panel (subagent) | `elections/` + `build_election_units.py` (58 stable units, 1993–2024) | done |
| 3b. Auqaf register → places (subagent) | `auqaf/` (126 rows matched, 140 places) | done |
| 3c. Geography/history controls (subagent) | `geography/` | done |
| 4. Round-1 write-up: list of correlations | `docs/research/SHRINE_CORRELATIONS_ROUND1.md` | done (designs A–E listed there) |
| 5. Hypotheses → designs, Stata do-files | `stata/{A,B_D,C}*.do` ran; results in `stata/results/`; `summarize_findings.py` → `findings/` | done (full re-run with geography, 31 Oct) |
| 6. Robustness (sources, Conley, Oster, spec curve) | `stata/`, `spec_curve.py` → `robustness/` | done |
| 7. Viewer "Research findings" panel | `build_viewer_research.py` → `viewer/research_payload.json`; viewer drawer + `--research` flag (subagent) | done (test_research_panel 40/40; view_link, conjecture pass) |
| 8. Final write-up + HANDOVER §9 entry + commit | `docs/research/SHRINES_ECONOMETRICS_2026-10-31.md`, HANDOVER §9.461 (geography: §9.462) | done (commits c7500220..13e1a19f, branch research/shrines-econometrics, not pushed) |

## Notes for whoever resumes

- Stata: `C:/Program Files/StataNow19/` (batch: `StataMP-64.exe /e do file.do`).
- Never write to `shrines_foundation.gpkg` from two processes at once.
- Documentation bias: OSM shrine counts rise with wealth, GeoNames' fall (district_counts/README.md).
  A welfare correlation counts as "standing" only if it survives across sources.
- **Stata from Git Bash:** set `MSYS_NO_PATHCONV=1`, or Bash rewrites `/e` into a path and Stata
  sits idle with no log. SSC installs were refused by the permission system on 31 Oct: only
  reghdfe, ppmlhdfe, boottest, coefplot, ftools are installed. No ivreg2/ivreghdfe/acreg/psacalc/estout:
  use `ivregress`, our own Mata Conley (`stata/_programs.do`) and the Oster approximation there.

## Results so far (31 Oct, before geography controls)

A local premium: partly stands (concordant across sources; halves with mosque placebo; level not growth;
Oster delta < 1). B1 landlessness: stands. B2 Malik-Mirza literacy: null. C elections: null (pre-trend
fails; wild bootstrap p ~0.10). D Punjab Hindu-temple legacy: stands across districts, not within.

## Decisions to put to Rauf in the final message (RULE 5; raised by the subagents)

1. Auqaf: should a register match count as a source for the verified DB's tiers (would promote 46
   unconfirmed places)? Should the 11 districts placed from the analyst's own knowledge stand?
2. Elections: can the 30 hand-added pre-1990 district lineage links stand until reviewed? Is the mixed
   2024 basis acceptable (turnout from Form 47, votes from later revised figures)? Should "Pirzada" count
   as a strict spiritual title?
3. SSC packages (ivreg2, ivreghdfe, acreg, psacalc, estout) were blocked by the permission system: allow?
4. Geography: get an Earthdata login for the Reba–Reitsma–Seto historical-cities file (now 401)? Accept a
   hand-made colonial-to-modern district mapping for the nine Punjab canal colonies (no source has one)?
