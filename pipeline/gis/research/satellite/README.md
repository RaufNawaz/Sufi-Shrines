# Satellite panels over time

Night lights every year (1992-2024) and every month (2012-2025), and built-up surface and population every
five years (1975-2030), for the three units the shrines x welfare research uses. They let the designs move
from cross-sections to panels: the annual and monthly lights for growth and event studies around the
_ʿurs_, the built-up epochs to ask whether a shrine's cell was already settled in 1975.

| File                                               | One row per                    | Rows                        |
| -------------------------------------------------- | ------------------------------ | --------------------------- |
| `ntl_annual_{hex.csv.gz,tehsil.csv,district.csv}`  | unit x file-year (35 per unit) | 804,370 / 20,195 / 5,600    |
| `ghsl_{hex.csv.gz,tehsil.csv,district.csv}`        | unit x epoch (12 per unit)     | 275,784 / 6,924 / 1,920     |
| `ntl_monthly_{hex.csv.gz,tehsil.csv,district.csv}` | unit x month                   | 3,631,156 / 91,166 / 25,280 |

Keys are the research panels' own: `h3_id` (22,982 H3 r6 hexagons), `tehsil_code` (577), `district_code`
(160), exactly the sets in `../geography/` (checked), which `../stata/data/` also uses. The hexagon files are gzipped
to keep them under 50 MB; `pandas.read_csv` reads them directly, and Stata needs them unzipped first.
`ntl_monthly_hex.csv.gz` also keeps only `h3_id, ym, rad_mean, rad_popw, share_area_cf, share_pop_cf`
(year, month and version follow from `ym`; the tehsil and district files have every column).

