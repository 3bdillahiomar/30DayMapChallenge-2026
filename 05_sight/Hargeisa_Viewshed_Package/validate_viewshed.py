"""Independent check of the gdal_viewshed rasters for the Hargeisa (Naasa Hablood) map, and a check of how close the OSM summit point is to the DEM's highest cell.

For random cells in the DEM window, decide visibility with a separate line-of-sight test written here (bilinear terrain along the
straight line, earth curvature and refraction applied the way gdal_viewshed's -cc option does, observer at the OSM point) and compare
with the gdal_viewshed result for the same cell. Also checks that the observer cell is visible and that the viewsheds are nested, and reports how far the OSM point is from the highest DEM cell within 500 m.

Reads data/ (made by prepare_data.py). Writes outputs/Hargeisa_Viewshed_Validation.json and prints a summary. No network.
Needs only numpy.
"""
import csv, json, math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'outputs'
OUT.mkdir(exist_ok=True)
R_EARTH, HEIGHTS, SEED, N_CELLS = 6378137.0, (2, 20, 100), 20261105, 600
d = np.load(DATA / 'dem_utm38n_30m.npz'); dem = d['dem'].astype(float); X0, Y0, PX = float(d['x0']), float(d['y0']), float(d['px'])
vs = np.load(DATA / 'viewshed.npz'); OX, OY, TZ, CC = float(vs['ox']), float(vs['oy']), float(vs['tz']), float(vs['cc'])
V = {2: vs['v2'] == 255, 20: vs['v20'] == 255, 100: vs['v100'] == 255}
nrow, ncol = dem.shape
peaks = list(csv.DictReader(open(DATA / 'osm_peaks.csv', encoding='utf-8')))


def bilinear(x, y):
    u, v = (x - X0) / PX - 0.5, (Y0 - y) / PX - 0.5
    j0, i0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - j0, v - i0
    return dem[i0, j0] * (1 - fu) * (1 - fv) + dem[i0, j0 + 1] * fu * (1 - fv) + dem[i0 + 1, j0] * (1 - fu) * fv + dem[i0 + 1, j0 + 1] * fu * fv


oi, oj = int((Y0 - OY) / PX), int((OX - X0) / PX)
z_obs0 = dem[oi, oj]


def visible(i, j, h):
    tx, ty = X0 + (j + 0.5) * PX, Y0 - (i + 0.5) * PX
    D = math.hypot(tx - OX, ty - OY)
    n = max(int(D / (PX / 2)), 4)
    s = np.linspace(0, D, n)
    terr = bilinear(OX + (tx - OX) * s / D, OY + (ty - OY) * s / D) - CC * s ** 2 / (2 * R_EARTH)
    zo = z_obs0 + h
    zt = dem[i, j] - CC * D ** 2 / (2 * R_EARTH) + TZ
    line = zo + (zt - zo) * s / D
    return not (terr[1:-1] > line[1:-1]).any()


rng = np.random.default_rng(SEED)
res = {}
for h in HEIGHTS:
    ii = rng.integers(2, nrow - 2, N_CELLS); jj = rng.integers(2, ncol - 2, N_CELLS)
    keep = np.hypot(X0 + (jj + 0.5) * PX - OX, Y0 - (ii + 0.5) * PX - OY) > 500
    ii, jj = ii[keep], jj[keep]
    mine = np.array([visible(i, j, h) for i, j in zip(ii, jj)])
    gdal = V[h][ii, jj]
    agree = float((mine == gdal).mean())
    res[str(h)] = dict(cells=int(len(ii)), agreement=round(agree, 4), gdal_visible_share=round(float(gdal.mean()), 3), own_visible_share=round(float(mine.mean()), 3),
                       disagreements=int((mine != gdal).sum()), own_visible_gdal_hidden=int((mine & ~gdal).sum()), own_hidden_gdal_visible=int((~mine & gdal).sum()))
    print(f'observer {h:3d} m: {len(ii)} random cells, agreement {100 * agree:.1f}% (gdal sees {100 * gdal.mean():.0f}%, own test {100 * mine.mean():.0f}%; '
          f'own-visible/gdal-hidden {res[str(h)]["own_visible_gdal_hidden"]}, own-hidden/gdal-visible {res[str(h)]["own_hidden_gdal_visible"]})')
    assert agree > 0.93, f'viewshed and independent line-of-sight disagree too much at {h} m'

r5 = int(500 / PX)
win = dem[oi - r5:oi + r5 + 1, oj - r5:oj + r5 + 1]
wi, wj = np.unravel_index(np.argmax(win), win.shape)
mx, my = X0 + (oj - r5 + wj + 0.5) * PX, Y0 - (oi - r5 + wi + 0.5) * PX
dist_max = math.hypot(mx - OX, my - OY)
imax = np.unravel_index(np.argmax(dem), dem.shape)
checks = dict(observer_cell_visible={str(h): bool(V[h][oi, oj]) for h in HEIGHTS},
              nested=bool((V[2] <= V[20]).all() and (V[20] <= V[100]).all()),
              dem_at_the_osm_point_m=round(float(z_obs0), 1), highest_dem_cell_within_500_m_m=round(float(win.max()), 1), highest_cell_distance_from_osm_point_m=round(dist_max),
              dem_window_highest_m=round(float(dem.max()), 1), dem_window_km=[round(ncol * PX / 1000), round(nrow * PX / 1000)])
assert dist_max < 500, 'the OSM point is not near a local DEM maximum'
print('checks:', checks)
(OUT / 'Hargeisa_Viewshed_Validation.json').write_text(json.dumps(dict(random_cells=res, seed=SEED, checks=checks), indent=2), encoding='utf-8')
