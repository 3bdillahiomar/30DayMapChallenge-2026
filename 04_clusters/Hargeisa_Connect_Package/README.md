# Hargeisa: how does the city connect?

Day 4: Clusters | #30DayMapChallenge 2026

## Contents

- `outputs/Hargeisa_Connect_Day04_Clusters.mp4`: the animation, 1080 x 1350 px (4:5), 17 s at 15 fps, H.264, 1.4 MB, no sound.
- `outputs/Hargeisa_Connect_Day04_Clusters_still.png` (3600 x 4200 px, 300 dpi, 5.7 MB) and `outputs/Hargeisa_Connect_Day04_Clusters_still_600dpi.png` (7200 x 8400 px, 15.8 MB): a still poster of the city at a 35 m link distance, in the Day 3 v4 template.
- `outputs/Hargeisa_Connect_Day04_Clusters_still_facebook.jpg`: the still at 1755 x 2048 px for Facebook (JPEG, quality 90, 0.65 MB).
- `outputs/Hargeisa_Connect_Stats.csv`: clusters and the biggest cluster at 17 link distances. `outputs/Hargeisa_Connect_Key_numbers.json`: the numbers quoted in the posts. `outputs/Hargeisa_Connect_Still_Size_Bands.csv`: the numbers in the still's legend.
- `outputs/Hargeisa_Connect_Day04_Clusters_keyframes.png` and `outputs/Hargeisa_Connect_Day04_Clusters_last_frame.png`: six key frames and the closing frame of the video, for a quick look.
- `outputs/validation_exact_links.txt` and `outputs/video_check.txt`: the output of the two check scripts (see Checks).
- `data/hargeisa_buildings.geojson.gz`: the 190,035 footprints, EPSG:32638 (10 MB gzipped), the same file as in the Day 3 package.
- `clusters_core.py` (clustering and drawing helpers), `make_animation.py`, `make_still.py`, `validate_links.py`, `check_video.py`, `package_outputs.py`, `write_metadata.py`: the code.
- `requirements.txt`: Python dependencies. `SOURCE_METADATA.json`: sources, method, numbers, checks and checksums.
- `../day4_linkedin maps/` and `../day4_facebook maps/`: copies of the files to post. `../Day04_Caption_Drafts.md`: caption drafts (LinkedIn in English; Facebook in Somali and English).

## What the map shows

Every building footprint in the Google Open Buildings layer for Hargeisa (190,035) is a point: the centre of its footprint. Two buildings are linked when their centres are closer than a chosen distance, and every group of buildings joined through chains of such links is a cluster. The animation lets that distance grow from 0 to 200 m and colours each building by the size of its cluster. The still shows the city at 35 m.

In plain words: the typical building has a neighbour about 9 m away (median 8.9 m; 90% are within 14.8 m, 99% within 35.1 m), so even a short reach joins buildings into blocks. The question is when the blocks join each other, and in Hargeisa that happens in a narrow range. At 20 m the city is still 21,091 clusters and the biggest holds 5.9% of the buildings. At 30 m it holds 32.7%. At 34.3 m the city's two big parts (92,297 and 49,446 buildings) connect, and three buildings in four (74.6%) become one cluster. After that the city mostly gains its edges: 87.6% at 60 m and 94.9% at 200 m. The remaining 5.1% (9,678 buildings) are small outlying clusters and single buildings that stay apart even at 200 m.

| Link distance | Clusters | Buildings in the biggest cluster | Share of all buildings |
| --- | --- | --- | --- |
| 0 m | 190,035 | 1 | 0.0% |
| 10 m | 105,863 | 2,173 | 1.1% |
| 20 m | 21,091 | 11,187 | 5.9% |
| 30 m | 7,709 | 62,167 | 32.7% |
| 34 m | 6,034 | 91,863 | 48.3% |
| 34.34 m (the tipping point) | 5,936 | 141,743 | 74.6% |
| 35 m | 5,773 | 142,335 | 74.9% |
| 60 m | 2,469 | 166,380 | 87.6% |
| 100 m | 1,279 | 174,834 | 92.0% |
| 200 m | 550 | 180,357 | 94.9% |

