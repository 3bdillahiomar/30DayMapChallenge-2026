# Villages follow the road

Day 9: Urban-rural | #30DayMapChallenge 2026

## The main idea

A strip 50 km wide between Hargeisa and Berbera (141.8 km along the line joining the two city centres). Every dot is a Google Open Buildings footprint outside the two cities, coloured by how far it is from a road. **37% of the 21,176 buildings stand within 400 m of the main road, which takes up only 5% of the land: a building is 7.4 times as likely to be near it as a random spot is.** Counting the other roads and tracks that join places, 83% of the buildings and 30% of the land are within 400 m of a road (2.8 times). 400 m is a 5-minute walk at 80 m a minute, in a straight line.

| Within 400 m of | Buildings | Land | Ratio |
| --- | --- | --- | --- |
| the main road (trunk, primary, secondary, tertiary) | 37.3% | 5.1% | 7.4 |
| any road or track that joins places | 83.4% | 29.9% | 2.8 |
| the same, with village streets counted | 87.4% | 30.3% | 2.9 |

The buildings fall into three groups: 37% near the main road, 46% near another road or track only, 17% far from every road (the three dot colours on the map). 28% are 2 km or more from the main road; the median building is 1,015 m from it, while more than half of the land is at least 4 km from it (distances are capped at 4 km). The zoom shows one 14 km stretch of the road: 1,911 buildings, 82% of them within 400 m of the main road. It was chosen by a rule (the 14 km window with the most buildings near the road), not by hand, so it is a village-rich stretch, not a typical one.

## Contents

