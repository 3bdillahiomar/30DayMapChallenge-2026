# The seismometers around Somalia

Day 24: Network | #30DayMapChallenge 2026 | Version 1

Theme text (30daymapchallenge.com, read 2026-11-18): "Route network, transit network, human network or something completely different." Here the network is the network of seismographs.

## What this is

The 2,497 seismograph sites (a station code at one place) that four open data centres list in the box 30 to 62 E, 5 S to 24 N: EarthScope (IRIS DMC), GEOFON (GFZ Potsdam), EPOS-France (RESIF) and Raspberry Shake. One dot for each site, sized by the years it was listed as listening; terracotta if it was listed as operating on 2026-11-18 (31 sites), teal if its listing has ended. **None of the sites is inside Somalia** (Natural Earth's polygons SOM and SOL together), and the International Seismological Centre's registry, checked for a box that holds Somalia, lists none either. Somalia is tinted on the map. Rings round Hargeisa mark the nearest site ever listed (187 km) and the nearest listed as operating (256 km).

Nothing is estimated. The user gave no idea for the day, so the topic is my choice (see the process note); it follows Day 20, where Hargeisa looked "quiet" on the earthquake map, by asking who is listening. The package makes no claim about how well earthquakes in Somalia can be recorded or located, only about where the listed instruments are.

## What the map shows

- Nearest sites to Hargeisa (9.5600 N, 44.0653 E, Natural Earth's point), ever listed:

| Site | Country | km | First listed | Last listed | Years | Data centre |
|---|---|---|---|---|---|---|
| ZF.BOBE | ETH | 187.2 | 2009-02-22 | 2009-10-06 | 0.62 | irisdmc |
| ZF.HYNE | ETH | 217.7 | 2007-10-26 | 2009-10-05 | 1.94 | irisdmc |
| YR.ALE | ETH | 223.2 | 2000-03-24 | 2002-11-07 | 2.63 | eposfr |
| 7C.ATA2 | DJI | 230.8 | 2010-11-19 | 2011-03-27 | 0.35 | eposfr |
| 7C.ARTA | DJI | 256.0 | 2010-11-30 | 2011-03-27 | 0.32 | eposfr |
| G.ATD | DJI | 256.4 | 1993-07-07 | open | 33.37 | eposfr, irisdmc |

  Listed as operating: G.ATD (256 km), AF.ANKE (474 km), AF.DESE (515 km), AM.R6957#2 (546 km), GE.DAMY (558 km). The nearest, G.ATD (Arta Cave, Djibouti, listed since 1993), is followed by AF.ANKE at 474 km.
- Nearest to Mogadishu: ever listed, AM.RE2F2 (ETH, 522 km; 2021-02-28 to 2021-11-10), AM.REB73 (sea, 656 km; 2022-10-28 to 2022-11-09), 6R.MOYE (ETH, 721 km; 2019-01-23 to 2019-11-07); listed as operating, GE.KIBK (KEN, 951 km), IU.KMBO (KEN, 969 km), GE.KMBO (KEN, 969 km).
- For every point of a 0.1 degree grid inside Somalia (5,212 points, weighted by the cosine of the latitude), the distance to the nearest site: ever listed, minimum 5.1 km, median 345.0 km, 90th percentile 487.0 km, maximum 627.6 km; 85.4 per cent of the country is more than 200 km from any, 63.0 per cent more than 300 km, 7.7 per cent more than 500 km. Listed as operating: minimum 44.9 km, median 643.9 km, 90th percentile 879.8 km, maximum 1012.6 km; 94.1 per cent more than 300 km, 75.5 per cent more than 500 km.
- By country (in the frame; Tanzania only north of 5 S). Station-years are the years each site was listed as listening, added up:

| Country | Sites | Listened 1 year or more | Under 1 year | Station-years | Listed as operating | First year listed |
|---|---|---|---|---|---|---|
| Ethiopia | 474 | 261 | 213 | 648.1 | 8 | 1994 |
| Kenya | 1469 | 61 | 1408 | 235.7 | 8 | 1995 |
| United Republic of Tanzania | 146 | 89 | 57 | 195.5 | 4 | 1994 |
| Uganda | 83 | 64 | 19 | 165.1 | 2 | 1999 |
| Oman | 147 | 61 | 86 | 130.6 | 2 | 2003 |
| Yemen | 85 | 28 | 57 | 116.7 | 2 | 1999 |
| Djibouti | 34 | 24 | 10 | 71.0 | 1 | 1985 |
| Seychelles | 25 | 3 | 22 | 51.9 | 1 | 1980 |
| Saudi Arabia | 12 | 9 | 3 | 47.0 | 2 | 1995 |
| Rwanda | 5 | 1 | 4 | 18.3 | 1 | 2008 |
| Eritrea | 15 | 13 | 2 | 16.3 | 0 | 2011 |
| sea | 2 | 0 | 2 | 0.0 | 0 | 2022 |
| Somalia | 0 | 0 | 0 | 0.0 | 0 |  |

- Counts of sites mislead: 1,883 of the 2,497 sites (75.4 per cent) listened for under a year and 1,420 for under a week. 1,401 of Kenya's 1,469 sites belong to one network (9B) with a median of 2.36 days of listening each; that is why the map sizes dots by years and labels countries by station-years.
- 43 sites are Raspberry Shake citizen stations (12 listed as operating); their positions are rounded to 0.1 degree. Sudan and South Sudan have no site inside the frame in these catalogues.

## Sources used

- EarthScope's FDSN federator (`https://service.iris.edu/irisws/fedcatalog/1/query`, `format=request`, `net=* sta=*`, the box above): it names the data centres that hold stations in the box (IRISDMC, GEOFON, EPOSFR, RASPISHAKE) and gives one request line for each station. Then each centre's own FDSN station service (`level=station`, `format=text`): irisdmc 2,246 epoch lines, geofon 164 epoch lines, eposfr 99 epoch lines, raspishake 105 epoch lines; 58 lines of network SY (synthetic stations that duplicate real ones) are left out. `fetch_stations.py` makes the requests; every answer sits in its own directory in `downloads/` with the URL and the time of the request.
- The International Seismological Centre's International Registry of Seismograph Stations, search form `https://www.isc.ac.uk/cgi-bin/stations_iscb` (`stnsearch=RECT`, 2 S to 12.5 N, 40.5 to 52 E): 68 rows (65 station codes), all between 40.5 and 43.3 E and 7.1 and 12.5 N (Ethiopia and Djibouti); none inside Somalia; the nearest is 4.9 km from a point of Somalia. HTML saved as received; used only as a check.
- Natural Earth 1:50m land, 1:10m countries and land boundary lines, 1:10m populated places (copies of the files of Days 7, 12 and 22; SHA-256 asserted). Public domain; "Made with Natural Earth." (terms read 2026-11-18). The line between Somalia and Somaliland is not drawn, and no name for the second appears on the image, because the catalogues and the statement concern Somalia as a whole.
- Credit and terms, read 2026-11-18: **EarthScope** How to Cite (acknowledge EarthScope Consortium and sponsors; example language "Data were accessed from the NSF NGF data archive operated by EarthScope Consortium (NSF award 2435260)") and Terms of Service (the clause on non-human visitors concerns the website and asks not to tax its resources beyond what is typical of a human; the web services were used for two list requests and 40 small re-reads). **GEOFON** data citation page (GE network DOI 10.14470/TR560404). **EPOS-France (RESIF)** citation guidelines (each network has a DOI; example G, 10.18715/GEOSCOPE.G). **Raspberry Shake** license page (attribution "Data powered by Raspberry Shake, S.A., a citizen-science project ... DOI: https://doi.org/10.7914/SN/AM"; waveform data are not used or redistributed). **ISC** citing page (International Seismological Centre (2026), International Seismograph Station Registry (IR), https://doi.org/10.31905/EL3FQQ40). The image carries these credits. Not read: the licences of the individual networks in the FDSN registry, and the DOIs of the temporary networks (7C, XF, YP, YR, ZS and others).
- No other data are used. No login was used.

## Method

- `prepare_data.py` reads the four station lists; drops network SY; makes a SITE of the epochs of one station code that lie within 0.05 degrees of each other (a code that moved farther makes two sites); takes the years a site listened as the union of its epochs, an open epoch or an end later than the day of the download running to 2026-11-18; calls a site listed as operating if one epoch is open; gives each site the country of the Natural Earth polygon that holds it (16 sites outside every polygon got the nearest country within 60 km; 2 stay "sea", both Raspberry Shakes: 1 day in 2023 in the Arabian Sea, 12 days in 2022 at 3.5 N, 51.1 E); rounds Raspberry Shake positions to 0.1 degree in the tables; measures great-circle distances (sphere, 6,371 km) from Hargeisa and Mogadishu; computes the distance from each grid point of Somalia to the nearest site; reads the ISC table; and projects land, borders, the outline of Somalia and the sites.
- `make_map.py` draws it in an equirectangular projection with true scale at 9.5 N (x = R cos 9.5 N (lon - 46 E), y = R lat). That projection was chosen so that the box that was asked for is exactly the frame: no corner of the map lies outside the area that was queried.

## Contents

- `fetch_stations.py` (network; never fetches a directory twice), `prepare_data.py`, `validate_stations.py` (network, for the re-reads), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the large PNG), `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day24_Seismic_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Seismic_Network_Day24_Network_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px); `Seismic_Network_by_Country.csv` (the table above); `Seismic_Network_Key_numbers.json`.
- `data/sites.csv` (one row for each site: network, station, position (Raspberry Shake rounded to 0.1 degree), country, first start, last end, listed as operating, years listened, data centres, site name (not kept for Raspberry Shake); local, not for sharing), `data/countries.csv`, `data/seismic_log.json`, `data/geometry.npz`, `data/validation_log.json`; `downloads/` (the station lists, the federator answer, the ISC page and the Natural Earth files; local, not redistributed).
- Posting copies: `../seismic_network_linkedin maps/` (600 dpi PNG and the post text) and `../seismic_network_facebook maps/` (JPEG).

## Interpretation limits

- "Listed" means listed in the four catalogues (and, for a box that holds Somalia, the ISC registry). Instruments that are not registered or shared would not appear, and no institution in Somalia was asked whether it runs any.
- A station list says where and when a station was registered, not whether it recorded or whether its data can be had. "Listed as operating" means that an epoch has no end date; it can be out of date.
- Two sites lie within 5 km of Somalia's border: 7C.ATA2 (Djibouti, four months in 2010 and 2011) and a Raspberry Shake in Ethiopia (eight months in 2021). That is within the accuracy of the 1:10m border line, so the exact statement is "none that Natural Earth places inside Somalia".
- The box is 30 to 62 E, 5 S to 24 N. Sudan and South Sudan reach west of it, so "none listed" for them means none inside the frame, and the ISC registry was not checked for them.
- Station-years add up listening time and say nothing about data quality, instrument type or whether the site was on land, at sea or on a volcano.
- Distances are great-circle distances on a sphere; against WGS 84 geodesics they differ by at most 0.513 per cent for the sites checked.

## Checks

Done (`data/validation_log.json`, 2026-11-18T12:29:19Z):

- The SHA-256 of every source file is asserted; every position lies in the box asked for; no site lies in two countries (asserted).
- The federator's own list of stations and the four station lists name the same station codes (0 codes in the federator and not in a centre's list, 0 in the lists and not in the federator).
- 40 sites drawn at random (seed 24) were asked for again from their own data centre by network and station code: 40 answered, 0 differences in position, start or end.
- Which sites lie inside Somalia was found again with ray casting instead of matplotlib's point-in-polygon: 0; the countries of all sites inside a polygon are the same by both methods.
- PROJ's own `eqc` (gdaltransform, same sphere, true scale at 9.5 N) equals the projection written out in the scripts at 5,497 places and at every site within 0.0 m. On Day 22 the equivalent check first failed because numpy floats were written as `np.float64(...)`; this script converts them first.
- The five nearest sites of Hargeisa and of Mogadishu, measured again as WGS 84 geodesics: largest difference 0.513 per cent from the sphere (test: below 0.6).
- Somalia's distances recomputed on a grid of 0.05 degrees and on a shifted grid of 0.1 degrees: medians 345.5 and 345.4 km against 345.0 km (ever listed), 643.1 and 643.0 km against 643.9 km (listed as operating).
- The sites, station-years, sites listed as operating and sites under a year recomputed from `data/sites.csv` equal the log; the ISC table read again with a second method gives 68 rows and none inside Somalia.
- The distance from every site near Somalia (at the positions the data centres list) to Somalia's boundary, with the boundary cut into steps of 0.005 degrees: exactly 2 sites lie within 5 km (7C.ATA2 at 1.46 km, AM.RE2F2 at 3.41 km); the third is 20.91 km away (ZF.BOBE).
- `make_map.py` asserts that the titles fit the page, that every text lies inside the page margins, that every label lies inside the frame and no two labels overlap, that the sources band fits, and that the hard-coded phrases (Arta in Djibouti since 1993; Kenya for Mogadishu) match the data. The first render stopped on a note line that ran off the page and on the "SOUTH SUDAN" label outside the frame; a visual check then found the Kenya and Tanzania labels straddling their borders (the check does not test that), and they were moved.
- Two consecutive runs of `make_map.py` gave byte-identical PNG, CSV and JSON at 300 dpi and again at 600 dpi; the tables are the same at both resolutions; `prepare_data.py` run twice gave identical files. The posting copies are byte-identical to the package outputs.
- The whole 300 dpi PNG was looked at in several versions; crops of the 600 dpi PNG (the Horn with the rings; Kenya, Uganda and South Sudan; the scale bar and the Seychelles) and of the 300 dpi PNG (the bottom of the page) were looked at; the final Facebook JPEG was opened.
- The numbers in the post (2,497; 648, 236 and 165 station-years; 187, 256 and 951 km; 7 months in 2009; 345 and 644 km; 75 per cent; 1,401 of 1,469; 5 km) were recomputed from the tables.

Not done:

- Whether any institution in Somalia or Somaliland runs seismometers that are not in these catalogues; whether the stations listed as operating stream data today; the licences of the individual networks and the DOIs of the temporary networks; the ISC registry for Sudan, South Sudan and the rest of the box; how the image displays on LinkedIn and Facebook.

## Reproduce

```bash
python3 -I fetch_stations.py      # network; skips what is already there
python3 -I prepare_data.py
python3 -I validate_stations.py   # network (40 small requests to the data centres)
python3 -I make_map.py
MAP_DPI=600 python3 -I make_map.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The user said "go ahead for day 24" without an idea. I looked for a recorded network. The research co-authorship network of Somali universities (OpenAlex) is open, but without an API key the daily budget is shared and a key needs the user's email address, which I did not send. I did not test flight or shipping route data. The seismograph network follows Day 20. A first check of EarthScope alone showed no station in Somalia; Raspberry Shake, GEOFON, EPOS-France and the ISC registry were then added to make sure that was not an artefact of one catalogue (one Raspberry Shake in the Ethiopian Somali Region turned out to lie within about 5 km of the border). A raw count of stations would have put Kenya first with 1,469 sites, mostly one network that listened for two days at a time, which is why station-years became the measure.