The tipping point is the first link distance at which half of all buildings are in one cluster: 34.34 m. It is the moment two big clusters join. Just before it (at 34 m) the biggest cluster has 91,863 buildings and the second 49,162 (the parts are 92,297 and 49,446 at the instant of joining). The larger part lies mostly in the north of the city (centroid E 396,799, N 1,058,365 in EPSG:32638) and the smaller mostly in the south (E 398,270, N 1,054,935). They come closest at one place, E 398,023, N 1,056,713, which the ring in the video and the still marks. The closest pair of buildings there is 34.34 m apart (centre to centre); the next-closest pairs between the two parts are 34.44, 35.58 and 35.74 m, then 40.06 m. Four pairs are closer than 36 m, so removing the single closest pair would move the tipping point by only 0.1 m. Even so, the figure is set by where two parts come closest, and is best read as "about 35 m".

In the animation (17 s): 1 s at 0 m; then the distance grows to 200 m over 12 s, about 2 s for 0 to 20 m, 6.7 s for 20 to 60 m (slowest around the tipping point, which is reached 5.9 s in) and 3.3 s for 60 to 200 m; then 4 s at 200 m, with a closing card that fades in over the first 0.8 s of that hold. A small chart traces the share of buildings in the biggest cluster. The soft glow around the buildings grows with the distance; it is a drawing aid, not data.

In the still, buildings are drawn as polygons and coloured by the size band of their cluster at 35 m (counts are in the legend and in `outputs/Hargeisa_Connect_Still_Size_Bands.csv`): 1,906 buildings stand alone, 25,710 are in clusters of 2 to 99 buildings, 20,084 are in clusters of 100 to 9,999, and 142,335 (74.9%) are in the one cluster of 10,000 or more.

## Data source and reuse

Building footprints: Google Open Buildings (Google Research), from a local shapefile supplied by the project owner. The shapefile carries no version, date or licence. Its fields and its 0.65 confidence floor match Google Open Buildings. Google publishes the dataset under CC BY 4.0 and ODbL 1.0; check <https://sites.research.google/gr/open-buildings/> before republishing. `data/hargeisa_buildings.geojson.gz` is the file from the Day 3 package, copied unchanged (SHA-256 `46df0e487e8481c5d9d5dd95827b2d3467684245d186eb58f38856e1fb2a2359`); how it was made from the shapefile is in `../../03_polygons/Hargeisa_Buildings_Package/SOURCE_METADATA.json`. No other data is used: no basemap, boundary or names.

The video is encoded with libx264 through the ffmpeg binary that the `imageio-ffmpeg` package bundles.

## Method

1. Take the centre of the bounding box of each footprint's outer ring as the building's point (EPSG:32638, metres).
2. Triangulate the points (Delaunay, `matplotlib.tri`) and keep the edges up to 200 m: 562,744 links. This gives exactly the clusters that every pair of buildings closer than the link distance would give, because the minimum spanning tree of a point set lies inside its Delaunay triangulation (see Checks).
3. Add links in order of length with a union-find, a link counting when it is strictly shorter than the link distance. The number of clusters and the size of each cluster follow at any distance.
4. Colour each building by the size of its cluster on a log scale from 1 to 190,035 buildings, with the teal, amber and coral ramp of the Day 3 v4 template.
5. The tipping point is the length of the link that first puts half of all buildings (95,018) in one cluster.
6. Animation: each frame is drawn from the clusters at its link distance, with a glow splatted on a 30 m grid, blurred with a radius that grows with the distance, and softly compressed in brightness with the hue kept. The 255 frames are encoded with libx264 (crf 17, preset medium, yuv420p, `+faststart`).
7. Still: polygons coloured by band; a dimmed glow only under clusters of fewer than 10,000 buildings, so small outlying clusters show and the gaps in the city stay clean.

## Checks