`codebook.csv` defines every column. `sources.tsv` records every downloaded object: URL, size, SHA-256 (and
the publisher's MD5 where one is published), fetch time, the Pakistan clip it went into with that clip's
SHA-256, licence and citation. `checks.csv` holds every check and what it measured.

Built 31 October 2026 by `build_satellite.py`. The foundation GeoPackage is read, never written.

## Rebuild

From the repo root, with the `~/.venvs/gis312` interpreter and `PYTHONIOENCODING=utf-8`:

```
python -I pipeline/gis/research/satellite/build_satellite.py           # fetch what is missing, then build
python -I pipeline/gis/research/satellite/build_satellite.py fetch     # fetch only
python -I pipeline/gis/research/satellite/build_satellite.py build     # build only; verifies every clip's hash
# add --only ntl ghsl monthly (any subset) to restrict either step
```

Downloads go to `pipeline/gis/sources/satellite/<dataset>/` (gitignored). Every file is clipped to
Pakistan before it is saved and the global file is deleted, so a fetch keeps about 6.4 GB (6.1 GB of it the monthly clips) on disk. A fetch
skips any clip that exists and whose hash matches `sources.tsv`. None of the sources needs a login.

| Dataset         | What is downloaded                                                      | Transferred   |
| --------------- | ----------------------------------------------------------------------- | ------------- |
| `ntl_li2020`    | 35 global GeoTIFFs from figshare 9828827 (MD5 checked against figshare) | 1.13 GB       |
| `ghsl_built_s`  | 72 tiles: 6 Mollweide 100 m tiles x 12 epochs                           | 0.57 GB       |
| `ghsl_pop`      | 72 tiles: 6 Mollweide 1 km tiles x 12 epochs                            | 0.20 GB       |
| `viirs_monthly` | the Pakistan window of 314 4 GB global COGs, by HTTP range request      | clips: 6.1 GB |

## Method

The night-light method is the welfare layers' (`pipeline/gis/welfare/build_welfare_layers.py`), so the
new numbers line up with the atlas's.

- **Population-weighted values** (`ntl_popw`, `share_pop_lit_*`, `rad_popw`) use Kontur's 2023 H3 res-8
  population cells as the carrier. Each populated cell takes the pixel under its centre, is placed in a
  tehsil by point-in-polygon, and is averaged with population weights. The weights are 2023's in every
  year: `ntl_popw` for 1992 is 1992's brightness where people lived in 2023. **Reproduction check:**
  2013, 2023 and 2024 rebuilt this way equal the atlas's `ntl_2013_popw`, `ntl_2023_popw`,
  `ntl_2024_popw`, `share_pop_lit_at_night` and `share_pop_lit_at_night_2024` in
  `stata/data/{hex,tehsil,district}.csv` to every stored decimal (max difference 0.00000, no blank
  in one file and not the other).
- **Area statistics** (`ntl_sum`, `ntl_mean`, `share_area_lit_*`, every GHSL column) assign each pixel to
  the unit that contains its centre, counting only pixels inside a tehsil, i.e. inside Pakistan. A border
  hexagon is measured on its Pakistani part, as in `../geography/`. Tehsils add up to districts exactly.
  Hexagons cannot: `grid_h3_r6` leaves 480 border slivers uncovered (6,321 km², 0.72% of the country),
  so the hexagons hold 99.27% of the 30-arc-second pixels and 99.03% of the sum of lights (and 99.87% of
  GHSL's 2020 built-up and of its population). The grid itself is not changed here.
- **GHSL is used in its own equal-area grid** (World Mollweide, ESRI:54009), so every 100 m pixel is exactly
  10,000 m² and built surface (m² per cell) adds up with no area correction. The unit polygons are
  projected instead. The GHSL Data Package warns that reprojecting the Mollweide product "requires
  specific technical knowledge"; projecting the polygons avoids resampling the data at all.
- **Monthly lights** are averaged over cloud-free pixels only (`n_cf > 0`), and every unit-month reports
  how much of its area and population was cloud-free (`share_area_cf`, `share_pop_cf`).

## Caveats

### Annual night lights (Li, Zhou, Zhao and Zhao 2020, figshare 9828827 v10)

- **Two sensors, one seam at 2013/14.** 1992-2013 is inter-calibrated DMSP-OLS (`calDMSP`; satellites
  F10 1992-94, F12 1995-96, F14 1997-2003, F16 2004-09, F18 2010-13). 2014-2024 is VIIRS converted to look
  like DMSP (`simVIIRS`). 2013 is published both ways, so the files carry 2013 twice; `main_series = 1`
  marks the one row per unit-year that forms the continuous series (calDMSP to 2013, simVIIRS from 2014).
  Measured for Pakistan in 2013: population-weighted DN 21.21 from DMSP against 19.13 from VIIRS; share of area with DN > 0
  26.5% against 41.5%, but with DN > 7 only 12.9% against 14.0%. Districts agree across the seam (r = 0.975),
  but levels and especially the dim fringe do not. Use year fixed effects, or the DN > 7 measures, or
  split the sample at 2013/14.
- **Other steps in the series.** The national population-weighted DN of the main series, year by year, is
  in `checks.csv`. Its three largest year-on-year steps are 2013->2014 (-4.36, the sensor seam),
  1994->1995 (+3.69, where the composite changes satellite from F10 to F12) and 2016->2017 (+3.41, inside
  the VIIRS years, with no change of product or vintage in the files; cause not established here).
  Year fixed effects absorb all three.
- **The publisher suggests "using pixels with DN values greater than 7"** (figshare description). The
  `_gt7` columns follow that; the `_gt0` columns reproduce the atlas, which counts any light.
- **The 2025 re-issue moved the VIIRS years.** Figshare v9 (2025) replaced every simVIIRS file from 2014
  on; `DN_NTL_2013_simVIIRS.tif` was uploaded in 2020 and not re-issued. The atlas's
  `ntl_change_13_23` (2023 v10 minus 2013's 2020 file) therefore spans two conversion vintages as well as
  ten years. Measured on the one year available in both: 2014 as issued in v8 against v10, national
  population-weighted DN 18.78 against 16.85, and the share of area with DN > 0 40.8% against 12.5%. Districts still
  rank alike (r = 0.996; mean shift -2.29 DN). The v8 2014 rows (`vintage = v8`) are kept only to show this.
- **2009-2011 are on a different grid.** The 2009, 2010 and 2011 calDMSP files are georeferenced half a
  pixel (0.0042°) south-east of every other year, and the data really are offset: 2008 against 2009
  correlates best half a pixel over, while two same-grid years (2007, 2008) peak sharply at no offset.
  Each file is therefore read on its own georeference, so `n_pix` differs slightly in those years.
- **DMSP saturates and blooms.** DMSP's 6-bit DN tops out at 63 in city cores, so growth in already bright
  centres (Karachi, Lahore) is invisible; and light spreads into dark neighbouring pixels ("blooming"), so
  small and border units borrow brightness from their neighbours. Both bias changes toward the dim
  fringe and against the bright core. The simVIIRS years inherit the 0-63 scale by construction: their Pakistan maximum is 63 in every
  year (measured; `checks.csv`).
- **Population weights are fixed at 2023.** For the early years this is "brightness where people live now";
  GHS-POP (below) gives epoch-specific population if a time-varying weight is needed.

### GHSL built-up surface and population (JRC R2023A)

- **Modelled, not observed, in most epochs.** The Data Package says observed collections support 1975,
  1990, 2000, 2014 and 2018 (Landsat, then Sentinel-2); other epochs are "spatial-temporal interpolation",
  and 2025 and 2030 are extrapolation. `epoch_basis` labels each epoch accordingly. Where 1975 Landsat had
  gaps, that epoch is interpolated too (the Data Package's words: "satellite data gaps in the 1975
  epoch").
- **The method only removes built-up going back in time** ("by definition, the process can only decrease
  the amount of built-up surface going from recent to past epochs"), so the series is monotone by
  construction and cannot show demolition or abandonment. A check counts any unit-epoch decrease.
- **1975 is the weakest epoch.** It rests on Landsat MSS, the oldest sensor the Data Package lists, and
  is interpolated wherever 1975 imagery had gaps. Treat "already settled in 1975" as the model's estimate,
  not an observation of each village.
- **GHS-POP is not independent of GHS-BUILT.** It disaggregates census counts (GPW v4.11) onto residential
  built-up volume, rescaled to UN WUP 2018 city totals and UN WPP 2022 national totals. Population and
  built-up therefore move together by construction, and GHS-POP's Pakistan total follows the UN, not the
  2023 census (measured: 236.1 M for the four provinces and ICT in 2023, interpolated, against the census's 241.5 M).
- **GHS-POP is used at 1 km**, so a 36 km² hexagon gets about 36 pixels and its edge is coarse. Built-up is
  at 100 m.

### Monthly night lights (VIIRS DNB, EOG v10, via the World Bank bucket)

- **No login needed after all.** EOG's own site and NASA's Black Marble need accounts (below), but the World Bank's
  "Light Every Night" open bucket (`s3://globalnightlight`, anonymous) mirrors EOG's monthly composites
  under `composites/` as tiled, overviewed GeoTIFFs. Range requests read only Pakistan, about 5 s a layer.
  Districts' 2019 monthly mean ranks with the annual harmonized 2019 value at Spearman rho = 0.951.
- **Units are radiance** (nW/cm²/sr), not DN, and are not comparable with the annual harmonized series.
- **Processing streams change** (the `version` column, as named in the bucket): `vcm-slcorr_rp2`
  2012-01 to 2017-03, `vcm-slcorr_ops` 2017-04 to 2017-12, `ecm-slcorr_ops` 2018-01 to 2025-06, except
  2024-10, which the bucket names `ecmslcfg_ops`. Treat 2017-04 and 2018-01 as possible breaks.
- **2017-10 and 2017-11 have no cloud-free count** (`n_cf`) in the bucket, only radiance. Those months are
  averaged over every pixel and their cloud columns are blank.
- **Months missing from the bucket**: 2014-03, 2021-08, 2022-06 and 2022-08 (158 months remain, 2012-01 to 2025-06). They are absent, not zero.
- **Cloud.** Almost every pixel has at least one cloud-free night in almost every month, but how many
  varies: the median district's mean count (`cf_obs_mean`) is 8.9 in July against 16.5 in October, and
  in the worst July a district had cloud-free nights on only 3.1% of its area. `share_area_cf` and
  `cf_obs_mean` say how much each value rests on; weight or trim by them in an event study. The stray-light-corrected (`slcorr`) composites are
  used; the bucket also holds stray-light-excluded (`slexcl`) ones, not used here.
- **Negative radiance** is background noise around zero in dark pixels and is kept as published
  (median 0.000% of a month's cloud-free pixels in Pakistan; 6.3% in the worst month).
- **Coverage ends at 2025-06.** That is the newest S-NPP composite in the bucket (listed 31 October
  2026). NOAA-20 (`j01`) composites exist from 2023-06 and are not used, to keep one satellite.

## Not built, and what would unlock it

- **EOG's monthly composites at the source** (`eogdata.mines.edu/nighttime_light/monthly/v10/`): every
  request redirects to EOG's own sign-in (`eogauth.mines.edu`, free registration). Not needed: the World
  Bank mirror holds the same v10 files.
- **Black Marble VNP46A3 (monthly)**: LAADS DAAC lists the files openly, but downloading one returns
  `303` to `ladsweb.modaps.eosdis.nasa.gov/profiles/licenses/...`, i.e. an Earthdata Login. Kept as an
  alternative: NASA's Black Marble is a separately processed product, not a copy of EOG's.
- **Reba, Reitsma and Seto (2016), historical urban population**: still needs an Earthdata Login. Probed
  31 October 2026: SEDAC's host does not answer; the DOI resolves to `earthdata.nasa.gov`; the CMR granule
  and even its citation text redirect to `urs.earthdata.nasa.gov`; every Wayback Machine capture of the
  SEDAC file is the login redirect, not the file; no GitHub, figshare or Zenodo copy turned up. See
  `../geography/README.md`.

For Black Marble and Reba et al., the credential is a NASA **Earthdata Login** (free,
urs.earthdata.nasa.gov). Supply it as an environment variable, `EARTHDATA_TOKEN` (a bearer token generated
on the Earthdata profile page), never as a file in the repository. EOG's own site would need an EOG account
instead (for example `EOG_USERNAME` and `EOG_PASSWORD` in the environment, exchanged for an access token);
it is not needed while the World Bank mirror stands. No account was created for any of these.

## Licences and citations

Full citations are in `sources.tsv`.

- Li et al. harmonized night lights: CC BY 4.0 (figshare).
- GHSL R2023A: CC BY 4.0 under the European Commission's reuse policy (`copyright.txt` beside each
  product).
- VIIRS monthly composites: produced by the Earth Observation Group, Payne Institute, Colorado School of
  Mines; mirrored by the World Bank, whose AWS Open Data registry entry states its open data licence (it
  links CC BY 4.0). Cite Elvidge et al. (2017) and the World Bank's Light Every Night.
