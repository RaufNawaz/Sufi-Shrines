# The Auqaf urs calendars as an input to the urs event study

_1 November 2026. Built for the design in `stata/U_urs.do` and `build_urs_panel.py`: a Hijri-dated urs drifts
about 11 days a year through the seasons, so monthly VIIRS radiance at the shrine, set against its own town,
separates the festival from season and settlement. The archive's own Events text gives 18 Hijri-dated shrines with
a pin. The provincial Auqaf departments publish official urs calendars. This folder turns those calendars into the
same kind of input, every row traceable to the page it came from._

Rebuild:

```
PYTHONIOENCODING=utf-8 ~/.venvs/gis312/Scripts/python -I pipeline/gis/research/urs/build_auqaf_urs.py
npx vite-node pipeline/gis/research/urs/export_auqaf_urs_windows.ts
```

The builder exits 1 if any check fails (`auqaf_urs_checks.csv`). Run it again after the exporter: one of its checks
reads the windows file.

## Sources

| Page                                                                                                                                                                                 | Saved as (under `pipeline/gis/sources/`)                                            | sha256                 |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------- | ---------------------- |
| Punjab Auqaf, "Events Calendar", `https://auqaf.punjab.gov.pk/event-calendar`                                                                                                        | `shrine_dbs/registers/punjab_auqaf_web/event-calendar.html`                         | `b8ef9400…eedc7689bf8` |
| Sindh Auqaf, "Statement showing date of annual urs of dargahs under the control of Auqaf Department Sindh", `https://arazud.sindh.gov.pk/calendar-of-annual-urs-of-auqaf-department` | `shrine_dbs/registers/sindh_arazud/calendar-of-annual-urs-of-auqaf-department.html` | `2d172861…70934846`    |

Both were saved on 30 October 2026 with the other register pages, but neither had a source record
(`welfare/sources_extended.tsv` and `fetched_extended.tsv` list the register pages, not these two). On 1 November
both were downloaded again into `refetch_2026-11-01/` beside the originals. The Punjab page is byte-identical. The
Sindh page differs only in its per-request CSRF token: the diff is the `csrf-token` meta tag and one `_token` in a
script, nothing else. The four files, with bytes, sha256, md5 and fetch time, are recorded in
`auqaf_urs_sources.csv`. The builder refuses to run on a page whose hash differs from the record. The records were
**not** added to the welfare manifests, which this work was told not to edit; copying the four rows there is a
one-minute job for whoever next runs `research/provenance/check_provenance.py`. Neither page states a date or a
licence.

## Files

| File                          | What it is                                                                                                                                                                                                                                     |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `build_auqaf_urs.py`          | Rebuilds every file below except the windows, and runs the checks                                                                                                                                                                              |
| `auqaf_urs_calendar.csv`      | **1. The calendars verbatim**, one row per entry: province, zone or division, entry number in source order (Sindh: its own serial), the section heading, name, location (Sindh only), date and remarks as written, source URL, file and sha256 |
| `auqaf_urs_dates.csv`         | **2. Each date parsed**, one row per observance: calendar, month, day_start, month_end, day_end, rule_based, the rule as written, precision, label, parse_note                                                                                 |
| `export_auqaf_urs_windows.ts` | **3.** Projects Hijri and Gregorian observances onto 2012–2025 with the site's own calendar code                                                                                                                                               |
| `auqaf_urs_windows.csv`       | 3. The windows, in the format of `urs_windows.csv` plus `obs_no`. The `id` is the calendar entry's `entry_id`                                                                                                                                  |
| `auqaf_urs_candidates.tsv`    | 4a. Mechanical: for each entry, up to 4 register rows and 5 verified-database places, scored                                                                                                                                                   |
| `auqaf_urs_judgments.tsv`     | **4b. The hand verdicts** (input): one line per entry, with route, register row, place, and a one-line reason                                                                                                                                  |
| `auqaf_urs_matches.csv`       | 4. The verdicts joined to the entries, the register and the places (with the point)                                                                                                                                                            |
| `auqaf_urs_spotcheck.tsv`     | The hand check of 25 random matches (input)                                                                                                                                                                                                    |
| `auqaf_vs_archive_dates.csv`  | Where a matched place is also an archive shrine: the Auqaf date beside the archive's                                                                                                                                                           |
| `auqaf_urs_sources.csv`       | The fetch record above                                                                                                                                                                                                                         |
| `auqaf_urs_checks.csv`        | Every count and invariant                                                                                                                                                                                                                      |

