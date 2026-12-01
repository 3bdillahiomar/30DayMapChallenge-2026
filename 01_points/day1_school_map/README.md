# Hargeisa: schools

Day 1: Points | #30DayMapChallenge 2026

A new Day 1 map, made alongside the posted Day 1 maps (Somalia airports and Runway Reach), which are untouched.

## Contents

- `outputs/Hargeisa_Schools_Day01_Points.png`: the map, 3600 x 4200 pixels (300 dpi).
- `outputs/Hargeisa_Schools_Day01_Points_600dpi.png`: the same map at 600 dpi, 7200 x 8400 pixels.
- `outputs/Hargeisa_Schools_Day01_Points_v2.png` and `outputs/Hargeisa_Schools_Day01_Points_v2_600dpi.png`, built by `make_map_v2.py`: version 2, with no country name on the map and a stronger urban polygon outline (see Version 2).
- `outputs/Hargeisa_Schools_Day01_Points_v3.png` and `outputs/Hargeisa_Schools_Day01_Points_v3_600dpi.png`, built by `make_map_v3.py`: version 3, with a plain subtitle (see Version 3).
- `outputs/Hargeisa_Schools_Day01_Points_v4.png` and `outputs/Hargeisa_Schools_Day01_Points_v4_600dpi.png`, built by `make_map_v4.py`: version 4, with a very light urban polygon outline (see Version 4).
- `prepare_schools.py`: turns the raw school lists into the name-free files below (needs the raw lists, which are not in this package).
- `make_map.py`: draws the map from the files in `data/`.
- `data/hargeisa_schools_placed.csv`: one row per placed school: source row number, level, ownership, rounded coordinates, cell id. No school names.
- `data/hargeisa_school_cells.geojson`: the 70 occupied 0.01-degree cells in EPSG:32638, with counts per level and ownership.
- `data/hargeisa_urban_area.geojson`: the urban polygon used to decide which schools are placed, in EPSG:32638.
- `data/hargeisa_school_totals.json`: listed, placed and not-placed counts, Somaliland-wide totals, and checksums of the source files.
- `data/hargeisa_buildings.geojson.gz`: the Day 3 building footprints (grey context on the map).
- `data/esri_world_imagery_map_r*c*.jpg` and `data/esri_imagery_log.json`: the Esri basemap tiles from Day 3 (same frame) and a trimmed copy of their log.
- `SOURCE_METADATA.json`, `requirements.txt`.

## What the map shows

Hargeisa's primary and secondary schools, one dot per school: teal for public, coral for private, circles for primary and diamonds for secondary. The headline is from the full school lists for Hargeisa district: **53% of primary schools (164 of 308) and 69% of secondary schools (47 of 68) are private**. Across Somaliland as a whole the shares are 26% (357 of 1,369) and 44% (94 of 216).

The source gives each school's coordinates rounded to 0.01 degrees, about 1.1 km. So the map does not pretend to know where a school is. Each school sits in the 0.01-degree cell that holds it, and the dots are arranged in a small grid inside the cell, public primary first. The arrangement within a cell is only a layout. The zoom inset shows the densest block of 3 x 3 cells (58 schools). It uses the same frame as Days 2 and 3 (27 km wide).

| | Listed (Hargeisa district) | Placed on the map | Private share, listed | Private share, placed |
| --- | --- | --- | --- | --- |
| Primary | 308 (144 public, 164 private) | 145 (45 public, 100 private) | 53.2% | 69.0% |
| Secondary | 68 (21 public, 47 private) | 43 (7 public, 36 private) | 69.1% | 83.7% |
| Total | 376 | 188 in 70 cells (busiest cell: 14 schools) | | |

## Placement rules

A school is placed only if all of these hold:

