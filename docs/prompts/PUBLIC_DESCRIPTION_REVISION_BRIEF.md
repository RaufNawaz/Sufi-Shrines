# Public description revision brief (v2): the spiritual heart, told as a story

**Ruled on 31 October 2026, at Rauf's meeting with Adil Ahsan; given to Claude by Rauf on 9 November 2026,
in chat.** Adil read the public descriptions (`PUBLIC_DESCRIPTION_BRIEF.md`, all 94 done on 29 October) and
asked for three changes:

1. **"Have more quotations, but a middle ground: the key good ones that capture the spiritual heart of
   the person."**
2. **"Towards the end of the book section things start getting boring. They need not be this long. No
   need to have encyclopedic sentences; it is okay to leave out some facts. The important thing is to
   capture the spiritual heart of the thing."**
3. **"It should be narrative, read like prose, and be intelligible to the average person."**

Rauf, the same day: **"do not delete the older ones, just transition to the new ones"**, and, asked how long
the new articles should be: **no fixed target**; a reader verifier judges, and the new article is never longer
than the current one. Scope: the 94 shrine public descriptions only (not the place articles).

**Length ruled, 9 November 2026 (Rauf, in chat, after reading the finished sial-sharif v2 at 0.36 of v1):** "the
writing is good but it could be longer". Asked how long, he chose **about 0.6 of the v1 public article** (still
never longer than v1), the extra length spent on **the saint's life** (family, teachers, disciples, episodes),
**the shrine and devotion** (what a visitor sees, the building, the rituals, the ʿurs, the music, the langar)
and **more quotations** where the team version has them; **not** on the setting, the town's history or legacy,
which stay cut short (Adil's point 2). He asked for **all eight rows already drafted to be redone** to the new
length (the five done and the three at `rauf`), so all 94 match. Measured that day, four of the eight already
stand at or above the floor (sharada-peeth 0.82, shrine-of-shah-yusaf-gardez 0.71, rahman-baba 0.61,
shrine-of-abdullah-shah-ghazi 0.56) and keep their state; the four under it (mazar-of-bulleh-shah 0.30,
sial-sharif 0.36, shah-jamal 0.44, shrine-of-makhdoom-nooh-hala 0.45) are lengthened, the two pilots first. The
queue sends any v2 English under 0.55 of v1 back to `draft-en` ("lengthen") ahead of new rows; the short drafts were copied to
`entries/descriptions_public_v2/superseded_2026-11-09_short/` first. A lengthening writer starts from the
short v2 (its wording passed V1 and V4) and adds back from v1 and the team version; its notes file is written
fresh (no verdict lines) with the line `URDU-REWRITE: yes` while an old Urdu file is present, and the Urdu writer
removes that line when the new Urdu is written. Verifier report rounds restart at r1 and overwrite the short
draft's reports (copies are in the superseded folder).

This brief is binding on whoever drafts, a scheduled firing or a worker it briefs. Read it whole, and read
`PUBLIC_DESCRIPTION_BRIEF.md` too: every rule there still holds **except where this brief replaces it** (the
list is in "What changes from v1" below). CLAUDE.md RULE 2 governs every sentence.

## Files: the old version stays, the new one sits beside it

| file | what it is |
|---|---|
| `entries/descriptions/<id>.md` | TEAM version. The only source of facts and quotations. **Never edit it.** |
| `entries/descriptions_public/<id>.md`, `.ur.md`, `.notes.md`, `verify/` | **v1 public**, verified 24 to 30 October. The starting point of v2 and what the site shows until Rauf switches. **Never edit, move or delete any file here.** |
| `entries/descriptions_public_v2/<id>.md` | **v2 public English.** |
| `entries/descriptions_public_v2/<id>.ur.md` | **v2 public Urdu.** |
| `entries/descriptions_public_v2/<id>.notes.md` | Verdict lines (four, below), what was cut and why, which quotations were chosen and why, any v1 consensus choice revisited. |
| `entries/descriptions_public_v2/verify/<id>.<V>.r<N>.txt` | Every verifier reply, saved the moment it arrives. |

Tools (RULE 4): `pipeline/book_queue/description_revision_queue.py` (status, next, view, resume, verdict) and
`pipeline/book_queue/check_description_revision.py` (must exit 0). They read only the v2 folder for state; v1
is read as the starting point.

## What changes from v1

- **v1 rule 7 ("keep every piece of obviously important information") is replaced.** Keep what a reader needs
  to understand who this person was, what they taught or lived for, why people still come, and what happens
  at the shrine; leave the rest to the team version. Lists of names, every family member, every disciple,
  measurements, endowments, the building's every alteration, the chain of masters link by link: keep one only
  when it carries meaning for the story (a master who transformed the saint, a son who became the keeper, the
  dome that sank in a legend). Otherwise one sentence of summary, or nothing.
- **v1 "Length" (0.40 to 0.85 of the team version) is replaced.** **About 0.6 of v1** (Rauf, 9 November 2026,
  below): the v2 English prose, verse aside, is never longer than v1's and never shorter than 0.55 of it (the
  checker's R1). The reader verifier (V4) still judges whether anything drags, but its fixes may not take the
  article under the floor.
- **v1 "Verse" (keep the team version's verse paragraphs exactly, add none) is replaced** by "Quotations"
  below.
- **v1 "Shape" headings** are kept but fewer: two to six sections before `## Bibliography` (R2). Merge thin
  later sections (The Setting, Legacy, a place section) into the narrative or into one short closing section.
- Everything else in v1 stands: RULE 2 (nothing the team version does not say); no citations or source
  narration; legends stay legends; no side by side disagreements; nothing resting on an uncertain reading; no
  archive talk; no em or en dashes, no coined hyphens; British spelling; terms glossed once; the
  `## Bibliography` verbatim from the team version (plus a verse original's source line, as in v1); the Urdu
  rules; V2 and V3 as written.
- **v1's consensus choices stand.** The v1 notes record each (a death year, an order, a master). Do not reopen
  them; if one turns out wrong against the team version, fix it and record why in the v2 notes.

## Narrative: how the article should read (Adil's points 2 and 3)

- **Reader:** someone who has never heard of the saint, a Sufi order or the place, reading on a phone. Warm,
  plain, confident English; short paragraphs (three to five sentences, never over 1,000 characters, R4);
  sentences of ordinary length, no catalogues (no sentence of eight or more commas outside verse, R5).
- **A story with an arc, not an inventory.** Open with the place and the person and why people come (the map
  card summary, two to four sentences). Then the life as a story: where they came from, the turning point
  (the meeting with a master, a conversion, a retreat, a trial), what they taught and how they lived it,
  the death. Then the shrine as a living place: what a visitor sees and what devotees do, the ʿurs, the
  music, the langar. Legends sit where they belong in the story, told as legends. Close with one short
  paragraph on why the person still matters, and stop.
- **The spiritual heart is the point.** Every section should help the reader feel what this person stood for
  (love over law, service, poverty, ecstasy, devotion to a master, the unity of faiths). A fact that does not
  serve that, or the visitor's understanding of the shrine, may go.
- **The ending must not drag.** v1's later sections (The Setting, Legacy, the town's history, building details)
  are where Adil found it boring. Cut them hardest. A last section of more than about four paragraphs needs a
  reason.
- **Connective prose.** Each paragraph leads into the next; no paragraph is a standalone fact sheet. Do not add
  evaluation or colour the team version does not give ("a tender story", "remarkably"); narrative comes from
  order and transitions, not invented adjectives (V1 still fails embellishment).

## Quotations (Adil's point 1): more, but chosen

- **Quote the person's own words, or the words that best show their spirit**: their verse, a saying, a prayer,
  a letter, a line spoken in a legend, or a devotee's or contemporary's line about them. Every quotation comes
  **verbatim from the team version** (or from the v1 file, for a verse original v1 already carries from
  `entries/verse_originals/registry.json`). The checker enforces this (Q1, Q2). Never translate a verse
  yourself; use the team version's English rendering and its translator credit as v1 does.
- **Middle ground.** Usually two to four quotations; five or six only for a poet saint whose team version is
  rich in verse (Bulleh Shah, Shah Hussain, Shah Abdul Latif, Baba Farid, Sachal Sarmast, Waris Shah, Iqbal);
  one where the team version has only one; none only where it has none. The checker fails more than eight
  (R3). Prefer the lines that capture the heart over lines that merely mention a place or event.
- **Each quotation earns its place**: introduce it in a sentence that tells the reader why it matters, and let
  the prose after it carry the story on. Do not paraphrase a line just before quoting it.
- **Adding and dropping.** Add a quotation v1 left out when the team version has it and it captures the heart;
  drop a v1 quotation that is illustrative only (a lament about a town, a line about a building). Record each
  chosen and dropped quotation in the notes, one line each.
- **Shape of a verse quotation** is v1's: the original-script paragraph exactly as the team version (or v1) has
  it, then the italic English rendering paragraph with the translator's credit only. A short prose quotation in
  English sits in double quotation marks inside the sentence.

## Verification: four verifiers

Each is a fresh worker that did not write the text, given only the files named. Each returns `PASS` or `FAIL`
with numbered issues quoting the sentence and giving the exact fix. Prompts at the end.

- **V1 English fidelity** (team version + v2 English + v1 notes): v1's V1, with two changes: an omission fails
  only when the spiritual heart or the core identity (who, where, which tradition, why people come, the central
  teaching or practice) is lost, or when a cut leaves a sentence misleading; and every quotation must be
  verbatim from the team version.
- **V4 Reader** (v2 English ONLY, no sources): reads as an intelligent general reader and as a magazine editor.
  Fails for: encyclopedic or catalogue passages; a dull or overlong stretch, especially towards the end;
  terms left unexplained; a paragraph that does not lead from the last; quotations that are too many, too few,
  badly introduced, or that do not show the person's spirit; anything a general reader would not follow. Its
  fixes may only cut, reorder or rephrase; never add a fact (V1 re-runs on every change anyway).
- **V2 Urdu fidelity** and **V3 Urdu fluency**: exactly as in `PUBLIC_DESCRIPTION_BRIEF.md`, with the v2 folder
  paths.

**Order:** write the English; run V1 and V4 (in parallel) until both PASS on the current English; THEN write
the Urdu; THEN V2 and V3 together. Fixing, confirming rounds, late round coordinator edits and the four round
limit (`rauf`) are as in v1's "Fixing", "Stopping" and "Late rounds". An English change after V1 and V4 have
passed makes both stale.

**Recording:** save the reply as `entries/descriptions_public_v2/verify/<id>.<V1|V2|V3|V4>.r<round>.txt`, then
`python3 pipeline/book_queue/description_revision_queue.py verdict <id> <V> PASS|FAIL <round>`, which writes the
four stamped lines at the top of the v2 notes file:

    V1 English fidelity: PASS (round 2) en:47a5be5b
    V4 English reader: PASS (round 1) en:47a5be5b
    V2 Urdu fidelity: PASS (round 2) en:47a5be5b ur:18d680d1
    V3 Urdu fluency: PASS (round 2) ur:18d680d1

## The Urdu

Write the v2 Urdu from the v2 English under v1's "The Urdu version" rules (same sections, same facts, nothing
more or less, verse copied byte for byte, an italic Urdu meaning under non Urdu verse, 0.85 to 1.15 of the
English). The v1 Urdu (`entries/descriptions_public/<id>.ur.md`) has passed V2 and V3: **reuse its sentences
wherever the English sentence survives unchanged in meaning**, so the Urdu inherits that polish, and write
fresh Urdu only for what is new or reshaped. A reused sentence is still checked in full by V2 and V3.

## The checker

`python3 pipeline/book_queue/check_description_revision.py <id> [--english-only | --no-verdicts]` runs every
v1 check (F1 to F6, P1 to P5, B1, U1 to U9) on the v2 files, and replaces or adds:

- **R1** length: v2 English prose without verse paragraphs is at most 1.00 and at least 0.55 of v1's (about 0.6; Rauf, 9 November 2026).
- **R2** two to six `## ` sections before `## Bibliography`.
- **R3** quotations: at least one when the team version has a verse paragraph or an English quotation of six or
  more words; at most eight in all (verse paragraphs plus quoted runs of six or more words).
- **R4** no prose paragraph over 1,000 characters.
- **R5** no prose sentence with eight or more commas (catalogues).
- **Q1/Q2** every Arabic script run of three or more words and every English quotation of six or more words
  occurs in the team version or in the v1 public file.
- **V** all four verdict lines PASS, stamped with the current files' md5s, each report saved.

## The queue and one firing

`python3 pipeline/book_queue/description_revision_queue.py status | next N | view <id> | resume <id> | verdict …`

Steps, read from the files alone: `draft-en` → `verify-en` (V1, V4) → `draft-ur` → `verify-ur` (V2, V3) →
`done` (or `rauf`). Order: rows already under way first; then the two **pilot rows**, `shah-jamal` (short) and
`mazar-of-bulleh-shah` (a poet saint, long), so Rauf and Adil see the new style early; then the shortest team
version first. Claims are `rev__<id>` in `pipeline/book_queue/notes_claims/` (`notes_claim.py`, 90 minute
expiry). Everything else about resuming after a firing is cut off is as in v1: write every result to the PC the
moment it exists, trust the files over any report.

One firing: read the newest three or four HANDOVER §9 sections; `status` and `next 3`; for up to three rows
(fewer for long ones) run the next step each needs, writing every draft, report and verdict to the PC as it
lands; re-run the checker on every row touched; release claims; write the §9 run record (`Stage: notes`,
"public descriptions v2") and a copy in the claude.ai project.

- `draft-en`: one writer worker gets this brief, `PUBLIC_DESCRIPTION_BRIEF.md`, the team version, the v1
  English and v1 notes, `data/glossary.csv`, and (once they are done) the two v2 pilots as house style. It
  writes `<id>.md` and `<id>.notes.md` in the v2 folder; the coordinator runs `--english-only` (exit 0).
- `verify-en`: V1 and V4 in parallel; save, `verdict`; on FAIL apply the fixes, check, re-run what failed.
- `draft-ur`: one writer (v1 "The Urdu version", the v2 English, the v1 Urdu, `urdu-i18n/urdu-dictionary.json`)
  writes `<id>.ur.md`; `--no-verdicts` (exit 0).
- `verify-ur`: V2 and V3 in parallel, as in v1.

## The transition: ask Rauf, do not build

The site keeps showing v1 until Rauf decides (RULE 5, ask in chat). When the two pilots are done, the run record
says so plainly so Rauf can show them to Adil. When all 94 are done: ask Rauf whether to build the import from
v2 (`pipeline/build_public_import.py` reads `entries/descriptions_public/`; it needs a `--public-dir
entries/descriptions_public_v2` option first, added and tested as RULE 4 asks) and copy the v2 Urdu into
`urdu-i18n/content/`. Never build an import, push, run git or touch the sheet in this stage. The v1 files stay
in the repository as the record of what was published.

## Appendix: the verifier prompts (use as written; fill in the paths and round)

**V1.** "You are an independent fact checking verifier (V1, English fidelity) for a heritage website. You did
not write the text. Be rigorous; do not rubber stamp, but do not invent problems. Read in full: the rules,
docs/prompts/PUBLIC_DESCRIPTION_REVISION_BRIEF.md and docs/prompts/PUBLIC_DESCRIPTION_BRIEF.md (the revision
brief wins where they differ); the source, entries/descriptions/<id>.md (the team version, the ONLY allowed
source of facts and quotations); the consensus choices in entries/descriptions_public/<id>.notes.md; the text
under review, entries/descriptions_public_v2/<id>.md; [from round 2: the previous round's report]. Check
sentence by sentence: (1) every statement, number and count is supported by the team version, with no
embellishment or invented colour (definitional glosses allowed); (2) every quotation is verbatim from the team
version (or is a verse original carried by the v1 file) and is attributed to the right person; (3) legends and
traditions stay framed as such; (4) disagreements per the v1 rule 4 and the recorded consensus choices; (5)
nothing resting on a reading the team version marks uncertain, illegible or [OCR?]; (6) no citation, source
narration, signposting, archive or process language; (7) no cut that loses the spiritual heart or core
identity (who, where, which tradition, why people come, the central teaching or practice) or that leaves a
sentence misleading. Leaving out other facts is intended and is NOT an issue. Do not edit any file. Reply
exactly: VERDICT: PASS or FAIL / ISSUES: numbered, [type] quote -> problem -> exact fix, or 'ISSUES: none' /
NOTES: minor points."

**V4.** "You are a senior editor of a popular heritage and travel magazine (V4, reader), reading an article
about a shrine in Pakistan for a general audience before publication. Read ONLY
entries/descriptions_public_v2/<id>.md (ignore its Bibliography) and the sections 'Narrative' and
'Quotations' of docs/prompts/PUBLIC_DESCRIPTION_REVISION_BRIEF.md. Do not consult any source; you are judging
how it reads, not whether it is true. Read it as an intelligent reader who has never heard of this person,
Sufism, or the place. FAIL for: (1) encyclopedic passages, catalogue sentences, lists of names, dates or
measurements that do not serve the story; (2) any stretch that drags, above all towards the end; (3) a
paragraph that does not lead from the one before, or a section that stands as a fact sheet; (4) a term, title
or practice left unexplained; (5) quotations that are too many, too few for the material, badly introduced,
paraphrased just before being quoted, or that do not show the person's spirit; (6) an opening that does not
say plainly what the place is, whose it is and why people come; (7) anything a general reader would stumble
on. Every fix may only CUT, REORDER or REPHRASE what is there; never add a fact, a quotation or colour. Do not
edit the file. Reply exactly: VERDICT: PASS or FAIL / ISSUES: numbered, [type] quote -> problem -> exact fix
(the replacement text, or CUT) / NOTES: taste. PASS when it reads as an engaging, clear story that conveys the
spiritual heart of the person, and what remains is taste."

**V2** and **V3**: the prompts at the end of `PUBLIC_DESCRIPTION_BRIEF.md`, with
`entries/descriptions_public_v2/` in place of `entries/descriptions_public/`.
