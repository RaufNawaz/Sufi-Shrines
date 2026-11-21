# The archive database: setting up Supabase and Adil's access

31 October 2026 · Rauf Nawaz

_Copy of the shared guide <https://claude.ai/artifact/55LhA7ocPcYNoJKkGX4xqT>; the shared doc is the one
people edit and comment on. Kept here because the repository is where work is retained (CLAUDE.md, RULE 0).
The technical record is [`docs/DATABASE.md`](../DATABASE.md)._

## Where things stand

**Update, 21 November 2026: cutover done.** Editing has moved to Supabase (Table Editor, schema `archive`). The
sheet is frozen as a historical copy. The website reads an export of the database, so an edit reaches the site
when Rauf runs `npm run data:pull` and publishes. The table below is the 31 October state.

The database is built and proven on Rauf's PC, but Adil cannot reach it until Rauf creates the Supabase project; nothing needs installing on Adil's laptop. The Google Sheet is still the master copy, and the website still reads it.

| Piece      | State on 31 October 2026                                                                                                                     |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Database   | PostgreSQL 17 with PostGIS, on Rauf's PC, local only. 489 sites and 261 images, equal to the sheet cell for cell (checked 30 October)          |
| Protection | A login per person, a change history editors cannot alter, nightly backups with a tested restore                                             |
| Hosting    | Supabase chosen by Rauf on 30 October, so Adil can edit in a browser without a VPN. **The project is not created yet**, so this is on hold   |
| Editing    | Still in the Google Sheet. The database takes over only at cutover (last section)                                                            |
| Website    | Unchanged: it reads the sheet, and at cutover it will read a snapshot exported from the database, never the database itself                  |

## How it fits together

