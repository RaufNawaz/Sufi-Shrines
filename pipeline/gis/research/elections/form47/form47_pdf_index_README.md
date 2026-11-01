# Form-47 PDFs: the database, the tags, the checks

Built 31 October 2026. Every 2024 National Assembly Form-47 number in the research is tagged here with
the PDF it comes from, and every PDF is listed with its URL, retrieval date, size and sha256. Re-verify
with `python -I check_form47.py` (exits 1 on any mismatch).

## Where the PDFs come from

**ECP Form 47, one PDF per seat (254 retrieved).** The ECP's results portal,
<https://www.elections.gov.pk/national-assembly>, embeds a published Google Sheet titled
"National Assembly Result.xlsx : (Provisional)" and headed "National Assembly (Provisional Results
Form-47)". Each seat number in that sheet is a hyperlink to a Google Drive file holding the seat's
Form 47. The sheet was exported with its hyperlinks from
<https://docs.google.com/spreadsheets/d/e/2PACX-1vQuhDcMPu9PXxgoLlEy2v44l5WvvGUwXDqE3UHliH6fze1rg1qJfaPrBZe2Fq7qjw/pub?output=xlsx>
and saved as `sources/elections/form47_pdfs/National Assembly Result.xlsx` (81,826 bytes, sha256
`2ae68430ca74eb1e884a503b02c428e983357c1d5486eceefcbfd9e86a85a6c3`). `fetch_form47_pdfs.py` read
the 269 Drive links in it and downloaded each file under the name Drive gives it (`NA-59.pdf`), one
request a second, on 31 October 2026. The PDFs total 113 MB and are gitignored with the rest of
`pipeline/gis/sources/`; this folder keeps their hashes.

- 254 links returned a PDF. 15 returned HTTP 404: every link for NA-1, 2, 4, 7, 8, 12, 14, 16, 19,
  20, 21 and 22, and the second of two Drive URLs that the sheet runs together in one hyperlink for
  NA-1, NA-30 and NA-209. The 404s are rows in the index with status `not retrievable (HTTP 404)`.
- The ECP's own scanned-forms page, <https://ecp.gov.pk/form4546474849>, returned the ECP firewall's
  "Web Page Blocked! ... Attack ID 20000018" page (HTTP 500) to a browser user-agent on 31 October 2026.
  It was not retried. The Wayback Machine has no capture of that page.

**These are the files aiwan-e-jamhoor read.** aiwan's notes say only "254 scanned official ECP
Form-47 PDFs (user-provided, 'National Assembly 2024' folder)" and give no URL. Two facts tie that
folder to the ECP portal's files: Adaad published the sha256 of aiwan's copies of NA-59, NA-186 and
NA-236 (<https://adaad.org/data/2026-10/women_turnout_source_checks.json>), and all three equal the
files downloaded here byte for byte; and the 12 seats aiwan had no PDF for are exactly the 12 seats
whose portal links are dead. For the other 251 seats the index says "aiwan-e-jamhoor read a
user-provided copy; original URL unknown. This is the file the ECP portal links for the seat."
aiwan's extraction is cited at <https://aiwan.adaad.org/data/results_2024/na_2024_form47_official.csv>,
byte-identical to our copy.

**CSSR compilation (1 PDF).** The Collective for Social Science Research publishes its typed table of
ECP Form 47 as <https://old.researchcollective.org/Documents/Elections_2024_data.pdf> (8 pages,
437,764 bytes, sha256
`96d051ea90a1fcba7cb749b0875247ee8e767147b4f3897a8360abb0cc38f74a`, created 14 February 2024 by Excel). This is the source
of record. The build reads the same table as an xlsx exported from CSSR's Google Sheet. The CSSR
PDF now has a row in `research/elections/sources.tsv`.

## The files

| File                           | What it is                                                                                                           |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| `fetch_form47_pdfs.py`         | Downloads the ECP portal's PDFs; writes `form47_download_manifest.csv` (one row per link, with HTTP status and hash) |
| `form47_lib.py`                | Readers shared by the build and the check: the CSSR PDF parser and the xlsx reader                                   |
| `build_form47_db.py`           | Writes the four tables below. Fetches nothing                                                                        |
| `check_form47.py`              | Re-verifies everything; exits 1 on any failure                                                                       |
| `form47_pdf_index.csv`         | The database: one row per PDF (270: the CSSR PDF, 254 ECP PDFs, 15 dead links)                                       |
| `form47_values_tagged.csv`     | Every Form-47 number, long format, with the PDF it comes from (3,357 rows)                                           |
| `cssr_pdf_vs_xlsx.csv`         | Every field of every seat, CSSR's PDF against the xlsx (3,192 cells)                                                 |
| `spot_check.csv`               | What the scan shows against aiwan's and CSSR's values, field by field (37 seats)                                     |
| `spot_check_scan_readings.txt` | The scan readings as typed while reading the rendered pages; `spot_check.csv` is built from it                       |

