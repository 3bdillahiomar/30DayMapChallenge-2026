# The communication towers of East Africa (as OpenStreetMap has them)

Day 24: Network | #30DayMapChallenge 2026 | Version 1 (a second Day 24 map, next to the seismometer map in `../Seismic_Network_East_Africa_Package/`)

The user found the seismometer map "not enough" for the Network day and asked for a water pipeline or telecommunication network of Hargeisa or Somalia. A check on 24 November 2026 found no open pipeline data for Hargeisa and one planned fibre route for Somalia; OpenStreetMap's communication towers were too few for Hargeisa alone (17), and the user then said the whole of East Africa is fine for them. This is that map.

## What this is

One dot for every tower, mast, communications tower and antenna that OpenStreetMap tags as used for communication, in the frame of the Day 24 seismometer map (23 to 52 E, 12.5 S to 18.8 N; equirectangular projection, true scale at 3 N, 346 km per inch), on the same land, coast, lakes and boundary lines. No country or area is named or tinted; Natural Earth's boundary lines are drawn in the classes Natural Earth gives them (solid, or dashed for its other classes), one tone and one weight.

**6,043 dots (3,990 towers, 1,320 masts, 432 antennas, 301 communications towers) at 5,637 places** (objects within 25 m of each other count as one place). **Half of them lie in 63 of the 510 one-degree squares that hold any**; the fullest square holds 207 and the ten fullest hold 19.7 per cent. **177 of the 6,043 (2.9 per cent) carry an operator tag**, 172 a height, 287 a name.

It is a map of what volunteer mappers have added, not of the towers that stand on the ground: there is no list of all towers to compare it with here, so how complete it is in any area is not known.

## Sources used

- OpenStreetMap through the Overpass API (`https://overpass-api.de/api/interpreter`), asked in nine boxes on 24 November 2026 (database times 09:52:21 to 10:07:32 UTC; `downloads/osm_overpass/requests.csv` has the SHA-256 and database time of each answer, `query.txt` the query). Asked for: every `man_made` = tower, mast, communications_tower or antenna, everything with `tower:type=communication`, a `communication:*` tag or a `telecom=*` tag: 9,342 objects. © OpenStreetMap contributors, Open Database License (ODbL). The public Overpass server asks automated users to keep their volume low: ten successful requests were made in all (nine boxes and one count request; the server answered HTTP 502 several times in between), plus 40 single objects from the OpenStreetMap API at one a second.
- The map geometry is the Day 24 seismometer map's (`inputs/geometry.npz`, a copy with its SHA-256 asserted): Natural Earth 1:10m countries, boundary lines and lakes (public domain). "Made with Natural Earth."

## Rules

- Drawn ("communication structure"): `man_made` is tower, mast, communications_tower or antenna AND one of: `tower:type=communication`; `man_made=communications_tower`; `man_made=antenna`; a `communication:*` tag that is not "no". 6,043 objects (5,883 nodes, 160 ways placed at their centre).
- Not drawn, counted apart: 1,816 towers and masts with no `tower:type` (OpenStreetMap does not say what they are for; some are certainly telecom masts); 1,410 towers and masts of another kind (470 minarets, 304 observation towers, 281 lighting masts, 146 bell towers, 83 watchtowers, 59 defensive towers, ...); 73 objects with only a telecom or communication tag that are not towers.
- Places: single linkage at 25 m (a node and the outline of the same tower, or several masts on one site): 406 objects share a place with another.
- Natural Earth units for the table only (`outputs/Telecom_Towers_by_Unit.csv`): the eleven units of Days 12 and 24 hold 3,905 of the dots and 2,138 lie in the rest of the frame. These counts are never printed on the image or in the post.

## Contents