1. Its District is "Hargaysa" (the lists' spelling of Hargeisa).
2. Both coordinates are given with two decimals. Coordinates with one decimal are about 11 km coarse, so those schools are not placed.
3. Its rounded coordinate, the centre of its cell, lies inside the urban polygon.

Schools that are not placed: primary 163 (125 with no coordinates, 38 whose cell lies outside the urban polygon); secondary 25 (11 with no coordinates, 7 with coarse coordinates, 7 outside the polygon). Four primary schools in other districts have a coordinate inside the polygon; they are not placed because their district is not Hargaysa.

## Interpretation limits

- **The placed schools are not a fair sample.** Public schools are placed less often than private ones: of the 163 primary schools not placed, 99 are public and 64 are private. So the dots show a higher private share (69% primary, 84% secondary) than the full lists do (53% and 69%). The headline uses the full lists, the legend shows placed against listed counts, and the map says "public ones less often".
- Only about half the listed schools (188 of 376) could be placed, so the dots are a partial picture.
- No distance or accessibility measure is drawn or implied. The coordinates are far too coarse for that.
- Ownership, level and district are as recorded in the lists; closed, new or merged schools were not checked. The lists were compiled for the authors' climate-education study; I did not check them against any official register.
- School names, pupil numbers and dropout records are not used. The enrolment files are district totals, and the dropout and student-list files hold pupil-level personal data, which this map does not touch.

## Data sources and permission

- **Schools:** `00_school_list_primary.csv` and `00_school_list_secondary.csv` from the climate-education study data (Somaliland). Where these lists originally came from and whether school counts may be published were not confirmed; the author must confirm that before posting. Checksums of the two files are in `data/hargeisa_school_totals.json`. The raw lists carry school names and are not in this package.
- **Urban polygon:** `hargeisa.geojson` (district Hargeysa, urban area; the metadata beside a copy of it names it UrbanAreaPolygon_Somalia_V2). Its publisher was not recorded.
- **Buildings (context only):** Google Open Buildings, the same file as Day 3. Check the licence on the dataset page (<https://sites.research.google/gr/open-buildings/>) before republishing.
- **Basemap:** Esri World Imagery, toned down. The nine tiles were fetched for Day 3 on 3 November 2026 and are reused here because the frame is identical. Credit text from the service: "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community". Imagery source dates under the map range from 2021 to 2024. Esri's terms apply; I did not check whether they allow redistributing the saved JPEGs, so check before sharing this package publicly.

## Method

1. `prepare_schools.py` reads the two lists, applies the placement rules, groups schools by 0.01-degree cell and writes the name-free files. It uses the standard library and the `ogr2ogr` command to reproject to EPSG:32638.
2. `make_map.py` draws the toned basemap, the building footprints (grey, faint), the urban outline (dashed), the occupied cells and the dots. It then checks that the cells contain exactly the schools counted in the totals, that no school name is in the placed file, and that the imagery covers the frame.
3. Dot spacing is 250 m and dot diameter 210 m everywhere, so dot size is comparable between cells and in the inset.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 make_map.py            # MAP_DPI=600 python3 make_map.py for the 600 dpi file
```

`make_map.py` needs only numpy and matplotlib (Pillow, installed with matplotlib, reads the JPEGs) and uses only the files in `data/`; it downloads nothing. To rebuild the data, run `python3 prepare_schools.py SCHOOL_LISTS_DIR URBAN_POLYGON.geojson` with the raw lists and the polygon; that step needs `ogr2ogr` (GDAL). Two consecutive runs of `make_map.py` gave byte-identical PNGs at both resolutions.

## Version 1

`outputs/Hargeisa_Schools_Day01_Points.png` and the 600 dpi file, built by `make_map.py`.

## Version 2

`outputs/Hargeisa_Schools_Day01_Points_v2.png` and `outputs/Hargeisa_Schools_Day01_Points_v2_600dpi.png`, built by `make_map_v2.py`. The data, frame, dots, inset and wording are unchanged except for the two changes below. `make_map.py` and the version 1 PNGs are untouched and still match the checksums in `SOURCE_METADATA.json`.

- **No country name on the map.** Version 1 printed the urban polygon's file name, which contains a country name, in the credit line. Version 2 calls it simply "Urban Area Polygon", both in the legend and in the credit line. The file's original name is still recorded in this README and in `SOURCE_METADATA.json` as provenance only; it is not drawn on the map.
- **Stronger urban polygon outline.** The outline was a thin, faint grey dashed line. It is now amber (`#F4B860`, from the template colour ramp, not used by the dots), 1.7 pt, mostly opaque, with a dark edge so it stays visible on the imagery. The legend swatch matches. `OUTLINE_COLOUR=#FFFFFF python3 make_map_v2.py` draws it in white instead; amber and white were compared on the same crop.
- Two consecutive runs of `make_map_v2.py` gave byte-identical PNGs at 300 and 600 dpi.

## Version 3

`outputs/Hargeisa_Schools_Day01_Points_v3.png` and `outputs/Hargeisa_Schools_Day01_Points_v3_600dpi.png`, built by `make_map_v3.py`. The only change from version 2 is the subtitle under the title: it now reads "Hargeisa primary and secondary schools map" instead of the private-share headline ("53% of primary and 69% of secondary are private"). The data, dots, inset, outline, legend and notes are unchanged. `make_map.py`, `make_map_v2.py` and the version 1 and 2 PNGs are untouched and still match the checksums in `SOURCE_METADATA.json`.

- The 53% and 69% shares are no longer printed on the map. They are still in this README, and the legend still shows the placed and listed counts they come from.
- Two consecutive runs of `make_map_v3.py` gave byte-identical PNGs at 300 and 600 dpi.

## Version 4

`outputs/Hargeisa_Schools_Day01_Points_v4.png` and `outputs/Hargeisa_Schools_Day01_Points_v4_600dpi.png`, built by `make_map_v4.py`. The only change from version 3 is the urban polygon outline, which is now very light so that it stays in the background: pale amber (`#F4B860`), 1.0 pt, 40% opaque, with no dark edge. Version 2 and 3 drew it in strong amber (1.7 pt, 95% opaque, dark edge). The legend swatch is the same pale amber, slightly stronger so it reads on the dark band. The data, dots, inset, subtitle and notes are unchanged. `make_map.py`, `make_map_v2.py`, `make_map_v3.py` and the earlier PNGs are untouched and still match the checksums in `SOURCE_METADATA.json`.

- White (`#FFFFFF`, 0.9 pt, 30% opaque) and pale amber were compared on the same crop. Pale amber was chosen because it keeps a trace of colour while staying quiet. `OUTLINE_COLOUR`, `OUTLINE_LW` and `OUTLINE_ALPHA` change the colour, width and opacity, for example `OUTLINE_COLOUR='#FFFFFF' OUTLINE_ALPHA=0.30 python3 make_map_v4.py`.
- Two consecutive runs of `make_map_v4.py` gave byte-identical PNGs at 300 and 600 dpi.
- A 1755 x 2048 px JPEG for Facebook, made from the 600 dpi file, is in `../day1_facebook maps/`. It is a derived copy, not a map version.

Any later change will be saved as v5 and the earlier versions left in place.
