# Election panel: Pakistan general elections by district, 1970-2024

Built 31 October 2026 by `build_elections.py`, which rebuilds every file here from the raw
downloads under `pipeline/gis/sources/elections/` (gitignored, as all `pipeline/gis/sources/` is;
`sources.tsv` gives URL, fetch date, bytes and sha256 for each) and exits non-zero if a hard
check fails. The last build passed with 0 hard failures and 10 warnings, all listed in `checks.csv`.

```bash
PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python pipeline/gis/research/elections/build_elections.py
```

## Files

| File                                  | What it holds                                                                            |
| ------------------------------------- | ---------------------------------------------------------------------------------------- |
| `elections_district_panel.csv`        | one row per election × assembly × district unit (1,257 rows)                             |
| `elections_candidates.csv`            | one row per candidate, cleaned (49,296 rows), with party group and title-token flags     |
| `constituency_district_crosswalk.tsv` | every constituency → atlas district codes, with method and `uncertain` flag (4,402 rows) |
| `party_map.tsv`                       | every raw party label seen → party group, with the rule used and notes                   |
| `codebook.csv`                        | column definitions for the panel and candidate files                                     |
| `checks.csv`                          | every invariant and cross-source check, with its result                                  |
| `sources.tsv`                         | provenance of every raw file                                                             |

## Coverage

General seats only (no reserved seats, no by-elections). AJK and Gilgit-Baltistan elect no NA or
PA members and are absent.

| Election | Assembly           | Seats     | Candidates     | Primary source                                                                                            |
| -------- | ------------------ | --------- | -------------- | --------------------------------------------------------------------------------------------------------- |
| 1970     | NA (West Pakistan) | 138       | 797            | Gallup Pakistan database                                                                                  |
| 1977     | NA                 | 200       | 730            | Gallup                                                                                                    |
| 1985     | NA (non-party)     | 207       | 1,065          | aiwan-e-jamhoor transcription of ElectionPakistani                                                        |
| 1988     | NA                 | 206       | 1,292          | Gallup                                                                                                    |
| 1990     | NA                 | 206       | 1,316          | Gallup                                                                                                    |
| 1993     | NA                 | 202       | 1,405          | Cookman (ECP scrape)                                                                                      |
| 1997     | NA                 | 204       | 1,747          | Cookman                                                                                                   |
| 2002     | NA                 | 270       | 2,049          | Cookman                                                                                                   |
| 2008     | NA / PA            | 268 / 565 | 2,180 / 5,051  | Cookman                                                                                                   |
| 2013     | NA / PA            | 269 / 561 | 4,496 / 10,368 | Cookman                                                                                                   |
| 2018     | NA / PA            | 270 / 570 | 3,431 / 8,257  | Cookman (provisional, as scraped 4 Sep 2018)                                                              |
| 2024     | NA                 | 266       | 5,112          | votes: aiwan-e-jamhoor / ElectionPakistani; electorate, polled, rejected: CSSR compilation of ECP Form 47 |

One source per election × assembly. The others serve only as cross-checks (`checks.csv`):
Cookman and Gallup agree on the winner in 201/202 (1993), 204/204, 270/270, 268/268, 253/269 and
243/270 (2018) seats; Gallup and ElectionPakistani agree on the 1977, 1988 and 1990 winners in
196/200, 205/206 and 201/206 seats.

**Missing, and why:**

- **Provincial Assemblies 1970-2002 and 2024.** No machine-readable source found. 2024 PA results
  exist only in the ECP's _General Election Report 2024_ Vol. II (PDF).
- **1985 party variables.** The election was non-party, so party shares and seat counts are empty;
  the sources give no electorate either, so no turnout.
- **Seats absent from the ECP scrape.** Gallup lists 4 (1993), 2 (1997), 2 (2002), 3 (2008) and
  2 (2013) seats that Cookman lacks (postponed or unreported). They are not filled from Gallup.
- **Turnout gaps.** 1977: rejected votes are given for only 24 seats, so turnout covers 24. 1985:
  none. Five seats where the source's votes cast exceed its electorate are left out of turnout:
  1990 NA-133, 2008 PK-63, PP-157 and PP-169, and 2013 PP-256.

## District units

