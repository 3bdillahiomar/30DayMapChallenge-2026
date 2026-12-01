# The built land

Day 9: Urban-rural | #30DayMapChallenge 2026

## The main idea

Where is the country's built-up area: inside its biggest towns, or spread across everything else? The map counts every 100 m cell of built-up surface once, either inside one of the 39 GHSL urban centres (amber) or everywhere else (teal), and tints the land by how far it is from the edge of the nearest centre. **51% of the built-up area (51.5%) is inside the 39 urban centres, which cover 0.10% of the land.** The other 49% is spread thin: 18% (17.6%) of all built-up area is more than 50 km from any centre.

| Distance from the edge of an urban centre | Share of the land | Share of the built-up area | Built-up share of its own land |
| --- | --- | --- | --- |
| Inside a centre | 0.10% | 51.5% | 20.6% |
| Within 5 km | 0.87% | 7.0% | 0.31% |
| 5 to 20 km | 7.06% | 9.0% | 0.050% |
| 20 to 50 km | 27.13% | 15.0% | 0.022% |
| Over 50 km | 64.84% | 17.6% | 0.011% |

Totals: 640,819 km2 of land (the raster's valid area) and 251.4 km2 of built-up surface. Mogadishu alone holds 19.4% of all built-up area, Hargeisa 7.4%, Burao 2.3%, Galkayo 2.1%, Baidoa 2.1%, Beledweyne 1.6%, Bosaso 1.6% and Garoowe 1.1% (37.8% for the eight). The full list of 39 centres is in `outputs/Built_Land_Urban_Centres.csv`.

"Everywhere else" is not "rural". It is whatever lies outside the 39 centres: towns smaller than the 50,000-people threshold, villages, camps and scattered buildings. Built-up area is not population.

## Contents

- `outputs/Built_Land_Day09_UrbanRural_v1.png`: 3600 x 4200 px (2.4 MB); `_600dpi.png` at 7200 x 8400 px (7.4 MB); `_facebook.jpg` at 1755 x 2048 px (JPEG, quality 90, 0.47 MB).
- `outputs/Built_Land_By_Distance.csv` (the table above), `Built_Land_Urban_Centres.csv` (39 centres: layer area, grid area, built-up km2, shares, and the layer's population estimate, which is not used on the map) and `Built_Land_Key_numbers.json`.
- `inputs/`: copies of the two GHSL inputs, with checksums (the originals are not changed).
- `data/`: `grid_100m.npz` (built-up values, distance class and centre number on the raster's 100 m grid), `urban_centres_mollweide.geojson` (the 39 centres, ESRI:54009), `prepare_log.json`.
- `prepare_data.py` (run with `python -I`), `make_map.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `SOURCE_METADATA.json`.
- Posting copies: `../day9_linkedin maps/` and `../day9_facebook maps/`.

## Data sources and reuse

- Built-up area: GHS-BUILT-S R2023A, epoch 2025, 100 m, World Mollweide (European Commission, Joint Research Centre, GHSL). Pesaresi, M. and Politis, P. (2023), doi:10.2905/9F06F36F-4B11-47EC-ABB0-4F8B7B1D72EA. The catalogue entry describes the 1975 to 2030 series as interpolated or extrapolated, so the 2025 layer is modelled, not observed.
- Urban centres: `som_ghs_2025_urban_centres`, 41 GHSL polygons from the Business Employment project's `ghsl/` folder; 39 are in the country (one in Kenya and one in Ethiopia are dropped). A GHSL urban centre is a cluster of dense cells holding at least 50,000 people. The layer's source release and download date are not recorded, so its origin is inferred from its field names only.
- Licences are not confirmed: the GHSL pages found call the data free and open but do not name a licence. Check the JRC data catalogue before republishing. The map credits the JRC.
- Place names are exactly as written in the layer. One is damaged in the file ("Luuq ???"); it is kept in the CSV and not drawn.

## Method

1. Keep the 39 centres in the country and number them. Draw 5, 20 and 50 km buffers around each centre's edge in an azimuthal equidistant projection centred on 46 E, 5 N (distance error under 0.4%; World Mollweide keeps area but is 10 to 20% off in distance here), then move them to World Mollweide.
2. Burn the distance class and the centre number onto the raster's own 100 m grid (each cell is 1 ha, so sums are areas).
3. Sum the built-up values per class and per centre, over valid cells only.
4. Draw: 100 m cells summed into 600 m blocks, land tinted by band, brightness stretched by a square root so thin settlement shows, rings drawn larger than the centres. The glow is not linear: compare the numbers, not the brightness.

## Interpretation limits

- The 2025 layer is modelled, and how well it finds thin settlement (huts, tents, bare-earth buildings) here was not assessed. The 0.011% built share over 50 km away is uncertain.
- Built-up surface means buildings, not roads.
- Centre polygons are smoothed GHSL shapes, not municipal boundaries. 1,617 of their 64,377 cells (2.5%) fall on NoData (sea or outside the territory) and are not counted: Mogadishu, for example, has a layer area of 186 km2 and 175 km2 on the grid.
- Distances are straight lines from the edge of a centre, not travel time.
- The national land area is the raster's valid area, not an official figure.
- Not checked: the data against imagery or a second source, the layer's provenance and licence, and display on LinkedIn and Facebook.

## Reproduce locally

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I prepare_data.py             # needs the GDAL command-line tools; reads the two inputs from the project's Downloads folder, or from inputs/
MAP_DPI=600 python3 -I make_map.py     # the 600 dpi PNG
python3 -I make_map.py                 # the 300 dpi PNG; run last so the JSON records 300 dpi (a few seconds)
python3 package_outputs.py             # the Facebook JPEG and the posting copies
python3 write_metadata.py              # SOURCE_METADATA.json
```

`make_map.py` reads only `data/` and downloads nothing. Two consecutive runs of the 600 dpi and 300 dpi passes gave byte-identical PNGs, CSVs and JSON (SHA-256 compared). `prepare_data.py` was run once; its output was not re-run for a byte comparison.

## Version 1

2026-11-07, the first build. An earlier 600 dpi draft used finer display blocks and looked fainter than the 300 dpi map; it was replaced before anything was posted.

## Clean-up of the Day 9 posting folders (2026-11-07)

The user asked to keep only two Day 9 photos, both of the City Edge map, and delete the rest, because there were many duplicates. This map's posting copies were deleted; its originals remain in `outputs/`. Kept: `../city_edge_linkedin maps/City_Edge_Day09_UrbanRural_v4_600dpi.png` (LinkedIn) and `../city_edge_facebook maps/City_Edge_Day09_UrbanRural_v4_facebook.jpg` (Facebook). Deleted: every other posting copy (the Built Land map, City Edge versions 1 to 3, the 300 dpi copies), and the two emptied folders `day9_linkedin maps` and `day9_facebook maps`.

- Nothing unique was lost: before deleting, each file was checked to be byte-identical to the original in a package `outputs/` folder, and the originals are all still there (City Edge versions 1 to 4 in `City_Edge_Package/outputs/`, the Built Land map in `Built_Land_Package/outputs/`). The package folders were not touched.
- `SOURCE_METADATA.json` lists the deleted copies under `posting_copies_removed` (their checksums still match the originals in `outputs/`) and keeps only the two remaining files under `posting_copies`.
- Statements above that name the posting folders describe how the package was first built. Running a `package_outputs` script again would copy files back into the posting folders.
- The Day 10 series map used the version 2 PNG from `day9_linkedin maps` as its Day 9 thumbnail; `../../10_prompting_only/Series_Map_Package/series.csv` now points at the identical original in `City_Edge_Package/outputs/` (the map is unchanged).