`entry_id` is `PB-<zone>-<n>` (zones as the page's own anchors: DD, LHR, GUJ, RWP, FSD, SGD, PPT, MUL, BWP, DGK; n
in page order within the zone) or `SD-<serial>`.

## 1. Transcription

The Punjab page is two tables: an in-page list of zones, then the calendar, with a heading row per zone and one
row per shrine (a one-item list and a date). The Sindh page is one table organised by Hijri month, with a
DIVISION column and a LOCATION column. Names and dates are kept exactly as written, typos included
("Darbar Hazart", "Frist Saturday", "Decemeber", "Raibus Sani", "08 - 07 Shaban"). Only whitespace is normalised,
as a browser renders it (no-break spaces to spaces, runs collapsed).

**Counts, each checked two ways** (rows parsed from the table cells, and an independent count of `<li>` items per
zone or numbered rows in the raw HTML; both must equal the count read off the rendered page):

| Province | Entries | By zone or division                                                                                                                            |
| -------- | ------: | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Punjab   |     212 | Data Darbar 1, Lahore 64, Gujranwala 33, Rawalpindi 10, Faisalabad 13, Sargodha 16, Pakpattan 29, Multan 17, Bahawalpur 11, Dera Ghazi Khan 18 |
| Sindh    |      48 | Karachi 24, Hyderabad 16, Sukkur 5, Larkana 2, and serial 36, which reads "No Urs in this month" (Shawwal)                                     |

So the calendars name 259 shrines. Punjab's 212 entries compare with 480 rows in the department's own register:
the calendar is a list of observances, not a register.

## 2. Parsing the dates

Rules, all from the brief and `src/lib/data/ursDates.ts`:

- **Hijri**: every spelling on the pages is read (Muharram-ul-Haram, Muharam, Moharram; Safar-ul-Muzaffar;
  Rabi-ul-Awal, Rabiul Awal; Rabi-ul-Sani, Rabius Sani, Raibus Sani; Jamadi-ul-Awal/Sani, Jamadiul Awal, Jamadius
  Sani; Rajab; Shaban; Ramzan, Ramadan Sharif; Shawwal; Zilqad, Zulqad; Zilhajj, Zulhaj). A bare "Rabi" or "Jamadi"
  would get no month; none occurs. "2nd Day of Eid-ul-Adha" is 11 Dhu al-Hijjah (10 + 2 − 1); there is no Eid-ul-Fitr
  entry.