Each constituency name is scanned for district names: current atlas names, spelling variants,
older names (Lyallpur, Campbellpur, Nawabshah, Turbat, Bolan) and source typos. Each match is
restricted to the seat's own province (Islamabad and Punjab count as one for this). A name for a
parent district that later split is expanded to the parent, plus every descendant that the same
election × assembly does not name separately. Constituencies whose district sets overlap are then
merged (union-find), so in each election the units partition the districts.

`district_group` is either one atlas code (`unit_type = district`) or several joined by `+`
(`district_group`). **Units differ between elections** (39 units in 1970, 112 in NA 2018), so the
panel is not balanced. To build a stable unit, explode `district_codes` from the crosswalk and
merge across the years you need.

Lineage (parent → child) comes from aiwan-e-jamhoor's `build_1990s_districts.py`: its PARENT
table (each present-day district → its October 1993 district) and its FOLD_1990/FOLD_1993 tables.
**30 pre-1990 edges were added by hand** (`LINEAGE` entries tagged `manual`, such as Lahore→Kasur,
Hazara→Abbottabad/Mansehra and Jhelum, Attock→Chakwal). Every seat that uses one is marked
`uncertain = 1`, and they need review.

Methods in the crosswalk: `exact`, `alias` (spelling or older name), `lineage`, `manual_lineage`,
`manual_alias` (districts notified in 2022-23 that the atlas lacks: Murree, Talagang, Wazirabad,
Kot Addu, Taunsa, Usta Muhammad, Hub → the district each was carved from), `borrowed_name`,
`fr_named_districts` and `province_group_pre1985`. `borrowed_name` covers FATA seats named only
"Tribal Area N": 2008 and 2013 take the 2002 name of the same seat, and 2018 takes the label in
aiwan's 2018 delimitation layer. `province_group_pre1985` covers 1970 and 1977 Balochistan, which
the sources name only by division-sized units, so each seat maps to the whole province. 4,402 of
4,402 constituencies are mapped; 370 are flagged uncertain. Fuzzy matching is available but
matched nothing.

Frontier Regions seats (1990, 1997, 2002, 2008, 2013, 2018) are kept as their own units,
`FR:<codes>`, `unit_type = fr_seat`. Otherwise one small seat would fuse Peshawar, Kohat, Bannu,
D.I. Khan, Tank and Lakki Marwat for the whole election.

## Parties

`party_group` is exclusive, and the `vs_*` group shares sum to 1 in every unit (checked):
ppp, pda, pmln, iji, pmlq, pmlf, pml_other, pti, mqm, anp, ji, deobandi, barelvi, mma,
other_religious, pna, independent, other. Derived columns:

- `ppp_family` = ppp + pda
- `pmln_family` = pmln + iji
- `pml_all` = pmln + iji + pmlq + pmlf + pml_other
- `religious_total` = ji + deobandi + barelvi + mma + other_religious
- `barelvi_parties` = TLP, TLI, JUP factions, MJUP (1970), Sunni Tehreek, Sunni Ittehad Council,
  Nizam-e-Mustafa
- `deobandi_parties` = JUI factions, plus the JUI-S-led MDM (2013) and Rah-e-Haq

Notes on the grouping:

- `other_religious` holds Shia parties, Ahl-e-Hadith parties (MJAH, Allah-o-Akbar Tehreek in 2018,
  PMML in 2024) and PAT. PAT is kept out of barelvi_parties.
- **The alliances are kept whole.** PNA (1977), IJI (1988, 1990) and MMA (2002, 2018) contained
  religious parties. PNA and IJI are not counted in religious_total; MMA is.
- PML-Q before 2002 means the Qayyum group (1970, 1977) or other factions, and goes to pml_other.
- PML-F is grouped with the GDA, the alliance it led (Pir Pagaro).
- Cookman labels the 2008 MMA's JUI-F winners as JUI-F, and Gallup labels the 2008 PML-Q as
  "Pakistan Muslim League". The labels differ by compiler, so party-based cross-checks were
  replaced by name checks.
- **2024:** ElectionPakistani records PTI-backed candidates as Independent. The 240 flagged
  `pti_backed = 1` (Gallup's `IND (PTI)` label, matched by name within the seat; 244 of 246 Gallup
  rows matched, with NA-8 and NA-255 unmatched) are counted as `pti`.
  `vs_independent_incl_pti_backed` gives the share with them counted as independents.

