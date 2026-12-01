"""Writes the front-page README.md of the repository from film_30_days/manifest.csv (the map of each day), the package folders and a short neutral description of each day.   ../.venv/bin/python -I make_readme.py
The README names no city or country in its own text. The core stack of each day is found by reading the imports and tool calls of the scripts of its package."""
import csv, os, re, urllib.parse
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; os.chdir(ROOT); q = lambda p: urllib.parse.quote(p)
DESC = {1: 'Schools as points, public and private, with the densest cells enlarged', 2: 'Every OpenStreetMap road of a city, drawn as lines', 3: 'Building footprints as polygons, with the densest squares enlarged', 4: 'How a city connects, as clusters', 5: 'What can be seen from a hill: a viewshed on a Copernicus elevation model', 6: 'A plan of a coastal town in the style of an old survey',
        7: 'How fast the sea floor falls away from the shore (NOAA bathymetry)', 8: 'An imagined metro for a city that has none', 9: 'Where does the city end? Built land seen from its centre outwards', 10: 'A map of the series, made only by describing it in words', 11: 'Road and rail noise of a big city', 12: 'Wind power density from the Global Wind Atlas',
        13: 'Where two rivers begin: a drainage network', 14: 'The same place at scales from 1:1,000,000 down to one to one', 15: 'The sea floor seen from below (ETOPO 2022)', 16: 'Who mapped the big cities: OpenStreetMap contributors per city', 17: 'A region at night, from NASA VIIRS night pictures', 18: 'Where the sea floor has been measured (GEBCO type-identifier grid)',
        19: 'Where frankincense and myrrh trees have been recorded (GBIF)', 20: 'Earthquakes 1973 to 2025 in 50 km equal-area hexagons (USGS)', 21: 'When roads were added to OpenStreetMap: bursts of mapping', 22: 'The world measured from one point: an azimuthal equidistant projection', 23: 'How salty the sea is (NOAA World Ocean Atlas)', 24: 'Communication towers as OpenStreetMap has them',
        25: 'A map made only of dots: Wikipedia articles with coordinates', 26: 'Where inland water was seen more or less often (JRC Global Surface Water)', 27: 'A 3D relief from the sea to the highlands, made in R with rayshader (Copernicus DEM)', 28: 'How hot the ground gets: NASA MODIS land surface temperature', 29: 'One reservoir in 20 Sentinel-2 pictures, one a month, and how often each pixel was water',
        30: 'How many times must a pen leave the paper to draw every street? An Euler count (OpenStreetMap)'}
rows = list(csv.DictReader(open('film_30_days/manifest.csv', newline='', encoding='utf-8'))); assert len(rows) == 30
for r in rows: r['file'] = r['repo_file']; r['title'] = r['repo_title'] or r['title']          # the repository shows no map that uses an imagery basemap
NSHOWN = sum(1 for r in rows if r['file'])
def package(r):
    stem = os.path.basename(r['file']).replace('_facebook.jpg', ''); folder = r['file'].split('/')[0]
    for dp, dn, fn in os.walk(folder):
        if 'outputs' in dp.split(os.sep) and any(f.startswith(stem) and f.endswith(('.png', '.jpg')) for f in fn): return dp.rsplit(os.sep, 1)[0]
    return folder
def stack(pkg):
    txt = ''; has_r = False
    for f in sorted(os.listdir(pkg)):
        if f.endswith('.py'): txt += open(os.path.join(pkg, f), encoding='utf-8', errors='ignore').read().lower()
        if f.endswith('.r'): has_r = True; txt += open(os.path.join(pkg, f), encoding='utf-8', errors='ignore').read().lower()
    out = []
    for key, name in (('numpy', 'numpy'), ('matplotlib', 'matplotlib'), ('from pil', 'Pillow'), ('import pandas', 'pandas'), ('imageio', 'imageio-ffmpeg')):
        if key in txt: out.append(name)
    if re.search(r'gdal|ogr2ogr|gdaltransform|gdalwarp', txt): out.append('GDAL')
    if has_r or 'rayshader' in txt: out.append('R, rayshader' if 'rayshader' in txt else 'R')
    if 'qgis' in txt or 'qgis' in pkg.lower(): out.append('QGIS')
    return ', '.join(f'`{s}`' for s in out[:5]) or '`Python`'
lines = ['| Day | Theme | Map | Core stack | Code |', '| :-- | :-- | :-- | :-- | :-- |']
for r in rows:
    d = int(r['day']); pkg = package(r) if r['file'] else {1: '01_points/day1_school_map', 14: '14_borgesian_map/Hargeisa_One_To_One_Package'}[d]
    cell = f'<a href=\"{q(r["file"])}\"><img src=\"{q(r["file"])}\" width=\"150\" alt=\"{r["title"]}\"></a><br>**{r["title"]}**<br>{DESC[d]}' if r['file'] else f'*Not shown here: the map uses an imagery basemap.*<br>**{r["title"]}**<br>{DESC[d]}'
    lines.append(f"| **{d:02d}** | **{r['theme']}** | {cell} | {stack(pkg)} | [`{pkg}`](./{q(pkg)}) |")