- Exact clusters: `validate_links.py` builds the clusters twice, from the Delaunay links and from brute force (every pair of buildings closer than 200 m, found with a grid of 200 m cells), in four 3 x 3 km windows (dense, medium, medium to sparse, sparse) and for the whole city (33,731,747 pairs). It compares the number of clusters and the size of the biggest cluster at 20, 30, 34, 34.34, 35, 40, 60, 100 and 200 m. All 45 comparisons are identical (`outputs/validation_exact_links.txt`).
- Bridging pairs: the closest pairs between the two big parts were counted by brute force (`pairs_between` in `clusters_core.py`); the closest equals the tipping link.
- Video: `check_video.py` reads the MP4 with ffmpeg: H.264 (High), yuv420p, 1080 x 1350, 15 fps, 255 frames, 17.00 s, and the last decoded frame is within 2.14 of 255 (mean) of the frame the script drew, which is normal for a lossy codec (`outputs/video_check.txt`). I did not play it back in LinkedIn or Facebook.
- `make_still.py` asserts that its tipping-point numbers, link position, bridging-pair count and 35 m cluster numbers equal those of the animation.
- Two consecutive runs of `make_animation.py`, `make_still.py` and `MAP_DPI=600 make_still.py` gave byte-identical outputs (SHA-256 of all eight files compared) on this machine. The MP4 bytes depend on the bundled ffmpeg build, so on another platform expect the same frames but possibly different bytes.
- The chart in the video covers 2 footprints in the lower-left corner, and the tipping-point caption, once it appears, covers 48 in the upper-left corner. In the still the chart and the caption cover none.

## Interpretation limits

- Distances are between footprint centres, so the wall-to-wall gap between two buildings is smaller than the link distance, by about a building width.
- Footprints are machine-detected from satellite imagery. This is not a cadastre or a building register. Small footprints may be sheds, dense areas can have buildings merged or split, and the date of the imagery is not in the file.
- Close buildings are not necessarily connected by roads, water or power. A cluster says how close buildings are, not how the city works.
- Single linkage lets one near pair join two big clusters. That is the point of the tipping-point story, and also why the exact tipping distance should not be over-read.
- The percentages describe the 190,035 supplied footprints, which lie in a window of about 29 km by 22 km (E 381,605 to 410,461, N 1,044,472 to 1,066,854). Where the supplied area ends is not known, and clusters cut by its edge count smaller than they are. The "outlying" clusters are not necessarily outside the municipality; no boundary is used.
- The narrow, winding strip with few buildings where the two big parts meet is not identified in the data. What it is on the ground (open land, a watercourse, something else) was not checked, and no text names it.
- The glow extends beyond the buildings and is not a measurement. Colours use a log scale, so equal colour steps are not equal numbers of buildings.
- UTM zone 38N distances: the scale error is well under 0.1% here.
- Self-intersections and overlaps between footprints were not checked; duplicate plus codes (11) and two apparent exact duplicates are kept, as in Day 3.

## Reproduce locally

Use Python 3.10 or later. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 validate_links.py          # optional: exact clusters against brute force (16 s, about 6 GB of memory)
python3 make_animation.py          # the MP4, key frames, CSV and JSON in outputs/ (about 25 s)
python3 make_still.py              # the 300 dpi still (about 5 s)
MAP_DPI=600 python3 make_still.py  # the 600 dpi still (about 6 s, 3.4 GB of memory)
python3 check_video.py             # checks the MP4
python3 package_outputs.py         # the Facebook still, and copies into the two posting folders
python3 write_metadata.py          # SOURCE_METADATA.json
```

Nothing is downloaded. DejaVu Sans is the specified font. `package_outputs.py` never overwrites a file in a posting folder: if a new version differs it stops, so make a new version instead.

## Version 1

2026-11-03, the first complete build. An earlier test render, which I deleted, approximated each building's links with its eight nearest neighbours. I checked it only on the dense centre, where it was close to exact, but over the whole city it under-links, so its numbers were wrong. Discard anything quoted from it: the tipping point of 35 m (exact: 34.34 m); at 200 m, 973 clusters (exact: 550), 91.5% in the biggest cluster (exact: 94.9%) and about 20 sizeable settlements apart from the main city (exact: 12 clusters of 100 or more buildings besides the biggest); and at 59 m, 2,547 clusters (exact at 59.3 m: 2,509).
