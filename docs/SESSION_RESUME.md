# Session resume — the standing work queue

**Purpose: this file is written so a cleared chat costs nothing.** It is the one place a fresh
context reads to know what is in flight, what is next, and what the working agreements are. If
you are starting with no conversation history, start here and read nothing else first.

Keep it current: an item finished is an item struck through with its commit, and an item found is
an item added. A queue that describes yesterday is worse than no queue — the same failure mode
CLAUDE.md's standing findings carry a warning about.

---

## Where the work comes from

**Newest first: [`docs/planning/PERF_COUNCIL_2026-09-04.md`](planning/PERF_COUNCIL_2026-09-04.md)**
— five lenses on *why the archive feels slow to use*, which is the one question every existing
instrument here was blind to. Eight findings shipped on 4-5 September 2026, eight ranked and open,
two council proposals measured and deliberately **not** taken, and a set of null results recorded
so they are not re-proposed. **Read its section 2 first**: the council corrected the headline
number its own baseline had published, and the correction is the most useful thing in it.

Run `npm run perf:interaction` against a preview build to reproduce any figure —
**on an idle machine**, alone. It throttles the CPU to a quarter and then measures main-thread
busy time, so anything running beside it corrupts the result in a believable direction.

`docs/planning/UX_COUNCIL_2026-08-30.md` — four reviewers, one lens each (visual craft;
interaction and mobile flows; information architecture and editorial presentation; accessibility
and Urdu parity), thirty-two findings, eleven of them retracted by re-measuring. The queue below
is that document's ranking, plus what has been found since.

**Read the retraction section of that document before trusting any finding in it**, including the
ones marked measured. The reviewers were required to publish what they got wrong, and the list is
the reason the rest is credible.

---

## Running to-do list (Rauf, 30 October 2026: "set them up as a to do list and work on them as you go")

**Ruled by Rauf, 30 October 2026:** a place recorded by **two independent sources is verified**. One-source places may stay, but for research they must be confirmed real (not synthetic) before use.

1. [x] Viewer: "All shrine records, every source" layer, 3,690 places from `district_counts/sites.csv`, filter by source (any / every / only), sources agreeing (1, 2+, 3+, 4+, exactly 1), tradition, hide archive; popup lists every record with links, a web search link and a satellite link; CSV download of the filtered set. (`rebuild_from_embedded.py --places`, `load_places`.)
2. [x] Viewer, "Test a conjecture": outcome and regressor menus offer every source's counts, not only the archive (district and province: `n_ext_*`), plus verified (2+ sources) counts.
3. [ ] Confirm one-source places exist: **on hold at Rauf's request, 30 October 2026.**
4. [x] Stata and R: run the workbench's generated Stata/R code against the browser's numbers (R 4.6.1 and StataNow 19 are now installed on this PC); then the question of running the tests on a Stata backend (asked in the chat).
5. [x] Research agents (6, launched 30 October): a separate dataset per outcome category in `pipeline/gis/outcomes_by_category/<theme>/`, and a currency audit of every outcome source. Coordinator writes the folder README when they report.
6. [x] Archive pins: 15 moved, imported by Rauf and refreshed through the site and the GIS layer (HANDOVER 9.442). A 16th, Ustad Nuriya: `data/import_2026-10-31b.csv`, **waiting on Rauf to import**. Chandragup kept; Feroz-ud-Din and the two Gandava rows need a person.
7. [x] Stata/R code under each result is self-contained (data embedded) and ends with the viewer's estimates; verified in Stata and R (HANDOVER 9.437).
8. [x] Newer outcome waves into the atlas: done (HANDOVER 9.438). Punjab MICS 2024 and LGHAP 2022-24 not taken.
9. [x] HeiGIT catalog year ("2023", data is the 2026 release) and GRIP4 licence (CC0): check and correct. (The Kummu GDP unit is corrected to 2021 $, HANDOVER 9.438.)
10. [x] Local Stata service (HANDOVER 9.439): the viewer sends a test to Stata on this PC and shows Stata's own output (Rauf: go ahead).
11. [x] Hybrid worker assessed; prompt at `docs/prompts/hybrid_worker_shrine_existence.md`, input exported (HANDOVER 9.440). Rauf runs it.
12. [x] Welfare map: place names, 570 GeoNames places, collision-aware, by zoom (HANDOVER 9.441).
13. [x] Overnight: verify the one-source places with the local models and build the verified shrine database, run by a separate session from `docs/prompts/overnight_verified_shrine_database.md` (Rauf, 31 October 2026). Default tiers set there: `web_confirmed` (one source + quoted web evidence) is separate from `verified` (two sources).
14. [x] Overnight, 31 October 2026 (Rauf: "work overnight to expand the functionality of the tool"): the research viewer gained fixed effects and clustered SEs, the shrine-records filter as a variable, a specification curve, data downloads with Stata/R loaders, a link to the view, and map export (SVG/PNG). Plan and log: `docs/planning/VIEWER_EXPANSION_2026-10-31.md`; HANDOVER §9.444.

## 21 November 2026: cutover to Supabase; the redesign deployed (read HANDOVER §9.512)

**Rauf ruled the cutover** ("move the editing to supabase because we already have all the data"), skipping the
multi-night trial. Final import 11:15, Supabase equal to the sheet, 489 rows. **Supabase is the master copy
from now on.** The parallel-run task was never registered (so it never ran at night) and is now gone from
`install_tasks.ps1`. **The redesign is live** on `1.7`: three commits cherry-picked (`6df0cd6d`, `8f9225e9`,
`c400458b`), without the 22 research commits under the branch.

**Next, for Rauf:**

1. Freeze the sheet: Share → everyone Viewer. Until that's done, the cutover is only on paper.
2. Edit in Supabase: Table Editor → schema `archive` → `sites`. To publish: `npm run data:pull`, commit the
   data files, push `1.7` (step 4 built the same day: the site reads `public/shrines-sheet.csv`).

The v2 public-description import, if built, now goes into Supabase, not the sheet.

## 19-20 November 2026: Supabase live, parallel run started (read HANDOVER §9.511, then `docs/DATABASE.md` "Status on 19 November 2026")

**State.** Nothing committed. Uncommitted: `pipeline/db/` (`backup.py`, `db.py`, `import_sheet.py`, `migrate.py`,
`setup_cluster.py`, `windows/install_tasks.ps1`, new `parallel_run.py`) and `docs/HANDOVER.md`, `docs/DATABASE.md`,
this file, on branch `research/shrines-econometrics`, which already held other uncommitted work. Supabase
(`shrines-archive`, Mumbai) equals the sheet cell for cell; `parallel_run.py` passed its first manual run on 19 November, 20:11.

**Next, for Rauf:**

1. Re-run `powershell -ExecutionPolicy Bypass -File "pipeline\db\windows\install_tasks.ps1"` so the new
   `Shrines DB - parallel run` task (02:15) is registered; check with `Get-ScheduledTask -TaskName 'Shrines DB*'`.
   The agent's own attempt is refused as persistence.
2. Each morning: `Get-Content $HOME\pgbackup\backup.log -Tail 4`. Expect "parallel run ok", a dump line and a
   "supabase … restore drill ok" line. A missed night (laptop off) runs at the next chance.
3. During the trial, edit only in the sheet: a Table Editor edit makes the nightly reload refuse (by design).

**Open decisions (asked in the chat, unanswered):** after how many clean nights to freeze the sheet (cutover);
whether to build the v2 public-description import (`entries/descriptions_public_v2/`; the live sheet is
still all v1, and `build_public_import.py` has no `--public-dir`) or preview it locally first; whether Adil
has been invited to Supabase (role Developer). Not yet checked: that the Table Editor works with the Data
API off, and that the nightly pull keeps the Free project from pausing.

**Redesign:** the kashi tile visual pass is in the worktree `C:\Users\g16\Desktop\Shrines-redesign`, branch
`redesign/visual-2026-11` (4e0943a3); its dev server serves localhost:5173 when started from there.

## 8 November 2026: the Urs Shock, Phases 1 to 3 (read HANDOVER §9.471 to §9.473, then `research/urs_shock/README.md`)

**State.** Branch `research/shrines-econometrics`. **Nothing from 7 to 8 November is committed:**
`research/`, `data/urs_shock/` and `data/sehwan_viirs_eventstudy.png` are untracked, and `docs/` has uncommitted
edits. `data/urs_shock/viirs_daily_p2.csv` is 54 MB, above GitHub's 50 MB warning.

- **Phase 1** (`PHASE1_REPORT.md`): the Sehwan pilot. GO WITH CAVEATS.
- **Phase 2** (`PHASE2_PLAN.md`, `PHASE2_REPORT.md`): ten shrine towns, daily VIIRS. The 1 km core is about
  0.40 log points brighter on urs nights than its control towns (wild cluster bootstrap p 0.033), concentrated in
  five shrines. The welfare characteristics show nothing at n = 10. `Mandatory_Quality_Flag` 1 is "poor quality"
  in Collection 2, not "ephemeral".
- **Phase 3** (`PHASE3_PLAN.md`, `PHASE3_REPORT.md`): two follow-ups, both null.
  - Daytime NO₂ shows nothing, but it is too coarse to see a town at all.
  - Urs places grew like other shrine places: VIIRS growth −0.015, se 0.035, within district.
  - The remaining route to money is the Auqaf auction results for urs-period contracts and each shrine's cash-box
    income. Neither is in the repo; the auction schedules hold no amounts (§9.472).

**Waiting on Rauf (asked in the chat, unanswered):**

1. **Press against Auqaf dates** at Jam Datar, Bulri, Mir Masum Shah and Daira Din Panah
   (`research/urs_shock/inputs/p2_date_conflicts.csv`). Which governs: (a) the press (recommended), (b) the Auqaf
   calendar, the pre-specified base under the 1 November ruling, or (c) drop the four? Every estimate is computed
   all three ways, and no Phase 3 conclusion changes.
2. **Commit Phases 1 to 3?** If yes, what should happen to the 54 MB daily VIIRS file: commit it, gitignore it and
   rebuild it from `p2_extract.py`, or compress it?

## 31 October 2026, evening: Stata tool, team edition live, guides for Adil (read HANDOVER §9.458 to §9.460)

