# CLAUDE.md — Mapping the Shrines of Pakistan

Read this file before doing anything. It is the operating contract for this repository.

Public archive of Sufi shrines and other religious sites in Pakistan — Muslim shrines, Hindu
temples, Sikh gurdwaras, Nanakpanthi/Udasi darbars, Jain temples, and secular memorials.
Live at `raufnawaz.github.io/Sufi-Shrines/`. React + TypeScript + Vite → GitHub Pages,
reading a Google Sheet as published CSV at runtime. Bilingual English/Urdu — the mission bar
is **equally excellent in both languages**, not English with an Urdu afterthought.

**Stack:** React 18 + TypeScript + Vite · React Router · Leaflet/react-leaflet · MiniSearch
(web worker) · PWA (vite-plugin-pwa) · Vitest + Testing Library · Playwright (e2e) ·
Storybook · axe (a11y) · Lighthouse CI. Data tooling in Python (`pipeline/`, OCR via
Tesseract `urd`/`fas`, translation drafts via NLLB/LibreTranslate).

---

## RULE 0 — This repository is the only place work is retained

**This folder is where I actually work. Anything that matters must end up here, in the repo,
before a session ends.** Not in a chat transcript, not in a scratch directory, not in a
temporary outputs folder that gets cleared. If it is not committed here, it does not exist.

That applies to all of the following:

| Kind of thing | Where it goes |
|---|---|
| Decisions, plans, roadmaps, proposals | `docs/` |
| Engineering notes (how a subsystem works, orientation for the next session) | `docs/` |
| Handover / status / runbooks | `docs/` |
| Prompts written for Claude Code or other agents | `docs/prompts/` |
| Pipeline scripts, termbase, manifests | `pipeline/` |
| CSV snapshots and patches | `data/` |
| Drafted shrine entries, field survey transcriptions | `entries/` |
| Raw downloaded media (gitignored, but kept here) | `media-source/` |
| Findings, measured numbers, gotchas | this file or `docs/HANDOVER.md` |

**Applies to any agent working on this project:** if you produce a document, a script, a
measurement, or a non-obvious finding, write it into the correct folder above as part of the
same task. Do not finish a task by describing a file that only exists in your reply. If you
learn something that would cost the next person an hour to rediscover, append it to
`docs/HANDOVER.md` §9 and say that you did.

**But a decision is not one of these things — see RULE 5.** Everything in the table above is
work product, and work product belongs in the repo. A question that is Rauf's to answer belongs
in the chat, and writing it into `docs/` instead is how this rule gets misread.

**Why this rule exists:** work has repeatedly been produced in scratch locations, then lost or
re-derived. A `image_urls.tsv` reported as written could not be found afterwards. Multiple
sessions rediscovered the same directory trap. The fix is not better memory, it is putting
things in one place on purpose.

The repository also sits inside an iCloud-synced Desktop folder, so files kept here are backed
up. Files in `~/shrines` are not.

---

## RULE 1 — The path trap

Two directories on the Desktop render identically in a terminal, differing only in the
apostrophe of "rauf's MacBook Air":

- straight `'` (U+0027) → one stale `archive/` folder, **no git. A decoy.**
- curly `’` (U+2019) → **this repository.**

`find ~/Desktop -maxdepth 3 -type d -name "Shrines Project" -print -quit` returns the decoy.
**Never derive this path by `find`.** Use the symlink:

```bash
ln -sfn "/Users/rauf/Desktop/Desktop - rauf’s MacBook Air/Harvard/Shrines Project" ~/shrines-repo
```

`~/shrines` (no suffix) is a legacy pipeline directory being folded into `pipeline/` here. It is
unversioned and unbacked-up. Prefer this repo; when you touch something in `~/shrines`, move it
in rather than editing in place.

Do not touch anything under `Awqaf/` on the Desktop. Separate project.

---

## RULE 2 — Never invent content

Not a date, not a coordinate, not a *silsila*, not a citation, not a founding year.

If a value is missing, leave it empty and report it. If a referenced file is missing, stop and
say so — do not reconstruct its contents from general knowledge.

The editorial standard is: **report whatever the data says, including when the data is
contradictory.** A field reading *"1416 AH is the survey's answer to 'in which year was this
place built', but may refer to the saint's death rather than construction"* is **correct** and
must not be tidied into a clean number. Those qualifying notes are the most honest content in
the archive.

