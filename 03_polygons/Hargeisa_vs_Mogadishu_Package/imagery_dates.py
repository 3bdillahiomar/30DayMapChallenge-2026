"""Which Esri imagery sources (and dates) lie under the building footprints in each panel? Writes two files in data/:

  esri_imagery_dates_under_footprints.csv  one row per imagery source polygon and city, with the number of drawn footprints whose
                                           centre lies inside it (a footprint under overlapping polygons counts in each)
  esri_imagery_dates_summary.json          per city: footprints per source year, footprints under no polygon, and the date range under
                                           the footprints

Why it exists: the 60 cm metadata layer (10) that the single-city fetch logs record lists only part of the sources. The panels here
are drawn at about 1:26,000 to 1:34,000, where Esri's metadata layers 13 and 14 (4.8 m and 9.6 m resolution) are the ones for the
scale; this script queries both with geometry, checks that they list the same polygons, and counts footprints under each polygon,
so the map's credit line can state the dates under each city.

The polygons are source footprints, not a statement of which source Esri draws where polygons overlap. Uses the network (two metadata
queries per city). Run after fetch_esri_imagery.py. Needs numpy and matplotlib.
"""
import csv, json, urllib.parse, urllib.request
import numpy as np
from matplotlib.path import Path as MPath
import common as c

SERVICE = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
LAYERS = (13, 14)
HEADERS = {'User-Agent': 'Mozilla/5.0 (30DayMapChallenge personal map; contact: project owner)'}


def query(layer, xlim, ylim):
    q = dict(geometry=','.join(f'{v:.3f}' for v in (xlim[0], ylim[0], xlim[1], ylim[1])), geometryType='esriGeometryEnvelope',
             inSR=c.CRS_EPSG, outSR=c.CRS_EPSG, spatialRel='esriSpatialRelIntersects', outFields='NICE_NAME,SRC_DATE,SRC_RES',
             returnGeometry='true', f='json')
    d = json.loads(urllib.request.urlopen(urllib.request.Request(f'{SERVICE}/{layer}/query?' + urllib.parse.urlencode(q),
                                                                  headers=HEADERS), timeout=180).read())
    assert not d.get('exceededTransferLimit'), 'more polygons than the service returned in one query'
    return d['features']


rows_out, summary = [], {}
for ct in c.CITIES:
    fp = c.load(c.DATA / ct['file'], ct['n'])
    drawn = (fp.cx >= ct['xlim'][0]) & (fp.cx <= ct['xlim'][1]) & (fp.cy >= ct['ylim'][0]) & (fp.cy <= ct['ylim'][1])
    layer_sets = {}
    for layer in LAYERS:
        feats = query(layer, ct['xlim'], ct['ylim'])
        layer_sets[layer] = sorted((a['attributes']['SRC_DATE'] or 0, a['attributes']['NICE_NAME'], a['attributes']['SRC_RES']) for a in feats)
        if layer != LAYERS[-1]:
            continue
        rows, by_year, under_any = [], {}, np.zeros(fp.n, bool)
        for a in feats:
            at = a['attributes']
            inside = np.zeros(fp.n, bool)
            allr = []
            for ring in a['geometry']['rings']:
                r = np.asarray(ring, float)
                allr.append(r)
                idx = np.flatnonzero(drawn & (fp.cx >= r[:, 0].min()) & (fp.cx <= r[:, 0].max()) & (fp.cy >= r[:, 1].min()) & (fp.cy <= r[:, 1].max()))
                if len(idx):
                    inside[idx] |= MPath(r).contains_points(np.c_[fp.cx[idx], fp.cy[idx]])
            allr = np.vstack(allr)
            year = str(at['SRC_DATE'])[:4] if at['SRC_DATE'] else 'undated'
            by_year.setdefault(year, np.zeros(fp.n, bool))
            by_year[year] |= inside
            under_any |= inside
            rows.append([ct['name'], at['SRC_DATE'], at['NICE_NAME'], at['SRC_RES'], int(inside.sum()), *[f'{v:.0f}' for v in (*allr.min(0), *allr.max(0))]])
        rows.sort(key=lambda r: (r[1] is None, r[1] or 0, -r[4]))
        rows_out += rows
        with_fp = [r[1] for r in rows if r[4] > 0 and r[1]]
        summary[ct['name']] = dict(layer=layer, polygons=len(rows), polygons_with_footprints=sum(r[4] > 0 for r in rows),
                                   footprints_drawn=int(drawn.sum()), footprints_under_no_polygon=int((drawn & ~under_any).sum()),
                                   footprints_under_a_polygon_of_year={y: int(m.sum()) for y, m in sorted(by_year.items())},
                                   first_source_date_under_footprints=min(with_fp), last_source_date_under_footprints=max(with_fp),
                                   first_year=str(min(with_fp))[:4], last_year=str(max(with_fp))[:4])
    same = layer_sets[LAYERS[0]] == layer_sets[LAYERS[1]]
    summary[ct['name']]['layers_13_and_14_list_the_same_polygons'] = same
    print(ct['name'], 'layers 13 and 14 list the same polygons:', same)
with open(c.DATA / 'esri_imagery_dates_under_footprints.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['city', 'source_date', 'name', 'source_res_m', 'footprints_under', 'bbox_e_min_m', 'bbox_n_min_m', 'bbox_e_max_m', 'bbox_n_max_m'])
    w.writerows(rows_out)
(c.DATA / 'esri_imagery_dates_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
