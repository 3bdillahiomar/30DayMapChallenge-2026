# How salty the sea is around the Horn of Africa and Arabia

Day 23: Taste | #30DayMapChallenge 2026 | Version 1

Theme text (30daymapchallenge.com, read 2026-11-18): "Food, drink or something else which you can taste." Salt is a taste. This map replaces my first Day 23 build, the camel milk map (`Camel_Milk_Package/`), which the user dropped ("no need this camel taste"); its files are still there and were not deleted.

## What this is

The surface salinity of the Red Sea, the Gulf of Aden, the Arabian Sea and the Persian Gulf, as NOAA's World Ocean Atlas 2023 gives it for 1991 to 2020: one square of 0.25 degrees (about 25 km) for every square of sea, coloured by the atlas's analysed mean. A square that holds no measurement of its own in the atlas is hatched; its colour is NOAA's analysis from measurements nearby. **The saltiest water here, in the Red Sea and the Persian Gulf, is also the least measured:** of the 711 squares of the frame with a salinity of 38 or more, 90.4 per cent have no measurement of their own (103 observations between them); of the other 13,154 squares, 12.6 per cent. Of the 711 squares, 415 lie in the Red Sea and 286 in the Persian Gulf.

Nothing is estimated by this package. The hatched values are NOAA's analysis, not measurements, and the image says so. The user gave no idea for the day, so the topic is my choice (see the process note).

## What the map shows