Provenance matters beyond dates too: sources come from OCR'd primary texts under `out/ocr/`
and `shrine_entries/`. Keep claims sourced; machine translations are drafts until reviewed.

---

## RULE 3 — The Google Sheet is production

**Superseded 21 November 2026: Supabase is production** (cutover, `docs/DATABASE.md`). The sheet is
frozen. People edit in Supabase's Table Editor (schema `archive`); `npm run data:pull` exports it to
`public/shrines-sheet.csv`, which both the build and the browser read, and a push to `1.7` publishes
it. An edit no longer goes live instantly. Agents still do not write to the master: produce a patch.
The rules below still hold for the frozen sheet and for any CSV import.

The live site fetches it at runtime (`CSV_URL` in `src/lib/data/constants.ts`, URL recorded
once in `data/csv-source.json`). A sheet edit deploys instantly, with no review step and no
history discipline. Therefore:

- Agents do not write to the sheet. Produce a CSV patch for a human to import.
- **Export CSV, never TSV.** Sheets' TSV export silently strips newlines inside cells, which
  destroys the markdown structure of every Description. Nothing errors; you find out later.
- Import settings: **Replace current sheet, comma separator, "Convert text to numbers, dates
  and formulas" OFF.** Left on, `1041` becomes a number and Hijri date strings mangle.
- **Sheet values are join keys. Code labels are cosmetic.** Never rename a value in the sheet to
  get a nicer label — change the display mapping in the code.

---

## RULE 4 — Encode invariants, don't rely on intentions

Every serious error in this project's history was a plausible assumption that was never cheaply
checked. What has actually worked is checks that fail loudly:

- unbalanced-asterisk check before writing a CSV
- refuse-to-write if any long Description has lost its newlines
- marker-count vs row-count after a front-end change
- RMS pixel comparison before any media sync (filenames lie — one filename spans two shrines)

When you fix a class of bug, add the invariant. Prefer a check that exits non-zero over a note
saying "be careful here".

And: **do not edit content to satisfy a failing check.** A linter once flagged the phrase "a
poet of note:" as a generation artefact, and a session responded by editing the prose. The
linter was wrong. Fix the check.

---

## RULE 5 — A decision is asked in the chat, never parked in a doc

**If there is a decision to be made, ask it in the chat, in the turn you find it.** Standing
instruction from Rauf, 5 September 2026. This is the one thing RULE 0 does *not* cover: RULE 0
is about **work** — findings, scripts, measurements, drafts — and it is right that all of that
lands in the repository. A decision is not work product. It is a question addressed to a
person, and **a question filed in `docs/` has not been asked.**

Write the decision down as well. But the document is the *record* of the question, with the
answer added when it comes. It is never the act of asking.

**This rule exists because the decisions were piling up.** `docs/EDITORIAL_DECISIONS_PENDING.md`
opens by diagnosing exactly this failure one level down — 52 entries carrying flagged
contradictions in `qa_note`, an internal column no visitor ever sees, so that the most careful
writing in the archive "become[s] a private archive of doubts." That document then became the
next place the same doubts sat. Beside it: six decisions parked out of the 30 August KB
council, A12/A13/A14 left awaiting a ruling after the 27 August overnight run, two KG review
CSVs awaiting verdicts, `docs/DECISION_oral_histories.md`. Each was individually reasonable.
Together they meant the project's open questions lived somewhere Rauf had to go looking.

**How to apply:**

- Ask when you find it, not in an end-of-session summary.
- Do everything that does not depend on the answer first, then ask. Only a decision where
  proceeding under *any* assumption would be unsafe, or would make the work useless if wrong,
  should stop delivery.
- A `qa_note`, a `needs_review` flag, a `data/review/` CSV, or a "parked for Rauf" line is
  evidence that a decision exists. Surface it; do not add to the pile.

---

## Schema

**`category`** — exactly one of: `Muslim Shrine` · `Hindu Temple` · `Sikh Gurdwara` ·
`Nanakpanthi / Udasi Darbar` · `Jain Temple` · `Secular / Memorial`

**`site_type`** — the built form (short term; prose belongs in `site_type_note`)

