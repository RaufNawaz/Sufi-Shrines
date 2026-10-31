# Pre-determined geography controls

Geographic and agro-climatic control variables for regressions of modern welfare and election outcomes
on shrine density. They come at four levels, sharing one codebook:

| File                     | One row per                                           | Rows           |
| ------------------------ | ----------------------------------------------------- | -------------- |
| `geography_district.csv` | district (`district_code`, e.g. PK634)                | 160            |
| `geography_tehsil.csv`   | tehsil (`tehsil_code`)                                | 577            |
| `geography_h3r6.csv`     | H3 resolution-6 hexagon (`h3_id`)                     | 22,982         |
| `geography_places.csv`   | verified-database place with coordinates (`place_id`) | 3,689 of 4,014 |

`codebook.csv` defines every column. `sources.tsv` records each raw file's URL, size, SHA-256, fetch time,
licence and citation. `checks.csv` holds the 141 hard checks and the value each one measured.

Built 31 October 2026 by `build_geography.py`. The build reads the foundation GeoPackage read-only.

## Rebuild

From the repo root, using the `~/.venvs/gis312` interpreter with `PYTHONIOENCODING=utf-8`:

```
python pipeline/gis/research/geography/build_geography.py fetch   # downloads what is missing into pipeline/gis/sources/geography/ (gitignored)
python pipeline/gis/research/geography/build_geography.py         # checks every hash, builds, exits non-zero on any failed check
```

The fetcher uses `curl` where it exists, because Windows' `curl.exe` uses the system certificate store
(see `docs/GIS_FOUNDATION.md`). The download is about 1.4 GB, mostly the Nunn-Puga TRI grid (631 MB) and
WorldClim (658 MB). On first build, the 3 GB TRI text grid is streamed out of its zip and cut to Pakistan.
The cut is cached as `sources/geography/nunn_puga/tri_pk_<hash>.npy`. A build takes a few minutes.

## Method

- **Equal-area sampling.** Each district and tehsil is filled with a regular lattice in the foundation's
  projection, `+proj=laea +lat_0=30 +lon_0=69`. The spacing is 1 km. Units under 200 km² get a finer
  spacing so they still have about 200 points; the smallest, Liaqatabad Town at 8.4 km², is sampled at
  about 205 m. Every mean is therefore an area mean and every share an area share. This also does the
  cell-area weighting Nunn and Puga require when averaging their grid. Lattice area matches polygon area
  within 1.8% for every district and 3.4% for every tehsil (checked).
- **Rasters** are read in the cell each point falls in. **Distances** are to the nearest line, in metres,
  in the same projection.
- **Hexagons** take the district lattice points that fall inside them. A hexagon is valued only over the
  part of it inside Pakistan. Three hexagons hold no point and are valued at their centroid.
- **Places** take the values at their own coordinate. They also get two 5 km neighbourhood measures
  (`elev_sd_5km_m`, `tri_mean_5km_m`), built from lattice points inside Pakistan only. One place, U02999
  Haptalar, lies 25 km outside the boundary file, so its 5 km measures are blank. The 325 places with no
  coordinates are omitted.

## Choices that a reader should know

- **Two definitions of "major river".**
  - _Natural Earth 10m_: inside Pakistan this is exactly the Indus and its five Punjab tributaries (Jhelum,
    Chenab, Ravi, Beas, Sutlej). No other river in the country is in the layer, so the Kabul, Swat, Zhob,
    Gomal and Hingol are not "major" on this definition. The nearest such river can lie abroad: measured
    from district centroids, it is the Helmand for 10 districts, the Panj for 2 and the Yarkant for 1.
  - _HydroRIVERS_: reaches whose long-term (1971-2000) naturalised average discharge is at least
    100 m³/s. The documentation reports that discharge errors improve to 13% sMAPE above that size. This
    definition adds the Kabul and other large tributaries: Nowshera averages 7 km from such a reach against
    18 km from a Natural Earth river. Smaller rivers such as the Zhob and the upper Chitral stay below the
    threshold, so Zhob averages 169 km from one.

  Both definitions come with a share of area within 10 km.

