# A map made only of dots

Day 25: Is this a map? | #30DayMapChallenge 2026 | Version 1 (one of three Day 25 candidates)

The theme asks: "Stretch the limits of maps and blend your map with an artwork or some creative data visualization. When does something become a map and when does it stop being one?" The first candidate was a star chart (`../Sky_Above_Hargeisa_Package/`); the user asked for another idea and chose two: this dots-only map and a strip of ships (`../Ship_Strip_Package/`). This one follows the layout of the first Day 18 map (title band, legend, source band, no chart panels).

## What this is

No coast, no borders, no names, no grid: one dot for every English Wikipedia article that has a coordinate in the Horn of Africa and southern Arabia (28 to 62 E, 5 S to 24 N, the frame of the Day 19 and Day 20 maps, in the same Lambert azimuthal equal-area projection centred on 45 E, 9.5 N). The only things on the page besides the dots are the ones that make something look like a map: the frame (the true box), a scale bar and a north arrow. If the shape of the land appears by itself, is it a map?

**10,795 dots. 97.3 per cent of them (10,500) lie on land as Natural Earth 1:10m draws it, so the sea shows as the empty space and the coast draws itself.** 547 of the 986 squares of one degree hold a dot; the most dots in one square of one degree is 558. 10,269 of the dots have a coordinate of their own; the others share one with another article and are drawn on top of each other.

Nothing is named on the page, no country is tinted, and no country figure is given: the picture is the same for every unit.

## Sources used

- The English Wikipedia's table `geo_tags`, file `enwiki-latest-geo_tags.sql.gz` (53,943,268 bytes, SHA-256 `f175e9237727654224061541ef67c32f04de22905cddaa74b47b04993ddf7edf`), fetched on 2026-11-19T22:04:46Z from dumps.wikimedia.org. It is the run of 1 November 2026, written on 7 November (the file at `https://dumps.wikimedia.org/enwiki/20261101/enwiki-20261101-geo_tags.sql.gz` has the same size and date: checked). 2,824,634 rows, one for each coordinate that a page carries; 2,810,633 are on Earth; 10,951 are primary coordinates in the frame.
- The MediaWiki API (`en.wikipedia.org/w/api.php`, `action=query`, `prop=info|coordinates`, `coprimary=primary`), asked in 220 batches of 50 page ids from 2026-11-19T22:06:49Z: for each of the 10,951 pages, does it exist, which namespace, which current primary coordinate. No login. The requests carry the generic User-Agent personal-map-script/1.0 (Wikimedia asks automated clients to name a contact; none was given) and were answered normally.
- Natural Earth 1:10m admin_0 countries (public domain), a copy of the file of Days 12 and 24, for one number only (dots on land): "Made with Natural Earth."
- Wikipedia's text is CC BY-SA 4.0; the map uses positions only (no title, name or text of any page is kept) and credits Wikipedia contributors. Wikimedia's pages on dump terms and on the User-Agent policy were not read.

## Method

- `fetch_geotags.py` downloads the table; `fetch_pages.py` reads the page ids with a primary coordinate in the frame out of it and asks the API about them.
- `prepare_dots.py` reads the rows with a regular expression (the head of each row: id, page id, globe, primary, latitude, longitude), keeps the primary coordinates on Earth in the frame, and joins the API's answers: a dot is a page that exists, is in namespace 0 (an article) and has its primary coordinate in the frame. Left out: 19 pages that are no longer there (deleted since the dump) and 137 pages of other namespaces (97 in namespace 2, 12 in namespace 6, 4 in namespace 4, 24 in namespace 118: user pages, files, project pages, drafts). The dump's coordinate is drawn; the API's current coordinate is the same for 10,786 of the 10,795 dots (5 have no primary coordinate now, 4 another).
- `make_map.py` draws the frame and the dots (3.4 pt, ink with 78 per cent opacity so that overlap darkens) and puts the key, the scale bar and the north arrow in the empty corner at the lower right, where the script asserts that no dot lies under them.

