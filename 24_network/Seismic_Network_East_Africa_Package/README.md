# The seismometers of East Africa

Day 24: Network | #30DayMapChallenge 2026 | Version 3

Theme text (30daymapchallenge.com, read 2026-11-18): "Route network, transit network, human network or something completely different." Here the network is the network of seismographs.

Versions: **v1** "The seismometers around Somalia" (`../Seismic_Network_Package/`, kept unchanged) was replaced at the user's request by the whole of East Africa with Natural Earth's units, so that Somaliland is visible but not highlighted. **v2** did that but printed each country's name with its station-years (and a first draft tinted three of them); the user then asked for no country names at all ("no need to mention country names ... and the rest"). **v3**, this one, prints no country or area name anywhere on the image or in the post; v2's images are still in `outputs/` (`..._v2...`), its script and README in `superseded/`, and its post text in `Post_Day24_East_Africa_v2_LinkedIn.txt`.

## What this is

The 2,545 seismograph sites (a station code at one place) that five open data centres list in the box 23 to 52 E, 12.5 S to 18.8 N: EarthScope (IRIS DMC), GEOFON (GFZ Potsdam), EPOS-France (RESIF), the IPGP Data Center and Raspberry Shake. One dot for each site, sized by the years it was listed as listening; terracotta if it was listed as operating on 2026-11-18 (63 sites), teal if its listing has ended. **The numbers on the image and in the post are for the whole frame** (2,545 sites; 1,828, 72 per cent, listened for under a year); no country or area is named on the image, and nothing is printed inside the frame except the key.

**The analysis below is kept for later use and is not on the image.** East Africa there is a choice, not a standard: the eleven Natural Earth units that the Day 12 map used: Eritrea, Djibouti, Ethiopia, Somaliland, Somalia, South Sudan, Kenya, Uganda, Rwanda, Burundi and Tanzania (Natural Earth ADM0_A3 ERI, DJI, ETH, SOL, SOM, SDS, KEN, UGA, RWA, BDI, TZA). 2,362 of the sites lie in them (1,656.8 station-years); the other 183 lie in neighbouring countries (Democratic Republic of the Congo, Malawi, Zambia, Yemen and others) or at sea; they are drawn on the map but not counted in that analysis. The frame is the box that was queried, so no unit is cut and no dot is missing at the edge.

**Natural Earth and Somaliland.** Natural Earth has Somaliland as a unit of its own, and the image shows it the way the Day 12 map did, through Natural Earth's own lines: every unit has the same land colour, none is tinted, coloured or named, and boundary lines are drawn as Natural Earth classes them, in one colour and one weight, solid for "International boundary" and dashed for its other classes in this frame (SDS-ETH (disputed), SDS-KEN (disputed), SDS-SDN (disputed), SOL-SOM (disputed), SOM-ETH (indefinite), TZA-MWI (disputed)). The line between Somaliland and Somalia is one line of Natural Earth's class "Disputed (please verify)", so it is dashed like the others; the image says nothing about the classes. The classes and the separate unit are Natural Earth's, not a statement of mine.

Nothing is estimated. The table is what the catalogues list.

## What the map shows