## Title tokens

Each candidate name is matched case-insensitively, whole word, against one column per token:

- `tok_pir`, `tok_pirzada` (kept separate from pir)
- `tok_makhdoom`, which includes Makhdoomzada
- `tok_sahibzada`, `tok_diwan`, `tok_sajjada`, `tok_gaddi_nashin`
- `tok_gilani`, which includes the Jilani/Jeelani forms
- `tok_qureshi`, `tok_shah`, `tok_syed`, `tok_bukhari`, `tok_khawaja`

`title_strict` is Pir, Pirzada, Makhdoom, Sahibzada, Diwan, Sajjada or Gaddi Nashin (Pirzada added
31 October 2026: Rauf ruled it a title). `title_broad` is any token. Seats won by a strict-title candidate,
by election (2024: the Form-47 winners):

|           | 1970 | 1977 | 1985 | 1988 | 1990 | 1993 | 1997 | 2002 | 2008 | 2013 | 2018 | 2024 |
| --------- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| NA strict | 3    | 13   | 13   | 7    | 9    | 11   | 9    | 17   | 16   | 19   | 11   | 13   |
| NA broad  | 14   | 30   | 38   | 35   | 35   | 25   | 28   | 45   | 45   | 46   | 37   | 44   |
| PA strict |      |      |      |      |      |      |      |      | 17   | 19   | 10   |      |
| PA broad  |      |      |      |      |      |      |      |      | 70   | 76   | 68   |      |

Known false positives and negatives:

- "Pir" and "Peer" are also first names: "Peer Bakhsh Khaskheli" (1985) is flagged.
- Sahibzada is also a Pashtun honorific with no shrine tie.
- Shah and Syed are very broad.
- A title the source omits is missed; Gallup and the ECP abbreviate names inconsistently.
- Gallup gives no names for 2018 NA; Cookman does, and is the 2018 source.

## Known problems

1. **1970** comes from Gallup's District column only; the source has no constituency names. It
   covers West Pakistan only and leans heavily on manual lineage: 89 of 138 seats are uncertain.
2. **1977** is the transcribed official result, widely regarded as rigged. 164 candidate rows have
   no votes (unopposed seats or withdrawals).
3. **2018** is Cookman's provisional scrape of 4 September 2018. 214 of 270 seat totals lie within
   0.5% of Gallup's figures.
4. **2024: Form 47 is the result of record** (Rauf, 31 October 2026: "form 47 is verified so use
   that as an actual and then the new results as the post change results"). `won` in 2024 is the
   Form-47 winner, located among the revised count's candidates by name (aiwan's extraction of the
   scanned forms, 254 seats) or by CSSR's Form-47 votes (11 more); NA-8 Bajaur has no Form 47 in
   either source, so its winner is the revised count's. `won_revised` is first in the revised count;
   the two differ in exactly aiwan's five reversals (NA-79, NA-81, NA-154, NA-251, NA-261), which is a
   hard check. `votes_form47` holds the Form-47 votes of the winner and runner-up, the only candidates
   the form gives. `votes` and the vote shares remain the revised count's (ElectionPakistani), since
   Form 47 gives no votes for the other candidates. Electorate, votes polled and rejected votes are
   CSSR's Form-47 compilation (downloaded by CSSR on 12 February 2024). The revised winner's votes
   equal Form 47 in only 44 of 266 seats. `research/build_form47_panel.py` builds the seat-level
   comparison of the two counts.
5. **Gallup 2024 was not used for votes.** It has duplicated rows (NA-32 sums to twice the
   ElectionPakistani total) and registered-voter values attached to the wrong rows (151 seats
   carry several). Its 2024 seat totals lie within 1% of ElectionPakistani's in 202 of 266 seats.
6. **Uncovered districts.** NA 2002 does not cover Barkhan, Killa Abdullah, Loralai, Musakhel,
   Duki or Chaman, because their seats are among those missing from the ECP scrape.
7. **2008 PA PK-63 and similar.** A seat-level turnout above 1 is a source error, and those seats
   are left out of turnout. The candidate votes are kept.
8. **Licences.** Cookman's data is GPL-3.0 and Gallup's is CC BY. aiwan-e-jamhoor's derived data is
   CC BY 4.0, subject to upstream terms. CSSR gives no licence on the compilation.