**`status`** — `Active` · `Occasional` · `Heritage` · `Ruin` · `Destroyed`
(prose belongs in `status_note`)

**`support_level`** — `Field-verified` · `Source-documented` · `Source-seeded` · `Web-compiled`
**`info_level`** — `Full` · `Moderate` · `Low`

**Dates, split:** `year_built`, `year_built_precision`, `year_built_note`, `figure_born`,
`figure_died`, `event_year`, `event_note`. Legacy `Category`, `Sufi Saint`, `Founded/Opened`
are still read as fallbacks — nothing goes blank mid-migration.

**`Description` contains meaningful markdown** — `*ʿurs*` italics, `## History` headings, `- `
bibliography items. Render as markdown; never strip or normalise it. Article sections can be
authored **inline** inside `Description` or in **dedicated columns** (`History`, `Architecture`,
`Rituals`, `Saint Biography`, `Events & Urs`, `Visiting Info`, `Sources`) — see
`ARTICLE_SECTION_DEFINITIONS` in `src/lib/data/constants.ts`, parsed by
`src/lib/data/articleParsing.ts`.

---

## Do not break these

**Seventeen directories under `public/photos/` carry live photo URLs.** Renaming any of them
breaks published images:

```
abul-faiz-qalander-ali-suharwardi · abul-muali-qadri · bibi-pak-daman · data-darbar
ganj-e-inayat-sarkar · ghazi-ilm-din-shaheed · khawaja-feroz-ud-din-gharib-nawaz
madho-lal-hussain · malik-ahmad-ayaz · mazar-e-iqbal · mian-qurban-ali-shah · peer-makki
shah-gohar-peer · shah-inayat-qadri-shattari · shah-jamal · tahir-bandagi-qadri
wasif-ali-wasif
```

*Fifteen until 8 October 2026, when the import made Shah Gohar Peer's and Mian Qurban Ali Shah's
rows shippable and their two directories, on disk since before their rows, went live.*

*This said **eight** until 30 August 2026 — a count with no date on it, in the section a
careful agent reads precisely so as not to do this. The seven it omitted serve **67 of the
134 self-hosted photographs, exactly half**. `src/lib/data/__tests__/publishedPhotos.test.ts`
now derives the set from the data, checks every URL resolves to a file in the repository, and
holds this block equal to what it derives — so the list cannot go stale again without the
build saying so. Note what it does not check: that the file exists is not that a browser can
paint it. Gurdwara Bhai Joga Singh's photograph serves 200 and 52 KB to a plain request and is
refused to an `<img>`.*

**MapTiler "Invalid key" tiles** are *not* an origin restriction, and not localhost-only —
that was this file's standing diagnosis until 18 August 2026, when it was actually measured.
The key is valid from every origin; what returns 403 is **raster tiles of a custom Map Designer
style** on this account, production included. MapTiler serves that 403 with an `image/png` body,
so Leaflet renders the error text as a basemap. The default is now the built-in `streets-v2`
style plus `language=en` (same English labels the custom style existed for, and it does serve
raster), and `ThemeAwareTileLayer` falls back to keyless CARTO after 4 `tileerror`s. Full
measurements and the "if it recurs" probe in `docs/FRONTEND_NOTES.md` §6. Never commit a key.

---

## Public view and team view

Since 11 September 2026 the site has two shapes behind one soft gate, `hasProjectAccess()` in
`src/lib/projectAccess.ts` (`?team=1` once, persisted; `?team=0` switches it back off, and a
browser that has ever followed the link gets a **Team view** switch on `/settings` — both added
9 October 2026). **The public reads a clean page; the team reads every qualification.** Team-only
today: the measured self-account on `/about` (eighteen sections and the contents nav, the places
index among them), the founded row's precision qualifier and `year_built_note`, every
"approximate" pill on Hijri projections, `SourcesProvenance`, `/review`, since 8 October 2026
"Not on the timeline" on `/chronology`, and since 9 October the figure index and the lineage-only
list on `/graph`. The data is untouched —
RULE 2 still holds in the sheet and in the team view; the gate decides only what a visitor is
shown. Tests that need the team view set `localStorage` `shrines_team_access` = `'1'`; a
`<Navigate>` redirect drops `?team=1`. Full list in `docs/HANDOVER.md` §9.183.