### `form47_pdf_index.csv`

`doc_id` (`CSSR-2024`, `F47-NA-<n>`, or `F47-NA-<n>-link2` for the second URL in a cell), `seat`,
`document` (`ECP Form 47` or `CSSR compilation`), `file_name`, `local_path` (relative to
`pipeline/gis/`), `source_url`, `published_via`, `retrieved`, `status`, `bytes`, `sha256`, `pages`,
`aiwan_extracted`, `aiwan_hash_match` (`yes` for the three seats whose aiwan hash is published),
`supports` (which of our fields the PDF supports), `note`.

### `form47_values_tagged.csv`

One row per seat, field and source. `tag_id` is `<seat>|<field>|<aiwan or cssr>`. Fields: `registered`,
`polled`, `rejected`, `valid`, `winner_votes`, `runner_up_votes`, `winner_name`, `runner_up_name`.
aiwan supplies all eight for 254 seats; CSSR supplies `registered`, `polled`, `rejected`,
`winner_votes` and `runner_up_votes` for 265 seats (NA-8 has none), and no names. CSSR has no valid
votes: where the panel uses CSSR's polled minus rejected, that is a derived number and is not tagged.

`source_document` is the index id the value was read from (`F47-NA-<n>` for aiwan, `CSSR-2024` for
CSSR). `page` is the CSSR PDF's page for CSSR values, and for aiwan values the pages read in the spot
check; it is empty where nobody has looked. `underlying_form47` gives, for a CSSR value, the ECP PDF
it can be checked against. `agrees_with_other_source` is `yes`, `no` or `only one source`, with
`other_source_value`. `spot_check` is `matches scan`, `differs from scan (scan reads …)`, a note that
the scan is ambiguous, or empty.

## Results

**CSSR PDF against the xlsx: identical.** All 12 fields of all 266 seats agree: province, seat name
and district (compared without whitespace, because the PDF wraps long names), the ten numbers, the
`N/A` cells (NA-8, and the sex splits of NA-19, 46, 50, 64, 87, 154 and 266) and NA-88's eight
`Repoll` cells. NA-241's rejected votes print as `-`, the sheet's accounting format for zero. One
thing the comparison shows that the PDF alone does not: in the xlsx, 58 registered-total cells and
55 polled-total cells (seats from NA-58 to NA-100 and NA-251 to NA-266) are formulas adding the women and men
cells, not totals typed from the form.

**aiwan against CSSR: 14 numbers differ, and the scans settle all 14.** aiwan matches the form in 13;
CSSR in 1.

| Seat   | Field           | aiwan                         | CSSR    | The form                                                                           |
| ------ | --------------- | ----------------------------- | ------- | ---------------------------------------------------------------------------------- |
| NA-5   | runner-up votes | 37,615 (Najmuddin Khan, PPPP) | 48,246  | 48,246, Sahibzada Tariqullah (JI); aiwan took the third-placed candidate           |
| NA-23  | runner-up votes | 33,910                        | 10,101  | 33,910; CSSR's figure is the third-placed candidate                                |
| NA-33  | runner-up votes | 26,574                        | 24,561  | 26,574; CSSR's figure is third                                                     |
| NA-48  | winner votes    | 69,699                        | 69,669  | 69,699                                                                             |
| NA-54  | rejected        | 5,224                         | 5,227   | 5,224                                                                              |
| NA-60  | rejected        | 5,709                         | 5,708   | 5,709                                                                              |
| NA-81  | polled          | 273,724                       | 278,271 | 273,724 printed; 278,271 is the men + women sum, which the form does not reconcile |
| NA-81  | winner votes    | 117,717                       | 117,713 | 117,717 (a low-resolution photograph)                                              |
| NA-124 | runner-up votes | 43,594                        | 43,954  | 43,594                                                                             |
| NA-148 | polled          | 229,507                       | 229,057 | 229,507                                                                            |
| NA-190 | winner votes    | 126,169                       | 129,169 | 126,169                                                                            |
| NA-232 | registered      | 594,131                       | 595,131 | 594,131                                                                            |
| NA-234 | winner votes    | 73,687                        | 73,697  | 73,687                                                                             |
| NA-236 | runner-up votes | 32,231                        | 21,082  | 32,231; CSSR's figure is third                                                     |