- `fetch_osm.py` (network), `prepare_towers.py`, `validate_towers.py` (network; GDAL/PROJ tool for one check), `make_map.py` (`MAP_DPI=600` for the large PNG), `check_post_numbers.py`, `package_outputs.py`, `repro_test.py`, `write_metadata.py`, `requirements.txt`, `Post_Day24_Telecom_Towers_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Telecom_Towers_East_Africa_Day24_Network_v1.png` (3600 x 4200 px), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Telecom_Towers_by_Unit.csv`, `Telecom_Towers_Key_numbers.json`.
- `data/towers.csv` (OSM type and id, position, kind, whether an operator, height or name is tagged, unit, place; no names or operator names are kept), `data/towers.npz`, the logs; `downloads/osm_overpass/` (the nine raw answers, 1.7 MB); `inputs/geometry.npz`.
- Posting copies: `../telecom_towers_linkedin maps/` (600 dpi PNG and the post text) and `../telecom_towers_facebook maps/` (JPEG). The seismometer map's posting folders are untouched; both maps are Day 24 candidates and the user chooses.

## Interpretation limits

- OpenStreetMap is incomplete and uneven. A dot is a tower that someone mapped and tagged; an empty area can mean no towers or no mappers. Lines of dots along roads and clusters in cities show mapping campaigns as well as towers. No comparison with an operator's or a regulator's list was made, so no share of "towers mapped" can be given.
- The tag decides: a telecom mast that is mapped without `tower:type` is among the 1,816 that are not drawn, and an object wrongly tagged as communication is drawn. No object was checked against imagery.
- A dot is a structure, not a network link: the map shows no cables, microwave links, operators or coverage. Only 2.9 per cent of the dots name an operator.
- The frame is the Day 24 box, which holds land beyond East Africa (the south of Arabia, parts of the Nile valley and of central and southern Africa); all dots in the frame are drawn and counted.
- The nine answers were given at database times 15 minutes apart; an object edited in between could be counted on either side of a box edge (the server's count for the whole frame, one minute later, is identical: see the checks).

## Checks

Done (`data/validation_log.json`, 6 checks, all passed):

1. The nine answers equal `requests.csv` (SHA-256) and carry no time-out remark; a second rule written apart from `prepare_towers.py` picks the same 6,043 OSM ids.
2. The server's own counts for the whole frame in one request (database time 10:08:36 UTC): 5,581 structures with `tower:type=communication`, 301 communications towers, 432 antennas; the downloaded objects give the same three numbers exactly.
3. 40 drawn objects read again one by one from the OpenStreetMap API: 40 unchanged (still such a structure, nodes at the same position).
4. Projection: 2,000 dots through PROJ's equirectangular projection equal `towers.npz` (largest difference 0.0 m).
5. Units: ray casting written for the check (not matplotlib) agrees for 3,000 of 3,000 dots; all dots lie in the frame; the counts by unit add up.
6. Places and squares: for 2,000 dots a brute-force search over all dots agrees with "shares its place" in 2,000 of 2,000; 5,637 places, 510 squares and 63 squares for half recounted with numpy.
- `make_map.py` asserts the layout (no dot under the key, nothing printed inside the frame but the key, no country or unit named on the page). `check_post_numbers.py` recomputes the post's numbers and checks that it names no country.
- `repro_test.py`: two runs of `prepare_towers.py` gave identical files and two runs of `make_map.py` gave byte-identical PNGs and tables at 300 and at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG at reduced size and a full-size crop were looked at.

Not done:

- Any measure of completeness (no reference list of towers); a check of objects against imagery; whether the image is an ODbL "produced work" needing more than the credit line; how it displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_osm.py                          # network; the public server is often busy, the script waits and retries
../../.venv/bin/python -I prepare_towers.py
../../.venv/bin/python -I validate_towers.py     # network
../../.venv/bin/python -I make_map.py
MAP_DPI=600 ../../.venv/bin/python -I make_map.py
python3 -I check_post_numbers.py
../../.venv/bin/python -I package_outputs.py
../../.venv/bin/python -I repro_test.py
../../.venv/bin/python -I write_metadata.py
```
