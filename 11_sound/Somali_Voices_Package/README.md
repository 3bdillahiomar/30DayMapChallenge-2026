# Where Somali voices were born

Day 11: Senses: Sound (third map, beside the London noise map and the Mogadishu road-hum estimate) | #30DayMapChallenge 2026

## What this is

A map of recorded facts, not an estimate: the birthplaces of people whom Wikidata describes as singers, musicians, composers, Quran reciters or poets, with Somali or Somaliland citizenship. Each town gets a dot sized by the number of people born there and a list of their names. 62 people have a birthplace with coordinates; 36 were born in a Somali town and are mapped (Mogadishu 9, Hargeisa 7, Barawa 4, then 12 towns with 1 or 2). 19 have at least one sound occupation (singer, musician, composer, singer-songwriter, rapper, record producer, songwriter or reciter) and 17 are poets with none listed. Title, one headline number ("17 of 36"), coastline only, no borders, no country names.

## Source used

- People: Wikidata, queried on 2026-11-11 (`downloads/wikidata/query.rq`, answer in `wikidata_musicians_raw.csv`, request and headers saved). Wikidata structured data is CC0 (from memory of its terms).
- Coastline: OpenStreetMap contributors via the Geofabrik Somalia extract already in the Day 10 water-distance package (ODbL; only ways tagged natural=coastline). Checksums are in `SOURCE_METADATA.json`.
- Decisions about which birthplaces count (towns mapped, countries, states, regions and places abroad left out) are written in the docstring of `prepare_data.py`.

## Contents

- `prepare_data.py` (run with `python -I`; needs numpy and the GDAL command-line tools), `make_map.py` (numpy and matplotlib; `MAP_DPI=600` for the big PNG), `validate_counts.py`, `package_outputs.py`, `write_metadata.py`, `requirements.txt`, `Post_Day11_Voices_LinkedIn.txt`, `SOURCE_METADATA.json`.
- `outputs/Somali_Voices_Day11_Sound_v1.png` (3600 x 4200 px, 300 dpi), `_600dpi.png` (7200 x 8400 px), `_facebook.jpg` (1755 x 2048 px), `Somali_Voices_People.csv` (name, town, class, Wikidata occupations), `Somali_Voices_Key_numbers.json`.
- `data/` (people and coastline as prepared) and `downloads/wikidata/`.
- Posting copies: `../somali_voices_linkedin maps/` (600 dpi PNG and the post text) and `../somali_voices_facebook maps/` (JPEG).
- The sibling folder `../Somali_Radio_Package/` holds the SHDS 2020 report fetched while looking at radio; it is not used by this map.

## Interpretation limits

- This is who has a Wikidata entry, not a count of all Somali singers, musicians or poets; who gets an entry depends on who is written about online.
- The place is the birthplace, not where the person worked or lived.
- Only citizens of Somalia or Somaliland are included; people of Somali origin with another citizenship are not.
- 26 of the 62 are not mapped: 11 with only "Somalia", 4 with only a state or region, 2 with a region whose Wikidata point is not the town, 1 with a plain, 7 born abroad, 1 with no English name.
- "Poet only" means no sound occupation is listed on Wikidata; the person may still sing.
- Occupations, birthplaces and spellings are as Wikidata gives them and were not checked against other sources.

## Check

`validate_counts.py` recounts the people from the raw answer with separate code and agrees with the map on every count. The Wikidata item numbers used in the query were checked against their labels, which caught a wrong item (see the process note).

## Reproduce

```bash
python3 -I prepare_data.py
python3 -I make_map.py            # 300 dpi; two consecutive runs gave byte-identical files (SHA-256 compared)
MAP_DPI=600 python3 -I make_map.py
python3 -I validate_counts.py
python3 -I package_outputs.py
python3 -I write_metadata.py
```

## Process note

The first query used a wrong Wikidata item for the ethnic group "Somali" (Q2086 is the racing driver Alberto Ascari); it matched nothing, so the results were citizens only, but the description would have been wrong. The clause was removed, the query re-run and the answer compared: identical. Two renders were criticised: the Berbera names sat on the coastline, the Garowe block touched it and the leader lines of left-hand blocks ended in empty space; all three were fixed.