## Contents

- `fetch_geotags.py`, `fetch_pages.py` (network), `prepare_dots.py`, `validate_dots.py` (network and GDAL), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day25_Wikipedia_Dots_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Wikipedia_Dots_Day25_IsThisAMap_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Wikipedia_Dots_Key_numbers.json`.
- `data/dots.csv` (page id, latitude, longitude and whether the dot is on land, for every dot; no title), `data/dots.npz`, `data/dots_log.json`, `data/validation_log.json`; `downloads/` (the dump, the 220 API answers, the Natural Earth file; the dump is 54 MB).
- Posting copies: `../wikipedia_dots_linkedin maps/` (600 dpi PNG and the post text) and `../wikipedia_dots_facebook maps/` (JPEG).

## Interpretation limits

- The map shows where the English Wikipedia has articles with a coordinate, not where places are. Editors write about what they write about; the density follows their interests, their sources and how easy a place is to find in them.
- An article may be about something that is not a place (an event, a ship, a person) and carry a coordinate. Coordinates are of very different precision, and a wrong coordinate puts a dot in the wrong place; no article was checked by hand.
- Only primary coordinates are used: an article with several coordinates is one dot, and an article whose coordinates are all secondary is not drawn.
- 2.7 per cent of the dots (295) are not on land as Natural Earth draws it. They were not looked at one by one: small islands, ports and features at sea are likely, and so are wrong coordinates.
- The other language editions of Wikipedia were not used. Lambert azimuthal equal-area: areas are true, shapes bend away from the centre, and the north arrow is true at the centre only.

## Checks

Done (`data/validation_log.json`, 2026-11-19T22:29:27Z; 7 checks, all passed):

- The local dump has the size and date of the dated address, and 20 pieces of 64 KB (the start and 19 random places) asked for again by range request are byte-identical.
- Another parser (split on commas, not a regular expression) finds the same 10,951 primary coordinates in the frame; every dot has the same latitude and longitude.
- The 220 stored answers of the API have the SHA-256 that `requests.csv` holds; 600 pages asked for again from 12 random batches: 0 with another existence or namespace, 0 with another coordinate.
- The dots built again from the raw answers and the second parser are the same 10,795 pages; the excluded pages by reason are the same.
- Projection: 2,000 dots projected back with `gdaltransform -i` give their longitude and latitude (largest difference 1e-13 degree); the areal scale against the WGS 84 ellipsoid's area element is 1 within 4e-06 at 300 places (equal area); the four corners of the frame are where the projection puts them.
- Dots on land counted again with ray casting written for the check (not matplotlib's): 10,500, the same dots (0 differ); two points of the sea and three of the land were tested as controls and came out right.
- Squares of one degree with a dot (547), the most dots in one (558), the distinct coordinates (10,269) and the share of dots on land were counted again with plain Python.
- `make_map.py` asserts the layout (the key inside the frame and under no dot, nothing else printed in the frame, nothing on the page names a country, a sea or a place).
- Two runs of `prepare_dots.py` gave identical files; two runs of `make_map.py` gave byte-identical PNG and JSON at 300 dpi and again at 600 dpi. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG and the final Facebook JPEG were looked at.
- The numbers in the post were recomputed from the tables.

Not done:

- Wikimedia's own pages on dump terms and the User-Agent policy; whether any coordinate is right; the other language editions; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_geotags.py     # network; 54 MB
python3 -I fetch_pages.py       # network; 220 requests, about 20 minutes
python3 -I prepare_dots.py
python3 -I validate_dots.py     # network and GDAL
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The idea was offered on 2026-11-19 among four when the user asked for another idea for Day 25, and the user chose it with the strip of ships. The first check of the data showed that the table holds coordinates of pages of every namespace and of pages deleted since, so the API was asked which pages are articles. A first count of "distinct positions" rounded the coordinates and two programs rounded one coordinate differently; it now counts the coordinates as the dump writes them.
