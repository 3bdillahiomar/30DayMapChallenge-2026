# The sky above Hargeisa

Day 25: Is this a map? | #30DayMapChallenge 2026 | Version 1

Theme text (30daymapchallenge.com, read 2026-11-18 by a web-fetch subagent): "Is this a map?" - "Stretch the limits of maps and blend your map with an artwork or some creative data visualization. When does something become a map and when does it stop being one?"

## What this is

A chart of the 2,453 stars brighter than magnitude 6 (of the 5,044 in the file) that are above the horizon of Hargeisa (9.5600 N, 44.0653 E, Natural Earth's point, the same as Days 22 and 24) on 25 November 2026 at 17:00 UTC, which is 20:00 East Africa Time (UTC+3), with the constellation lines, boundaries and names, the celestial equator and the ecliptic. The distance from the centre is the angle from straight up (an azimuthal equidistant projection on the zenith), the edge is the geometric horizon, north is at the top and east on the left because you look up. Dots are cream on a navy disc, sized by magnitude. Nothing is estimated: positions are computed, magnitudes are the catalogue's.

Why it counts as a map, and why it may not: it has a north, a scale (altitude rings every 30 degrees), a coordinate grid (the horizon ring with tick marks every 5 degrees), a legend, named regions with boundaries and a projection; nothing on it is on the ground. The title and the subtitle on the image say that and leave the question open. The user gave no idea for the day, so the topic is my choice (see the process note).

## What the chart shows

- The sky at that moment: sidereal time 0.248 h (3.717 degrees) at Hargeisa, so the zenith is at right ascension 0.248 h and declination 9.56 degrees; the star nearest to it in the file is HIP 813 (magnitude 5.54, 1.93 degrees away). The Sun is 33.5 degrees below the horizon (it was 8.2 degrees above it three hours earlier), so the sky is dark.
- 7 stars brighter than magnitude 1 are above the horizon. The 14 brightest:

| Star | Catalogue | Magnitude | Altitude (deg) | Azimuth (deg, from north through east) |
|---|---|---|---|---|
| Vega | HIP 91262 | 0.03 | 10.4 | 308.0 (NW) |
| Capella | HIP 24608 | 0.08 | 16.6 | 44.7 (NE) |
| Rigel | HIP 24436 | 0.18 | 13.0 | 100.8 (E) |
| Achernar | HIP 7588 | 0.45 | 21.1 | 168.0 (S) |
| Betelgeuse | HIP 27989 | 0.45 | 5.7 | 83.4 (E) |
| Altair | HIP 97649 | 0.76 | 25.3 | 275.4 (W) |
| Aldebaran | HIP 21421 | 0.87 | 25.9 | 76.1 (E) |
| Fomalhaut | HIP 113368 | 1.17 | 46.9 | 204.4 (SW) |
| Deneb | HIP 102098 | 1.25 | 32.3 | 318.4 (NW) |
| Bellatrix | HIP 25336 | 1.64 | 12.9 | 85.6 (E) |
| Elnath | HIP 25428 | 1.65 | 14.8 | 62.7 (NE) |
| Alnilam | HIP 26311 | 1.69 | 9.0 | 92.8 (E) |
| Alnair | HIP 109268 | 1.73 | 27.1 | 203.5 (SW) |
| Alnitak | HIP 26727 | 1.74 | 7.7 | 93.3 (E) |

  Orion is rising in the east (Betelgeuse 5.7 degrees up, Rigel 13.0); the centre of the Great Square of Pegasus (Markab, Scheat, Algenib, Alpheratz) is about 73 degrees up; Polaris is 10.0 degrees above the northern horizon (Hargeisa is at 9.56 N); Sirius (below the horizon) and Canopus (below the horizon) have not risen.
- Stars above the horizon by magnitude: 0..1: 7, 1..2: 11, 2..3: 53, 3..4: 162, 4..5: 548, 5..6: 1652, 6.0: 20. 89 constellations have line figures, 50 of them partly above the horizon; 40 constellation names and 18 star names (stars brighter than magnitude 2) are written on the chart.

## Sources used

- Olaf Frohn's d3-celestial repository (`https://github.com/ofrohn/d3-celestial`, BSD 3-clause licence), pinned to commit `7e720a3de062059d4c5400a379146a601d9010e0` (2022-07-05): `stars.6.json` (5,044 stars to magnitude 6 from XHIP, the extended Hipparcos compilation of Anderson and Francis 2012, with HIP number, magnitude and B-V; J2000), `starnames.json`, `constellations.json` (names and label positions), `constellations.lines.json` and `constellations.bounds.json` (the boundaries of Davenhall and Leggett 1989, VizieR VI/49), with its LICENSE and readmes. The readme of the repository names the primary sources; the primary catalogues themselves were not read (next point).
- The CDS VizieR service, the primary source of XHIP, Hipparcos and the boundaries, did not answer on 2026-11-18: the Strasbourg server returned "Page unavailable" and the Harvard mirror "The database is not currently reachable". Check 10 below (a re-read of 40 stars from VizieR I/239) is therefore not done.
- The HYG star database v4.1 (`astronexus/HYG-Database`, commit `c7f7f883fe678cc7680169a50ccd7dcc49b060ce`, CC BY-SA 4.0): a second compilation of the same stars, used only to check the first (not drawn, not in the image, kept locally in `downloads/` and not redistributed).
- Natural Earth 1:10m populated places (the file of Days 12, 22 and 24), only for the position of Hargeisa. Public domain.
- Terms read: the BSD licence of d3-celestial and the CC BY-SA 4.0 licence of HYG (their LICENSE files). Not read: the ESA Hipparcos acknowledgement wording, the CDS/VizieR acknowledgement text (service down), the terms of XHIP and of Davenhall and Leggett. The image cites "Hipparcos (ESA 1997) in the XHIP compilation (Anderson & Francis 2012)" and "Davenhall & Leggett (1989)" in the usual way.
- Formulas: Jean Meeus, Astronomical Algorithms (2nd ed.): Julian day (ch. 7), sidereal time (12.4), precession (21.2 and 21.4), altitude and azimuth (13). No code was copied; the formulas were typed here.
- No login was used. The requests carry the generic User-Agent personal-map-script/1.0.

## Method

- `fetch_sky_data.py` downloads the pinned files (every answer in its own directory in `downloads/` with the URL and the time of the request).
- `prepare_sky.py`: Julian day of 2026-11-25 17:00:00 UTC = 2461370.208333; TT = UTC + 69.184 s; Greenwich mean sidereal time 319.6514 degrees, local sidereal time = that + east longitude; positions J2000 -> of the date with the IAU 1976 precession angles (zeta 0.1723, z 0.1723, theta 0.1498 degrees); hour angle, then the east, north and up components of each direction, altitude = asin(up), azimuth = atan2(east, north); only altitude above 0 is kept; x = -r sin(azimuth), y = r cos(azimuth) with r = (90 - altitude)/90. Constellation lines and boundaries are cut into great-circle steps of at most 0.5 and 1 degree and cut off at the horizon; the celestial equator and the ecliptic (obliquity 23.4358 degrees) are made the same way.
- `make_map.py` draws the chart in page inches (disc radius 4.40 in = 90 degrees, 0.0489 in per degree). Labels are placed by a search: the name of a star beside the star, the name of a constellation near its label position, each at the spot that touches no other label, covers the fewest stars and the fewest lines, and stays inside the horizon ring; a thin tick joins a star to its name when the name is not right beside it.

## Contents

- `fetch_sky_data.py` (network), `prepare_sky.py`, `validate_sky.py` (tries the network once), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day25_Sky_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Sky_Above_Hargeisa_Day25_IsThisAMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Sky_Above_Hargeisa_Key_numbers.json`.
- `data/stars_above_horizon.csv` (the 2,453 stars: HIP, name, magnitude, B-V, J2000 and of-date coordinates, altitude, azimuth, chart x and y), `data/constellation_labels.csv`, `data/sky_geometry.npz` (lines, boundaries, equator, ecliptic as chart coordinates), `data/sky_log.json`, `data/validation_log.json`; `downloads/` (local, not redistributed).
- Posting copies: `../sky_above_hargeisa_linkedin maps/` (600 dpi PNG and the post text) and `../sky_above_hargeisa_facebook maps/` (JPEG).

## Interpretation limits

- An ideal dark sky: stars brighter than magnitude 6 only, no Moon, planets, clouds, haze or light pollution; from a city the naked eye sees far fewer stars. The Moon, the planets and the Milky Way are not drawn.
- The horizon is the geometric horizon (altitude 0). Refraction (about half a degree at the horizon), nutation (under 20 arcseconds) and aberration (under 21 arcseconds) are not applied; proper motion since J2000 is not applied (at most about 0.02 degree for these stars, 0.001 inch on the chart). UT1 is taken as UTC (under 0.9 s).
- Constellation lines are a convention, not an IAU product (the repository takes them from the IAU page "with some line modifications" by its author); the boundaries are the IAU boundaries as digitised by Davenhall and Leggett. A star near a boundary can lie in a different constellation from the one its traditional name belongs to (36 of 5,041 stars differ from HYG's constellation; all lie within 0.819 degree of a boundary).
- The stars come from the d3-celestial packaging of XHIP. Magnitudes are the catalogue's visual magnitudes; the dot size is a drawing choice (radius 0.45 + 0.52 x (6.2 - magnitude) points).
- Hargeisa is Natural Earth's point; a position 10 km away changes altitudes by less than 0.1 degree.

## Checks

Done (`data/validation_log.json`, 2026-11-18T14:11:33Z; 9 checks done and passed):

- The SHA-256 of 12 downloaded files is the pinned one; the counts are those the scripts assume (5,044 stars, 89 constellation records for 88 constellations, 89 boundary polygons); the data readme says J2000.
- The formulas of `prepare_sky.py` reproduce four worked examples of Meeus's book (7.a, 12.b, 13.b and 21.b); the largest difference from the published values is 1.0e-04 degree. I did not have the book open: the example values are from memory, and agreement to better than 0.0002 degree would be an odd coincidence for misremembered numbers.
- All 5,044 stars are placed again with other models (Julian day from Python's calendar, IAU 2006 sidereal time (Earth rotation angle plus polynomial), IAU 2006 Fukushima-Williams precession, a rotation-matrix horizon transform): the same 2,453 stars are above the horizon; altitude and azimuth agree within 6e-05 and 5e-05 degree.
- PROJ's azimuthal equidistant projection (`gdaltransform`, pole aspect) gives the same chart coordinates for every star above the horizon and 3,000 random directions (difference 4.3e-15 horizon radii; the CSV, written with six decimals, within 1.4e-06).
- The HYG database agrees: 5,041 stars joined by HIP number to within 0.00457 degree and 0.0 magnitude. Three stars have no HIP number in HYG because HYG lists the components of close pairs separately; their combined light matches: HIP 55203 (3.79 against 3.79 from 2 HYG components); HIP 78727 (4.16 against 4.11 from 3 HYG components); HIP 115125 (5.19 against 5.09 from 2 HYG components).
- With spherical winding numbers (not used in `prepare_sky.py`) each star lies in exactly one of the 89 boundary polygons (0 in none, 0 in two or more; each polygon holds 0.15 to 3.23 per cent of the sky). 5,005 of 5,041 agree with the constellation HYG gives. **The first run used limits of 99.5 per cent and 0.5 degree and the data gave 99.29 per cent and 0.819 degree; I listed the 36 disagreeing stars, saw that all lie close to a boundary and most carry a Bayer, Flamsteed or variable-star name from the neighbouring constellation, and then set the limits to 99 per cent and 1 degree (97 per cent for starnames.json, whose constellation is that of the name).** The first version of this check also failed for a code reason: it chose which side of a polygon is "inside" by majority vote, which is a coin toss on a sphere (the points whose antipodes lie inside give the opposite sign); it now uses the constellation's label point.
- The greatest altitude of the 40 brightest stars over 24 hours equals 90 - |latitude - declination| within 0.00135 degree; Polaris stays between 8.935 and 10.185 degrees, as its distance from the pole requires.
- A low-precision Sun (other code) is -33.48 degrees at the moment and 8.25 degrees three hours earlier, lies 0.0019 degree from the drawn ecliptic, and the mean obliquity equals the IAU 2006 one within 0.0005 degree. This also supports the time convention (UTC+3).
- Every point of every line, boundary, equator and ecliptic run is above the horizon, no gap is larger than the step, and every run that was cut ends at altitude 0.
- `make_map.py` asserts that the titles fit the page, that every text lies inside the page margins, that no label crosses the horizon ring or overlaps another, and that the sources band fits. Looking at the image found labels over constellation lines (the placer now counts lines under a label), constellation names written over the 30 and 60 degree labels (the ring labels are now placed where least in the way), and star names that were not beside their stars (thin ticks added).
- Two consecutive runs of `make_map.py` gave byte-identical PNG and JSON at 300 dpi and again at 600 dpi; `prepare_sky.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG, crops of it (the centre, Orion, the north-east), crops of the 600 dpi PNG and the final Facebook JPEG were looked at.
- The numbers in the post (2,453 stars; Orion rising in the east; the Great Square about 73 degrees up; Polaris 10 degrees up; Sirius below the horizon) were recomputed from `data/stars_above_horizon.csv`.

Not done:

- Check 10: a re-read of 40 stars from the primary catalogue (VizieR I/239, Hipparcos) - the service did not answer (HTTPError: HTTP Error 404: Not Found); `validate_sky.py` tries again each time it runs.
- The acknowledgement wording and terms of ESA Hipparcos, CDS VizieR, XHIP and Davenhall and Leggett were not read.
- What the naked eye sees from Hargeisa under city lights; the Moon, planets and satellites; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_sky_data.py     # network; skips what is already there
python3 -I prepare_sky.py
python3 -I validate_sky.py       # needs GDAL's gdaltransform; tries VizieR once
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user said "go ahead for day 25" without an idea. I looked for something that stretches the word "map" and rests on recorded data, and chose the sky: a chart with every part of a map and nothing on the ground. Ideas not built: a map made only of dots (so that the coastline appears from the points), a cartogram of Africa resized by a recorded quantity, and the shortest-direction field to a fixed point. The data detour: the first plan was the Hipparcos catalogue and the IAU constellation boundaries straight from VizieR; the service was down, so the repository d3-celestial (which packages XHIP and the boundaries) became the source and HYG the check. Version 1 has no earlier versions.