Squares are the squares of sea in the 0.25 degree download (26 to 80 E, 20 S to 34 N) whose centres lie in the named sea (Natural Earth's polygons); means are weighted by the cosine of latitude; "measured" is the share of squares with at least one observation in the atlas (s_dd above 0); observations are the sum of s_dd.

| Sea | Squares | Mean salinity | Range | Squares measured (%) | Observations | Median per square |
|---|---|---|---|---|---|---|
| Gulf of Aden | 322 | 36.241 | 35.949 to 36.362 | 94.1 | 1,555 | 5 |
| Gulf of Oman | 145 | 36.763 | 36.482 to 36.994 | 91.0 | 1,359 | 10 |
| Persian Gulf | 302 | 39.299 | 36.943 to 40.042 | 10.3 | 39 | 0 |
| Red Sea | 556 | 38.662 | 36.201 to 40.396 | 9.4 | 89 | 0 |
| Arabian Sea | 5,496 | 35.983 | 34.527 to 36.709 | 90.6 | 26,032 | 4 |
| whole frame (30 to 74 E, 8 S to 31 N) | 13,865 | 35.78 | 34.43 to 41.206 | 83.4 | 48,626 | 3 |

- The world average, from the 1 degree analysed field over all 41,088 sea squares weighted by the cosine of latitude, is 34.601. 99.3 per cent of the frame's squares are above it; the 98 squares at or below it (lowest 34.43) all lie between 71 and 74 E, at the eastern edge of the frame.
- Red Sea: mean 38.662, 9.4 per cent of 556 squares measured, 89 observations in all. Gulf of Aden: mean 36.241, 94.1 per cent of 322 squares measured, 1,555 observations.
- The highest value in the frame is 41.206 at the head of the Gulf of Suez, in a square with no measurement of its own.
- The sea squares next to the coast have no value in the atlas; they show as a thin strip of the frame colour (the key says so).
- The nearest sea square of some places (from `data/places.csv`; the image prints no salinity for places): distance in km from the place, the analysed value, the number of observations in the square.

| Place | Distance to the square (km) | Analysed | Observations | Sea |
|---|---|---|---|---|
| Berbera | 24.2 | 36.343 | 1 | Gulf of Aden |
| Hargeisa | 118.6 | 36.284 | 3 | Gulf of Aden |
| Djibouti | 24.9 | 36.35 | 0 | Gulf of Aden |
| Aden | 21.3 | 36.328 | 4 | Gulf of Aden |
| Mogadishu | 21.6 | 35.336 | 0 | (none of the five) |
| Port Sudan | 16.6 | 38.856 | 0 | Red Sea |
| Jeddah | 37.3 | 39.034 | 0 | Red Sea |

## Sources used

- NOAA National Centers for Environmental Information, World Ocean Atlas 2023, salinity, annual climatology 1991 to 2020 ("decav91C0"), surface (0 m), through NCEI's THREDDS server (https://www.ncei.noaa.gov/thredds-ocean/, open): the 0.25 degree file (950 MB; only a box of 26 to 80 E, 20 S to 34 N was asked for, by WCS, as a GeoTIFF of floats) for s_an, s_mn and s_dd, and the 1 degree file (whole globe) for s_an. `fetch_woa.py` makes the four requests; each file sits in its own directory in `downloads/woa23/` with the URL and the time of the request.
- The file's own description of the variables: s_an "objectively analyzed mean fields"; s_mn "average of all unflagged interpolated values ... in each grid-square which contain at least one measurement"; s_dd "the number of observations ... in each grid-square at each standard depth level". Summary: "Climatological mean salinity for the global ocean from in situ profile data". Units: practical salinity, a unitless number; close to, not exactly, grams of salt per kilogram of seawater (the exact relation was not checked).
- Reference in the file (used for the credit on the image): Reagan, J.R., D. Seidov, Z. Wang, D. Dukhovskoy, T.P. Boyer, R.A. Locarnini, O.K. Baranova, A.V. Mishonov, H.E. Garcia, C. Bouchard, S.L. Cross, and C.R. Paver (2023). World Ocean Atlas 2023, Volume 2: Salinity. A. Mishonov Technical Editor, NOAA Atlas NESDIS 90, https://doi.org/10.25923/70qt-9574. Licence in the file: "These data are openly available to the public. Please acknowledge the use of these data with the text given in the acknowledgment attribute." The file has no acknowledgment attribute, so the reference is the acknowledgement.
- Natural Earth 1:50m land, 1:10m marine polygons (named seas) and 1:10m populated places (copies of the files of Days 7, 15 and 12; SHA-256 asserted). Public domain; "Made with Natural Earth." (terms read 2026-11-18).
- No other data are used.

## Method

- `prepare_data.py` reads the four GeoTIFFs with `gdal_translate` and handles a quirk of the server's GeoTIFF writer: it replaces missing values by a value that it also writes as the NoData tag (32.243813 for s_an, 31.099998 for s_mn; for s_dd the tag says -32768 but land is -32767). Sea is s_dd of 0 or more; it asserts that the tag value of s_an is held by exactly the land squares, that of s_mn by exactly the land squares and the sea squares without a measurement, and that no sea square holds it by chance. It gives each sea square to the first of Gulf of Aden, Gulf of Oman, Persian Gulf, Red Sea, Arabian Sea whose polygon holds its centre (no square lay in two), computes the statistics, the world average and the places, and projects the land.
- `make_map.py` draws one quadrilateral for each sea square (14,197 in the frame; 2,397 hatched) in a Lambert azimuthal equal-area projection centred on 52 E, 11 N (a sphere of radius 6,371,007 m), coloured from 34 to 41 with a seven-step teal to navy ramp; hatched squares have thin lines in the page colour on top; land is blank with its coast; the key has the colour bar, the world average, the hatch and the no-value swatch.

## Contents

- `fetch_woa.py` (network; never fetches a file twice), `prepare_data.py`, `validate_salinity.py` (network, for OPeNDAP), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day23_Sea_Salt_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Sea_Salt_Day23_Taste_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Sea_Salt_by_Sea.csv` (the table above); `Sea_Salt_Key_numbers.json`.
- `data/cells.csv` (one row for each of the 23,474 sea squares of the download: longitude and latitude of the centre, named sea, observations, measured mean, analysed mean), `data/places.csv`, `data/geometry.npz` (land, projected), `data/salinity_log.json`, `data/validation_log.json`; `downloads/` (the four GeoTIFFs and the Natural Earth files).
- Posting copies: `../sea_salt_linkedin maps/` (600 dpi PNG and the post text) and `../sea_salt_facebook maps/` (JPEG).

## Interpretation limits

- Hatched squares carry NOAA's analysis, not a measurement. "No measurement" means no unflagged observation in the atlas for that square at the surface level in 1991 to 2020. It does not mean that nobody has ever measured the water there; why the Red Sea and the Persian Gulf have so few observations in the atlas (fewer profiles, quality control, or both) was not examined.
- The annual climatology averages 30 years and all seasons: no season, no trend, no single year.
- Squares are 0.25 degrees, about 24 to 28 km across. Sea averages use the squares whose centres lie in Natural Earth's generalised sea polygons; 7,045 sea squares of the frame lie in none of the five (the open Indian Ocean, the Gulf of Suez and Aqaba and others) and are in no sea average. 10 of the 711 squares at 38 or more are among them: they lie at 27 to 31 N, 32.6 to 35.4 E, the Gulf of Suez, the Gulf of Aqaba and the north of the Red Sea, which Natural Earth's Red Sea polygon leaves out; none of the 10 has an observation, so the Red Sea's share of measured squares would be a little lower with them.
- The world average includes the marginal seas and the analysed squares.
- Hargeisa, Berbera and Mogadishu are Natural Earth points, drawn for orientation. Natural Earth lists Hargeisa and Berbera with the code SOL; only their coordinates are used, and no borders and no country names are drawn.

## Checks

Done (`data/validation_log.json`, 2026-11-18T11:58:42Z):

- The SHA-256 of every source file is asserted; the missing-value encodings are asserted (see Method).
- 60 sea squares and 10 land squares, drawn at random (seed 23), were read again through NOAA's OPeNDAP service, which reads the same file another way and returns its own latitude and longitude: s_an, s_mn, s_dd and the coordinates equal the table's (largest difference 5e-05); the land squares are fill. This is a second route to the same dataset, not a second dataset.
- The world average was computed again from the whole 1 degree surface slice read through OPeNDAP: 34.6007, over the same 41,088 sea squares (34.601 in the log).
- PROJ's own `laea` (gdaltransform, same sphere and centre) equals the numpy projection at 3,000 places within 0.0 m (test: below 1 m).
- The squares of each named sea, found again with ray casting instead of matplotlib's point-in-polygon, are the same (0 differences in 23,474 squares). The shares, means and observation counts, and the two shares behind the headline (squares at or above and below 38), are recomputed from `data/cells.csv` and equal the log's.
- `make_map.py` asserts that the frame corners lie inside the downloaded box, that the titles fit the page, that every text lies inside the page margins, that every label lies inside the frame and no two labels overlap, and that the sources band fits. The first render stopped on a label outside the frame and on the sources band running off the page; both were fixed.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at in several versions and in crops (the Red Sea and Persian Gulf, the Gulf of Aden, the labels). Two crops of the 600 dpi PNG (the Red Sea and Persian Gulf; the key and sources) were looked at on an earlier render that differs from the final one in the ends of the label leader lines and the wording of the subtitle. The final Facebook JPEG was opened.
- The numbers in the post (38.7; 39.3; 36.2; 36.0; 34.6; 711 squares; 90 per cent; 103 observations; 13,154 squares; 13 per cent; 9 and 94 per cent measured) were recomputed from the tables.

Not done:

- Why the Red Sea and the Persian Gulf have so few observations in the atlas; the same salinity from another dataset (satellite salinity, Argo floats); the exact relation of practical salinity to grams of salt per kilogram; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_woa.py              # network; skips what is already there
python3 -I prepare_data.py
python3 -I validate_salinity.py      # network (OPeNDAP, about 70 small requests and one slice of 1 MB)
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user dropped the camel milk map, whose headline figures were FAO estimates, and asked for something else. I looked for a Taste topic with recorded data and checked four: coffee records in GBIF (296 records for Ethiopia and no field that separates wild from cultivated plants), Somali cuisine in OpenStreetMap (44 objects in the world, and the Overpass server was at capacity), Open Food Facts products sold in Somalia (474, small and not obviously mappable) and ocean salinity (NOAA's atlas, reachable). Salinity won: salt is a taste, the region includes the sea off Berbera, and the atlas counts its observations, which let the map show where the numbers are thin. The first look at the data showed the pattern that became the headline: the saltiest seas have the fewest observations. During the build, the server's GeoTIFFs hid their missing values behind the NoData tag (handled and asserted), a comparison of a list with a tuple stopped the data stage once (my bug), and the first renders had the key on the frame border and a leader line running through a label; all fixed.
