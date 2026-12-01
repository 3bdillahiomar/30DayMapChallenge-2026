# The world measured from Hargeisa

Day 22: Projections | #30DayMapChallenge 2026 | Version 1

Theme text (30daymapchallenge.com, read 2026-11-18): "The different ways of representing a globe on a flat surface. What does your favourite map projection say about you?"

## What this is

The land of the world and 14 labelled cities on an azimuthal equidistant projection centred on Hargeisa (9.560022 N, 44.065310 E, Natural Earth's own point for the city), on a sphere of radius 6,371.007 km. Distance and direction from Hargeisa are true: a straight line from the centre is the shortest route (a great circle) to a place. Teal rings mark every 2,500 km; grey lines are parallels (-60 to 60) and meridians every 30 degrees. The edge of the circle, 20,015.109 km from Hargeisa, is one point: the opposite side of the Earth, at -9.56 S, 135.93 W, in the Pacific Ocean. Shapes and areas stretch towards the edge.

Nothing is estimated. No borders and no country names are drawn. The 14 cities are my selection (the choice was mine; the user gave no list), not a ranking and not a sample.

## What the map shows

Distances in km from Hargeisa: on the sphere (what the map uses), as labelled (rounded to 100 km), along the WGS 84 geodesic, and the difference; the bearing from north; the highest latitude the shortest route reaches (degrees N).

| City | Natural Earth country code | Sphere | Labelled | WGS 84 geodesic | Difference (%) | Bearing | Highest latitude |
|---|---|---|---|---|---|---|---|
| Nairobi | KEN | 1,448.4 | 1,400 | 1,443.4 | -0.345 | 214.04 | 9.6 |
| Cairo | EGY | 2,638.6 | 2,600 | 2,631.1 | -0.286 | 331.5 | 30.1 |
| Dubai | ARE | 2,107.2 | 2,100 | 2,101.5 | -0.272 | 32.79 | 25.2 |
| Mumbai | IND | 3,269.7 | 3,300 | 3,272.0 | 0.068 | 68.02 | 19.0 |
| Johannesburg | ZAF | 4,334.5 | 4,300 | 4,316.9 | -0.405 | 203.21 | 9.6 |
| Lagos | NGA | 4,489.8 | 4,500 | 4,494.9 | 0.115 | 268.72 | 9.6 |
| London | GBR | 6,142.2 | 6,100 | 6,137.5 | -0.077 | 328.12 | 51.5 |
| Moscow | RUS | 5,167.5 | 5,200 | 5,155.2 | -0.239 | 355.0 | 55.8 |
| Beijing | CHN | 7,822.8 | 7,800 | 7,828.4 | 0.071 | 50.88 | 39.9 |
| Tokyo | JPN | 9,895.7 | 9,900 | 9,906.7 | 0.112 | 53.93 | 37.1 |
| Sydney | AUS | 12,174.0 | 12,200 | 12,178.9 | 0.04 | 122.73 | 9.6 |
| São Paulo | BRA | 10,500.5 | 10,500 | 10,505.3 | 0.046 | 246.83 | 9.6 |
| Toronto | CAN | 11,806.3 | 11,800 | 11,819.7 | 0.113 | 321.11 | 51.8 |
| Los Angeles | USA | 14,822.3 | 14,800 | 14,835.4 | 0.088 | 339.67 | 70.0 |

- The North Pole is 8,944.5 km above Hargeisa on the map and the South Pole 11,070.6 km below it, both on the vertical axis; a pole is a point on this map, not a line.
- The shortest route from Hargeisa to Los Angeles climbs to 70.0 N, inside the Arctic Circle (66.56 N); to Toronto, 51.8 N. Routes to cities that lie south or at similar latitudes stay at the latitude of Hargeisa or of the city.
- Near the rim the projection stretches shapes without limit: the small islands near the antipode (the 6 land features within 5 degrees of it) are drawn as slivers along the edge. The farthest land vertex is 19,703.9 km from Hargeisa.

## Sources used

- Natural Earth 1:50m land, `downloads/natural_earth/land/ne_50m_land.geojson` (1,420 features): fetched 2026-11-07 for Day 7 from https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson, copied here from that package (SHA-256 asserted). The version of the file in the repository was not recorded.
- Natural Earth 1:10m populated places (simple), version 5.1.2, `downloads/natural_earth/populated_places_simple/ne_10m_populated_places_simple.zip` (7,342 points): fetched 2026-11-12 for Day 12 from https://naciscdn.org/naturalearth/10m/cultural/ne_10m_populated_places_simple.zip, copied here (SHA-256 asserted). Used for the 14 cities and the position of Hargeisa. Natural Earth lists Hargeisa with the country code SOL; only its coordinates are used.
- Licence and credit (Natural Earth terms of use, https://www.naturalearthdata.com/about/terms-of-use/, read 2026-11-18): all versions of the data are in the public domain; no permission is needed; crediting the authors is unnecessary; the suggested citation is "Made with Natural Earth." The image carries it.
- No other data are used. No download was made for this map.

## Method

- `prepare_data.py` writes the projection out in numpy (angular distance c and azimuth az from the centre; x = R c sin az, y = R c cos az), cuts the edges of the land polygons into pieces of at most 0.25 degrees (they are straight in longitude and latitude), projects every vertex, and keeps the polygons with their holes (1,421 polygons, 1 hole, 70,708 vertices after cutting). It projects the 14 cities and checks each projected distance against the haversine distance on the same sphere (asserted).
- `validate_projection.py` checks the projection against PROJ's own `aeqd`, the distances and bearings against the WGS 84 geodesic, the rim, the poles and the antipode (see Checks).
- `make_map.py` draws the circle (3,776.436 km per inch on the page), the land, the graticule, the rings, the rays to the cities, the poles, and the labels. Labels are placed by trying ten positions around each dot in turn, nearest city first, and taking the first that overlaps no other label, dot or ring label and lies inside the circle (ties broken by the fewest rays crossed); the script stops if a label cannot be placed.

## Contents

- `prepare_data.py`, `validate_projection.py`, `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG; `GRATICULE=0` leaves the graticule out), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day22_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Hargeisa_World_Distances_Day22_Projections_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Hargeisa_World_Distances.csv` (the 14 cities); `Hargeisa_World_Distances_Key_numbers.json`.
- `data/land.npz` (projected land rings in metres), `data/cities.csv`, `data/geodesic_check.csv`, `data/projection_log.json`, `data/validation_log.json`; `downloads/natural_earth/` (the two source files).
- Posting copies: `../hargeisa_world_distances_linkedin maps/` (600 dpi PNG and the post text) and `../hargeisa_world_distances_facebook maps/` (JPEG).

## Interpretation limits

- Only distances and directions **from Hargeisa** are true. Distances between two other places, and the shapes and areas of places far from Hargeisa, are not.
- The sphere has the radius of equal surface area to the WGS 84 ellipsoid (6,371,007.181 m). On the WGS 84 ellipsoid the 14 distances differ by at most 0.405 per cent and the bearings by at most 0.179 degrees. Labels are rounded to 100 km.
- The shortest route is a great circle on a sphere, not a flight path or a road.
- The cities are Natural Earth points (one point for a whole urban area; the classes are admin-0 capital, admin-1 capital and populated place). The selection is mine.
- Land is 1:50m: small islands are missing and coasts are generalised.

## Checks

Done (`data/validation_log.json`, 2026-11-18T11:15:19Z):

- The projection in numpy equals PROJ's `aeqd` (gdaltransform, same sphere and centre) at 3,016 places (3,000 random places, the 14 cities, the two poles) within 8e-06 m (test: below 1 m). The first run of this check failed: gdaltransform answered with the same position for every input, because my script wrote numpy floats as `np.float64(...)`. It was a script error, not a projection error; it is fixed, and an assertion now stops the check if the tool does not answer for every place.
- The distances of the 14 cities equal their haversine distances on the same sphere (asserted); against the WGS 84 geodesic (`invgeod`) the largest difference is 0.405 per cent (Johannesburg; test: below 0.6 per cent). The bearings differ from the WGS 84 forward azimuth by at most 0.179 degrees (Nairobi; test: below 0.5 degrees).
- Every land vertex lies within the rim (19,703.934 km at most; rim 20,015.109 km); the poles lie on the vertical axis at 8,944.528 km above and 11,070.582 km below the centre.
- The antipode is ocean: no land feature has its extent within 2 degrees of it (0); a box of 5 degrees catches 6 (the positive control).
- The highest latitude of each route, by sampling the great circle (4,001 points) and by the formula cos(lat) = sin(azimuth) cos(lat0), agree within 0.05 degrees where the route peaks inside the arc (asserted).
- `make_map.py` asserts that the titles fit the page, that no text overlaps another text, that every city label lies inside the circle and every note and key line outside it, and that the sources band fits.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG and crops of it (the centre, the top-left key, the bottom) were looked at. Two crops of the 600 dpi PNG (Tokyo and Beijing; the bottom band) were looked at on an earlier render that differs from the final one only in the position of the key and the wrapping of the two corner notes. The final Facebook JPEG was opened.
- The numbers in the post (1,400; 2,600; 6,100; 11,800; 12,200; 14,800 km; 70 N; rings 2,500 km; 20,015 km; 14 cities; 0.4 per cent; Pacific Ocean) were recomputed from the tables.

Not done:

- How the image displays on LinkedIn and Facebook; the version of the Natural Earth file on GitHub; a comparison with a third-party implementation of the projection other than PROJ.

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I validate_projection.py
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user said "go ahead for day 22" without an idea, so the idea is mine: put Hargeisa in the middle and show what that projection keeps (distance and direction from the centre) and what it gives up (shape and size far away). The alternative I did not build: Somalia's outline moved north on a Mercator map, to show how much a country near the equator is enlarged at high latitudes. During the build, a 20,000 km ring label overlapped the rim label (the rings now stop at 17,500 km and the rim carries the last label), the key at the top left touched the circle (moved up, and the check now covers the key and the notes), and the first projection check failed for the script error described above.
