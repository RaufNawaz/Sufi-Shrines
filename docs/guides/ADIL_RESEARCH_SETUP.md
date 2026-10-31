# Setting up the shrine research files: a guide for Adil

31 October 2026 · Rauf Nawaz

_Copy of the shared guide <https://claude.ai/artifact/6rU5xrAjeGG7TcUmF4vPW2>; the shared doc is the one
people edit and comment on. Kept here because the repository is where work is retained (CLAUDE.md, RULE 0).
This covers the research layer (verified shrine database, GeoPackage, welfare viewer, Stata service). The
archive database that replaces the Google Sheet is a different thing: see
[`ADIL_DATABASE_SETUP.md`](ADIL_DATABASE_SETUP.md)._

## What you are setting up

You need the repository and, for map work, one 77 MB file from Rauf; everything else is optional.

| Part                                            | What it is                                                                                      | Where it comes from                   | Needed?                         |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------- | ------------------------------- |
| Verified shrine database                        | 4,014 shrine places from seven sources, each with an evidence tier, as CSV and GeoJSON          | In the repository                     | Yes                             |
| Research GeoPackage (`shrines_foundation.gpkg`) | Archive sites, districts, tehsils, an H3 hexagon grid and every welfare indicator, in one GIS file | Copied from Rauf (not in git: 77 MB)  | For GIS and the atlas           |
| Welfare viewer (`index.html`)                   | One web page with the data built in: maps, "Test a conjecture", downloads                       | In the repository                     | Recommended                     |
| Stata service                                   | Lets the viewer run its tests in your Stata                                                     | In the repository                     | Only if you run tests in Stata  |

None of this touches the public website or the Google Sheet.

## Before you start: what to install

| Software                | Version            | For                                         | Get it                                                            |
| ----------------------- | ------------------ | ------------------------------------------- | ----------------------------------------------------------------- |
| Git                     | any recent         | Getting and updating the repository         | <https://git-scm.com/downloads> (on a Mac, `xcode-select --install`) |
| Chrome, Edge or Firefox | current            | The welfare viewer and the team edition     | already installed                                                 |
| QGIS                    | 3.34 or later      | Opening the GeoPackage and the GeoJSON      | <https://qgis.org/download/>, free                                |
| Python                  | 3.11 or later      | The Stata service                           | <https://www.python.org/downloads/>; tick "Add python.exe to PATH" on Windows |
| Stata                   | **19** (StataNow 19) | Running the viewer's tests in Stata       | your licence                                                      |
| R                       | 4.3 or later       | Only if you prefer R to Stata               | <https://cran.r-project.org/>                                     |

Two limits of the Stata service as it stands: it runs on **Windows only** (on a Mac it calls Stata the wrong
way), and its do-files begin `version 19`, which Stata 18 or older refuses. Both are small changes.

## Get the repository

```
git clone https://github.com/RaufNawaz/Sufi-Shrines.git "Shrines Project"
cd "Shrines Project"
git checkout cleanup/perf-stability-security
```

Avoid a folder synced by iCloud or OneDrive. To push changes back, Rauf adds your GitHub account.

## The verified shrine database

`pipeline/gis/shrine_sources/verified_db/`: `shrines_verified.csv` (every place), `shrines_verified.geojson`
(the final set with a point: 1,033), `shrines_verified_codebook.csv` (25 columns) and `README.md` (tier
rules). Filter on `in_final` (`yes`: 1,044 places). In the final set: `verified` 233, `doam_documented` 649,
`web_confirmed` 100, `archive_documented` 58, `literature_documented` 4. `unconfirmed` (2,897) means no
searched source names the place, not that it does not exist.

Stata:

```
import delimited using "pipeline/gis/shrine_sources/verified_db/shrines_verified.csv", ///
    varnames(1) encoding(utf-8) asdouble clear
keep if in_final == "yes"
```

`asdouble` keeps coordinates exact. In Excel use Data → From Text/CSV with UTF-8, or the Urdu is garbled.

## The research GeoPackage and the welfare viewer

`shrines_foundation.gpkg` (77 MB) is gitignored: Rauf sends it, and it goes at
`pipeline/gis/shrines_foundation.gpkg`. Start analysis from the `atlas_*` layers (`atlas_district`,
`atlas_tehsil`, `atlas_province`, `atlas_grid_h3_r6`, `atlas_sites`, `atlas_codebook`). Rebuilding it
(`pipeline/gis/rebuild.sh`) needs gigabytes of sources and DHS registration: only if Rauf asks.

The viewer: double-click `pipeline/gis/viewer/index.html`. Data built in; internet only for map tiles.
Tests are kept in that browser: export the log before switching browser.

## Optional: running the viewer's tests in Stata

Once: in Stata `ssc install boottest`, `ssc install reghdfe`, `ssc install ppmlhdfe`, `ssc install ftools`;
set `SHRINES_STATA` if Stata is not at `C:\Program Files\StataNow19\StataMP-64.exe`; check with
`python pipeline/gis/viewer/stata_service/stata_service.py --check`.

Each session: double-click `pipeline/gis/viewer/stata_service/start_stata_service.cmd`, paste the token it
prints into the viewer's "Run in Stata on this computer" box, press **Run in Stata**.

## The team edition of the website

<https://raufnawaz.github.io/Sufi-Shrines/team/> in a normal (not private) window, with the passphrase Rauf
sends by Signal or in person. It stays unlocked until **Lock** or a passphrase change.

## Staying up to date and troubleshooting

`git pull` before each session. Garbled Urdu: re-import as UTF-8. Blank viewer map: no internet. "Not
reachable": start the service. "Token is wrong": copy it again. "Different versions": `git pull`, restart
the service, reload. Detail: `docs/HANDOVER.md` §9.458 and §9.459.