**Since 31 October 2026 the gate is fixed per build, and the public site carries no team content**
(Rauf's ruling, option C; `docs/TEAM_ACCESS_PLAN.md`, HANDOVER §9.459). `VITE_TEAM_GATE` selects
the shape (vite.config.ts `define`):

- **`public`, the default for `vite build`:** the gate is constant off and team modules, strings
  (`src/lib/i18n/uiStrings.team.ts`) and data are never emitted. `?team=1` opens the team edition's
  passphrase page.
- **`team`:** gate on. Published at `/Sufi-Shrines/team/` only encrypted (`scripts/team/`, secret
  `TEAM_PASSPHRASE`, optional `TEAM_SALT`).
- **`runtime`, the dev server, vitest and `build:e2e`:** the old switchable `?team=1` gate, so
  localhost and the tests still show both views.

**New team-only code goes behind `__TEAM_CODE__ ? import(...) : null`, and a team-only string goes
in the team table.** `scripts/check-public-bundle.mjs`, part of `npm run build`, fails the public build
on any team chunk, string or data. The data itself (sheet, repo, `data/kg.json`) is still public.

**Credit and citation are two names and the website, nothing else** (Rauf, 11 September 2026):
"Adil Ahsan and Rauf Nawaz" (that order, ruled 11 September 2026) — no institution, no address, anywhere public.
`src/lib/data/__tests__/citation.test.ts` greps `CITATION.cff`, `codemeta.json`,
`LICENSE-data.md` and `data/datapackage.json` for an institution name and an e-mail and fails on
either. `CONTACT_EMAIL` is empty until there is a project address that is not a person's.

**Display labels are not sheet values** (RULE 3). `support_level` renders as *Field documented ·
Book verified · Text documented · Web compiled*; the sheet still says `Field-verified` etc. The
mapping and the rules behind each badge are in `docs/planning/BADGE_GLOSSARY.md`. Likewise the
route `/almanac` is titled **Urs Calendar** and the sidebar's list button is **Search**.

---

## Internationalization — READ BEFORE TOUCHING URDU

The Urdu experience must be **as complete and native-feeling as English**. The full plan is in
`docs/planning/URDU_IMPLEMENTATION_PLAN.md`; roadmap in `docs/planning/PROJECT_VISION.md`. Hard
rules:

1. **UI strings** live in `src/lib/i18n/uiStrings.ts` (`UI_TEXT.en`/`.ur`, `t()`, `tFn()`). Do
   **not** add inline `lang === 'ur' ? '…' : '…'` in components — add a key. An ESLint rule
   blocks new inline ternaries.
2. **Data translations** (names, saints, places, categories, facets, dates) live in
   `urdu-i18n/` and are wired via `src/data/urdu-seed.json` → the cache in
   `src/lib/i18n/urduFallback.ts`. Regenerate with `npm run data:build:urdu` (or the full
   pipeline `npm run urdu:build`); `npm run data:validate` runs the same script in `--check`
   mode (no writes).
3. **Never render character-by-character transliteration.** Unknown Latin input returns the
   original string (+ a DEV warning). The old `CHAR_URDU_MAP` path must stay removed.
4. **Nastaliq everywhere.** `--font-urdu` must apply to all elements including
   buttons/inputs/chips in `[dir='rtl']`.
5. **Numerals:** Eastern (۰–۹) by default in Urdu with a persisted toggle. Use `fmtNum()`
   from `LanguageContext` at **every** number render site. **Coordinates stay Western.**
   (`toEasternDigits`/`localizeDigits` in `src/lib/i18n/numerals.ts`.)
6. **RTL/bidi:** logical CSS properties (`inset-inline-*`, `margin-inline-*`,
   `text-align: start`), `<bdi>` around mixed Latin/number runs (e.g. an unreviewed English
   source note shown in the Urdu view), locale-aware `localeCompare(…, 'ur')`.

7. **Citations may be Latin; prose may not.** (Decided 20 August 2026; acted on 27 August, when
   it turned out **98 of 169 entries showed an Urdu reader no citations at all** — the Urdu
   article has no bibliography and it *replaced* the English one. The Urdu view now falls back to
   the English bibliography where the Urdu article has none, which is what this rule exists to
   permit.) A bibliography entry
   carries the source's real title, publisher and URL, because an archive whose distinguishing
   claim is provenance must leave the reader an exact search string. Everything *before* the
   first bibliography heading (`## کتابیات` / `## حوالہ جات` / `## حوالے`) must be Urdu:
   Latin there is an untranslated sentence. `scripts/data/validate-urdu-leak.mjs` and
   `pipeline/urdu_content_qa.py` both enforce exactly that split, and the latter's length
   ratio is computed on prose only so citation practice can never fail a build.

**Definition of done for any Urdu/i18n change:** `npm run verify` + `npm run e2e` green
(including the no-leak guard); ESLint blocks new inline ternaries; Nastaliq on all controls;
Eastern numerals reach every number site; no English or transliteration in the Urdu view
outside citations/URLs/coordinates/`<bdi>`.

---

## Coding conventions

- TypeScript strict; keep `npm run verify` green. No new lint warnings (`--max-warnings 0`).
- **Safari and phones** (25 October 2026, `docs/CLEANUP_2026-10.md`): read and write
  `localStorage` only through `readStorage`/`writeStorage` in `src/lib/safeStorage.ts`, because
  Safari with cookies blocked throws on access. No regex lookbehind (`(?<=`, `(?<!`): Safari before
  16.4 cannot parse it, and `scripts/check-no-lookbehind.mjs` fails the build on one. JSON put into
  a prerendered `<script>` goes through `scriptSafeJson()` in `scripts/prerender.mjs`, and every
  `.replace()` that inserts sheet text uses a function replacer, so `$&` in a cell stays literal.
- Components are functional + hooks; prefer existing patterns (see `TRADITION_LABELS` in
  `src/lib/tours/tours.ts` as the model for enum label maps).
- Accessibility is a requirement, not a nice-to-have (axe + Storybook a11y). 44px targets,
  correct `lang`/`dir`, focus states. `e2e/a11y.spec.ts` scans **every route in both
  languages, and nine routes in the dark theme**, and must stay at zero critical/serious
  violations; it waits for animations to settle first, because axe folds ancestor `opacity`
  into the colour it measures and a mid-fade element reports a contrast failure that does not
  exist (HANDOVER §9.46). The dark half was added on 27 August 2026 after the first dark run
  found **63 serious failures on every route** — this sentence used to say "both languages" and
  was read as "everywhere". Never distinguish a link from surrounding prose by colour alone —
  and never fix that with an underline on a line that can be Urdu (§9.48). **A ground that
  changes with the theme never carries a hardcoded foreground**: use
  `var(--color-text-inverse)` on `--color-primary`, `var(--color-on-accent)` on
  `--color-accent`, and let `src/styles/__tests__/themeFlippingGrounds.test.ts` refuse the
  rest.
- Respect provenance and the three traditions in copy, imagery, and terminology (honorifics
  per `data/glossary.csv`).
- Tests: unit for logic (`src/**/__tests__`), Playwright for journeys. The
  **"no-English-leak"** guard for `?lang=ur` (`e2e/urdu.spec.ts` — fails on `[A-Za-z]` under
  `[dir='rtl']` except URLs/coordinates/`<bdi>`) must stay green.

---

## Standing findings

- ~~**49 of 167 entries (29%) have no bibliography at all.**~~ **Closed — re-measured
  21 August 2026; count corrected 24 August; re-measured 8 and 30 October.** 170 of 171 entries now carry a bibliography,
  **1452** citations in total (538 on 8 October, before the rewritten entries; 544 until the counting rule was fixed — one regex matched twice
  inside any citation ending in a URL, and nine do), **143** of
  them citing three or more sources. Of the entries with a Description, exactly one cites nothing (Sant Baba Asudaram
  Darbar); the 318 rows seeded from two books in October have no Description and cite nothing yet. *That 103 read 107 until 30 August 2026, when this sentence's four numbers were
  computed rather than quoted for the first time. Three were right; the fourth had drifted —
  four lines below this paragraph's own account of the 544→533 drift.
  `siteCountConsistency.test.ts` now holds all four against `buildCoverage()`.* The
  enrichment passes since this note was written closed it. Kept struck through
  rather than deleted, because the note itself is the lesson: **a standing finding is a
  measurement with a date on it, and this one was quoted as current for weeks after it stopped
  being true.** That is why `/about` now computes these figures from the shipped data on
  every page load — a page cannot go stale the way a note can. Method:
  `buildCoverage()` in `src/lib/data/coverage.ts`, tested against the shipped snapshot.
  (They computed on `/coverage` until 24 August 2026, when `/coverage` and `/report` were
  merged into `/about`; both remain as redirects into it.)
- Coverage is ~32% of Punjab Auqaf's Punjab register alone (171 described entries vs 534; 169 until the 8 October 2026 import; the 318 book rows of October are not counted here, being mostly temples, mosques and graveyards). *Measured 21 August
  2026* for the 169; the 534 is an external figure from the register, not computed here.
- **51 of 169 entries carry no photograph at all**, and 242 image fields are populated across
  the other 118. *Measured 21 August 2026 from `src/data/shrines-fallback.json`.* Also on
  `/about`, which recomputes it on every load. **But 51 counts a field, not a picture:**
  `pipeline/check_image_liveness.py` fetched all 242 again on *30 August 2026* and found **4 dead**
  — the three from 27 August (two 404s on Wikimedia, one 403 on heritageofpakistan.org) plus
  **Garh Maharaja (Shorkot)**, whose host `sultan-bahoo.com` now fails certificate validation
  outright. **Three entries lose every image they have**, so the honest figure is **54**, and
  `/about` cannot see the difference.
  The new one is the script's own warning coming true rather than a new breakage: its docstring
  recorded on 27 August that `sultan-bahoo.com` served a certificate expired 24 June on one
  connection and a valid one on the next, that curl through this environment reported
  `206 image/jpeg` regardless, and that the image was therefore "recorded here as alive and is at
  least intermittently broken for real readers." Four days later curl fails on it too. **An
  instrument that records what it cannot see is worth more than one that is merely right.** Re-run the
  script rather than trusting either number; its docstring records the four instruments that
  gave wrong answers first, including a browser pass that reports 80 failures from inside a
  proxied sandbox and is measuring the proxy. **And note what the script cannot see:** "the file
  exists" and "a browser can paint it" are different questions. Gurdwara Bhai Joga Singh's
  photograph serves a 200 and 52 KB of `image/jpeg` to a plain request and is refused to an
  `<img>`; Chrome reports that as a blocked request carrying no response at all, so an instrument
  watching response statuses misses it twice over (§9.145).
- 18 video files, **zero audio recordings**, despite oral history being the stated purpose.
  **Re-measured and confirmed 30 August 2026 — both numbers exactly.** The "cannot be checked from
  the repository" caveat is withdrawn: `pipeline/photo_manifest.tsv` types every Drive file, which
  is a better instrument than the directory listing the original count came from, because it reads
  a recorded `mime_type` rather than trusting an extension. **18 `video/mp4`, 0 `audio/*`** — 14
  matched to shrines, 4 sitting in Drive with no survey row.
  The sharper version of the finding: the survey's video/audio question was answered **20 times**,
  and every answer was video. It is not that nobody uploaded audio into a silence — it is that
  twenty people were asked for video *or* audio and none of them gave audio.
  (The manifest is gitignored, so this is checkable by anyone holding it and not from a fresh
  clone. Whether it should be tracked is an open question in `docs/SESSION_RESUME.md`.)
- Mauj Darya Bukhari lost all 12 media files (verified 404s). **Confirmed from the manifest on
  30 August 2026, and it is now clear what "lost" means:** all 12 of the manifest's
  `id_not_in_drive` rows — every one in the archive — belong to this single shrine, 10 answering
  the photo question and 2 the video/audio one. The survey recorded twelve uploads and **Drive no
  longer resolves any of those file IDs**. Not 404s on a web host: the Drive objects themselves are
  gone, which is why re-shooting rather than re-linking is the remedy. Data Darbar and Bibi Pak Daman photos are WhatsApp-compressed.
  **Confirmed from the manifest, 30 August 2026, and one shrine should be added.** Bibi Pak Daman's
  six are named `IMG-20260615-WA0116`–`WA0121`, which is WhatsApp's own convention, at 160–206 KB;
  Data Darbar's one is literally `WhatsApp Image …` at 129 KB. Against a **3,346 KB median** for
  every other image in the archive, so the compression is a factor of ~19, not a nuance.
  **Darbar Hazrat Shah Gohar Peer belongs on this list too** — 259 KB median across nine images —
  though its filenames are placeholder mash (`dfdfdfd`, `ffdfdf`), so the *cause* is unattributed
  there rather than WhatsApp. Those three are the only shrines under 400 KB median of the twelve
  the manifest sizes. All need re-shooting. **The "cannot be checked here" caveat
  this line used to carry is wrong and is removed:** external hosts are reachable from this
  environment, and `pipeline/check_image_liveness.py` fetched all 242 of the sheet's image URLs
  on *27 August 2026*. What that shows is that the 12 lost files are **not the same thing as the
  sheet's images** — the sheet holds one image for Mauj Darya Bukhari and it is alive, as are all
  nine across Data Darbar and Bibi Pak Daman. The 12 were media-drive paths, so they are still
  unverifiable from the repository, and the re-shoot case rests on compression and coverage
  rather than on those 404s.

Full detail, plus a list of previously-confident-but-wrong diagnoses, in `docs/HANDOVER.md`.

---

## Layout

```
docs/          plans, roadmaps, handover, proposals, briefs
docs/prompts/  prompts written for agents
pipeline/      python scripts, termbase.tsv, photo_manifest.tsv
pipeline/gis/  research GeoPackage: sites × admin boundaries × H3 grid × Census 2023 (docs/GIS_FOUNDATION.md)
data/          CSV snapshots and import patches
entries/       drafted entries and field survey transcriptions
media-source/  raw downloaded media (gitignored, kept for backup)
public/        the site's published assets, including photos/<slug>/
```

Front-end source layout, for orientation:

- `src/pages/` — routes: `MapPage`, `ShrinePage`, `SaintPage`, `OrderPage`, `PlacePage`,
  `GraphPage`, `AlmanacPage`, `TypologyPage`, `ReviewPage`, `AboutPage`, `NotFoundPage`.
  (`/coverage` and `/report` were merged into `AboutPage` on 24 August 2026; both routes
  survive as redirects, so both still need a file.) Every route needs a
  prerendered file (`scripts/prerender.mjs`) — GitHub Pages serves files, not routes, and
  `scripts/check-routes-prerendered.mjs` fails the build if one is missing.
- `src/components/map/` — `ShrineMap`, `MapSidebar` (browser + filters, with
  `WelcomeCard`/`ShrinePreview`), `ShrineMarkers`, `TimeSlider` (era filter),
  `TourPanel`/`TourList`/`TourPreview`/`TourRoute` (guided tours).
- `src/components/shrine/` — `ShrineArticle`, `ShrineInfobox`, `ContentsNav` (ToC),
  `RelatedShrines`, `ShrineGallery`, `LocationMap`, `SourcesProvenance`, `useArticleContent`.
- `src/components/kg/` — `LineageView`, `NetworkGraph` (saints/orders graph).
- `src/lib/i18n/` — `LanguageContext`, `uiStrings`, `numerals`, `urduFallback`,
  `localizeShrineName`. **All user-facing strings and localization flow through here.**
- `src/lib/data/` — `articleParsing`, `fieldAliasing`, `era`, `categoryKey`, `constants`,
  `shrineModel`, `slugify`, `fieldLabels`, `infoLevel`, `supportLevel`, `siteStatus`,
  `coverage`, `places` (the closed place vocabulary behind `/place/:slug`, mirrored for the
  scripts in `scripts/data/lib/places.mjs` under a drift guard).
- `src/lib/tours/` — tour model, geo/distance, progress, audio (TTS), autoplay.
- `src/data/` — `tours.json` (8 tours), `urdu-seed.json` + `urdu-content.json` (from
  `urdu-i18n/`), fallback shrine data.
- `urdu-i18n/` — **Urdu dictionary + article content source of truth.**

---

## Session start — the dev server is the review surface

**We do not review work on the live site.** (Decided 26 August 2026.) At the start of each
session, make sure the local dev server is running, and keep it running for testing and review
throughout — the reviewer looks at **http://localhost:5173** and that link must be the same
every session (`vite.config.ts` pins `port: 5173, strictPort: true`, so a taken port fails
loudly instead of Vite silently drifting to 5174).

```bash
curl -sf -o /dev/null http://localhost:5173/ && echo "already running — reuse it" \
  || nohup npm run dev > /tmp/shrines-dev.log 2>&1 &
```

- **Check before starting**: another agent or an earlier session may already have one up (see
  the parallel-agents note in the memory), and one server on the pinned port is the point.
  If `strictPort` fails, that is what happened — reuse the running one.
- Review and demonstrate changes against this server (Playwright driving it included), not
  against GitHub Pages. Deploys happen only when explicitly requested.
- Dev-only quirk to not chase: the *first-ever* open of the search palette in a fresh dev
  server reloads the page once — Vite discovering `minisearch`, not an app bug
  (HANDOVER §9.122).

---

## Commands

```bash
npm run dev              # local dev server — then check the console for errors
npm run build            # tsc + vite build + scripts/prerender.mjs — must pass before any commit
npm run verify           # typecheck + lint + format + unit tests + data gates  ← before every commit
                         # Deliberately a superset of what CI runs. Every gate that was
                         # left out of it eventually shipped red: data:validate broke a
                         # deploy on 18 Aug, and format:check had been failing on every
                         # CI run in the repo's visible history (19 Aug).
npm run test             # vitest run
npm run e2e              # playwright (build first with npm run build:e2e — root base path)
                         # Chromium, plus a WebKit iPhone smoke project (e2e/webkit-smoke.spec.ts)
                         # since 25 Oct 2026: npx playwright install chromium webkit
npm run lint / typecheck
npm run format           # prettier --write (format:check in CI)
npm run data:pull        # Supabase → public/shrines-sheet.csv → data/shrines.json + app snapshot
npm run data:build       # the same rebuild from public/shrines-sheet.csv, no database
npm run data:build:urdu  # regenerate Urdu seed files (build_dictionary.py)
npm run data:validate    # dataset + tours + Urdu-parity (--check) + no-leak gates
npm run data:export      # KG + JSON-LD + RDF
npm run urdu:build       # full Urdu pipeline (urdu-i18n/build-all.sh, 4 steps)
npm run storybook

cd pipeline
python3 validate_shrines.py <sheet-export>.csv --termbase termbase.tsv --fail-on NONE
```

**If a build dies with `ENOTEMPTY … dist/…`**, iCloud has dropped conflict copies (`<name> 2`,
`<name> 4`) into `dist/` while successive builds rewrote it — 549 of them on 9 October 2026.
`rm -rf dist` and rerun; nothing in `dist/` is source (HANDOVER §9.275).

Commit in coherent units with a scope prefix (`data:`, `media:`, `feat:`, `docs:`). Show
`git diff --stat` before committing. Do not push without being asked.

---

## Pointers

- `docs/SESSION_RESUME.md`: the standing queue. Read its newest dated section first: on 8 November 2026, the Urs Shock study (`research/urs_shock/`, three phases, uncommitted) and its two open questions (press against Auqaf dates; the commit and the 54 MB file). The 31 October section beneath it still holds five unanswered questions (Supabase, the Auqaf register, the 534/548 denominator, Adil's laptop, the passphrase page's Urdu).
- `docs/README.md` — index of all reference and planning docs.
- `docs/HANDOVER.md` — full state, trust calibration, risks. Read §1, §2, §9 first.
- `docs/planning/URDU_IMPLEMENTATION_PLAN.md` — full phased Urdu plan.
- `urdu-i18n/README.md` — dictionary files, coverage, regeneration.
- `docs/planning/PROJECT_VISION.md` — blue-sky roadmap.
- `docs/GIS_FOUNDATION.md` — the spatial research layer (`pipeline/gis/`, added 15 October 2026).
  Not read by the website. Built from `data/shrines.csv`, so rebuild it after `npm run data:build`.
- `docs/planning/SHARED_GROUND_VISION.md` — the current phase: 38% of sites stand within 800 m
  of another, and **33** of those pairings cross a tradition, over 35 sites, with all six
  traditions represented (*re-measured 31 October 2026, after the pin review moved fifteen
  placeholder pins: the nine pairings lost were artefacts of wrong pins, HANDOVER §9.442. It read
  40 over 42 from 29 August; it said "eight places" for nine days before that, and the number is
  computed on `/shared-ground` rather than quoted*). **Track A is
  complete** as of 29 August 2026 — the shrine section, `/shared-ground`, and the map lens;
  B shipped; D in progress.