text = f"""<div align="center">
  <h1>#30DayMapChallenge 2026</h1>
  <p><strong>30 days in the world of maps and geospatial data</strong></p>
  <p>Scripted, checked and reproducible maps: every map is built by code that validates its inputs and recomputes the numbers it prints.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.14" />
    <img src="https://img.shields.io/badge/numpy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="numpy" />
    <img src="https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge&logo=python&logoColor=white" alt="Matplotlib" />
    <img src="https://img.shields.io/badge/GDAL-4CAF50?style=for-the-badge" alt="GDAL" />
    <img src="https://img.shields.io/badge/R-rayshader-276DC3?style=for-the-badge&logo=r&logoColor=white" alt="R rayshader" />
    <img src="https://img.shields.io/badge/QGIS-589632?style=for-the-badge&logo=qgis&logoColor=white" alt="QGIS" />
  </p>
</div>

---

## Overview

One map a day for the 30 days of the #30DayMapChallenge in November 2026. The maps combine open data (OpenStreetMap, Copernicus Sentinel-2 and elevation data, NASA, NOAA, USGS, GEBCO, GBIF, Natural Earth and others) with careful, reproducible cartography: viewsheds, bathymetry, remote sensing, network analysis, a 3D relief, a film, and a puzzle from pen and paper.

![The maps of the 30 days](overview/Overview.png)

![The 30 days in one film](film_30_days/repo_version/Map_Challenge_2026_Repo.gif)

The film in full: [film_30_days/repo_version/Map_Challenge_2026_Repo.mp4](film_30_days/repo_version/Map_Challenge_2026_Repo.mp4) (50 s, silent) and [with a small original piano piece](film_30_days/repo_version/Map_Challenge_2026_Repo_piano.mp4) (made from scratch; no sample, no recording, nothing to license).

**{NSHOWN} of the 30 maps are shown here.** Day 1 and Day 14 use an imagery basemap and are not included (their code is); Day 3 and Day 10 show a substitute map without one. The overview and the film follow the same rule.

---

## Tech stack

* **Rendering and analysis:** `numpy`, `matplotlib`, `Pillow`, with `imageio-ffmpeg` for films
* **Raster and vector tools:** the GDAL and PROJ command-line tools (`gdal_translate`, `gdalwarp`, `ogr2ogr`, `gdaltransform`, `invgeod`)
* **3D relief:** R with `rayshader`, and QGIS (Day 27)
* **Data access:** public archives and APIs with no login (Earth Search for Sentinel-2, OSM Overpass and ohsome, USGS, NOAA, GBIF, JRC); each package records what was fetched, when, and its SHA-256

---

## Challenge index

{chr(10).join(lines)}

Where a day has several maps, the table shows the one used in the film (see `film_30_days/manifest.csv`); the other maps are in the same day folder, except those that use an imagery basemap.

---

## How each package is organised

`fetch_*.py` (network, with a generic client name) &rarr; `prepare_*.py` &rarr; `validate_*.py` (independent checks; the map refuses to draw unless they passed) &rarr; `make_map.py` (the layout is asserted: texts inside their boxes, no overlaps) &rarr; `check_post_numbers.py` (every number of the post recomputed) &rarr; `package_outputs.py` &rarr; `repro_test.py` (a second run gives byte-identical files) &rarr; `write_metadata.py` (`SOURCE_METADATA.json`: checksums, results, limits). Each package also has a `README.md` that says what the map shows, the numbers, the checks, the limits and the sources.

* `*facebook maps/` hold the posted images, `*linkedin maps/` the post texts.
* `film_30_days/`: the film (`repo_version/`), the piano music and the scripts that make them. `overview/`: the figure above and the script of this README.

---

## What is not here

Maps that use an imagery basemap (Days 1, 3, 10 and 14), and anything made from them; downloaded source data, film frames, the Python and R environments, raw and large data files, and the 600 and 1200 dpi PNGs are left out to keep the repository small. Each package's `README.md` says where its data came from and how to fetch it again; sources and credits are also printed on each map. Licences differ by source (for example OpenStreetMap contributors, ODbL; Copernicus Sentinel and DEM data; Natural Earth, public domain): check them before reusing a dataset.

---

## Getting started

1. **Set up Python:**
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Install GDAL** (command-line tools), for example `brew install gdal`. Day 27 also needs R with `rayshader` (see its package README).
3. **Run a package** (every package README lists its steps; most use `python -I`):
   ```bash
   cd <day folder>/<package>
   python -I fetch_*.py        # only where data must be downloaded
   python -I prepare_*.py && python -I validate_*.py && python -I make_map.py
   ```

---

## Licence

The code is released under the [MIT licence](./LICENSE). The maps, data and credits keep the licences of their sources (see "What is not here" and the credits on each map); the MIT licence does not change them.

<div align="center">
  <p><strong>Author:</strong> 3bdillahiomar</p>
</div>
"""
(ROOT / 'README.md').write_text(text, encoding='utf-8'); print('README.md written,', len(text.split()), 'words')
