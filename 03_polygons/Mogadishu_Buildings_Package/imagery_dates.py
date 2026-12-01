"""Which Esri imagery sources (and dates) lie under the building footprints? Writes two files in data/:

  esri_imagery_dates_under_footprints.csv  one row per imagery source polygon in the map window, with the number of footprints
                                           whose centre lies inside it (a footprint under overlapping polygons counts in each)
  esri_imagery_dates_summary.json          footprints per source year (and under no polygon), and the date range under footprints

Why it exists: fetch_esri_imagery.py logs the 60 cm metadata layer (10), which lists only the 2021-2024 sources and is the layer
for the 1 km insets. The 9 m per pixel map window is drawn at about 1:34,000, where Esri's metadata layers (11 to 15 all gave the
same 43 polygons when checked) also include 2010 and 2025-2026 sources. This script reads layer 14 with geometry and counts
footprints under each polygon, so the map's credit line can state the dates under the city.

The imagery polygons are source footprints, not a statement of which source Esri draws where polygons overlap. Uses the network
(one metadata query). Run after fetch_esri_imagery.py. Needs numpy and matplotlib.
"""
import csv, json, urllib.parse, urllib.request
import numpy as np
from matplotlib.path import Path as MPath
import common as c

SERVICE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
LAYER = 14
HEADERS = {'User-Agent': 'Mozilla/5.0 (30DayMapChallenge personal map; contact: project owner)'}

fp = c.load_footprints()
V = c.VIEW
q = dict(geometry=','.join(f'{v:.3f}' for v in (V[0], V[2], V[1], V[3])), geometryType='esriGeometryEnvelope', inSR=c.CRS_EPSG,
         outSR=c.CRS_EPSG, spatialRel='esriSpatialRelIntersects', outFields='NICE_NAME,SRC_DATE,SRC_RES', returnGeometry='true', f='json')
d = json.loads(urllib.request.urlopen(urllib.request.Request(f'{SERVICE}/{LAYER}/query?' + urllib.parse.urlencode(q), headers=HEADERS),
                                      timeout=180).read())
assert not d.get('exceededTransferLimit'), 'more polygons than the service returned in one query'
rows, by_year = [], {}
under_any = np.zeros(fp.n, bool)
for a in d['features']:
    at = a['attributes']
    inside = np.zeros(fp.n, bool)
    allr = []
    for ring in a['geometry']['rings']:
        r = np.asarray(ring, float)
        allr.append(r)
        idx = np.flatnonzero((fp.cx >= r[:, 0].min()) & (fp.cx <= r[:, 0].max()) & (fp.cy >= r[:, 1].min()) & (fp.cy <= r[:, 1].max()))
        if len(idx):
            inside[idx] |= MPath(r).contains_points(np.c_[fp.cx[idx], fp.cy[idx]])
    allr = np.vstack(allr)
    year = str(at['SRC_DATE'])[:4] if at['SRC_DATE'] else 'undated'
    by_year.setdefault(year, np.zeros(fp.n, bool))
    by_year[year] |= inside
    under_any |= inside
    rows.append([at['SRC_DATE'], at['NICE_NAME'], at['SRC_RES'], int(inside.sum()), *[f'{v:.0f}' for v in (*allr.min(0), *allr.max(0))]])
rows.sort(key=lambda r: (r[0] is None, r[0], -r[3]))
with open(c.DATA / 'esri_imagery_dates_under_footprints.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['source_date', 'name', 'source_res_m', 'footprints_under', 'bbox_e_min_m', 'bbox_n_min_m', 'bbox_e_max_m', 'bbox_n_max_m'])
    w.writerows(rows)
with_fp = [r[0] for r in rows if r[3] > 0 and r[0]]
summary = dict(layer=LAYER, polygons=len(rows), polygons_with_footprints=sum(r[3] > 0 for r in rows),
               footprints=fp.n, footprints_under_no_polygon=int((~under_any).sum()),
               footprints_under_a_polygon_of_year={y: int(m.sum()) for y, m in sorted(by_year.items())},
               first_source_date_under_footprints=min(with_fp), last_source_date_under_footprints=max(with_fp),
               first_year=str(min(with_fp))[:4], last_year=str(max(with_fp))[:4])
(c.DATA / 'esri_imagery_dates_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