_(A diagram in the shared doc: the Google Sheet feeds the Supabase database by a daily import until
cutover; Rauf and Adil edit Supabase after cutover; Supabase gives the public website a snapshot at each
deploy; Rauf's PC takes a nightly dump, restored and compared with the original.)_

Until cutover the sheet feeds the database each day; afterwards people edit only Supabase, Rauf's PC keeps a checked copy every night, and the website never touches the database directly.

## Rauf's steps (about 15 minutes, once)

Rauf creates the project and invites Adil; the database password never goes into the chat, an email or the repository.

1. Sign in at [supabase.com](https://supabase.com) and create an organization, "Mapping the Shrines of Pakistan", on the Free plan.
2. Create a project in it:
   - Name: `shrines-archive`.
   - Database password: press Generate and save it in your password manager straight away. Supabase will not show it again.
   - Region: the one nearest the people who edit. Mumbai (South Asia) is nearest Pakistan.
3. Turn on PostGIS: Database → Extensions → search `postgis` → enable it, in schema `extensions`.
4. Invite Adil: Organization settings → Team → Invite, his email address, role **Developer**. A Developer can view and edit table data but cannot delete the project or change billing.
5. Tell Claude in the chat: "Supabase is ready". Claude then tells you which connection line to copy from Project settings → Database, and the one line to paste into your password file yourself.

On the Free plan Supabase pauses a project that is idle for a week. The nightly backup pull to Rauf's PC should count as activity, but that is not yet verified.

## What Claude does next

Once Rauf says the project is ready, Claude moves the database there and proves it matches the sheet, in one working session:

1. Builds the schema on Supabase with the same migrations as on the PC (`pipeline/db/migrate.py`). The tables go in schema `archive`, with row-level security on. That keeps them off Supabase's public web API.
2. Loads the sheet (`import_sheet.py --from-sheet`). It reads every cell back before committing, so a mismatch loads nothing.
3. Checks the export against the sheet cell for cell, through the website's own parser (`export_snapshot.py --verify-against`).
4. Points the nightly backup at Supabase. Rauf's PC pulls a dump each night, restores it into a scratch database and compares it with the original.
5. Asks Rauf to run `pipeline/db/windows/install_tasks.ps1` once, so the backups also run after a reboot. Claude's own attempt was refused as a startup change.

One limit to know: Supabase's table editor saves every edit as the same database user. The history therefore records what changed and when, but not whether Rauf or Adil made the change. A sign-in admin page, planned for later, would fix that.

## Adil's steps

Adil edits in his browser; nothing needs installing. **Until cutover he only looks:** an edit made in the database before then would block the daily refresh from the sheet.

1. Open the invitation email from Supabase and accept it. Sign in with GitHub or with that email address.
2. Open the project `shrines-archive`, then **Table Editor** in the left bar.
3. Switch the schema selector at the top from `public` to **`archive`**. The tables are there:

| Table              | One row per                  | Notes                                                                       |
| ------------------ | ---------------------------- | --------------------------------------------------------------------------- |
| `sites`            | Site in the archive (489)    | Every sheet column, the internal ones (`qa_note`, `needs_review`, `flags`) included |
| `site_images`      | Image of a site (261)        | `position` 1 to 16; position 1 is the lead image                            |
| `audit.change_log` | Change made to either table  | Read-only, in schema `audit`: when, the row before and after                |

**Editing rules, after cutover.** The database refuses some mistakes by itself; the rest are the archive's rules.

- **Closed lists the database enforces.** It refuses any other value:
  - `category`: Muslim Shrine, Hindu Temple, Sikh Gurdwara, Nanakpanthi / Udasi Darbar, Jain Temple, Secular / Memorial.
  - `status`: Active, Occasional, Heritage, Ruin, Destroyed.
  - `support_level`: Field-verified, Source-documented, Source-seeded, Web-compiled.
  - `info_level`: Full, Moderate, Low.
- **Coordinates.** Latitude and longitude come both or neither, and must fall inside Pakistan.
- **Never invent a value.** Leave a missing date, coordinate or citation empty, and keep a qualifying note exactly as it reads ("may refer to the saint's death rather than construction").
- **Do not tidy `description`.** It is markdown: keep its `## History` headings, `*ʿurs*` italics and `- ` bibliography lines.
- **Do not rename a value to change how it displays.** Values are join keys; display labels are changed in the website's code.

## Optional: reading the database from Stata, R, Python or QGIS

For analysis Adil connects with a read-only login of his own, so a query can never change the archive. Rauf asks Claude to create it. The password is set by Adil himself and goes into his own password file, never into a message.

| Tool   | How it connects                                                                     | Notes                                           |
| ------ | ----------------------------------------------------------------------------------- | ----------------------------------------------- |
| QGIS   | Layer → Data Source Manager → PostgreSQL, with SSL mode `require`                    | `sites.geom` draws as points                    |
| R      | `DBI::dbConnect(RPostgres::Postgres(), ...)`, then `sf::st_read(con, query = ...)` |                                                 |
| Python | `geopandas.read_postgis(sql, engine)` with SQLAlchemy and psycopg2                  |                                                 |
| Stata  | `odbc load`, after installing the PostgreSQL ODBC driver                            | Simpler: use the CSV snapshot the export writes |

The host, port and user for each come from Supabase's Connect button. Use the **session pooler** string if the direct one fails: the direct connection is IPv6 only, and many home networks are IPv4 only.

## Cutover: when editing moves from the sheet to the database

Cutover is a decision for Rauf, taken only after a few days in which the database and the sheet stay identical. Until then, everyone edits the sheet as before.

1. **Parallel run.** Each day Claude re-imports the sheet and checks the export against it. It must stay identical for several days in a row.
2. **Freeze the sheet.** Rauf makes it view-only for everyone and records the moment in `docs/DATABASE.md`.
3. **Last import, then the database only.** From the first edit a person makes in the database, the import from the sheet is locked for good, so no reload can overwrite that work.
4. **Point the website at the export.** The build reads a snapshot exported from the database instead of fetching the sheet. This changes website code, so it is a separate, reviewed change.
5. **Keep the sheet** as a read-only historical copy. Never delete it.

Open question for Rauf: when to start the parallel run. It can begin the day the Supabase project exists.