- **Coast** is the Natural Earth coastline south of 30°N, which is the Arabian Sea and the Gulf of Oman.
  The cut keeps out the Caspian, which Natural Earth also draws as coastline.
- **Elevation is not masked.** The boundary polygons of coastal units cover some sea and tidal flat, where
  ETOPO reports bathymetry. `share_elev_below_0` records how much: at most 6% of a district (Sujawal),
  and down to -120 m off Gwadar. District and tehsil means all stay above 0 m. Hexagon means reach
  -72 m where a hexagon is mostly sea, so the hexagon check allows down to -150 m.
- **GAEZ suitability is for rainfed land, over all land in each cell (`sx`), for 1981-2010.**
  - The irrigated layers exist only for current cropland (`su`), which is an outcome of irrigation and
    land use, so they are not used.
  - Rainfed suitability is near zero across the Indus plains (the median district scores 6 out of 10,000
    for high-input wheat). That is correct for an arid plain watered by canals. It measures rain-fed
    potential, not canal-fed potential.
  - Layer meanings come from the GAEZ image service's own records (`gaez_service_records.json`), not
    from the file names.
- **TRI** is in metres. Nunn and Puga's country file uses hundreds of metres, and their grid uses
  millimetres.

## Sanity checks (measured)

- **National TRI** is 194.1 m against Nunn and Puga's published Pakistan value of 194.9 m. The share of
  land above 240 m is 0.250 against their 0.251. Both figures are for all 160 districts, which shows that
  their DCW boundary included Azad Kashmir and Gilgit-Baltistan.
- **Most rugged districts:** Nagar (TRI 1,086 m), Rondu (1,006), Kohistan Lower (938), Gilgit (937) and
  Kohistan Upper (932).
- **Least rugged districts:** Lodhran (3.0 m), Tando Allahyar (3.9) and Multan (4.6).
- **Elevation by province:** Gilgit-Baltistan districts average 3,977 m and Sindh districts 57 m.
- **Distances:**
  - every Karachi district averages under 40 km from the coast (the largest is 37 km);
  - Lahore averages 13 km from a Natural Earth river (the Ravi);
  - Gwadar averages 455 km from one.
- **Precipitation:** Tharparkar gets 276 mm a year and Islamabad 1,005 mm.
- **Tehsils add back to districts.** For elevation, TRI, precipitation, coast distance and river distance,
  the area-weighted tehsil mean is within 0.014 cross-district SD of the district value.

## Not built, and why

- **Distance to pre-colonial cities.** Reba, Reitsma and Seto (2016), _Historical Urban Population
  3700 BC-AD 2000_ (doi:10.7927/H4ZG6QBX), is the citable source. SEDAC's host no longer answers. The
  dataset's file in NASA's CMR, `data.earthdata.nasa.gov/.../urbanspatial-hist-urban-pop-3700bc-ad2000-xlsx.xlsx`,
  returns 401 without an Earthdata login. No mirror was found. It can be built once someone with an
  Earthdata account downloads that file into `sources/geography/hist_urban/`.
- **Punjab canal colonies dummy.** A sourced list of the nine colonies exists: Wikipedia's _Punjab Canal
  Colonies_, citing Cassan and Gilmartin. That list gives each colony's colonial districts, such as
  Montgomery, Lyallpur and Shahpur, not present-day districts, and several colonies covered only parts of
  a district. Turning it into a district dummy would need a colonial-to-present crosswalk that no source
  found here supplies. Following the instruction not to construct it without a source, it was not built.
- **Grand Trunk Road.** No citable vector route was found, only scanned colonial survey sheets in the
  Berkeley, MIT and NYU geodata catalogues. A road line would mean digitising one of those sheets, or
  using the modern N-5 as a stand-in, and the N-5 is not the historical route.

## Licences

- **WorldClim** data may not be redistributed. Only area means derived from it are kept here; the raw
  files stay in the gitignored sources folder.
- **GAEZ v4**: the documentation is CC BY-NC-SA 3.0 IGO.
- **Nunn and Puga** state no licence and ask to be cited.
- **ETOPO 2022** is a US Government work.
- **HydroRIVERS** is free for commercial and non-commercial use under the HydroSHEDS licence.
- **Natural Earth** is public domain.

Full citations are in `sources.tsv`.