- **Weekday and week rules** ("First Friday of Muharram", "1st Wednesday after 12 Rabiul Awal", "1st Week of
  October", "Last Sat-Sun March") are **month precision with `rule_based = 1`**; the rule is kept in
  `rule_as_written`, the day is not computed. "Nth Day of <month>" is a day ("Ist Day of Rabi-ul-Awal" is 1 Rabi
  al-Awwal; "7th Day of Katak" is 7 Katak). "Last Day of Jeth" is a rule (Jeth's length varies).
- **Gregorian**: full names and Jun/Jul abbreviations. A range across months ("31 May - 02 June", "15 February - 15
  May") is one observance with `month_end`. "August - September" is a month range. "29 - 31 Jun, 31 Oct, 01 Nov"
  is three observances; June has 30 days, which the note says.
- **Desi** (Punjabi solar months, numbered from Chet = 1: Chet, Vaisakh, Jeth, Haar, Sawan, Bhadon, Assu, Katak,
  Maghar, Poh, Magh, Phagan; "Chiter" read as Chet): month and day or rule as written. **Not converted** to
  Gregorian: no published conversion table was used. These months are solar, so they do not drift and do not serve
  the design. "Nau Chandi Thursday of Chiter" is a lunar rule (the Thursday after the new moon) inside a solar month,
  noted as such.
- A range written high to low ("19 - 18 Shaban", 6 cases) is recorded low to high, with a note.
- The precision vocabulary is day / month / rule / unparsed, plus `none` for the three rows that give no date ("Urs
  not held" twice, and serial 36). `rule` is unused: every rule names its month, and the brief says to record those
  as month precision.
- Anything left over after the dates are read must be a separator or one of three known labels ("(Mela)",
  "(Urs)", "(Last Week)"); any other residue fails the build.

| Observances     | Hijri | Gregorian | Desi |
| --------------- | ----: | --------: | ---: |
| day precision   |   106 |        81 |   35 |
| month precision |     8 |         9 |   24 |

33 observances are rule-based. **0 are unparsed.** For Sindh, every parsed month equals the month heading the page
sets it under; that is checked.

By entry: 112 entries are dated in the Hijri calendar only (Punjab 67, Sindh 45), 85 in the Gregorian only, 58 in
the desi only, 3 have no date, and two mix calendars and are excluded from the design: "24 - 26 June (Rabi-ul-Awal)"
(PB-RWP-01: a Gregorian day range with a Hijri month in brackets, and the page does not say which governs) and "10 -11
Chet / 24 - 23 April" (PB-BWP-07, both solar).

**Punjab dates mostly by the solar calendars, Sindh entirely by the Hijri one.** The Sindh table's own header is
"DATE OF ISLAMIC CALENDER".

## 3. Windows

`export_auqaf_urs_windows.ts` does exactly what `export_urs_windows.ts` does: the Umm al-Qura calendar through
`src/lib/data/hijriCalendar.ts` (`buildHijriIndex`, `hijriDayRangeWindows`, `hijriMonthWindows`), index from 1
December 2011 to 31 January 2026, windows starting in 2012–2025. Hijri windows are flagged `approximate = 1`: the
observance follows the local moon-sighting committee, which can land a day or two off. Month-precision and
rule-based Hijri dates get the whole month. Gregorian dates recur exactly; a range across months is one window
(`day_end` is then a day of `month_end`, not of `month`); "29 - 31 Jun" stops on 30 June. Desi dates are not
projected.

2,900 windows for 199 entries. The builder checks that every Hijri observance has 14 or 15 windows in the 14 years
(a Hijri month recurs about 14.4 times), every Gregorian one exactly 14, and that no window belongs to anything
else.

## 4. Matching to a place with a point

**Primary route: the register.** `research/auqaf/auqaf_match_verdicts.tsv` already judges each of the 560 Auqaf
register rows against the verified shrine database. A calendar entry is linked to a register row of the same
province and the same zone (Punjab) or a circle inside the same division (Sindh) whose name is the same name as
written, allowing spelling variants (Darbar/Dabar/Darbr, Abd-ul-/Abdul, Goas/Ghaus, Malha/Mallah, Chinan/Channan,
Eshan/Aishan, Matto/Matu, Nolakh/Nau Lakh). The Punjab page renders Ghulam, Sultan and Suleman as "Gh-ul-am",
"S-ul-tan", "S-ul-eman"; matching repairs that, the transcription does not. The entry then inherits the register
row's place, and **never a stronger verdict than the register row had** (checked).

**Secondary route: the verified database directly**, only for a place with a point in the zone's or division's
districts (the zone lists are `match_auqaf.py`'s; the division to circle grouping is in the builder; neither is
stated by any source, and both are used only to rank candidates), and only with a distinctive name or the locality
the Sindh calendar states. 12 entries use it, 3 of them as a match.

**Verdicts.** `match`: the same place. `possible`: plausible but not settled (a common name with one candidate, a
spelling that may be another word, a register row that was itself only `possible`). `no_match`: no candidate, or
several with nothing to choose between them. Common names ("Noor Shah", "Hussain Shah", "Lal Shah", "Ali Shah",
"Zinda Pir") are never a match on the name alone. A place without a point cannot be a match: five entries identify
an archive figure that has no pin (Pir Hadi Rahnuma and Mian Qurban Ali Shah, which the register matched, and
three that it judged only possible); they are `no_match` with the place in `no_point_place_id`.

|                                            | Entries | match | possible | no_match |
| ------------------------------------------ | ------: | ----: | -------: | -------: |
| All                                        |     260 |    83 |       46 |      131 |
| Hijri-only, day or month precision, Punjab |      67 |    28 |       10 |       29 |
| Hijri-only, day or month precision, Sindh  |      45 |    20 |        8 |       17 |

**The design sample: 48 entries, 48 distinct places** (Punjab 28, Sindh 20), Hijri-dated at day precision (46) or
month precision (2, both rule-based), each matched to a place with a point (46 of them `verified` in the database,
2 `unconfirmed` single-source points). 9 of the 48 are among the archive's own Hijri-dated shrines (Data Darbar,
Pir Makki, Malik Ayaz, Abul Maali, Mauj Darya, Bibi Pak Daman, Shah Jamal, Bhit Shah, Lal Shahbaz Qalandar), so
**39 are new to the design**. A further 18 Hijri-dated entries are `possible`.

**Spot check.** 25 matches drawn at random (`random.Random(20261101).sample` of the sorted match ids), each checked
by hand against the register's wording, the place's sources and its point: **25 of 25 confirmed**
(`auqaf_urs_spotcheck.tsv`). The check found two things, both fixed before the final draw: "Darbar Hazrat Goher Shah"
(Lahore) had been a match through the zone's only Gohar Shah register row, but the archive records a second Gohar
Shah shrine in Lahore, so it is now `possible`; and of the two points for Mian Channu, the one used had been labelled
a Hindu temple in the verified database (a kind error there), so the other is used. The builder refuses to pass if
the sample drawn from the current matches is not the one in the file, so a change to the verdicts forces a new check.

## Caveats

- **Two pins disagree for two design shrines.** Imam Ali-ul-Haq (Sialkot): the OSM/DOAM point in Sialkot city is
  used; the archive's pin for the same shrine is 29.8 km away. Shah Chiragh (Lahore): the archive point on the Mall
  is used (the department's offices page puts the shrine there); the DOAM point is 1.4 km away, beyond the design's
  1 km core. `alt_place_ids` and `alt_max_km` carry both.
- **The Auqaf calendar and the archive disagree** for 8 of the 12 matched archive shrines where both give a date
  (`auqaf_vs_archive_dates.csv`). Some are the same days in another month: Abul Maali 15–17 Shaban (Auqaf) against
  15–17 Rabi al-Awwal (archive); Shah Jamal 3–4 Rabi al-Awwal against 3–5 Rabi al-Thani; Mauj Darya 16–18 Rabi
  al-Thani against 17–19 Rabi al-Awwal. Others differ outright: Malik Ayaz 18–19 Shaban against 12–14 Dhu al-Hijjah;
  Mian Mir 7–8 Rabi al-Awwal against 7 February; Madho Lal Hussain "Last Sat-Sun March" (the Mela Chiraghan)
  against 9–11 Shawwal; Baba Farid 29–30 Haar against Muharram. (Bibi Pak Daman's "differ" is an artefact: the
  archive's Muharram is its Muharram observances, not its urs.) Outside the design, Mian Qurban Ali Shah's
  calendar date is "First Thursday of March"; the archive's is 24–26 Rabi al-Thani. **Nothing here decides which
  source is right.** The windows file uses the Auqaf date throughout.
- The calendar is a government list, not a record of observance. One Sindh entry says "Permanent date not fixed"
  (Saman Shah Sarkar), two say "Urs not held"; the Punjab page gives no such remarks. Whether a listed urs was held in
  a given year (Covid in 2020–21, security closures) is not known from either page.
- Matching rests on the register's own match judgments (31 October 2026) and on the verified database as of 1
  November 2026. Rebuilding `match_auqaf.py` or the database can change the inherited verdicts; the checks will then
  fail on any judgment that no longer holds.
- The zone and division groupings that rank candidates are the analyst's, not a source's. No district is assigned
  from them.

## Ruling on conflicting dates

Where the Auqaf calendar and the archive's Events text give different urs dates for the same shrine
(`auqaf_vs_archive_dates.csv`, 8 shrines in the design), **the Auqaf calendar governs** (Rauf, 1 November 2026).
`stata/U_urs.do` uses that as its main specification (V4, `union_auqaf_rules`) and keeps every other combination as
a check.