**State.** All committed. `1.7` = `452a5b81` and **deployed** (the public site, plus the encrypted team
edition at `/Sufi-Shrines/team/`, live with Rauf's `TEAM_PASSPHRASE` and pinned `TEAM_SALT`). The working
branch is one docs commit ahead of `1.7` and later ones; it was not pushed at the end of the session.

- **Stata tool, protocol 2** (§9.458): the viewer sends data, the service writes the do-file; diagnostics,
  wild cluster bootstrap (`boottest` installed), robustness panel, reproducible zip. `npm run test:stata`.
- **Team and public builds** (§9.459, `docs/TEAM_ACCESS_PLAN.md`): `VITE_TEAM_GATE`; the public build is
  checked free of team content in every build; the team edition is encrypted (`scripts/team/`).
- **Guides for Adil** (§9.460): `docs/guides/ADIL_DATABASE_SETUP.md` (Supabase and the archive database)
  and `docs/guides/ADIL_RESEARCH_SETUP.md` (research files), copies of two shared docs.

**Waiting on Rauf (asked in the chat, unanswered):**

1. ~~**Supabase:**~~ **Done 19 November 2026** (project created, archive loaded and verified, nightly pull proven; HANDOVER §9.511). Was: create the project and invite Adil (steps in `docs/guides/ADIL_DATABASE_SETUP.md`), then
   say so; the agent then migrates, imports, verifies and points the backups at it (`docs/DATABASE.md`).
2. **Auqaf register** (`pipeline/gis/shrine_sources/registers/`): do the district pass (auction schedules
   by circle, then matching within districts, then a spot-check) so the 480-name Punjab register becomes a
   source in the verified database? It is transcribed but counts nowhere, because names alone match wrongly.
3. **`/about`'s denominator:** `AUQAF_PUNJAB_REGISTER = 534` (from Wikipedia) or the department's own 548
   (its FAQ)?
4. **Adil's laptop:** Mac or Windows, and does he need the Stata tool? The service is Windows-only and its
   do-files say `version 19`; both are small changes.
5. **Urdu review** of the team passphrase page (`scripts/team/shell/index.html`, `unlock.js`): an agent's
   draft.



Rauf: "finalize a database of all the shrines in Pakistan … first build one that has all the shrines that are verified and double checked." Measured from `data/shrines.csv` (489 rows) and `pipeline/gis/shrine_sources/district_counts/archive_location_check.csv`, 30 October 2026:

- **171 described rows, 318 book-seeded rows.** The 318 (Tareekh-e-Lahore 165, Hadeeqat-ul-Aulia 153) have no coordinates, no description, no status; 118 carry `needs_review`. 36 are mosques, 4 graveyards: not shrines.
- **Support:** Field-verified 19 · Source-documented 100 · Source-seeded 368 · Web-compiled 2. Info: Full 19, Moderate 150, Low 320.
- **Pins:** 169 pinned. Against independent records: confirmed 61, near 5, disputed 6, `pin_suspect` 10, GeoNames only 2, **no independent record 85**.
- **Shared pins (placeholders):** four Lahore darbars (Ghazi Ilm Din, Feroz-ud-Din, Tahir Bandagi, Wasif Ali Wasif) on one point; Malik Ayaz on Data Darbar's; Sevapanthi Darbar Gandava on Ayub Shah Bukhari's; Javindi Bibi on Baha'al-Halim's.
- **Strict tier** (Field-verified or Source-documented, no open `needs_review`, pin confirmed independently): **43 rows**. Without the pin test: 109.
- **Scale outside the archive:** deduplicated union of OSM A/B + GeoNames + Wikidata + DOAM = 3,637 places; Chapman estimate ~35,000 (25,900 to 44,100). Punjab Auqaf register: 534.

**The "thousands" (`pipeline/gis/shrine_sources/district_counts/sites.csv`, commit `cd32228c`):** 4,346 source records → 3,690 places (GeoNames 1,856 · OSM 1,194 · DOAM 1,034 · archive 169 · Wikidata 93). Built to count shrines per district, not as entries. **3,482 places (94%) rest on one source**; 215 on two or more. **124 places are in two or more independent sources and not in the archive** (110 Muslim): the natural first pool for a corroborated register. Noise in one-source rows is real (an OSM tier-C sample includes a CNG station). Beside it: `registers/auqaf_registers.csv` (560 named, 13 with a district, no coordinates) and `registers/heritage_monuments.csv` (9,030 monuments, 1,621 `tomb_shrine`, 5,832 not religious).

**Asked in the chat (RULE 5):** what "verified and double-checked" means (the tier rule), whether "shrines" means all six traditions or Muslim shrines only, and whether the 318 book rows are in scope for this pass.

---

## 30 October 2026, night (later): deploy fixed, read-only folders, shrine counts beyond the archive (read HANDOVER §9.432 to §9.434)

**State.** `1.7` = `096b8a08`, deployed (Pages run succeeded): the deploy of `9f2a428b` had failed on the docs index; four place tests and one Urdu budget were stale after the provinces became places. The "Deletion of directory failed" loop was 8,977 read-only folders, cleared (`scripts/windows/clear-readonly-dirs.ps1`). The shrine-count work is in `pipeline/gis/shrine_sources/district_counts/` and the viewer.

**Asked in the chat (RULE 5), record here; ask again if unanswered:**

1. Ten archive pins are placed elsewhere by the DOAM inventory and OSM or Wikidata agreeing (Lal Shahbaz Qalandar ≈ 900 m among them; `archive_location_check.csv`, verdict `pin_suspect`). Prepare a CSV patch for the sheet moving them to the agreeing point, after a person checks each on a satellite view?
2. Give each Punjab Auqaf register entry a district (from the place names many carry, then a person's check), so the official register can calibrate the counts as DOAM does now?

---

## 30 October 2026, late night: verse, data refresh and three deploys (read `docs/_APPEND_422.md`, §9.422)

**State.** All committed and pushed. `1.7` = `9801b63f`; the live site has the verse figures, Gurmukhi originals, language captions, the new Urdu articles, the October cleanup and the 489 row snapshot. Deploys: `606aca00` succeeded; `ca4d3354` failed at its test step (`DATABASE.md` not indexed, fixed in `bb19b05a`); `9801b63f` **deployed successfully** (Pages run completed, 30 October); its CI run was still going at the end of the session, so glance at it (`https://api.github.com/repos/RaufNawaz/Sufi-Shrines/actions/runs?branch=1.7`).

**Answered by Rauf this session** (strike these in the section below): the verse look, the translator credit as "tr. NAME" (approved with the look); the deploy (done); KG evidence whose words left the sheet points to `entries/descriptions/<id>.md` or `data/live_sheet_2026-10-15.csv`; displayed order and tradition excerpts are reselected from the public text, dropped where it no longer allows (Junaidi now has none); the 318 book rows got the full refresh; the approximate pin flag stays off (pin caveats live in `qa_note`).

**Still open, ask again in the chat (RULE 5):** questions 1 to 4 and 6 of the section below (standard editions; romanized songs; Farid in Shahmukhi; "Gurmukhi" or "Punjabi"; `DATA_SOURCE_OPTIONS.md`). The 58 drafted Urdu names in `urdu-i18n/shrine_names_book_rows.tsv` (basis `draft`) and Mint Stop's منٹ اسٹاپ await a reader.

**Next: verse originals, ready to start (Rauf: "I can pick it up when I start work tomorrow").** Rafat's PDF is now on disk at `media-source/books/rafat_bulleh_shah_a_selection.pdf` (gitignored, kept), copied on 30 October 2026 from `C:\Users\g16\Desktop\Abshaar\Bulleh Shah\` (the Z-Library copy; 8,456,393 bytes, md5 `CB62DB3868B3287FE5BC5FC65BE76CB9`, the same size as the Drive file `1izCDHloTDmnAq8X7Sl6q1sb6HlELmswr`). Nothing has been read from it yet. Work: the registry's 9 `open-rafat-*` entries (folios 73, 129, 165, 169, 185, as `rendering_cited_to` gives them), originals on the facing versos; quote only Bulleh Shah's Shahmukhi; then the pipeline in the section below. The same Abshaar folder also holds *Kafian, Baba Bulleh Shah* (PDF, not copied): a possible source for the Shahmukhi of the 36 Shackle renderings, which turns on open question 1 (may an original come from a named standard edition?). Ask that first.

**Before any deploy after a data refresh:** run the Playwright suite too (`MSYS_NO_PATHCONV=1 VITE_BASE_PATH=/ npm run build` in Git Bash, then `npx playwright test --project=chromium --output=<scratch>`); the deploy workflow does not, and that is how two live faults shipped this session. `e2e/palette.spec.ts`'s keyboard test failed once under load and passes alone.

---

## 30 October 2026, late night: the database, the GIS leads and the research viewer (read HANDOVER §9.418 to §9.421, then `docs/DATABASE.md`)

**State.** Everything is committed on `cleanup/perf-stability-security` and pushed; `1.7` was fast-forwarded to `9801b63f` with Rauf's approval in the other session, which watched the deploy (its result is that session's record). `npm run verify` was green at `9801b63f`. Two sessions worked this checkout side by side that night (`shrines-project-1c`: this work; `shrines-project-97`: the verse and deploy work below).

**Done that night** (each in the repo, each verified):

- **Merged shrine leads** (`pipeline/gis/shrine_sources/merged_leads.*`, §9.418, `GIS_FOUNDATION.md` "Merged leads"): Wikidata over OSM, GeoNames dropped, 817 places, 724 leads not in the archive; figure filled only from structured statements (25). Rauf's verdicts recorded: Gurdwara Chowa Sahib's two Wikidata items are one place (`wikidata_duplicates.tsv`; still to merge on Wikidata itself); Samadhi of Bhai Vasti Ram is the archive's Samadh Bhai Vasti Ram (`archive_match_verdicts.tsv`).
- **The GIS viewer** (`pipeline/gis/viewer/index.html`, §9.419, §9.421): blank map, Compare two (bivariate) and Composite modes, a raised tile with an info card, one Wikidata + OSM lead layer, and **"Test a conjecture"**: pre-stated signs, OLS with HC1, Poisson for counts, permutation correlations, Moran's I of residuals, the same test at every unit, a log with Benjamini-Hochberg, CSV/Markdown/JSON/Stata/R exports. Numbers matched a stdlib reference (coefficients to 1e-13). Rebuild without the GeoPackage: `python pipeline/gis/viewer/rebuild_from_embedded.py --leads pipeline/gis/shrine_sources/merged_leads.json`. Exported research findings belong in `docs/research/`.
- **The archive database** (`pipeline/db/`, `docs/DATABASE.md`, §9.420): Rauf ruled it **replaces the Google Sheet as the master**. PostgreSQL 17 + PostGIS on this PC (`~/pgsql-17`, data `~/pgdata/17`, backups `~/pgbackup`, all outside iCloud), localhost only, a login per person, an audit trail of every change, tables in schema `archive` (migration 0002). Import reads every cell back before committing; the export reads identically to the sheet through the build's own parser (489 rows); restore drill and point-in-time recovery both proved. **The sheet is still production**: no cutover yet.

**On hold at Rauf's request (30 October, before sleeping). Ask again in the chat, RULE 5:**

1. **Supabase.** Rauf chose Supabase as the hosted home (open source, web table editor so Adil can edit without a VPN); this PC becomes the backup target. Rauf to create the project, keep its password in a password manager (never in the chat or the repo), invite Adil, then say so. The agent then gives him one pgpass line to add himself, runs `migrate.py`, `import_sheet.py`, the cell-by-cell verify, and points `backup.py` at it. Known limits are in `DATABASE.md` ("Hosting").
2. **Scheduled start and backups are not registered.** The agent's attempt was refused as persistence; Rauf runs it himself: `powershell -ExecutionPolicy Bypass -File "pipeline\db\windows\install_tasks.ps1"`. Until then the server does not start after a reboot and no backup runs on its own. **Start it by hand** (PowerShell): `Start-Process "$HOME\pgsql-17\pgsql\bin\pg_ctl.exe" -ArgumentList @('-D',"$HOME\pgdata\17",'-l',"$HOME\pgdata\logs\startup.log",'start') -WindowStyle Hidden`.
3. **The parallel run and the freeze** (`DATABASE.md` "Cutover"): daily re-import + verify for a few days, then the sheet goes view-only and `scripts/data/build-dataset.mjs` reads the export. That last step is website code.
4. **Defaults in the conjecture workbench** Rauf may want changed: the Benjamini-Hochberg family is the whole log (unit re-runs included); p-values two-sided despite the stated sign; hexagons use H3 neighbours only; the log lives in one browser until exported.
5. **Viewer defaults**: in One measure, an indicator missing at the current unit switches unit (other modes disable it); whole zoom levels (opens at 5, not 5.5); the Compare-two legend's vertical label is cut off ("Night lights whe…"), a small fix still to make.

**Known gaps.** The viewer's embedded welfare data predates the 8 October import (counts 169 sites); a full rebuild needs `shrines_foundation.gpkg`, which is not on this PC. With leads on, 725 markers cover Lahore's hexagons (`test_viewer.js` fails its two hexagon checks for that reason only; `test_viewer_noleads.js` passes). The Stata/R code the workbench writes has not been run (neither is installed). WebKit untested.

---

## 30 October 2026, night: start here (read HANDOVER §9.412 to §9.417)

**Working copy and branch.** `C:\Users\g16\Desktop\Shrines Project`, branch `cleanup/perf-stability-security` (cut 25 October from `d368297`, `docs/CLEANUP_2026-10.md`). Last commit, by Rauf on 30 October at 02:12Z: "feat: verse originals in Gurmukhi, restored lines, verse language labels, new Urdu articles". **Not pushed.** GitHub Pages deploys only on a push to `1.7` (`.github/workflows/deploy-pages.yml`); `origin/1.7` was at `9435527` when last fetched and has none of this branch.

**The sheet.** The import of 30 October is in: the published sheet, read on 30 October and hashed row by row, is byte for byte `data/import_2026-10-30.csv`. The live English therefore carries the 94 public descriptions, Guru Nanak's and Farid's lines in Gurmukhi, and the four restored lines.

**Why the live site does not look right yet.** Rauf, 30 October, with a screenshot of Bulleh Shah's English article showing a rendering as italic prose with "(translated by Christopher Shackle)": "i imported the csv but the poetry still reads like this". How verse is set is site code, and the code of 29 and 30 October exists only on this branch: renderings as centred figures with a colophon credit (§9.414), Gurmukhi originals and the lone verse line rule (§9.415), the language captions (§9.416), and the new Urdu articles in `src/data/urdu-content.json`. The live site runs `1.7`, which sets a rendering as italic prose, shows a Gurmukhi original as plain left aligned text (a two line original runs on as one line), and still serves the old Urdu articles beside the new English. **A deploy fixes it; nothing in the sheet can.**

**To deploy (Rauf's decision, asked in the chat on 30 October).** A deploy of this branch also ships the October cleanup on it (21 commits: Safari fixes, a Content Security Policy, service worker changes; `docs/CLEANUP_2026-10.md` says "not merged and not pushed until Rauf says so"). In order:

1. `npm run data:build`, then `npm run data:validate`. Until `data:build`, `pipeline/urdu_content_qa.py` compares the new Urdu articles with the old English in `data/shrines.csv` and fails on the 94 rows.
2. `npm run verify`, `npm run build`.
3. Commit the refreshed data (`data: refresh snapshot after the 30 October import`).
4. See how the branch relates to `1.7` (`git fetch`, `git log --oneline origin/1.7..HEAD`, `git merge-base HEAD origin/1.7`), push the branch, bring it into `1.7` (merge or pull request) and push `1.7`. The workflow runs `data:validate` before it deploys.

**On this PC (Windows PowerShell 5.1).** `&&` is not a statement separator here: one command per line, or `;`. After the commit of 30 October, Git's automatic tidy up asked "Deletion of directory '.git/objects/00' failed. Should I try again?" over and over. *Diagnosis corrected 30 October 2026 (§9.432): the folders were read-only, not held open; cleared, and `scripts/windows/clear-readonly-dirs.ps1` clears them again if it recurs.* An aborted commit message left `.git/.COMMIT_EDITMSG.swp`; if Vim warns about a swap file, press D.

**Asked in the chat, not yet answered** (this is the record; ask again in the chat, RULE 5):

1. Originals not in the corpus: may an original come from a named standard edition (a *Shah jo Risalo*, a *Hir* of Waris Shah, an edition of Shah Hussain's kafis), cited in the bibliography as the Guru Granth Sahib is?
2. Songs the books give only in romanization (Abbas, Qureshi): write them in Shahmukhi, or show the romanization as the original?
3. Farid's "Ajj na suti" stands in Gurmukhi, as the Granth keeps it: keep, or add the Shahmukhi?
4. Guru Nanak's lines are captioned "Gurmukhi" (the script), not "Punjabi", because one gurdwara article says he composed "in Hindi": keep, or say Punjabi?
5. The translator credit set as "tr. NAME" (§9.414): is it the credit he wants?
6. The four questions at the end of `docs/DATA_SOURCE_OPTIONS.md` (who edits the data; may an edit take minutes to appear; any truly private fields; start step 1, the articles compiled from the repository files).
7. The deploy above.

To check by hand: the restored line `مسجد و چاہ را انکو تعمیر` in Madho Lal Hussain's article (`انکو` is not Persian as printed; Chishti, *Tahqiqat-e Chishti*, p. 441).

**Next work.** Rauf approved all four poetry routes on 29 October, with the rule "the original needs to be there". `entries/verse_originals/README.md` has the state (10 of 179 renderings found) and the table of where the rest are. In order:

1. Rafat's Bulleh Shah: the Shahmukhi of each kafi faces the translation on the verso of the PDF in Adil Ahsan's Drive folder (file id `1izCDHloTDmnAq8X7Sl6q1sb6HlELmswr`). Read the originals of his 10 renderings (and of any Shackle rendering of the same kafi) off those pages, enter them in `entries/verse_originals/registry.json` as found, then run `pipeline/apply_verse_originals.py`, `pipeline/verse_languages.py --write --check <sheet csv>`, rebuild the Urdu content (`urdu-i18n/build_urdu_content.py` after copying the changed `.ur.md` into `urdu-i18n/content/`) and build a new import.
2. Shackle's *Risalo* PDF (Drive file id `1HOEtLylAPFcrkmL5SfOBZnriOl4qMZjW`): does it carry the Sindhi facing text?
3. Khalid, *Walking with Nanak*, p. 144, "God is One, / The Path is One": identify the line (not in the Granth by a BaniDB search; perhaps a Janamsakhi saying). Nothing is inserted until it is identified.
4. The rest waits on question 1.

BaniDB gives the Granth's Gurmukhi exactly (`https://api.banidb.com/v2/angs/<ang>/G`); the cloud sandbox could not reach it and read it through a browser on sikhitothemax.org, but this PC may reach it directly.

**Invariants for any change to a public description:** `python3 pipeline/apply_verse_originals.py --check` (every found original stands above its rendering in both languages), `python3 pipeline/verse_languages.py --check <sheet csv>` (every quoted verse has a recorded language), and `pipeline/build_public_import.py`, which refuses a file whose V1/V2/V3 stamps are not on its current md5. A verse added by hand, beyond the registry, needs V1/V2/V3 again (§9.415 shows the focused form used for the four restored lines).

---

## 9 October 2026, evening — the phone pass (read HANDOVER §9.281)

Phone header fixed (theme into the gear, one language button, title whole); Shared Ground's
strip is interactive (distance bands, search, linked rows and dots); a three-seat mobile council
on Adil's "clunky" — route changes no longer stream the page past, the progress bar no longer
lays out per scroll, a marker tap no longer closes its own sheet, Data Darbar can be tapped
open, Urdu basemap labels are shaped (RTL plugin), sticky iOS hover gone.
**Next:** the map sheet's `height` animation → `transform`; the sheet header over a preview on
phones; Leaflet attribution as a compact control on phones; the tour specs on an idle machine.

---

## 9 October 2026, later afternoon — the explorer pages drawn; sheets; the council queue closed (read HANDOVER §9.279)

The lineage accordion, the figure indexes as sheets (`components/ui/Sheet.tsx`), Shared Ground
as a ring and a distance strip, the Atlas as a mosaic, the palette, `/about`'s facts as tiles,
the Urdu tab bar, the shrine table's listbox semantics. Every changed page's browser specs are
green against a fresh build; **the tour specs have still not run** (they speak aloud).
**Next:** run the whole e2e suite on an unattended machine (`rm -rf dist && npm run build:e2e &&
npm run e2e`); the remaining pages the
plan names — the order and saint pages' lists, the welcome card — in the same idiom.

---

## 9 October 2026, afternoon — the Apple pass continued; /chronology rebuilt (read HANDOVER §9.277)

Settings as iOS inset groups, `/about` tiles and citation cards, the tour panel at 44px, RTL
chevrons fixed (with `rtlChevron.test.ts`), the Urdu wordmark whole on a phone, and
`/chronology` rebuilt around a packed-lane chart. **The e2e suite has not been run over any
of it** — Rauf was at the machine and the tour specs speak aloud (`speechSynthesis` ignores
`--mute-audio`). First thing next session on an idle machine: `rm -rf dist && npm run
build:e2e`, then the full `npm run e2e`.
**Next:** the council's remaining items — the front-door Search as a search well, the palette's
keyboard affordances on a phone, the table-mode list's listbox semantics, Urdu tab-bar labels,
the team half of `/about`.

---

## 9 October 2026 — the Apple pass: calendar, almanac, chrome, the explorer pages, `/graph` rebuilt (read HANDOVER §9.274–9.275)

Rauf's standing direction since this night: **the whole site should read as a professional-grade,
minimalist Apple product.** What that means here and the page-by-page plan:
[`planning/APPLE_PASS_2026-10-09.md`](planning/APPLE_PASS_2026-10-09.md). Shipped: the Urs
Calendar as a compact card + agenda, the whole `/almanac` page, cool neutrals in both themes,
sans display titles and section headings, pill buttons, the welcome card's destinations as an
inset list; then, the same night, the sidebar's destinations as a system list with icons and
descriptions, a **Look** setting (Current / Classic) that reverses the theme, a **Team view**
switch on `/settings` (visible once a browser has followed `?team=1`), and the first pass over
`/typology`, `/chronology` and `/shared-ground` (pills, card rows, stat tiles); then `/graph`
rebuilt under live review — order cards that choose, the network coloured by century with names
on hover, the lineage as a tree of teachers with one row per disciple and the source on demand,
and the two figure lists team-only (§9.274, §9.275).
**Next session:** `/about` as tiles and inset lists, the tour panel, settings as inset groups,
the sidebar's list rows — convene a lean council with the briefs in the plan. If a build dies
with `ENOTEMPTY` on `dist/`, it is iCloud's conflict copies: `rm -rf dist` (§9.275).

---

## 8 October 2026, late — the Mac is in line with Windows; four UI changes; Urdu drafts; deploy

**Read HANDOVER §9.271.** `cloud-ocr-queue` now carries everything: the Windows merge, the
reconciliation branch (`post-import-2026-10-08`, merged at `3b9392d`), the Mac's scheduled runs
(renames `cb746ab`, khulasat 481-488 `3af2103`), the Urdu drafts that turned the deploy gates
green (four cells in `0ef0d76`, Peer Makki's survey section after it; **all unreviewed**), and four UI changes Rauf asked for in the chat: the
shared-ground lens is a map control; the palette has tradition chips and grouped browse mode;
"Not on the timeline" is team-only on `/chronology`; the Urs Calendar grid follows Google
Calendar's conventions. `1.7` and `cloud-ocr-queue` were pushed at `48aa07a`; the deploy
succeeded. CI's full e2e job then failed on six tests, three of them tonight's and three stale;
all six are fixed in the commits after `48aa07a` (HANDOVER §9.271, last paragraph), and the
session closed with those pushed too.

**Switching views:** `?team=1` on any URL turns the team view on and persists it in the browser;
`?team=0` turns it off again (added 9 October 2026). A private window is always the public view.

**Open, asked in the chat on 8 October (late):** review or replace the five Urdu drafts; Shah
Gohar Peer's KG duplicate was resolved under the recommended assumption (keep `shah-gohar-peer`,
one `saintMergeVariants` line — say if the page title should carry the full honorific); the forty
Descriptions, still unanswered from the Windows session; whether the chronology counts line and
the almanac's "day not recorded" strip should also go behind the gate.

---

## 8 October 2026 — the import landed, the site deployed, and what is waiting on Rauf

**Read this first if you are resuming, on either machine.** Since 8 October Rauf works from the
MacBook and a Windows PC; they sync through GitHub. On Windows the repo is
`C:\Users\g16\Desktop\Shrines Project` (setup and gotchas: [`WINDOWS_SETUP.md`](WINDOWS_SETUP.md)).
Never build or commit in the `G:` Drive copy from Windows; it is the Mac's own folder.

**Done on 8 October:**

- **Sheet imported** by Rauf: `data/import_2026-10-08.csv` (the never-imported 10 September set
  plus the 23 September rulings: Bulleh Shah `figure_died` 1758, Baba Farid 1265, Hinglaj Mata's
  `id`). Verified afterwards: the live sheet is 171 × 47 and matches the file cell for cell.
- **Deployed** `794c355` to `1.7`. spiritualsitespakistan.com and GitHub Pages were both serving it
  (Mehr Nastaliq present) about four minutes after the push. The domain follows `1.7`.
- **Two darbars are now public for the first time:** Darbar Hazrat Shah Gohar Peer and Darbar Mian
  Qurban Ali Shah. Their malformed categories used to make the site drop them. **Their Urdu pages
  show English** until the items below are written.
- `0fba8f1`: five checks that were themselves wrong, found during reconciliation (schema rejected
  unmapped rows, the `--reconcile` writer's indent, a UTC date stamp, CRLF in
  `measure_image_shapes.py`, a wrong command name). `cloud-ocr-queue` is green.
- The Mac folder's book-queue commits `0772743` and `d9bcf05` (26 September to 8 October runs, the
  integration stage) had not been pushed. They are now merged into `cloud-ocr-queue` and pushed.

**Merged on the Mac, late on 8 October 2026:** `post-import-2026-10-08` (`8bfa4f7`, `80b9dba`), reconciling
the repo to 171 sites (counts, regenerated fixtures, social card, KG, schemas, the photo list in
CLAUDE.md, emptied "patch imported" allowlists). Full record: HANDOVER §9.270 (written on Windows
as §9.268; renumbered on merge because the Mac's scheduled run had already taken 9.268). Merged
with it: the Mac's two uncommitted scheduled runs, the 37 `shrine_entries/` renames to `<id>.md`
(`cb746ab`) and khulasat 481-488, §9.269 (`3af2103`). `data/provenance.json` was regenerated after
the merge, which gave the two new darbars their content-provenance entries; the KG rebuild changed
nothing but timestamps and was discarded. Local `1.7` fast-forwarded to `origin/1.7` (`794c355`).

**Asked in the chat on 8 October; no answer yet (RULE 5: this is the record, not the asking):**

1. **Urdu, five pieces:** both darbars' observance (`Events`) cells; two strings in
   `urdu-i18n/build_dictionary.py` (Shah Gohar Peer's Location, Mian Qurban Ali Shah's founded
   note); a full Urdu article for Mian Qurban Ali Shah; Peer Makki's Urdu article, now 0.46× its
   English after the field-survey additions; English and Urdu reader-facing source notes for Mauj
   Darya Bukhari, Peer Makki and Shah Jamal. *Question: should Claude draft these, marked
   unreviewed, or will Rauf or a translator write them?*
2. **Shah Gohar Peer appears twice in the KG:** `shah-gohar-peer` and
   `hazrat-sufi-peer-syed-gohar-ali-shah-known-as-shah-gohar-peer` share the altName "Syed Ali
   Gohar" and the dates 729 AH to 825 AH. The merge decides the public URL. *Recommended: keep
   `shah-gohar-peer`.*
3. **Forty Descriptions:** `entries/web-research-2026-09/` holds sourced research on 40 thin
   entries, none of it in the live sheet. *Question: draft them as a separate CSV for review, with
   the Urdu articles flagged as needing a matching revision?*

**Also open, smaller:** README's "35 of the 169 sites are in or around Lahore" is now stale (both
new darbars are in Lahore) and nothing computes it. The draft to Adil
([`ADIL_UPDATE_2026-10-08.md`](ADIL_UPDATE_2026-10-08.md)) should gain one line about the two new
darbars before it is sent.

---

## 14 September 2026 — the entry page's two optional sections come off, behind switches

**Read this first if you are resuming.** Rauf: *"there is english overflowing here and then also,
for the time being remove the shared ground section in the shrtine page and then also remove the
auqaf mosque and make it so that these 2 are toggles that can be turned on and off in the
settings."* Shipped; HANDOVER §9.193–194.

- **Both sections are off by default.** `src/lib/shrineSectionPreferences.ts`, two keys, same shape
  as `toursPreference.ts`. `/settings` has an **Entry pages** section with a switch each.
- **Nothing else moved.** `/shared-ground`, the map's shared-ground lens and the Awqaf site are
  untouched — *the switch removes a block from an entry, never a fact from the archive*, and
  `e2e/entry-sections.spec.ts` asserts that half as hard as it asserts the switches.
- **The "overflowing" English was a Latin run wearing Nastaliq's metrics.** The mosque names
  computed **24.19px on 49.59px leading** against the English view's 16px on 25.6px, because
  `--font-scale-urdu` (1.44) and `--leading-urdu` (2.05) are inherited by a run that is neither.
  **The no-leak guard cannot see this:** it asks whether Latin is *declared*, and this was, for
  years. Every other `[data-latin]` run in the Urdu view carries the same inheritance and only this
  one has been measured.
- **Off has to cost nothing.** `NearbyMosques` fetches a second Google Sheet on mount, so the switch
  is read at the call site; the spec counts requests carrying the Awqaf token and requires zero.
- **Three specs opt in** through `showSharedGroundSection` / `showNearbyMosquesSection` in
  `e2e/fixtures.ts`. `shrine`'s declared-Latin budget in `urdu-no-leak.spec.ts` falls 10 → 6.
- **Pre-existing and not from this work, verified by stashing and re-running on the baseline:**
  `places.spec.ts` ×2 (the `/about` places index builds no links) and `urdu.spec.ts`'s "State of the
  Archive reads fully in Urdu" (`.report-ledger-text` never appears). Someone's queue.

---

## 14 September 2026 — the Urdu reads like Rekhta: a new face, and the furniture off

**Read this first if you are resuming.** Rauf, in four messages: the Urdu still does not look
minimalistic; use `rekhta.org/?lang=ur` as the template; everything at the end should look like
it too; **use the fonts etc from rekhta as well.**

Full record, with every measurement: [`docs/URDU_TYPOGRAPHY_2026-09-14.md`](URDU_TYPOGRAPHY_2026-09-14.md).
The one-paragraph version, because it explains three days of failed spacing work:

> **Noto Nastaliq Urdu's own content box is 2.50em.** `--leading-urdu: 2.05`, set on
> 11 September to stop the lines touching, was *below the face's natural line* — the ink of one
> line necessarily entered the box of the next, and no value under 2.5 could have fixed it.
> Rekhta's face, **Mehr Nastaliq Web**, draws inside **1.79em**. Same leading, real air.

What shipped:

| | |
| --- | --- |
| Reading face | **Mehr Nastaliq Web** (CSaLT, Information Technology University of the Punjab, Lahore; CC BY 4.0, credited on `/about` and in `public/fonts/MehrNastaliqWeb-LICENSE.txt`) |
| Urdu critical path | 481 KB of font → **43 KB**; service-worker precache 481 KB → 202 KB for *every* visitor. `NotoNastaliqUrdu-600/700.woff2` deleted; `-400` kept, unpreloaded, as the per-glyph fallback |
| `--font-scale-urdu` | 1.15 → **1.44**, derived (Noto draws 1.27× larger ink at the same nominal size), so the optical size and the line breaks are unchanged |
| Bold | gone — Mehr has one weight and claims 100–900 so nothing is synthesised. Heading hierarchy moved to size (`--font-scale-urdu-heading`) |
| Furniture | the fact panel de-boxed, the status note de-filled, the bibliography de-bulleted and set LTR, the contents rail widened so all seven entries fit one line |
| Two bugs equally wrong in English | the breadcrumb had **never** drawn an ellipsis (`text-overflow` is inert on a flex container) and cut names mid-word in both languages; the trust badges wrapped one-per-line |

**Watch for:** three codepoints — `ݨ` (Bulleh Shah's Punjabi), `٭` (a Persian hemistich
separator), `ڀ` (Shah Abdul Latif's Sindhi) — are absent from Mehr and fall back to Noto
per-glyph, which breaks the Nastaliq join mid-word. All three sit in quoted verse.
`src/styles/__tests__/nastaliqCoverage.test.ts` fails on a fourth; regenerate its manifest with
`python3 pipeline/build_nastaliq_coverage.py` after any font change.

**Second round, same day** (`97b8095`), after Rauf read the result — HANDOVER §9.192 and
`URDU_TYPOGRAPHY_2026-09-14.md` §5a:

- **A recorded value can be an English sentence.** Five `year_built` values are prose, not
  dates; Bibi Pak Daman's rendered as 329px of undeclared, right-aligned English in the fact
  panel. `looksLikeProse` in `ShrineInfobox.tsx` now tells a sentence from a date — *a word
  next to a number is a unit; three words next to each other are a sentence* — and only the
  sentence is demoted to a secondary LTR block. Prose keeps Western digits; a date takes
  Eastern.
- **`urdu-no-leak.spec.ts` had never seen that shape**, because its two shrine routes both
  carry bare years. A third is added. *Its routes are shapes, not pages.*
- **De-boxing overshot**: 4px inside a row against 17px between them is not grouping when the
  line boxes are 39 and 45px. Label sits on its value; rows take `--space-3`.
- **Chrome gaps halved.** Masthead 412 → 379px, rail 842 → 660px, panel 1037 → ~975px.
- **`--header-height` (56px) has never been the header's height** — 71px English, 95px Urdu.
  Every desktop sticky offset now reads the measured `--page-header-height`. The fact panel had
  been sticking *underneath* the header.
- **Left for someone's queue, measured not fixed:** the *English* contents-rail links are 27px
  against the project's 44px minimum. The Urdu ones are 45px.

**Decision for Rauf — asked in the chat on 14 September, unanswered:**

1. **The category kicker duplicates the breadcrumb in the Urdu view.** In English they are a
   small-caps genre label and a 12px trail — two obviously different objects. Nastaliq has
   neither case nor tracking, so both render as `سکھ گردوارہ`, twice, thirty pixels apart, above
   the title. Hiding the kicker in RTL was tried and reverted (`e2e/nastaliq-metrics.spec.ts`
   asserts it is visible). Which one should an Urdu reader keep?

---

## 13 September 2026 — deployed, bundled, the last two Urdu articles, the entity-page sweep

**Read this first if you are resuming.** Rauf's four-item list for the day, and where each stands:

| # | Asked | State |
| --- | --- | --- |
| — | Merge into `1.7` and push | **Done.** `a62af8f` fast-forwarded to `1.7`; run 34775610348 green; production serves the new citation order and the cool-paper palette. `main` was **not** pushed — the push to a shared branch was refused by the session's permission classifier; run `git push origin claude/website-explorer-improvements-f5bwgk:main` by hand so `main` does not sit 7 behind `1.7`. |
| 1 | Complete the OCR setup, one zip for the other machine | **Done.** `~/Desktop/shrines-ocr-bundle-2026-09-13.zip`, 1.4 GB, 1,653 files, self-checked (`tools/make_ocr_bundle.sh`; HANDOVER §9.187–188). The UTRNet sibling's local patch is now in the repo and the setup scripts apply it. |
| 2 | Merge and deploy (again, after the day's work) | **Done.** `63bd487` (bundle, articles, sweep, docs) fast-forwarded to `1.7`; run 34792150717 green; production's prerendered `/saint/shah-hussain/` carries zero `unreviewed` chips and zero file-path citations. `main` still needs the by-hand push above. |
| 3 | Sweep the remaining pages (saint/order/place/graph…) | **Done** from the one council seat that survived the usage limit, plus own probes. HANDOVER §9.190; `e2e/entity-team-gate.spec.ts`. |
| 4 | Generate the articles for them | Read as the two shrines with no Urdu article: **done**, `urdu-i18n/content/darbar-abul-muali-qadri.md` and `darbar-malik-ahmad-ayaz.md`, `reviewed=false` (§9.189). 170 of 171 rows now carry one. |

**Decisions for Rauf — asked in the chat on 13 September, unanswered:**

1. **Evidence quotes on the public entity pages.** The English sentence under every lineage, kin,
   descent and membership row (and every row of `/tradition/:slug`) is still public; the chips
   and file paths beneath it are now team-only. Gate the quotes too on saint/order/graph and keep
   them on the tradition pages (the seat's recommendation), or keep them public everywhere as
   "the sentence the claim rests on"? Left public until ruled.
2. **`main`** — push it yourself (command above), or leave `main` as a waypoint that lags.

**Standing instruction from the day (memory `feedback_limit_agents_for_usage`):** limit agents to
control usage. The five-seat council cost four terminated seats; run councils lean or not at all.

**Next, in order:** OCR the 42 books on the other machine (unzip, `START_HERE.txt`); a human read
of the 170 Urdu drafts, the two new ones first (spellings to check listed in §9.189); the sheet's
off-schema `category` "Islam" on Abul Muali Qadri, which is what keeps that page out of the leak
matrix; `darbar-mian-qurban-ali-shah` sits in the pending import CSVs and not in the sheet — it
needs an Urdu article only once it is imported.

---

## 11 September 2026 — Rauf's fourteen items, and the next session's first move

Rauf gave a fourteen-item
list on 11 September (recorded in `feedback_direction_2026-09-11` in memory and summarised here),
then three amendments in the same sitting: **Urdu is the main thing**, the books can come last,
and — after seeing the new calendar — **"make the calendar theme different, and in general the
brownish theme looks bland for the website."** Everything below shipped on branch
`claude/website-explorer-improvements-f5bwgk`; ~~nothing was pushed or deployed~~ **deployed
13 September 2026** (see above).

### ~~The next session's first move: the palette~~ — **done 12 September 2026, `c04df25`**

Rauf chose "cool paper + tradition colours" from four options asked in chat. Light ground
`#fbfbfa`, neutral hairlines, black ink; dark near-neutral `#151413`; cobalt and the six
tradition colours unchanged; the dark basemap retint dropped to a 6% saturation ceiling. Screenshots
before/after in the session scratch (light + dark, 1280 + 400). Every style guard and the a11y,
palette-legibility and accent-is-interactive suites green. The paragraph below is the brief as it
stood before the ruling, kept for the reasoning.

The whole site sits on warm beige — `--color-bg: #f9f6f0`, `--color-bg-alt: #f0ebe0`, sand
borders, brown-black ink (`src/styles/tokens.css`, 117 colour tokens, dark block from line 466).
Rauf's verdict is that it reads bland, and the calendar in particular should not look like the
rest of the page. The change is a token edit, not a redesign, and the guards already exist:
`themeFlippingGrounds`, `textColorTokens`, `cssTokensDefined`, `hairline` in
`src/styles/__tests__/`, plus `e2e/a11y.spec.ts` in light **and** dark. Proposed direction, to be
confirmed by Rauf in chat before starting (RULE 5): a cool paper ground (near-white, neutral grey
hairlines, true black ink), Kashi cobalt kept as the one interactive colour, and the six tradition
colours (`--color-cat-*`, already tokens) carrying the site's chroma — which is exactly what the
new calendar's bars use, so the calendar becomes the most coloured surface on the site by design.
Screenshot both themes at 400 and 1280 before and after; the shot script pattern is in this
session's scratch and is trivial to recreate (fresh browser context per route, or the language
preference leaks between routes — that cost one round of screenshots today).

### What shipped (one commit per row unless noted)

| Item | What changed | Commit |
| --- | --- | --- |
| 2 Urdu spacing | `--leading-urdu` 1.9→2.05, word-spacing token 0.12em reaching root **and** form controls, `.article-prose` RTL rule (the prose had been getting 1.75 all along), infobox value `--text-base`, badge leading; `urduSpacing.test.ts`; `docs/URDU_TYPOGRAPHY_2026-09-11.md` | `a3b219d` |
| 3, 4 citation | Two authors, no institution, no address, in `citation.ts`, `CITATION.cff`, `LICENSE-data.md`, `LICENSE`, `codemeta.json`, `datapackage.json`, README, release README; `citation.test.ts` greps for both; footer credit dropped "Harvard Research Project" | `a3b219d` |
| 3, 6 About | Public shape: lede, byline, Scope, four counts, How it is built, Licence, Cite, Corrections. Team shape (`?team=1`): everything it had. `about-merge.spec` runs as the team and adds a public test | `a3b219d` |
| 7 Urs Calendar | Renamed (route kept); month grid with spanning bars, lanes, +N more, popover, phone day-list; Coming-up removed; coverage one row; undated behind `<details>`; `docs/URS_CALENDAR_2026-09-11.md` | `36cf7cf` |
| 8 Search | "Table of Shrines" → "Search" (تلاش); list is one alphabetical list, no category pools; one badge per row | `a3b219d` |
| 9 preview | Location > 60 chars → place vocabulary, else region, else absent; figure clamped to two lines | `a3b219d` |
| 10 labels | Field documented · Book verified · Text documented · Web compiled (values unchanged; `BADGE_GLOSSARY.md` records the mapping) | `a3b219d` |
| 11 tail | Nearby grid removed; Related is four, same order first then nearest (`findRelatedShrines`, tested) | `a3b219d` |
| 12 events | Infobox Events row is bullets, one per `;` segment, `*ʿurs*` rendered as italics | `a3b219d` |
| 13, 14 qualifiers | Founded precision + note, and every "approximate" pill (calendar cards, popover, shrine observances) are team-only | `a3b219d`, `36cf7cf` |
| 5 domains | `docs/DOMAIN_AND_HOSTING_2026-09-11.md` — every shortlisted name free in .com/.org/.pk; Cloudflare or Porkbun; stay on GitHub Pages with a CNAME | `a3b4562` |
| books | `pipeline/books_manifest_2026-09-11.tsv` (45 files, 3 dupes, 42 to fetch, 1,357 MB), `tools/setup_ocr_machine.{sh,ps1}`, `tools/run_new_books_ocr.sh`, `docs/OCR_NEW_MACHINE_RUNBOOK.md`. ~~Nothing downloaded: all 42 files were private~~ **Downloaded 12 September after Rauf shared the folder: 42 of 42 verified, sorted into the Urdu and English intake folders** (gdown refused 7; a curl fallback in `download_books.py` fetched them) | `a3b4562`, 12 Sep commit |

Verified before committing: `npm run verify` green after the two test rewrites the gate caused;
`npm run build:e2e` green; Playwright on the twelve specs the changes touch — result recorded in
the commit message of this commit.

### Still open from the list

- **1 (direction)** is a steer, not a task: prefer work that raises epistemic value (orders,
  chronology, provenance) over gadgets (tours). Recorded in memory; apply it when ranking.
- **Urdu beyond spacing.** ~~168~~ **170** Urdu articles (the last two drafted 13 September 2026,
  HANDOVER §9.189), **0 reviewed**; ~~two pages still fall back to English~~ no page falls back to English
  prose in the Urdu view (`darbar-abul-muali-qadri`, `darbar-malik-ahmad-ayaz`), measured by a
  probe over all 169 `/ur/shrine/` pages. The 15 `urdu-content.json` keys that do not match a
  current id **do** resolve at runtime (that probe is the proof) — do not "fix" them.
- **`Location` prose on the shrine page infobox.** The preview no longer prints a 340-character
  survey paragraph; the infobox still does (Malik Ahmad Ayaz). Not asked for; noted.
- ~~**`e2e/urdu-no-leak.spec.ts` budgets** for `about` (102) and `almanac` (3) are now generous~~
  **Done 12 September, `4db8815`:** re-measured by zeroing the budgets — about 6, almanac 1,
  almanac:list 6.

### Decisions for Rauf — asked in chat on 11 September, **answered 12 September**

Answers, in the order asked: **1** Adil Ahsan and Rauf Nawaz (reversed and shipped). **2** GitHub
issue form only; no address. **3** Yes — both names on the MIT copyright line (done). **4** Urdu
spelling confirmed: عادل احسن اور رؤف نواز. **5** Domain: **wait for now**; research the cheapest
and best hosting instead (addendum at the end of `docs/DOMAIN_AND_HOSTING_2026-09-11.md`:
GitHub Pages now, Cloudflare Pages when the domain is bought, both $0). **6** Books: Rauf set the
folder to "anyone with the link" on 12 September; the download ran the same day. **7** Palette:
**cool paper + tradition colours**, confirmed — in progress. The original questions follow.


1. **Author order.** Item 3 said "Adil Ahsan and Rauf Nawaz", item 4 said "Rauf Nawaz Adil Ahsan".
   Shipped as **Rauf Nawaz and Adil Ahsan**; one-line change in `citation.ts`, `CITATION.cff`,
   `LICENSE-data.md`, `codemeta.json`, `datapackage.json`, README, `release.mjs` if reversed.
2. **A contact address.** `CONTACT_EMAIL` is now empty (it was the college address); the GitHub
   issue form is the only correction channel. A project address (not a person's) brings the
   mailto links back with no code change.
3. **`LICENSE` copyright line** now reads "Rauf Nawaz" alone (Harvard removed). Adding Adil there
   is a copyright statement, not a credit, so it was not done without asking.
4. **Urdu spelling of the names** on `/ur/about`: رؤف نواز اور عادل احسن — confirm.
5. **Domain** — the three decisions at the top of `docs/DOMAIN_AND_HOSTING_2026-09-11.md`
   (which name; whether to buy the .pk; whether to keep the GitHub redirect).
6. **Books** — either set the Drive folder to "anyone with the link" or run the download from a
   logged-in browser per `docs/OCR_NEW_MACHINE_RUNBOOK.md` §4 (cookies).
7. **Palette direction** — see the first move above.

## Done (30 August 2026)

| Finding | Commit |
| --- | --- |
| A mosque emoji labelled Guru Nanak and Shiva in the map preview | `251d3d0` |
| A shared `?selected=` link opened a different shrine, silently | `492b747` |
| The language toggle had no visible keyboard focus, in either theme | `9e2ccaa` |
| The reading-size slider moved no Urdu control and no page title | `6d1ce06` |
| The Urdu shrine page could be left holding slim-index rows for good | `e508648` |
| 174 tab presses across the map; 404 with no `<main>`; two English `aria-label`s; four missing Eastern-numeral sites | `6db6bf5` |
| Two thirds of shrine pages downloaded 92 KB of source notes to render none | `e3adcd9` |
| Every Urdu route downloaded 253 KB gz of article prose | `9a4f227` |
| A map marker could not tell its photograph had stopped existing | `49e5527` |
| The pin that had a tap target was exactly the pin that did not | `1d39105` |
| The search-document builder with the tests on it was not the one that ran | `7fe1b2a` |
| Two Urdu URLs published a file the router could not resolve | `287ef2a` |
| An Urdu reader could not find a figure by their Urdu name | `0fb1a10` |
| The archive called itself something 88 of its 171 sites are not (English half) | `730f045` |
| Four entries published a note addressed to a colleague in a public field | `68173c4` |
| The seven badge definitions, derived for review | `ce4a0c3` |
| Filters changed the URL and the list and never the map | `b768cb5` |
| Four entity routes answered an unknown slug by silently becoming the map | `f95c7ad` |
| The archive search palette announced nothing, and both comboboxes lied | `1093709` |
| Thirteen section-header treatments, and six headings with no class at all | `c472ce7` |
| Starting a guided tour dropped focus to `<body>` and announced nothing | `38e6eca` |
| The accent that means "interactive" painted 120 data marks and a chart bar | `1db5eca` |
| The photo strip ran left-to-right in Urdu while its own arrows ran right-to-left | `571607a` |
| Search said 44 matches and showed 40, silently | `d096824` |
| A shrine named its order and never linked to it — the graph's one one-way edge | `4ba4b8a` |
| The shrine page overwrote its own clean share snippet with raw markdown | `68c1e35` |
| `/about` ruled its section headings off at two different x, nine at one and fifteen at the other | `870db33` |
| The rename missed the footer, which sits under every page and all ~800 prerendered files | `73ee903` |
| `/graph` opened "the Sufi orders and saints" over a list where 64 of 134 figures are neither | `73ee903` |
| A figure-search assertion followed a gurdwara to the almanac, because `hasText` is a substring | `639e069` |
| The rename missed `index.html`, so ~940 prerendered pages still said "Sufi shrines" | `b9e04f3` |
| Three routes' bundle budgets sat at exactly zero headroom, six more under 3 KB | `4e655bb` |
| The kin reading pile held nine relatives the archive records and never names | `400a250` |
| Fourteen pages described the homepage rather than themselves, in English on the Urdu half | `0534a91` |
| The newline invariant RULE 4 names was in a script nothing in the build path calls | (this cycle) |
| A pir-brother is not a teacher; both scanner piles worked out | `9c4eeb3` |
| RULE 4's asterisk guard ran only where a person was already being careful | `827068b` |

### From the knowledge-base council (30 August 2026)

Ranked queue, four decisions for Rauf and the five raw reports:
[`docs/planning/KB_COUNCIL_2026-08-30.md`](planning/KB_COUNCIL_2026-08-30.md).

| Finding | Commit |
| --- | --- |
| 48 measurements dated a day that had not happened, the catalogue of wrong measurements included | `0c72998` |
| The coordinate gate had a baseline, an exit code and no caller | `3206a7e` |
| The schema gates read one dataset file and the site ships another | `9552e47` |
| Three closed vocabularies enforced by nothing; `/about` is two active sites short | `910b907` |
| The only hard error on a category rejected three the archive uses | `692ef14` |
| Every kg guard compared the graph to another kg artefact, never to the dataset | `0debf21` |
| CLAUDE.md's "107 citing three or more sources" was 103 | `070f0ab` |
| "Eight slugs carry live photo URLs" — fifteen do, and seven served half the photographs | `df318c3` |
| The published schema described 11 of 44 columns and omitted every provenance one | `0c6cc49` |
| `.find()` flattened eleven compound silsilas out of the data release | `372709e` |
| The 544→533 correction reached one file of three, twice | `3801d99` |
| "Already withheld from every page" was never true of the payload | `48d355c` |
| The almanac said 52 sites record no observance; 51 of them do | `216829d` |
| Four contradiction disclosures were keyed to a slug the site does not use | `fbf29bb` |
| The four unsourced order memberships were the four the guard could not see | `a53b350` |
| An Urdu reader who browsed English first got the English article, permanently | `fc453b9` |
| The infobox withheld the date note whenever the year was missing — 28 entries | `0a02e72` |
| A two-decimal locality guess was printed as a five-decimal coordinate | `60ddb15` |
| Sixteen Latin budgets re-measured; the almanac's went 47 to 3 | `4fbd727` |
| All 64 place pages were unreachable by an Urdu search query | `1db2775` |
| `/chronology` was reachable from nowhere in the application | `f6823ec` |
| A phone opened the map with a third of the archive off-screen | `ff5b185` |
| Seven graph links 404'd in production only, and left-click hid it | `e8bc1af` |
| 111 of 112 marker photographs were ellipses, and Leaflet was sizing them | `071a870` |
| Seventeen measurements in the UI lane were dated a day that had not happened | `4d3a82b` |
| 290 of the archive's 459 entity pages could not be cited | `2357fd3` |

---

## Next, in order

Each item names what a reader loses, so the ranking can be argued with rather than just followed.

~~1. **82% of on-screen pins do not receive a tap at their own centre.**~~ **Closed 31 August
    2026.** Measured before believing it, and it was **90%**, with a median nearest-neighbour
    distance of **1 px** — 169 markers forming **21 visually distinct shapes**, the largest holding
    **66 sites**. Put to Rauf as four costed options
    (`docs/planning/MAP_PIN_DENSITY_2026-08-30.md`); the ruling was **fan on tap, and leave the
    resting map alone**. Shipped as `src/lib/map/spiderfy.ts` + `e2e/marker-fan.spec.ts`, which
    asserts both halves — the fan works, *and* no clustering arrived by the back door.
    **Amended by Rauf, 1 September 2026: the tap gesture went.** A tap on a pile now flies the
    map toward it, and whatever depth cannot separate (10 sites share exact coordinates) fans out
    on its own at z16, animated, gathering on the way back out. Ruling and the measurements
    behind the threshold are appended to the density doc; the spec was rewritten to hold the new
    contract, and `selectMarker` in `e2e/fixtures.ts` now taps until a tap lands as a selection.

    **What was deliberately not fixed, and is still true:** the map still opens looking like a
    21-entry collection. A reader has no cue that 66 sites are under one mark until they tap it.
    That half was considered and declined, and the spec holds the decline in place rather than
    letting it drift.

~~The queue has nothing else on it that an agent can take without a decision.~~ **It has
twenty-three more as of 30 August 2026**, from a second council convened that evening on a
different brief — the first asked what is broken, this one asked what the archive should *become*.
Findings, retractions and the ranking are in
[`docs/planning/UI_COUNCIL_2026-08-30.md`](planning/UI_COUNCIL_2026-08-30.md); the top of it is
reproduced here so this file stays the one queue.

**Read that document's "the numbers the council got wrong" section before trusting any figure in
it.** Three headline numbers did not survive re-measurement, one of them inside the finding that
has already shipped — it said 524 entity pages and 94 places, and it is 459 and 29.

2. **U-1 · An Urdu reader is served the English article. Two mechanisms fixed, the race still
   open.** *Partially closed 30 August 2026.*

   Confirmed before believing it, and the council's framing was too narrow. Measured over a
   12-entry sample: after visiting the English map first, **9 rendered a different article and 8
   of those rendered materially more English** — Latin share of the article body going from 6–20%
   on a clean start to 45–79%. `shrine-of-shah-yusaf-gardez` 8% → 53%, `kali-bari-mandir`
   0% → 70%.

   **Two real defects, both fixed, and they had to be fixed together.** `fingerprintShrines`
   hashed name, founded and the *English* description length; the Urdu merge writes
   `Description Urdu`, so a merged dataset and its English source were indistinguishable and
   `adoptCsvResult` kept the English one as a no-op. Teaching the fingerprint to see Urdu fixes
   that — **and opens a second hole**, because `fetchShrines` awaits the Urdu *seed* but not the
   Urdu *article payload*, so a CSV that lands first is built English-only and would then be
   *adopted* over a merged dataset instead of discarded. `adoptCsvResult` now re-merges against
   the current payload state before comparing. Held by
   `src/hooks/__tests__/datasetFingerprint.test.ts`, mutation-checked.

   **What is still wrong, and it is not what the finding said.** The remaining defect does not
   need an English visit at all. Loaded five times from a *clean* context,
   `/shrine/darbar-hazrat-tahir-bandagi-qadri?lang=ur` settles into **one of two different
   articles** — 11,115 characters at 30% Latin, or 4,021 at 55% — and a 15-second floor does not
   change the split. So the article payload races the dataset build on every load; an English
   visit only makes the wrong outcome likelier. **Next step: instrument which of the two states
   the payload subscription is in when the page settles**, rather than measuring the rendered
   text, which cannot tell a lost merge from a slow one.

   **No e2e spec was added, deliberately.** A browser assertion of "no English after an English
   visit" would fail intermittently for a reason unrelated to its name, on a suite the other
   session also runs. The flakiness is the finding, not a reason to encode it.

   *And the standing lesson:* **a suite whose every case starts clean cannot see a defect that
   needs a dirty start.** Every existing Urdu spec opens a fresh context, which is why this lived
   this long — the same shape as the gallery specs that asserted against images the browser had
   never requested.
~~3. **J-1 · A phone opens the map with a third of the archive off-screen**, including 14 of 14
    Nanakpanthi/Udasi darbars and 16 of 36 Hindu temples.~~ **Closed 30 August 2026**, `ff5b185`.
    Fixed centre and zoom against a portrait viewport plus the sheet. Does not reopen the
    pin-density ruling: the resting map is unchanged.

~~4. **IA-1 · `/chronology` is reachable from nowhere** — 0 links across 81 rendered pages, while
    prerendered, in the sitemap at priority 0.7, and rendering 171 shrine links.~~ **Closed
    30 August 2026**, `f6823ec`. Six e2e specs exercised it and every one arrived by `page.goto`,
    which is why it survived that long — the standing lesson being that a route reached only by
    `goto` in its own tests has no evidence a reader can reach it at all.

5. **IA-2 · Desktop has no top-level navigation at all** — `.tabbar` is hidden at ≥641px, and five
   routes hang off one component that renders only when nothing is selected.

### Performance council — what shipped, and the one thing still unmeasured

**Twelve commits, 4–5 September 2026.** Eight council findings plus four defects found while
fixing them. `npm run verify` green (178 files, 1504 tests); `npm run e2e` 519 passed, 3 failed —
**and those 3 fail identically at the pre-session commit `35bb63d`**, verified in an isolated
worktree, so they are environmental and not from this work. (The map route's `load` event never
fires here; the app renders, but a subresource hangs, almost certainly MapTiler being unreachable
from this network.)

**Still open, and it is the timing comparison itself.** Four attempts produced no usable
before/after numbers — two contaminated by concurrent builds in this session, one by a stale
`dist/` another session had rebuilt under a different base path, one blocked by that session's CPU
load. **The instrument is fine; the machine was never free.** Re-run
`npm run perf:interaction -- --only lang-toggle,route-nav,select-marker` against
`npm run build:e2e && npm run preview`, **alone**, when nothing else is working in this tree.
Baseline to compare against is in the council document's table.

**What is verified regardless of timing**, by evidence contention cannot distort:
MapTiler requests on a language toggle **27 → 5** (0 style.json, 0 sprite, same GL canvas);
**168 of 168 markers survive** a language change, asserted by element identity; the citation date
guard fails 3-of-4 under `TZ=Asia/Karachi` before the fix and passes 4-of-4 after; both caches
mutation-checked.

**The lesson this cycle paid for twice, now encoded in the harness:** a preflight that asks for
HTTP 200 will get it from a completely dead application. `dist/` is shared state here, and
`vite preview` answers an unmatched path with the SPA fallback, so both the document *and* a HEAD
probe for a missing script return 200. The check now fetches the first script and requires a
JavaScript content type.

### From the performance council (4 September 2026)

Ranked by what a reader feels; full evidence and the measured null results in the council document.

6. **Every language, filter and lens change destroys all 169 markers and builds 169 new ones**
   (`ShrineMarkers.tsx`) — ~2,700 listener registrations and 114 `<img>` re-created, measured floor
   16.8 ms at 4× for the DOM half alone. Only the tooltip and three attributes are
   language-dependent. Wants reconciliation against `markerMapRef` rather than a layer-group
   teardown. **The largest remaining item.**
7. **The browse directory renders all 171 rows unwindowed and unmemoized** (`MapSidebar.tsx`) — a
   filter press costs 99–218 ms in table mode against 72 ms with the list closed, on a path the
   reader chooses deliberately from `/settings`.
8. **The sidebar animates `width` and `height`**, neither of which can be composited — the phone
   sheet animates height 184→641 px over 250 ms, re-laying out up to 169 rows ~15 times per gesture.
9. **124 KB of provenance JSON ships on every shrine navigation** for a panel behind `?team=1`.
   Zero CPU cost — it is bytes, not milliseconds, so it is ranked here rather than higher.
10. **Nothing warms the `ShrinePage` chunk** before a tap the marker preview has already made
    unambiguous — ~196 KB across 15 chunks requested *after* the tap.
11. **38 of 114 marker photographs are fetched at full resolution to paint a 30 px circle**; 14 are
    this repository's own, totalling 4.7 MB. `thumbnailUrl` only rewrites Wikimedia URLs.
12. **Zero `contain` / `content-visibility` in 14,145 lines of CSS.** Explicitly unmeasured — the
    list scenario it would affect is not yet in the harness. Add the scenario before acting.

### Decided by Rauf, 5 September 2026

**The marker flight duration — shown before deciding.** Centralised as `FLIGHT_DURATION_S` in
`src/components/map/mapMotion.ts` (it was a bare `0.9` at four call sites) and **left at 0.9**.
Rauf compares 0.9 / 0.65 / 0.45 on the dev server, which hot-reloads on that one constant, and
rules afterwards. The measurement is recorded beside it.

~~**A citation can be dated a day that has not happened.**~~ **Fixed 5 September 2026** (`2ddacb6`)
— `localIsoDate` in `src/lib/data/citation.ts`, mutation-checked under `TZ=Asia/Karachi`.
`AlmanacCalendar` and `OfflineDataBanner` use the same call and were **deliberately left**: the
almanac compares two values that both go through it, so it may be internally consistent, and
deciding that is separate work.

### Superseded — the original framing

**The marker flight duration.** One tap fires **34 `zoom` events**, each reaching **170 listeners**
(169 markers plus the GL basemap) — so ~5,750 `Marker.update()` calls and 34 unthrottled
`jumpTo()` per tap. Halving `duration: 0.9` to ~0.45 halves both fan-outs, and a shorter flight
plausibly reads as *more* responsive rather than less. **Not done, because it is a design decision
and you made it on 1 September** ("tap flies, depth fans, motion glides"); halving a motion
constant you tuned last week is a design change wearing a performance argument. Related and
uncontroversial either way: the duration is written at **four sites** rather than once in
`mapMotion.ts`.

**A citation can be dated a day that has not happened.** Found while measuring, out of that
council's brief and not fixed. `src/components/shrine/CiteThisEntry.tsx:70` and
`src/lib/data/citation.ts:71` build the *accessed* date with `toISOString().slice(0, 10)`. The
archive's primary audience is UTC+5, where **every visit between 00:00 and 05:00 local cites
yesterday**. `CiteThisEntry` is worse than inconsistent — line 70 takes the date in UTC and line 74
takes `now.getFullYear()` in local time, so on 1 January the year and the date inside one citation
can disagree. It matters here more than it would elsewhere: the accessed date exists *because* the
sheet is live and can change under the reader, so it is the field carrying the provenance claim.

The rest of the ranking, and the items that need Rauf rather than an agent, are in the council
document. What was already in "Waiting on a person" below still stands.

---

~~**Left from the header work:** `/about` still shows two right edges.~~ **Closed 31 August
2026.** Measured before believing the note, and it was nine headings at x=767 against **fifteen**
at x=1054, not seventeen — the note's own count was a heading out. The cause was not the
containers as such: `.about-section` carried `max-width: 68ch` and `.coverage-section` carried
none. The measure moved onto the prose inside the section, so the tables and bar rows keep the
width they need and all 24 headings now rule off at one x. `e2e/typography.spec.ts` asserts both
halves — one edge, *and* prose still under 700px — because deleting the measure would have passed
an edge-only test and given the reader 130-character lines. The `.settings-page` `max-width` this
note pointed at is a different bug and is still there.

~~**Left from the share-snippet work:** seven index routes ship the map's blurb as their
description; and `hreflang` appears on `dist/index.html` only, zero on the ~800 other prerendered
pages.~~ **One half fixed, the other half retracted — 30 August 2026.**

**The `hreflang` half was never true.** It was measured against a local `npm run build`, and
`replaceHreflang()` *strips* all three alternates when `enUrl` is falsy, which it is whenever
`SITE_URL` is unset. Re-run with `SITE_URL` set, **941 of 942** files carry their alternates, and
`.github/workflows/deploy-pages.yml` sets it on every deploy. The deployed site has always been
correct. **A local build produces different `<head>` output from the deploy** — no canonical, no
hreflang, an empty sitemap — so any head-level measurement taken locally is measuring the wrong
artefact. The build says so in one line that is easy to read past.

**The description half was real, and the cause was not the seven routes.** `index.html` is the
template every prerendered page starts from, and its `<head>` still said "An interactive map of
**Sufi shrines** across Pakistan" — the string the 30 August rename had already corrected in
`UI_TEXT.en.siteMetaDescription` and not here. So eight routes and their Urdu mirrors described
the archive as Sufi shrines, `/graph` among them, whose own intro had just been corrected for
making that exact claim about that exact data. Both template strings now match the shipped ones,
and `staticTemplateCopy.test.ts` ties `index.html`'s description to
`UI_TEXT.en.siteMetaDescription` so they cannot drift apart again — while explicitly permitting
`/Sufi-Shrines/`, which is the repository name and would have taken the site down if a sweep had
banned the string outright.

~~**Still open:** the seven routes inherit the root's description, and the Urdu edition ships an
English one.~~ **Both closed the same day, and the cause was a third thing again.**

Two of the seven *already had* a description. `STATIC_PAGES` carried a `descEn` for `/graph` and
`/almanac`, written for exactly this; the `APP_ROUTES` loop runs afterwards, writes the same two
files, and set no description at all — so it overwrote both. **The defect was a second writer
silently discarding the first**, which is the third time in two days that the answer was a
mechanism rather than a missing value. Those two entries are deleted rather than superseded: a
dead entry that looks effective is how this happened.

**The Urdu half needed no fluent speaker after all, and that is the part worth keeping.** Every
one of these pages already opens with a reviewed sentence saying what it is, in both languages —
`almanacIntro`, `graphExplorerIntro`, `chronologyIntro`, `sharedGroundPageLede`, `typologyIntro`,
`settingsIntro`, `reviewIntro`. Quoting seven reviewed Urdu sentences is not authoring seven, so
all fourteen pages now describe themselves in the reader's own language. `scripts/lib/
routeDescriptions.mjs` holds them verbatim and `routeDescriptions.test.ts` asserts
character-for-character equality with the UI strings, so a quote cannot drift from the page it
quotes. `leadSentences()` shortens them for a `<meta>` tag on whole sentences, never mid-clause.

**The rule this generalises to, and it is worth reaching for before writing new copy:** the page
already says what it is, in both languages, and a description that is not the page's own words is
a second place for the archive to describe itself from.

Still English-only, and genuinely Rauf's: `/about` and `/coverage`, whose descriptions are not
built from a UI string. `/report` keeps the site blurb deliberately — it is a redirect stub whose
canonical points at `/about`.

## The corpus scanners are worked out — of one of the archive's two prose corpora

**Scope correction, 30 August 2026 (KB2-8).** The sentence below says the piles are worked out, and
that is true of `data/shrines.json` and **unmeasured for the markdown corpus**.
`scripts/data/lib/sentenceScan.mjs` reads `data/shrines.json` rows and nothing else. The archive
also holds **48 hand-written prose entries** — 39 in `shrine_entries/`, 9 in `entries/` — and it
already treats them as evidence: **17 relations in `data/kg.json` cite 10 of those files as their
`source`.** A pass that does not read a corpus the graph cites is a pass with a named gap, which is
the same shape as HANDOVER §9.161's lesson that a scanner missing ties inside its own rows is a
sample rather than a pass.

**The yield is low and that is measured, not assumed.** The council reviewer read all 45 candidate
sentences that corpus offers and found **one** ambiguous case — no new edge. So this is a
correction to the *claim*, not a queue item: nobody should re-read those 45, and nobody should
repeat "the piles are worked out" without the qualifier.

Both reading piles were taken to the end on 30 August 2026, and the result is a negative worth
recording so nobody re-reads them looking for edges.

**Kin: 30 to read → no unrecorded edge.** Every candidate was already in the graph — Bahadur Baba
as Kaka Sahib's father, Shah Kamal and Shah Jamal as brothers, Shah Ali Akbar eight generations
from Shams Sabzwari, Bhittai from Shah Abdul Karim Bulri, Bebe Nanaki and Guru Nanak. What the
pile held was family the archive states and *cannot name*, and `kinNotes` had two entries in it.
It has twelve.

**Lineage: 36 to read → one finding, and it is a non-relation.** A *pir-bhai* is a fellow disciple
of the same master, which no relation type here holds. Recorded, not acted on: one sighting is not
a vocabulary.

**And what is left is not agent-work.** `scripts/data/measure-kb-gaps.mjs`, run after both piles:
**434 gaps closeable only by evidence** — the archive does not record it, and RULE 2 says an agent
may not supply it — **135 by human review**, 20 informational (long slugs, and renaming one breaks
a published URL), and 4 that already carry a written adjudication. There is no pile left that
reading harder would move.

**Found 30 August 2026 while looking for what a reader sees where the archive is silent:** the
guard RULE 4 names — *"refuse-to-write if any long Description has lost its newlines"* — exists
and **was not in the build path**. It lives at `pipeline/append_new_shrines.py:155`, which runs
only when a person appends shrines by hand. `data:build`, `data:validate` and `verify` never
called it, so the archive had no standing protection against the single most destructive thing
that can happen to its prose: a TSV export, which strips newlines inside cells silently and
flattens every heading, bibliography item and paragraph break in all 169 entries at once. Nothing
errors. The site loads. Now `scripts/data/validate-description-structure.mjs`, in
`npm run data:validate`, with a distinct message for the one-entry case and the 169-entry one —
they are different emergencies and must not read alike.

**One entry has already lost them, and it needs a person.** *Sant Baba Asudaram Darbar (Panno
Aqil)* is 1,339 characters in a single unbroken block — the archive's only entry with no
bibliography and its only entry with no paragraph break. Whether an import flattened it or it was
written that way cannot be told from the data, which is precisely the problem: the failure leaves
no mark. It is recorded as a named exception rather than fixed, because deciding where a
surveyor's sentences divide is editorial work on someone else's prose (RULE 2) and the sheet is
production (RULE 3). The test fails if the exception ever stops being true, so paragraphing it in
the sheet will tell you to delete the line.

**The orphaned-guard sweep, finished 30 August 2026 — and the answer is reassuring, which is why
it is written down.** Two of RULE 4's four named checks turned out to live in hand-run paths, so
the obvious next question is how much of the rest of the repo is like that. Measured across every
gate-shaped script (`check-*`, `validate-*`, `verify-*`) in `scripts/`, `scripts/data/` and
`pipeline/`:

**14 gate-shaped scripts · 9 reached by `verify`, `build`, `e2e` or CI · 5 reachable only by
hand — and all five for a defensible reason.** Three need the network
(`validate-images.mjs`, `check_image_liveness.py`, `check-live-sheet.mjs`, which reads production)
and two need a file a person exports (`validate_shrines.py`, `check_descriptions.py`). None is an
invariant that could be running automatically and is not. **The two orphans were specific, not
symptomatic**, and the sweep is recorded so nobody re-derives it.

*Measure the instrument first:* the sweep's first pass reported **16** orphans. It was counting
`measure-*` scripts — which are instruments, not gates, and correctly manual — and it looked for
filenames in the CI workflows when CI invokes `npm run <name>`. That alone mislabelled
`check-production-base.mjs`, which `verify:pages` calls. The corrected pass is the one above.

**One thing the sweep turned up and did not act on:** the newline rule now has **three**
implementations — `pipeline/append_new_shrines.py` (on append), `pipeline/check_descriptions.py`
(on a mid-pipeline file) and `scripts/data/validate-description-structure.mjs` (on the dataset,
in `data:validate`). Left alone deliberately: they guard different artefacts at different moments,
which is not the same defect as `searchDocs` having two drifting copies of one map. Worth knowing
before a fourth is written.

**Checked independently, and the conclusion holds — but the reason is sharper than "different
artefacts", and matters if anyone tries to harmonise them.** The three use *different thresholds*,
and each is right for its own input. `validate-description-structure.mjs` needs
`LONG_ENOUGH = 600` and an allowlist because it runs over the whole dataset, which legitimately
contains short entries and one long unbroken one. `append_new_shrines.py:155` asserts
`"\n" in desc` unconditionally, with no threshold — correct there, because its inputs are the four
hand-authored `entries/entry_*.md` files, measured at 8,923–18,373 characters with 113–141 newlines
apiece. A markdown entry of that size with zero newlines is unambiguously damaged; a 39-character
row in the dataset is not.

**So do not give the append script a length threshold to "match".** It would pass a TSV-stripped
short entry that the unconditional assert catches. I set out to report these two as disagreeing and
they do not — the difference is the point.

**A photograph that cannot be fetched used to offer itself anyway — closed 30 August 2026.**
Measured on `/shrine/gurdwara-sacha-sauda`, whose only image 404s: the gallery rendered one tile,
the tile was a `<button>` announcing *"Image 1: Open image"*, and pressing it opened the lightbox
full-screen over a broken image with **no text in it at all**. A sighted reader was invited to
open a picture that does not exist; a screen-reader user was told there was one and then handed an
empty dialog. Three entries were in that state, and it is not a fixed list — `check_image_liveness.py`
went 53 → 54 in four days when a host's certificate expired.

A photograph that cannot be fetched is now treated as a photograph the archive does not have,
which is what it is, and which is how the **51 entries with no photograph already render**: no
gallery section at all. No new sentence, so no Urdu to author. `e2e/gallery-dead-image.spec.ts`
injects the failures rather than pointing at a URL that is dead today.

*Three drafts of that spec asserted against a page whose images had never been requested.* Gallery
images are `loading="lazy"` below a long article, so on an untouched page the browser never asks
for them — nothing is fetched, nothing can fail, and the fix reads as broken. **Anything testing
image failure has to scroll the gallery into view first.** Two earlier implementations were wrong
the same way and are recorded at the code: a listener on the grid never fired (`error` does not
bubble, and React binds media events to the element), and matching a failed `<img>` back to its row
by URL prefix marked the wrong one dead — every Wikimedia Commons URL here shares 43 leading
characters, so an entry with one broken photograph and one good one lost the good one.
`ShrineImage` now reports its own failure through an `onLoadError` callback, which has neither
problem.

**`pipeline/photo_manifest.tsv` is gitignored, so a repair to it is not retained** *(raised by the
other session, 30 August 2026)*. They fixed 44 of 206 rows that were one field too wide — a stray
empty at index 2 shifting the Drive ID into `drive_filename` — which `csv.DictReader` then dropped
before they reached the list a person reads. **The repair is what made three of CLAUDE.md's
standing findings checkable**, two of which carried caveats saying they were not: the 18-video/
zero-audio count, Mauj Darya Bukhari's twelve lost files (all twelve `id_not_in_drive` rows in the
manifest are that one shrine), and "filenames lie" — `dfdfdfdfd - Saifullah Imtiaz.jpg` is three
rows, three Drive ids and three byte sizes across two shrines, where CLAUDE.md says one filename
spans two shrines. **The unfiled-media figure behind the RMS question is 30 files and 223 MB, not
the 44 and 448 MB first reported** — fourteen were re-uploads of already-matched rows, eleven of
them Mazar-e-Iqbal, and none of the unfiled objects is a video. The repair is recorded in HANDOVER with the steps to
redo it, and their test skips when the file is absent so a clone stays green. **Whether to track
it is a judgement for Rauf:** CLAUDE.md's layout puts manifests in `pipeline/` and RULE 0 argues
for retaining it; against that, its ~200 filenames name the surveyor, and this archive moved a
colleague's name out of a public field on 30 August. It belongs beside the RMS question.

## Waiting on a person, not on an agent

**Deployed 10 September 2026 — `4e2bf8d` on `1.7`, run 34499356983, build and deploy both green.**
Twenty-four commits reached production, nine days after the previous deploy (`35bb63d`,
1 September): the performance council's eight, the kinship/order work, RULE 5 itself, the three
research instruments and both web-research passes. Gate run before pushing was
`verify` (1504 tests / 178 files) + `build` + `verify:pages` (13/13 routes at `/Sufi-Shrines`),
all exit 0. Confirmed live rather than assumed: `/order/junaidi/` returns 200 — it did not exist
in the previous deploy — and `/ur/order/shattari/` now serves `<title>شطاری …</title>` where it
served an English one.

**What that deploy did *not* change is the archive's content, and cannot.** `npm run data:check:live`
exits 1 today: **live sheet 171 rows, committed snapshot 169**. The code is current; the data is
not, and closing that is a sheet edit (RULE 3), not a push.

> **`data/import_2026-09-05.csv` is a mirror of the un-patched sheet — importing it fixes no
> schema problem.** Measured 10 September 2026. It carries `category` = `Islam` for Darbar Abul
> Muali Qadri and Darbar Hazrat Shah Gohar Peer, and `Sufi shrine (Islam)` for Darbar Mian Qurban
> Ali Shah — verbatim, the same three off-schema values `data:check:live` fails on. The line below
> offers it as the whole-sheet route to the field-survey-orphan fix, which it is; it is *not* a
> consolidated current state, and a "Replace current sheet" import of it silently applies none of
> the other five pending patches. `data/patch_schema_hygiene_2026-08-27.csv` is the file that holds
> the corrected values (`Muslim Shrine`, `status` `Active`) for exactly those three rows.
>
> Also measured: `data/provenance.json` covers **169** shrines and contains **zero** entries for
> either drift row, so `npm run data:build` alone would reproduce the 18 August failure — refresh
> means `data:build` *and* `data:build:provenance`, `data:kg`, `data:index`, traditions, then
> `data:check:live` to confirm zero drift.


- **A patch is pending import: three entries cite no field survey.** Built 5 September 2026 from a
  live read of both sheets. The Shrine Information Form has had **no new responses since 11 August**
  (28 submissions, 11 `Delete`, 19 live) — but Shah Jamal, Peer Makki and Mauj Darya Bukhari publish
  survey-derived content with no `Shrines Project field survey` line and at `Source-seeded` /
  `Moderate`, while the sixteen surveyed entries beside them are `Field-verified` / `Full`. Import
  `data/import_2026-09-05.csv` (whole sheet) or `data/patch_field_survey_orphans_2026-09-05.csv`
  (three rows) — see `data/patch_field_survey_orphans_2026-09-05.INSTRUCTIONS.md`, and
  `docs/responses_sync_2026-09-05.md` for the full reconciliation. Then `npm run data:build &&
  npm run data:validate`. **Two things in it are yours, not an agent's** (the third,
  `year_built`, was ruled on 5 September — *fill it, with the qualification carried in
  `year_built_precision`* — and this line said "left blank" for five days after it stopped being
  true): whether the Shah Jamaal book uploaded on 29 July
  is even the right saint (its opening pages read like a Baghdad-born *Ma'shuq-e-Rabbani*, not the
  Shah Jamal of Ichhra — nothing should cite it until someone opens it); and **sending the Saifullah message**, which is
  updated and ready — `docs/message_to_saifullah_2026-08-16.md`. Mauj Darya Bukhari's twelve survey
  files are gone from Drive (authenticated read, 5 September 2026; the manifest's own `_deprecated`
  note has said so since 10 August, and `tools/fetch_shrine_photos.py` now refuses instead of
  failing ten times in a way that reads like a permissions problem). **Do §3(a) of that message
  first:** the form uploads into a folder on Adil's Drive, so his trash is a one-minute check that
  could save a re-shoot; then Saifullah's phone; then a trip.


- **RULE 4's fourth guard has no implementation.** "RMS pixel comparison before any media sync
  (filenames lie — one filename spans two shrines)" is listed in CLAUDE.md among checks that *have
  worked*, and there is no code for it in `scripts/`, in `pipeline/`, or in the unversioned
  `~/shrines` legacy directory. It was probably an ad-hoc comparison a session ran and did not
  keep — the RULE 0 failure that rule exists for, in the same directory that swallowed
  `image_urls.tsv`. Deliberately not invented: media lives on a gitignored drive absent from a
  fresh clone, so a guard written here could not be tested against what it guards. **Two decisions
  are yours** — whether it should exist as code, and whether CLAUDE.md's RULE 4 list should say so
  meanwhile. An agent should not quietly edit the operating contract to match what it measured.
  (The other three are audited in HANDOVER, 30 August 2026: one was live, two were orphaned in
  hand-run paths, both now in `data:validate`.)


All four were put to Rauf on 30 August 2026 and answered. What is left is the half an agent
cannot do.

- **The archive's Urdu name, and its Urdu description.** The English rename shipped (`730f045`): it is *Mapping the Shrines
  of Pakistan*, the name the project has carried in CLAUDE.md all along, and no slug or deploy
  path changed. `UI_TEXT.ur.siteTitle` still reads 'پاکستان کے صوفی مزارات' — "Pakistan's Sufi
  shrines" — which has the same problem the rename fixed. An archive's name in Urdu is Urdu
  content (RULE 2), so it is annotated in place and left saying the wrong thing rather than
  guessed at. **The two editions disagree about the archive's name until a fluent speaker
  settles it.** `siteMetaDescription` on the line below it falls under the same ruling and is
  the clearer error of the two: it promises "an interactive map of Sufi shrines across Pakistan"
  where the English now enumerates shrines, temples, gurdwaras and darbars.
- **One Urdu noun, swapped and wanting a reader's eye.** `graphExplorerIntro` said "صوفی سلسلوں
  اور **اولیاء**" over a figure list that is 20 deities and 5 Sikh Gurus. The replacement — شخصیات —
  is not authored: it is the word `graphExplorerAllFigures` and `graphExplorerFiguresNote` already
  use, in reviewed Urdu, for this exact set of people. Applying the archive's own term in the same
  grammatical slot is a substitution, not composition, which is why this moved where
  `footerCredit` above did not. Worth one glance at the agreement all the same.
- **`/graph` is titled "Saints & Orders Explorer" and lists 20 deities.** The same overclaim as
  the intro, deliberately not fixed: a title is a name rather than a claim, it reaches the
  document title, breadcrumb, welcome card and a hand-synced copy in `scripts/prerender.mjs`, and
  it has an Urdu twin. Renaming a page a reader may have linked is the decision the archive
  rename was, at smaller scale. The archive's own neutral word is already on the page —
  "Figures in the archive".
- ~~**Three citation strings give three answers.**~~ **Answered 30 August 2026: v2.0.0 / 2026**
  (`306e568`). Five files now agree and `citation.test.ts` reads the version out of all five and
  the year out of four — it had only ever compared `citation.ts` against `CITATION.cff`, and those
  two happened to agree, so three files drifted in the blind spot beside a green test. Still open
  and still deliberately unrenamed: `PUBLICATION.attribution` mirrors the ODbL attribution that
  `LICENSE-data.md` *requires of people using the data*. Changing that is a licence change, not a
  rename, and it is the one part of this item an agent must not do.
- **The pending patches are now ONE file: `data/import_2026-09-10.csv`** (171 rows x **47**
  columns), built 10 September by `pipeline/build_consolidated_import.py` against a live fetch,
  with `data/import_2026-09-10.INSTRUCTIONS.md` beside it. One "Replace current sheet" import
  instead of six. It folds in `patch_schema_and_truncation`, `patch_data_hygiene_2026-08-21`,
  `patch_location_notes_2026-08-26`, `patch_schema_hygiene_2026-08-27`,
  `patch_javindi_bibi_figure_2026-08-28`, `patch_site_type_2026-08-30`,
  `patch_location_hygiene_2026-08-30` and `patch_field_survey_orphans_2026-09-05` — 9 rows,
  47 cells, no `Description` touched. `npm run data:check:location` fails until it is imported,
  by design. The independent instrument agrees: `pipeline/validate_shrines.py` goes from
  **6 errors to 3** on it, `category_not_in_schema` to zero, WARN and INFO unchanged.

  **The file adds three columns the sheet does not have** — `site_type_note`, `status_note`,
  `silsila_note`. `shrineModel.ts` and `constants.ts` already read all three. That absence is
  *why* those patches were never importable as value-only edits, and it is the answer to why
  they sat since August.

  **`patch_year_built_precision_2026-08-29.csv` is excluded, and that is the finding.** It sets
  `year_built_precision` to the bare token `unknown` on three rows that hold a real
  qualification — *"Uncertain — field value is a Hijri day-and-year, not a building date"*,
  *"Uncertain — date derived from the figure's death date; calendar era not stated"*,
  *"uncertain / referent disputed"*. RULE 2 forbids tidying those; `yearPrecision.ts` renders
  free-form values verbatim **by design** and names one of them in its docstring; and the
  5 September ruling writes prose into that same column while citing one of these three rows as
  its model. The 29 August patch would have deleted the model the later ruling was built on.
  `INV-11` in the builder now refuses this shape of write generally — tested both ways, since
  its first version wrongly failed the `site_type` and `status` patches, whose whole purpose is
  to move prose into a note column (RULE 4: fix the check).

  `patch_provenance_badges.csv` stays excluded for the reason `build_final_import.py` recorded on
  16 August. **Shaktipeeth Shri Hinglaj Mata Mandir still has no `status` and no `site_type`
  after this import** — no patch supplies either and none is invented (RULE 2). That one needs a
  source or a ruling.
- **Then `npm run data:build`**, which closes the 171-vs-169 drift — two shrines (Darbar Hazrat
  Shah Gohar Peer, Darbar Mian Qurban Ali Shah) currently invisible to the graph, search, `/about`
  and the Urdu dictionary. Order matters: patches first, then `data:build`, `data:kg`,
  `data:index`, traditions, and `data:check:live` to confirm zero drift.

  **This costs more than two absent pages, measured 30 August 2026 — it publishes a false claim
  about the archive's own holdings.** Both figures have `/saint/` pages: prerendered, in the
  sitemap, in both languages. The knowledge graph is built from the same 169-row snapshot, so both
  are marked `lineageOnly`, and both pages therefore tell a reader *"The archive holds no entry of
  its own for this figure."* The archive holds **5,268 and 5,374 characters** about them, live in
  the sheet right now, and **8,923 and 12,875 characters** of drafted entry in `entries/`. On the
  one surface whose whole claim is provenance, that is not a gap — it is a misstatement.

  `npm run data:check:unpublished` now asks the question RULE 0 implies and never checked: does the
  finished work in this repository reach a reader? It exits 1 until `data:build` runs, names both
  entries with their character counts, and names the `/saint/` page each one is contradicting. It
  is a named script rather than part of `verify` for the same reason `data:check:location` is —
  red until a person acts, on a sequenced action, and reddening the shared build helps nobody.
  Verified by adding the two live rows: at 171 it goes green.

  **And the bill is larger than two pages of prose.** Re-measured from the repaired
  `pipeline/photo_manifest.tsv` on 30 August 2026: the two shrines hold **23 media files between
  them, every one `matched` and fetchable** — Shah Gohar Peer 12 (9 images, 3 video) and Mian
  Qurban Ali Shah 11 (10 images, 1 video, 348 MiB). Set that against 54 entries with no working
  photograph, and against the archive's **18 video rows in total: four of them belong to these two
  entries**, in an archive whose stated purpose is oral history.

  **The line worth putting in front of Rauf is the share, not the count.** The two entries hold
  **360 MiB of the manifest's 4,782 — 7.5% of all the media the archive has recorded** — and the
  site says neither of them exists. *(Two sessions measured this independently and reported 365
  and 347 for the same file: decimal MB against binary MiB, agreeing all along and neither saying
  which. Units stated here for that reason.)* The gate reports these when the
  manifest is present and says nothing when it is not — the file is gitignored, so a clone has
  none of it, and the defect is the missing row either way.

  **The reason this drift existed was wrong for eight days and is corrected (30 August 2026,
  `d38d57c`).** `.gitignore` said `build-dataset` "drops for having no coordinates" the two rows a
  live export carries. It does not, and has not since 22 August: `isValidRow` keeps a named row
  with empty coordinates *on purpose*, and the comment beside it names Shah Gohar Peer — one of the
  two — as the case that motivated the change. Over the committed 171-row export the current
  predicate keeps **171 of 171**. The snapshot ships 169 because it **predates the fix**. Nothing
  rejects those rows, they are **not blocked on coordinates**, and they will ship as honestly
  unmapped pages. Four instruments had tripped over this drift and all four reported the symptom
  correctly; none read the predicate, and a dated sentence in a config file stood where the answer
  should have been.
- **Twenty-four coordinate verdicts**, in `data/review/coordinate-review-2026-08-30.csv`
  (30 August 2026, `d38d57c`). 22 shipped rows carry a *placeholder* coordinate — twelve typed to
  one or two decimal places (~1.1 km), ten sharing a point with another row — plus the two unmapped
  entries above. All 22 were queried against OpenStreetMap and Wikidata: **six answered, sixteen
  did not**, and no coordinate was written for those sixteen (RULE 2). Two confirm the current
  value; four are candidate moves; one is a rejection worth keeping, because the Wikidata entity
  for Mohra Sharif is the **village** and a name match is not a source. One proposal is annotated
  as *no more precise than what it would replace*, so no verdict is given on a lateral move by
  mistake. **Sixteen need a field survey** — this is the half no agent can do.
  `pipeline/audit_coordinates.py` holds the line meanwhile: it fails when the placeholder count
  rises above the recorded baseline, and it measures precision, not accuracy.


- **Does the archive publish its own raw QA notes?** *Measured 30 August 2026 by the KB council
  (KB4-1); the decision is yours and nothing has been changed.* `qa_note` holds **50,009
  characters across 50 of 169 rows** — internal deliberation, including a block headed
  *"9. SENSITIVE — EDITORIAL DECISION NEEDED"* discussing a conversion claim, a conflict claim
  naming the Sikh community, and an undated property-origin claim about a named existing Lahore
  institution. It is not rendered on any page, and it **is published three times over**: in
  `src/data/shrines-fallback.json`, which builds to a 925 KB chunk listed in the Workbox precache
  manifest and therefore fetched in the background on every first visit; in this public
  repository; and in the Zenodo bundle, via `data/shrines.json` in `release.mjs`'s `DATA_FILES`.

  **Two files reasoned from the premise that it was withheld, and it never was.**
  `validate-publication-safety.mjs` exempted the internal columns because they "are already
  withheld from every page by `INTERNAL_ONLY_KEYS`" — that constant feeds `NON_DETAIL_KEYS`,
  whose only consumer filters the infobox's row iteration. And `build-location-hygiene-patch.mjs`
  moved four colleague-directed notes into `qa_note` on 30 August because it "already never
  renders", so those notes are in the public bundle now. **Both premises are corrected in place;
  the behaviour is not changed**, because whether a provenance archive should publish its own
  doubts is an editorial question and a good archive might answer yes.

  Three ways to go, and they are not equivalent: **(a)** strip `INTERNAL_ONLY_KEYS` from the
  snapshot in `build-dataset.mjs`, which covers the bundle, the repo and the release in one
  filter and costs the release its `qa_note` column; **(b)** keep publishing and say so, in
  `datapackage.json`'s field description and in `DATA_RELEASE.md`, so a downstream reader knows
  what they have; **(c)** publish the *reviewed bilingual* `src/data/source-notes.json` instead —
  the cleaned, attributed form the 22 August ruling created for exactly this material, which is
  currently in neither the release bundle nor the descriptor. Under (a) or (c) the sensitive block
  still wants reading by a person before anything ships.
- **Four order memberships have no basis in the archive, and render as *more* settled than the
  sourced ones.** *Measured 30 August 2026 by the KB council (KB1-1); the guard is in, the
  reader-facing half is yours.* `rahman-baba → chishtiyya`, `makhdoom-burhan-ud-din →
  suhrawardiyya`, `sufi-shah-inayat-shaheed → qadiriyya`, `sachal-sarmast → qadiriyya`. Their only
  basis is a bare `slug → orderSlug` line in `kg-seeds.json#saintOrders`. All four shrine rows'
  `silsila` cell is empty and none of the four Descriptions names the order.

  **The presentation inverts the truth.** `getOrderMemberships` reads `reviewed: r.reviewed !==
  false`, and `reviewed` is *absent* on every hand-seeded edge, so it resolves to `true` and the
  chip never shows. The four unsourced claims are bare order badges; the 43 machine-extracted
  memberships beside them carry a chip, a verbatim quote and a citation.

  Done here: `build-kg.mjs` now reports `seeded-order-has-no-basis` — its
  `seeded-order-contradicts-sheet` check was nested inside `if (asRecorded)`, so the four seeds
  with no sheet cell were exactly the four it could not question. `saintOrders` now accepts
  `{ "order", "source", "note" }` so a seed can be closed by naming a work. And
  `orderMembershipBasis.test.ts` fails on a fifth.

  **Two ways to close it, and both are yours.** Name a source the archive holds for each — all
  four are well attested in the general literature, and *that is not this archive saying so*
  (RULE 2), so it has to be an entry, a survey or a work in the collection. Or mark the four
  `reviewed: false` so the chip appears — which also needs `/about`'s sentence reworded, because
  it currently reads *"Machine-extracted claims … are marked unreviewed wherever they appear"* and
  ties the chip to machine extraction. That rewording needs Urdu.

- **`/about` says the archive rests on "464 distinct sources"; 57 of those are placeholders.**
  *Measured 30 August 2026 (KB1-2). The classification now reaches the data; what the page says
  about it is yours.* The archive's own `GENERIC` rule in
  `pipeline/build_sources_registry.py` defines a placeholder — "General established histories of
  the Chishti revival in nineteenth-century Punjab", "Local hagiographical tradition … to be used
  with due caution" — and **one of the 57 is a withdrawal notice**: *"Pending. Prior source
  attribution for this entry has been withdrawn as unreliable."* It holds a source id and a slug
  and is counted among the archive's distinct sources. 59 of 533 citations point at one.

  The separation is documented as load-bearing in three places — `build_sources_registry.py`'s
  docstring ("until they are separated you cannot tell a sourced claim from an unsourced one"),
  HANDOVER §3, and `BADGE_GLOSSARY.md` ("without that separation the badge would be flattering
  rather than honest"). It was applied to the **badge**, in Python, offline, writing TSVs that
  nothing ships — and never to the **count**.

  **Two of the 57 are in the prominent shared list, and a reader can walk to one.** `SourceReach`
  links any citation shared by two or more entries to `/about#source-…`, so following "also cited
  by 1" under a Uch Sharif bibliography lands on "General established histories of the Suhrawardi
  order and of Uch Sharif."

  Done here: the rule is ported to `src/lib/data/sourceKind.ts` and
  `scripts/data/lib/sourceKind.mjs`, `kg-sources.json` tags all 57, `buildSourceIndex` returns
  `placeholders`, and `sourceKindSync.test.ts` runs all three implementations — including the
  Python — over every one of the 464 names and requires identical answers.

  **Nothing renders it, because the choice is a wording one and it is yours.** Three options,
  and they say different things: leave the headline at 464 and mark the 57 in the list; drop the
  headline to 407 and say "distinct citable sources"; or publish both, the way `/about` already
  publishes "of them read and signed off by a human reader — 0". **Do not delete the lines**
  (RULE 2) — the withdrawal notice is among the most honest sentences in the archive. Whichever
  way it goes, the copy lands in `uiStrings` and needs Urdu.

- **The citable release calls itself "a bilingual (English/Urdu) dataset" and contains no Urdu.**
  *Measured 30 August 2026 (KB4-7). The contents-table half is fixed (`a1d7fbc`); this half is
  yours.* `scripts/data/release.mjs` bundles fifteen files. Arabic-script character counts across
  all of them: the 1,192 in `shrines.json` are Urdu *terms inside English prose*, and
  `grep -o '@en\|@ur' data/export/graph.ttl` gives **2,088 `@en` and zero `@ur`**.

  Not in the bundle: `src/data/urdu-content.json` (433,765 Urdu characters, **168 full Urdu
  articles**), `src/data/urdu-seed.json` (the data dictionary), `src/data/source-notes.json` (the
  bilingual "where the source contradicts itself" disclosures — 131 notes, none with an empty
  `ur`), `data/kg-traditions.json` and `src/data/tours.json` (8 tours, 46 of 46 stops with a
  `narrativeUr`).

  `CITATION.cff` — the file the release exists to be cited by — opens *"A bilingual
  (English/Urdu), schema-validated, open dataset…"*; `codemeta.json` repeats it; `/about` says
  *"The Urdu edition is a first-class edition, not a translation layer."* A researcher who follows
  `DATA_RELEASE.md` to the DOI, cites it, and works from the deposit has the English half of a
  bilingual archive and a citation record saying otherwise. The 168 Urdu articles are the largest
  body of original work in the repository after the English prose.

  **Two ways to close it and they are not equivalent.** Add the Urdu artefacts to `DATA_FILES` —
  a three-line change, and that every Urdu article is an unreviewed draft is already the archive's
  stated position on `/about` ("of them read and signed off by a human reader — 0"), so it belongs
  in the release README rather than being a reason to withhold. Or amend `CITATION.cff` and
  `codemeta.json` to stop claiming bilingual. Publishing is the better answer, and it is a
  licensing-adjacent decision about what the archive distributes, so it is yours.

  A third, mechanical part needs no ruling and is not done: both exporters emit `@en` on 2,088
  literals with no Urdu path, and adding `@ur` where `urdu-seed.json` has a name is wiring.

- **Two Urdu group headings are the same word, and one of them is now visible.**
  *Found 30 August 2026 while wiring Urdu place search; needs a fluent speaker.*
  `searchGroupSites` and `placesTitle` are both `مقامات`, while English
  distinguishes "Sites" from "Places". An Urdu query now returns three groups
  headed **«مقامات | شخصیات | مقامات»**. The collision is in the strings and
  predates the wiring — it was invisible only because the Places group never
  appeared in Urdu.

  **Which of the two is wrong is already settled by the archive's own usage:**
  reviewed Urdu uses مقامات for *sites* consistently (`sharedGroundIntro` — "پیدل
  فاصلے پر N دیگر مقامات"; `sharedGroundSamePin` — "ایک ہی درج مقام"). So
  `searchGroupSites` is idiomatic and `placesTitle` is the ambiguous one. There
  is **no reviewed Urdu term for a locality anywhere in the repo** to substitute,
  so choosing one is composition rather than substitution, and it is yours.
  Shipped ambiguous rather than held: unreachable is worse than
  ambiguously-labelled, and the place rows are distinguishable by their
  site-count meta even while the headings are not.

- **The Urdu UI calls every site a shrine, which is the overclaim the English
  rename corrected.** *Found the same way, and it is the larger of the two.*
  Three reviewed strings render English "site" as **مزارات** (shrines/tombs):
  `placeSitesHeading` — English "Sites recorded here", Urdu "یہاں درج مزارات";
  `placeSiteCount` — "N sites" against "N مزارات"; `placesUnplaced` — likewise.

  On 30 August the archive was renamed *away* from "Sufi shrines" in English
  precisely because **88 of its 171 sites are not shrines** — they are temples,
  gurdwaras, darbars, a Jain complex and a memorial. The Urdu edition still makes
  that claim on every place page, in the reviewed strings. It is the same defect
  as `UI_TEXT.ur.siteTitle` already recorded above, in a place nobody had looked.
  `src/lib/i18n/uiStrings.ur.ts`, and it is Urdu content (RULE 2) — annotated
  here rather than guessed at.

  **Measured 30 August 2026, and the wording is not merely imprecise.** Of the
  **29 published place pages, 25 show "یہاں درج مزارات" above at least one site
  that is not a Muslim Shrine, and on 13 of them there is no Muslim Shrine under
  it at all** — Dadu 3 of 3, Qambar-Shahdadkot 2 of 2, Hingol 2 of 2, Karachi 8
  of 11. On those thirteen the heading contradicts every item beneath it.

  **Why the obvious substitution is not available, which is the decision.** The
  archive's own reviewed word for a site is مقامات, so swapping it in looks like
  the `graphExplorerIntro` substitution that needed no fluent speaker. It is not
  the same case: **that replacement word was idle, and this one is already
  doing another job.** `placesTitle` is also مقامات, and it renders on *every*
  place page as the breadcrumb crumb (`PlacePage.tsx:304`) and on `/about`
  directly above the per-place counts (`ArchiveKnows.tsx:369` over `:379`). So
  substituting would put مقامات in two senses on one page, on two surfaces.
  The two strings have to be settled together, as one question: **what is the
  Urdu for a locality, and does مقامات then belong to sites alone?**

- **Five figure pairs claim the same name and the identity gate reported zero.** *Measured
  30 August 2026 (KB2-5); the gate now sees them, the verdicts are yours.* `saintNameKey` is the
  archive's identical-name test and `validate-kg-identity.mjs` states the rule it enforces —
  *"identical names are the one signal this project accepts as proof of the same person."*
  `findNameKeyCollisions` read `node.name` and nothing else. **An `altName` is a name.**

      "bhai gurdas singh"   bhai-gurdas-singh (name)     ·  bhai-gurdas (alt)
      "kanhiya lal"         bhai-gurdas-singh (alt)      ·  bhai-gurdas (alt)
      "bhai kanya lal"      bhai-gurdas-singh (alt)      ·  bhai-gurdas (alt)
      "jhulelal"            jhulelal (name)              ·  sheikh-tahir (alt)
      "zinda pir"           khwaja-muhammad-qasim (alt)  ·  jhulelal (alt)

  **Three of the five are the same two nodes**, and they are otherwise near-identical: both typed
  `Sant`, both titled "Bhai", both `disciple_of guru-gobind-singh`, differing in their shrine
  (Balochistan vs Sindh). Both came out of composite cells — the retired slugs
  `bhai-gurdas-veneration-of-guru-nanak` and `bhai-gurdas-singh-disciple-of-guru-gobind-singh` say
  so — which is the process that produced this archive's known splits *and* its known false
  merges.

  **Not decided here, and deliberately.** `docs/KG_REVIEW_WORKFLOW.md` records that **19 of 21**
  name-similarity merges attempted in this project were wrong, so a shared name is a question and
  RULE 2 forbids answering it from general knowledge. The likelier reading is not that they are
  one man but that they are two correct pages each carrying the other's names in its "also known
  as" list — which is its own defect: a reader at `/saint/bhai-gurdas` sees "Bhai Gurdas Singh"
  as an alias and has no way to learn a different figure holds it as a name.

  Each pair is cleared the same way any decision here is: merge them, or add a `saintDoNotMerge`
  entry with the verbatim quote and its source. The five are allowed **by name**, so a sixth fails
  while these wait and clearing one does not license another. `saintDoNotMerge` currently holds 14
  entries and a decision on none of these.

  *One is data hygiene rather than identity and can go without a ruling:*
  `khwaja-muhammad-qasim` carries both `Zinda Pir` and `"Zinda Pir"` — the same alt-name twice,
  once with literal quote characters in the string.

- **62 entries have a substantively different Description under an unchanged provenance record.**
  *Measured 30 August 2026 (KB1-3). The fabricated dates are removed (`this commit`); the
  re-tiering is yours.* `data/provenance.json` is frozen at its `updated` stamp by design —
  `build-provenance.mjs` is additive-only and never revisits a record when the text it describes
  changes, and there is no digest of that text. Diffed against the 12 July commit, normalising the
  known `=====` separator artefact and smart quotes and requiring the **word count** to have moved:
  **62 changed, 51 of them having gained an entire bibliography.** 43 are still recorded as
  *"Automated enrichment pipeline … Claude-assisted web research"*, `method: llm`,
  `confidence: 0.6`.

  Six `Field-verified` / `Full` entries added in August — every one citing the Shrines Project
  field survey in its own prose — are recorded as *"Pre-existing sheet content … origin inferred by
  elimination, not independently confirmed"*, which renders to a reader as **"pre-existing
  entry"**. The panel is behind `hasProjectAccess()`, so its audience is the project team, which is
  exactly who consults it to decide whether a sentence needs re-checking.

  **Re-tiering is not an agent's.** `contentTier` is a claim about how a passage was written, and
  the store's own note calls `sheet-original` "inferred by elimination". Deriving it afresh from
  today's text would be inventing provenance (RULE 2). The six field-survey entries are the
  exception — their tier is answerable from survey records the project already holds.

  **The guard that would catch the next 62 is a digest** of the described text stored beside
  `contentTier`, failing when a shipped Description no longer matches its record. Not written here
  on purpose: stamping today's digest onto a record that describes yesterday's text would bless the
  drift rather than find it, so the first digests have to be written by whoever re-tiers.

- **The badge glossary's wording.** The seven definitions are derived and written up in
  `docs/planning/BADGE_GLOSSARY.md` — not authored: each is the rule
  `pipeline/build_sources_registry.py` already applies. Three things are open and are yours: the
  wording, whether to publish the Moderate rule's 150-word threshold, and the Urdu. **The English
  half is ready to ship the moment there is an Urdu half** — shipping it English-only would put
  seven English paragraphs into the Urdu view.

---

## Working agreements for a fresh context

- **The tree is shared with another Claude session.** Commit with `git commit -o <paths>` and
  never `git add -A`. Their lane: `data/`, `scripts/data/`, `urdu-i18n/`, `src/lib/kg.ts`,
  `src/lib/data/`, `src/lib/i18n/uiStrings*`. Mine: `src/pages/`, `src/components/`, `src/hooks/`,
  `src/lib/search/`, `src/styles/`, `e2e/`, `docs/planning/`.
- **iCloud makes conflict copies of files you are editing** — `components 2.css`, `kg 2.css`,
  `GraphPage 2.tsx` all appeared mid-session on 30 August. They redden `repoHygiene` directly and
  `readingScale` as collateral, because a duplicate stylesheet double-counts what that test walks.
  `find src e2e scripts docs -name "* [0-9].*" -delete` before committing a run of style edits.
- **Never leave a scratch file in the tree.** `prettier --check .` walks untracked files, so a
  stray file turns `npm run verify` red for both sessions and reads as the other one's failure.
- **`npm run build:e2e` and `npm run e2e` must be one chained command** — the other session
  commits every few minutes and the stale-dist guard fires on any gap. And the guard fires
  *between* runs too: on 31 August a `data/` write landed after a full suite finished, so the
  next isolated run of an unrelated spec aborted in `global-setup` with a message about a stale
  dist. It reads like a failure of the spec you are looking at. **A red spec on a shared tree is
  worth exactly one rebuild-and-retry before you believe it** — that turned 1 failed into 480
  passed with nothing else changed.
- **`git commit -o` cannot take an untracked path.** `git add <that one path>` first — never
  `-A`, never `.` — then `-o` the full list. A new test file is the usual case.
- **A budget failure is not automatically yours.** Check `data/kg.json`'s size against the last
  commit before touching `check-bundle-budget.mjs`.
- Run the whole `npm run verify` before every commit, and mutation-check every new test by
  reverting the fix and watching it fail.
- **`innerText()` is rendered text; `textContent` is source text.** A locator on anything with
  `text-transform: uppercase` — `.palette-status`, `.settings-section-heading`, the entity
  kickers — reads back in capitals. A lowercase pattern against it matches nothing, and the
  failure looks like the value never arriving rather than like a case mismatch. It cost two
  failures from one cause on 30 August, one loud and one silent.

## How the session is meant to run

**Long sessions, not frequent small ones.** Work continuously through this queue — finish an
item, commit it, strike it off, take the next one, keep going. Do not end a turn because one item
is done; end it when there is nothing left you can do without a decision from Rauf.

The `/loop` wakeup is a **restart net, not a metronome**. Its job is to bring the session back if
it stops, so the delay should be long (an hour) rather than short. A ten-minute tick was tried on
30 August 2026 and was the wrong shape: it paced the work instead of resuming it, and turned a
development session into a series of small ones. Corrected the same day, by Rauf.

One item per commit is still right — that is about coherent history, not about stopping.
- **The full suite flakes under parallel load, and the rate rose as the day went on.** A run on
  30 August produced four failures across `no-overflow`, `a11y`, `search-announcements` and
  `tabbar` — and all 112 of those tests passed in isolation immediately after. Two sessions
  building and testing on one machine is the likely cause. **A single full-suite failure is not
  evidence; re-run the file.** Do not skip that step because a failure looks like yours — two of
  those four looked exactly like regressions from the change in flight.
- **A `HEAD` placeholder in the table above is a bug in this file**: write the real hash after
  committing, or the row records nothing. It has happened once.