- `outputs/Road_Villages_Day09_UrbanRural_v1.png`: 3600 x 4200 px; `_600dpi.png` at 7200 x 8400 px; `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90).
- `outputs/Road_Villages_Shares.csv` (shares of buildings and of land within 100 to 3,200 m, for the three road groups), `Road_Villages_Sensitivity.csv` (corridor half-width 10 to 25 km, near = 200, 400, 800 m) and `Road_Villages_Key_numbers.json`.
- `data/corridor.npz` (positions, areas, distances, road lines and the land sample, in the corridor's own frame and in EPSG:32638) and `prepare_log.json`.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting photos, two only: `../road_villages_linkedin maps/Road_Villages_Day09_UrbanRural_v1_600dpi.png` and `../road_villages_facebook maps/Road_Villages_Day09_UrbanRural_v1_facebook.jpg`.

## Data sources and reuse

- **Buildings:** Google Open Buildings v3, the two raw tiles kept in `../../06_vintage/Berbera_Plan_Package/downloads/` (tile 163 for Hargeisa and the west of Berbera, tile 3d9 for the east of Berbera; they meet at 45.0 E, and Berbera lies across that line). Google publishes the dataset under CC BY 4.0 and ODbL 1.0; the user has not confirmed the licence, so check <https://sites.research.google/gr/open-buildings/> before republishing.
- **Roads:** OpenStreetMap contributors (ODbL 1.0), an `oex` export of 22 June 2026, `som_roads/roads_lines.shp` in the folder beside the project folder (set `SOM_ROADS` to use another path). The file is not copied here; its SHA-256 is in `prepare_log.json`.
- **City centres and radii:** the two cities of the first version of the "Where does the city end?" map (`../City_Edge_Package/data/hargeisa.npz` and `berbera.npz`): the centre is the median position of the city's footprints and the radius is the distance holding 99 in 100 of them (6.8 km for Hargeisa, 3.6 km for Berbera).

## Method

1. Take the rectangle whose long side joins the two city centres and whose half-width is 25 km. Draw it turned so that it runs left to right (north points up and to the right).
2. Read the footprints of the two tiles inside it (Google's own latitude and longitude of each footprint, converted to EPSG:32638; repeats across the two tiles dropped). Leave out the two cities: everything within the city-edge radius of a centre (83,976 footprints, drawn in stone colour).
3. Sort OSM roads into groups. **Main roads:** trunk, primary, secondary, tertiary and their links. **Roads joining places:** the main roads plus unclassified roads, tracks and `road`. **Streets:** residential, service and living_street, which are drawn inside villages and towns and are **not** counted as roads in the headline, because mappers draw them where the buildings already are and every building would then be near a "road" by construction. Footpaths and planned roads are in no group.
4. Cut every road line into points 25 m apart. A building's distance is to the nearest point (right to about 12 m; checked against a brute-force calculation on the earlier run: the largest difference was 0.13 m). Distances beyond 4 km count as 4 km.
5. Put 600,000 random points over the corridor outside the two cities and measure them the same way: that gives the share of the land within each distance (standard error of the headline land share 0.028 points).

## Interpretation limits

- A road missing from OpenStreetMap looks like empty land, and roads are often mapped from the buildings seen in imagery, so part of the link between buildings and roads is built into the data. A building far from a mapped road may stand on an unmapped track, and a mapped track may be disused.
- Where the village streets are counted the share near a "road" is higher (87% against 83%); the choice to leave them out is a judgement, and the table above shows both.
- The comparison is with random spots, not with places where a village could have been built (water, slopes and land use are not considered). It shows that buildings are close to roads; it does not show that roads came first or that they caused the villages.
- The answer is for this one corridor. The ratio for the main road changes with the width of the corridor and the distance used: at 400 m it is 6.45 for a 20 km wide strip, 7.04 at 30 km, 7.77 at 40 km and 7.36 at 50 km; at 800 m it is about 4 to 5. A first run on the Hargeisa to Burco corridor (not kept) gave 22% of buildings and 4% of land (5.3 times).
- Footprints are machine-detected, not a survey; the imagery date is not in the file; small ones may be sheds. Distances are straight lines, not walking routes.
- Not checked: the roads against another source or the ground, whether every tertiary road counted as a main road is one on the ground, colour-blind legibility of the teal, ochre and terracotta dots, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools, the two Google tiles and the OSM road file (about 20 seconds)
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG, the CSVs and the JSON; run last so the JSON records 300 dpi
python3 package_outputs.py             # the Facebook JPEG and the two posting photos
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and downloads nothing. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical PNGs, CSVs and JSON (SHA-256 compared). The colours are the light palette of Day 7 and Day 8 version 2.

## Version 1

2026-11-09, the first build (Hargeisa to Berbera, at the user's request; a first run between Hargeisa and Burco was not kept).

## Version 2 (2026-11-09): the village in the zoom is named

The user asked whether the big village in the zoom has a name, and then to add it to the map. Version 2 is version 1 with the label **Dacarbudhug** next to that village, and one sentence in the notes saying where the name comes from. Everything else, and every number, is as in version 1.

- **Where the name comes from:** the nearest populated place in GeoNames (CC BY 4.0) to the centre of the densest cluster of buildings in the zoom (about 44.527 E, 9.857 N): GeoNames lists it as Dacarbudhug (also Daarbuduq), 0.48 km from that centre, with no population given. `name_village.py` finds it by that rule and writes `data/village_label.json` (with the other GeoNames records within 8 km). The match is by position only: it was not checked against another source, a local spelling or the ground.
- **Files:** `outputs/Road_Villages_Day09_UrbanRural_v2.png`, `_v2_600dpi.png`, `_v2_facebook.jpg`, `Road_Villages_Key_numbers_v2.json`; scripts `name_village.py`, `make_map_v2.py`, `package_outputs_v2.py`, `add_version2_metadata.py`. The two CSVs are not repeated: `make_map_v2.py` recomputes them and stops unless they equal version 1's.
- **Posting photos:** version 2 replaced version 1 in `../road_villages_linkedin maps/` (600 dpi PNG) and `../road_villages_facebook maps/` (JPEG), so each folder holds one photo; version 1's copies were deleted and its originals stay in `outputs/`.
- **Checks done:** the 12 checksums recorded for version 1 were re-verified unchanged; the numbers equal version 1's; two consecutive 600 dpi and 300 dpi runs gave byte-identical PNGs and JSON; the zoom was looked at in a crop.
- **Not checked:** the name against a local source, and display on LinkedIn and Facebook.