- By unit (names appear here, in the README, because the table is meaningless without them; none is on the image). Station-years are the years each site was listed as listening, added up. The two median columns are the distance from a point of the unit (a 0.1 degree grid inside Natural Earth's polygon, weighted by the cosine of the latitude) to the nearest site ever listed and to the nearest listed as operating; they moved by up to 3.8 km when the grid was shifted or halved, so read them to the nearest 10 km. The last column is the share of the unit's area more than 300 km from a site listed as operating:

| Unit | Sites | Listened 1 year or more | Under 1 year | Station-years | Listed as operating | First year listed | Median km to nearest site ever | Median km to nearest listed as operating | % of area over 300 km from one listed as operating |
|---|---|---|---|---|---|---|---|---|---|
| Ethiopia | 474 | 261 | 213 | 648.09 | 8 | 1994 | 46 | 306 | 51 |
| Tanzania | 241 | 173 | 68 | 385.94 | 7 | 1994 | 52 | 180 | 13 |
| Kenya | 1469 | 61 | 1408 | 235.71 | 8 | 1995 | 71 | 182 | 26 |
| Uganda | 97 | 75 | 22 | 186.52 | 2 | 1999 | 35 | 154 | 11 |
| Rwanda | 31 | 21 | 10 | 99.79 | 6 | 2008 | 22 | 45 | 0 |
| Djibouti | 34 | 24 | 10 | 70.97 | 1 | 1985 | 23 | 72 | 0 |
| Eritrea | 15 | 13 | 2 | 16.25 | 0 | 2011 | 102 | 505 | 89 |
| Burundi | 1 | 1 | 0 | 13.56 | 1 | 2013 | 56 | 73 | 0 |
| Somalia | 0 | 0 | 0 | 0.00 | 0 |  | 380 | 761 | 100 |
| Somaliland | 0 | 0 | 0 | 0.00 | 0 |  | 289 | 460 | 78 |
| South Sudan | 0 | 0 | 0 | 0.00 | 0 |  | 325 | 696 | 93 |

  Taken together, a point in the eleven areas is a median 79 km from the nearest site ever listed and 299 km from the nearest listed as operating (50 per cent of the area is more than 300 km from one listed as operating). 33 sites in the eleven are listed as operating: Ethiopia 8, Kenya 8, Tanzania 7, Rwanda 6, Uganda 2, Djibouti 1, Burundi 1; none in Eritrea, Somaliland, Somalia or South Sudan.
- Counts of sites mislead: 1,733 of the 2,362 sites in the eleven (73.4 per cent) listened for under a year. 1,401 of Kenya's 1,469 sites (59.3 per cent of the 2,362) belong to one network (9B, listed from 30 November 2012 to 30 January 2013) with a median of 2.36 days of listening each; that is why the map sizes dots by years and labels units by station-years. Ethiopia, Kenya, Tanzania and Uganda hold 96.6 per cent of the sites and 87.9 per cent of the station-years.
- 37 sites in the frame are Raspberry Shake citizen stations (9 listed as operating); their positions are rounded to 0.1 degree.
- The units with no site. The sites nearest to their boundary (every station line of the five lists, at the positions the data centres list; the boundary cut into steps of 0.005 degrees):

| Unit | Within 5 km of its boundary | Next nearest |
|---|---|---|
| SOL | 7C.ATA2 at 1.46 km | ZF.BOBE at 20.91 km, 7C.MCH at 26.83 km |
| SOM | AM.RE2F2 at 3.41 km | AM.REB73 at 349.61 km, YY.GINR at 360.96 km |
| SDS | Z5.DUFI at 3.52 km | Z5.KOBK at 20.57 km, Z5.LAMW at 22.71 km |

  The three sites within 5 km are placed by Natural Earth in Djibouti (7C.ATA2, listed four months in 2010 and 2011), Ethiopia (a Raspberry Shake, eight months in 2021) and Uganda (Z5.DUFI, two years). That is within the accuracy of the 1:10m border lines, so the exact statement is "none that Natural Earth places inside" the unit. The International Seismological Centre's registry was read for two boxes: 2 S to 12.5 N and 40.5 to 52 E (68 rows, 65 station codes, none inside Somalia or Somaliland, the nearest 4.9 km from a point of them) and 3 to 12.5 N and 23.5 to 36 E (14 rows, 12 codes, none inside South Sudan, the nearest 61.6 km). The registry was not read for the other eight units.
- Hargeisa and Mogadishu are no longer on the map; their numbers are unchanged from version 1 (the wider box changes none of them): the nearest site ever listed to Hargeisa (9.5600 N, 44.0653 E, Natural Earth's point) is ZF.BOBE (ETH, 187 km, 2009-02-22 to 2009-10-06) and the nearest listed as operating is G.ATD (Arta, Djibouti, 256 km), then AF.ANKE at 474 km; for Mogadishu (2.0686 N, 45.3647 E) they are AM.RE2F2 (522 km) and GE.KIBK (951 km, Kenya).

## Sources used

- EarthScope's FDSN federator (`https://service.iris.edu/irisws/fedcatalog/1/query`, `format=request`, `net=* sta=*`, the box above): it names the data centres that hold stations in the box (IRISDMC, GEOFON, EPOSFR, IPGP, RASPISHAKE) and gives one request line for each station. Then each centre's own FDSN station service (`level=station`, `format=text`): irisdmc 2,335 epoch lines, geofon 135 epoch lines, eposfr 102 epoch lines, ipgp 3 epoch lines, raspishake 98 epoch lines; 75 lines of network SY (synthetic stations that duplicate real ones) are left out. `fetch_stations.py` makes the requests; every answer sits in its own directory in `downloads/` with the URL and the time of the request. IPGP lists three stations in the box: two that EarthScope and EPOS-France also list (G.AGD and G.ATD, Arta in Djibouti) and one that only it lists (QM.GGLO, Grande Glorieuse, in the Mozambique Channel, outside the eleven areas).
- The International Seismological Centre's International Registry of Seismograph Stations, search form `https://www.isc.ac.uk/cgi-bin/stations_iscb` (`stnsearch=RECT`), for two boxes, 2 S to 12.5 N and 40.5 to 52 E (Somalia and Somaliland), and 3 to 12.5 N and 23.5 to 36 E (South Sudan); HTML saved as received; used only as a check.
- Natural Earth 1:10m countries (5.1.1), land boundary lines (5.1.0), lakes (5.0.0) and populated places (5.1.2), from naciscdn.org on 2026-11-12 for Day 12 and copied here (SHA-256 asserted; request.txt, headers.txt and source.txt kept next to each file). Public domain; "Made with Natural Earth." (terms read 2026-11-18). Land is the countries in the frame, and the coast is the outline of all countries joined together (as on Day 12), so land, coast and units are the same shapes.
- Credit and terms, read 2026-11-18: **EarthScope** How to Cite (acknowledge EarthScope Consortium and sponsors; example language "Data were accessed from the NSF NGF data archive operated by EarthScope Consortium (NSF award 2435260)") and Terms of Service (the clause on non-human visitors concerns the website and asks not to tax its resources beyond what is typical of a human; the web services were used for a few list requests and 48 small re-reads). **GEOFON** data citation page (GE network DOI 10.14470/TR560404). **EPOS-France (RESIF)** citation guidelines (each network has a DOI; example G, 10.18715/GEOSCOPE.G). **IPGP Data Center** citations page (read by a web-fetch subagent): "Data is made available through the IPGP Data Center (re3data.org, 2021)", bibliography entry "re3data.org (2021). IPGP Data Center. re3data.org - Registry of Research Data Repositories", https://doi.org/10.17616/R31NJN23; its data page lists per-network DOIs (G 10.18715/GEOSCOPE.G, QM 10.18715/MAYOTTE.REVOSIMA); neither page states a licence for station metadata. **Raspberry Shake** license page (attribution "Data powered by Raspberry Shake, S.A., a citizen-science project ... DOI: https://doi.org/10.7914/SN/AM"; waveform data are not used or redistributed). **ISC** citing page (International Seismological Centre (2026), International Seismograph Station Registry (IR), https://doi.org/10.31905/EL3FQQ40). The image carries these credits. Not read: the licences of the individual networks in the FDSN registry, and the DOIs of the temporary networks.
- No other data are used. No login was used.

## Method

- `prepare_data.py` reads the five station lists; drops network SY; makes a SITE of the epochs of one station code that lie within 0.05 degrees of each other (a code that moved farther makes two sites; two network codes at one place, for example IU.KMBO and GE.KMBO, make two sites); takes the years a site listened as the union of its epochs, an open epoch or an end later than the day of the download running to 2026-11-18; calls a site listed as operating if one epoch is open; gives each site the Natural Earth unit or country of the polygon that holds it (9 sites outside every polygon got the nearest country within 60 km, among them 1 to Djibouti and 2 to Tanzania; 1 stays "sea": a Raspberry Shake listed for 12 days in 2022 at 3.5 N, 51.1 E); rounds Raspberry Shake positions to 0.1 degree in the tables; measures great-circle distances (sphere, 6,371 km); computes the distance from each grid point of each unit to the nearest site; reads the ISC tables; and projects land, coast, lakes, boundary lines with their class, the eleven units and the sites. `data/sites.csv` holds the years listened to five decimals, so the table adds up to the station-years in the label (three decimals would not: Kenya's 1,401 two-day sites would lose 0.5 station-year).
- `make_map.py` draws it in an equirectangular projection with true scale at 3 N (x = R cos 3 N (lon - 37.5 E), y = R lat), so that the box that was asked for is exactly the frame. There are no labels on the map: the key and the scale bar sit in the sea at the lower right, clear of every dot and of the small islands there.

## Contents

- `fetch_stations.py` (network; never fetches a directory twice), `prepare_data.py`, `validate_stations.py` (network, for the re-reads), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day24_East_Africa_v3_LinkedIn.txt`, `SOURCE_METADATA.json`; `superseded/` (the v2 script and README, with a note) and `Post_Day24_East_Africa_v2_LinkedIn.txt`.
- `outputs/Seismic_Network_East_Africa_Day24_Network_v3.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); the same three files with `_v2` are the superseded version with country names; `Seismic_Network_by_Country.csv` (the eleven units, the other countries together, and the one site at sea) and `Seismic_Network_Key_numbers.json` belong to the latest run.
- `data/sites.csv` (one row for each site: network, station, position (Raspberry Shake rounded to 0.1 degree), country, first start, last end, listed as operating, years listened, data centres, site name (not kept for Raspberry Shake); local, not for sharing), `data/countries.csv`, `data/seismic_log.json`, `data/geometry.npz`, `data/validation_log.json`; `downloads/` (the station lists, the federator answer, the ISC pages and the Natural Earth files; local, not redistributed).
- Posting copies: `../seismic_network_linkedin maps/` (600 dpi PNG and the post text) and `../seismic_network_facebook maps/` (JPEG). `package_outputs.py` removed the version 1 and version 2 files from these two folders after checking by SHA-256 that they were byte-identical to their originals (`../Seismic_Network_Package/outputs/` and this package's `outputs/` and `Post_Day24_East_Africa_v2_LinkedIn.txt`), which are untouched.

## Interpretation limits

- "Listed" means listed in the five catalogues (and, for two boxes, the ISC registry). Instruments that are not registered or shared would not appear, and nobody in the units with no site was asked whether they run any.
- A station list says where and when a station was registered, not whether it recorded or whether its data can be had. "Listed as operating" means that an epoch has no end date; it can be out of date.
- Which countries make East Africa is a choice (the same eleven as Day 12), and it matters only for the analysis tables: the image counts the whole frame, which also holds neighbouring countries and a little sea. The boundaries, the separate Somaliland unit and the dashed classes are Natural Earth's.
- A unit's number (in the tables only) is for the unit as Natural Earth draws it; a site 1 to 4 km from a border can be on either side, so "none" is "none that Natural Earth places inside". The image makes no such statement: a blank area on it means no site in these catalogues.
- Station-years add up listening time and say nothing about data quality, instrument type or whether the site was on land, at sea or on a volcano.
- Distances are great-circle distances on a sphere; against WGS 84 geodesics they differ by at most 0.513 per cent for the sites checked. The per-unit distance statistics use a 0.1 degree grid; on other grids the medians differed by at most 3.77 km and the 300 km shares by at most 0.48 points.
- Earthquakes are not mapped: no inference is made about how well earthquakes can be recorded or located, only about where listed instruments are.

## Checks

Done (`data/validation_log.json`, started 2026-11-18T12:59:58Z; ten checks, all passed):

- The SHA-256 of every source file is asserted; every station position lies in the box asked for; no site lies in two units (asserted); every one of the eleven units lies wholly inside the box (asserted and checked again).
- The federator's own list of stations and the five station lists name the same station codes (0 codes in the federator and not in a centre's list, 0 in the lists and not in the federator).
- 43 sites (40 drawn at random, seed 24, and the 3 IPGP sites) were asked for again from every data centre that lists them, by network and station code: 48 questions, 48 answered, 0 differences in position, start or end.
- The unit of every site was found again with ray casting instead of matplotlib's point-in-polygon: 0 sites in two polygons, 0 differences for the sites inside a polygon, the 10 sites in no polygon got the same assignment by a second method, and the unit counts agree; Somaliland, Somalia and South Sudan hold 0.
- PROJ's own `eqc` (gdaltransform, same sphere, true scale at 3 N) equals the projection written out in the scripts at 5,545 places and at every site within 0.0 m; the sites in `geometry.npz` sit where `sites.csv` puts them.
- The five nearest sites of Hargeisa and of Mogadishu, measured again as WGS 84 geodesics: largest difference 0.513 per cent from the sphere (test: below 0.6).
- Every unit's distances to the nearest site recomputed on a grid of 0.05 degrees and on a shifted grid of 0.1 degrees, from sites rebuilt from the lists: largest difference in a median 3.77 km, in a 300 km share 0.48 points (tolerances 5 km and 2 points; 3 km and 4 points for Rwanda, Burundi and Djibouti).
- The sites rebuilt from the five lists with another routine (connected epochs, sweep line for the years) have the same codes, positions, years (largest difference 0.0 year) and operating flags as `data/sites.csv`; the totals (2,545 sites, 2,063.8 station-years, 63 listed as operating, 1,828 under a year; 2,362 sites and 1,656.8 station-years in the eleven) and the numbers by unit equal the log's.
- The ISC tables read again with a second method give 68 and 14 rows and none inside the units.
- The distance from every station line to the boundary of each unit with no site, from another densification of the boundary, gives the same sites within 5 km and the next one farther than 15 km.
- Natural Earth's line between Somaliland and Somalia is in the geometry file with its class.
- `make_map.py` (v3) asserts that the titles fit the page, that every text lies inside the page margins, that no text is printed inside the frame except the key (so no name or number can slip onto the map), that no dot lies under the key, that the sources band fits, and that the hard-coded phrases (network 9B: 1,401 sites, all first listed in 2012 or 2013, median about two days; most sites listened for under a year; the number listed as operating equals the number of terracotta dots) match the data. Things the checks did not catch and a look at the image did: the first v3 render put the key over a few small islands (by their position, probably the Aldabra group), so the key was moved up. (v2's label checks and their findings are in `superseded/README_v2.md`.)
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at; crops of the 600 dpi PNG (the Horn, the key and scale bar, before and after the key was moved) were looked at; the final Facebook JPEG was opened.
- The numbers in the post and on the image (2,545 sites; 1,828, 72 per cent, under a year; 63 listed as operating; 1,401 sites from one network, 2012 and 2013, about two days) were recomputed from the tables.

Not done:

- Whether any institution in the units with no site, or elsewhere, runs seismometers that are not in these catalogues; whether the stations listed as operating stream data today; the licences of the individual networks and the DOIs of the temporary networks; a licence statement of the IPGP Data Center for station metadata (none was found); the ISC registry for the other eight units and the rest of the frame; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_stations.py      # network; skips what is already there
python3 -I prepare_data.py
python3 -I validate_stations.py   # network (about 50 small requests to the data centres)
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user asked for "whole East Africa, no need only Somalia" and for Natural Earth "so Somaliland is visible but don't make it super highlight". The first draft of the East Africa version tinted Somalia, Somaliland and South Sudan (the units with no site), coloured their label and put them in the headline; the user asked why those three were highlighted, and the tint, the coloured text and the headline about them were removed (that is v2, with every country named and given its station-years). The user then said there was no need to mention country names (Somaliland, Somalia, Ethiopia, Kenya "and the rest"), as on the Day 12 map, so v3 prints no country or area name and no per-country number; the headline numbers became those of the whole frame, the ISC check line was dropped from the image and the post (it cannot be tied to areas that are not named; it stays in this README), and the freed room went to a larger map. Somaliland is visible only through Natural Earth's lines.

The wider box brought in a fifth data centre (IPGP), so `fetch_stations.py` was patched for the box and two ISC boxes, and the validation, preparation and map scripts were rewritten for eleven units (version 1's scripts treated Somalia and Somaliland as one unit). One run of `validate_stations.py` took 27 minutes of wall-clock time at almost no CPU time (a data centre was slow to answer; the other runs took about 40 seconds).