**Spot check.** 26 seats: a random 20 drawn with seed 20261031 from aiwan's 254 (excluding the six
below), plus the five reversal seats NA-79, NA-81, NA-154, NA-251, NA-261 and NA-204. Eight fields
each, 208 in all, against the rendered pages. aiwan matched the form in 206: the exceptions are
NA-146's winner, whose form reads ظہور (Zahoor) where aiwan writes Zaheer, and NA-204's runner-up.
CSSR matched in every comparable number except three (NA-23 runner-up, NA-81 polled and winner). The
11 seats of the 14 disagreements not already in the sample were read as a second stratum.

**NA-204, what the form says.** Form 47 lists 13 candidates and 13 vote cells, but the vote and party
columns are drawn with taller rows than the name column, so they drift down the page: the first vote
cell sits half a row below serial 1, and the last, 549, sits a full row below serial 13 with no name
beside it. The cell holding 87,501 and the label Grand Democratic Alliance is printed level with
serial 12, مہرین رزاق بھٹو (Mehreen Razzaq Bhutto); read in cell order, it is serial 11's,
معظم علی خان (Moazzam Ali Khan), and serial 12's is 164. aiwan followed the horizontal alignment;
the revised count (87,501 to Mozzam Ali Khan Abbasi of the GDA, 487 to Mahreen Razzaq Bhutto)
follows cell order. Cell order also agrees with the revised count where that count is exact: 173 for
Ijaz Ahmed and 549 for Mir Khan Mangnejo. The number 87,501 is not in doubt; whose it is, the form
does not settle by itself.

**Other things the forms show.**

- NA-261 and NA-190 add an eighth line to the standard form: results from 248 of 255 polling stations
  (NA-261, a reversal seat) and 433 of 434 (NA-190). Those Form 47s are themselves incomplete.
- NA-81's Form 47 is an English-language page, photographed, annotated by hand "This is manually
  generated form 47. It is final and authentic", and signed by the Returning Officer on 9 February 2024.
- NA-69 prints valid 287,271 + rejected 11,609 = 298,880 against polled 298,999. The mismatch is on the
  form; aiwan flags it.
- Three of aiwan's "illegible" flags are fields the form does not print: NA-154 gives no men/women split
  for registered or polled voters; NA-240 leaves the polling-stations line blank; NA-251 has no date line.
- NA-88's Form 47 is dated 15 February 2024 in aiwan's extraction, after the repoll; CSSR records the
  seat as `Repoll`. (The research's notes date CSSR's download 12 February 2024; neither CSSR file
  carries that date.)
- NA-250 page 2 shows the same column drift as NA-204, by half a row; there it does not change the reading.

## What could not be sourced

- No Form 47 for NA-1, 2, 4, 7, 8, 12, 14, 16, 19, 20, 21 and 22: the portal's links are dead and aiwan
  had none. CSSR's numbers for 11 of them (all but NA-8) rest on CSSR's typing alone and cannot be
  checked against a form here. NA-8 (Bajaur) has no Form-47 figures in any source.
- The URL aiwan-e-jamhoor's copies came from is not recorded anywhere; the hash match ties three of them
  to the portal's files, and the rest are inferred to be the same set.
- `page` is empty for aiwan values outside the spot check.

## Wiring the tags in downstream

Join on seat and field from `form47_values_tagged.csv` (or on seat from `form47_pdf_index.csv`).
Suggested columns:

- `elections_candidates.csv` (2024 rows with `form47_role` set): `votes_form47_doc` (the index id:
  `F47-NA-<n>` where aiwan's figure is used, `CSSR-2024` where CSSR's is), `votes_form47_page`,
  `votes_form47_extracted_by`, `votes_form47_tag` (the `tag_id`), and `votes_form47_scan_check`
  (the tag's `spot_check`).
- `stata/data/form47_seats.csv`: `f47_doc` and `f47_sha256` (the seat's ECP PDF), `cssr_doc`
  (`CSSR-2024`) and `cssr_page`, and `w47_votes_tag`, `r47_votes_tag`, `registered_tag`,
  `polled_f47_tag`, `rejected_f47_tag`, plus `f47_values_agree` (all of aiwan's and CSSR's shared
  numbers equal) and `f47_scan_checked`.
- `stata/data/form47_strict.csv`: `cssr_doc`, `cssr_page`, `f47_doc` and `f47_sha256`.

Two corrections the scans make to values the build now uses: NA-5's Form-47 runner-up is Sahibzada
Tariqullah with 48,246, not aiwan's Najmuddin Khan with 37,615; and CSSR's figures in the table above
are wrong where the form reads otherwise. NA-204's runner-up name is ambiguous on the form itself.
