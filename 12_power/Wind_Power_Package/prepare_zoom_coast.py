"""Day 12 (Power), Facebook version zoomed on the Gulf of Aden coast (Zeila to Berbera, with Hargeisa inland): prepare a 250 m equal-area grid of the Global Wind Atlas power density.

Run from anywhere:   python -I prepare_zoom_coast.py        (-I: the downloaded files are untrusted data, so Python ignores the current directory)

Inputs (read only, SHA-256 asserted; the same files as prepare_data.py):
  downloads/global_wind_atlas/SOM_power-density_100m.tif   Global Wind Atlas v3 mean power density at 100 m, W/m2, EPSG:4326, 0.0025 degree cells (about 280 m), Float32, NaN = no data
  ../../09_urban_rural/Built_Land_Package/inputs/ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif   GHS-BUILT-S R2023A 2025 epoch, 100 m: used ONLY as the land mask (a cell is land when it has data)
Tools: gdalwarp and gdaltransform from the GDAL command-line tools on PATH (GDAL 3.13.1 was used), numpy. No network.

Method
  grid     the same Lambert azimuthal equal-area projection as the national map (+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84), 250 m cells, a 350 km by 308 km window centred on 44.45 E, 10.40 N,
           snapped to whole 250 m. The 500 m grid of the national map is too coarse for a zoom, so the Atlas is warped again from its own 0.0025 degree cells.
  wind     bilinear resampling of the native Atlas cells (their size, about 280 m, is close to 250 m, so this neither invents nor hides much detail).
  land     the 100 m GHS-BUILT-S raster by nearest neighbour; outside the country the mask has no data, so the neighbouring countries and the sea stay blank.
  towns    Zeila, Lughaya, Bulhar, Berbera (coastal) and Hargeisa (inland, for orientation). Positions are typed from general knowledge, so each is checked against the land mask here: whether the
           point is on land and how far it is from the coast, and the modelled wind within 10 km of it is tabulated.

Writes data/zoom_coast.npz (pd as float32 with NaN, land as bool, the frame, the town positions) and data/zoom_coast_log.json.
"""
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
DL = ROOT / 'downloads' / 'global_wind_atlas'
LAND = PROJECT / '09_urban_rural' / 'Built_Land_Package' / 'inputs' / 'ghs_built_s_e2025_r2023a_54009_100_v1_0_som.tif'
SHAS = {DL / 'SOM_power-density_100m.tif': 'ca82f6a528b5cf13e7fb53bd93029432ca1e610a68231f0df070efafd7d0962b',
        LAND: 'be15ec872b7c4a50aff3bbb87599156294548b91d74e9f029a13e9e2827f62e5'}
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
PROJ = '+proj=laea +lat_0=6 +lon_0=47 +datum=WGS84 +units=m'
CELL, W_KM, H_KM, CENTRE = 250.0, 350.0, 308.0, (44.45, 10.40)
TOWNS = {'Zeila': (43.4753, 11.3558), 'Lughaya': (43.9333, 10.6833), 'Bulhar': (44.4833, 10.3833), 'Berbera': (45.0131, 10.4395), 'Hargeisa': (44.0606, 9.5656)}
COASTAL = ('Zeila', 'Lughaya', 'Bulhar', 'Berbera')
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p, h in SHAS.items():
    assert sha(p) == h, f'{p.name} is not the file this package was built from'


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, f'{n} (GDAL command-line tools) is needed'
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:2], r.stderr[:400])
    return r


def to_xy(points):
    r = run([tool('gdaltransform'), '-s_srs', '+proj=longlat +datum=WGS84', '-t_srs', PROJ], input='\n'.join(f'{a} {b}' for a, b in points) + '\n')
    return np.array([[float(v) for v in l.split()[:2]] for l in r.stdout.strip().splitlines()])


cx, cy = to_xy([CENTRE])[0]
X0 = round((cx - W_KM * 500) / CELL) * CELL; X1 = X0 + round(W_KM * 1000 / CELL) * CELL
Y0 = round((cy - H_KM * 500) / CELL) * CELL; Y1 = Y0 + round(H_KM * 1000 / CELL) * CELL
NX, NY = int(round((X1 - X0) / CELL)), int(round((Y1 - Y0) / CELL))


def warp(src, dst, resample, ot, srcnodata, dstnodata, s_srs=None):
    cmd = [tool('gdalwarp'), '-q', '-overwrite', '-t_srs', PROJ, '-te', str(X0), str(Y0), str(X1), str(Y1), '-tr', str(CELL), str(CELL), '-r', resample, '-ot', ot,
           '-srcnodata', srcnodata, '-dstnodata', dstnodata, '-of', 'ENVI']
    if s_srs:
        cmd += ['-s_srs', s_srs]
    run(cmd + [str(src), str(dst)])
    dt = {'Float32': '<f4', 'UInt16': '<u2'}[ot]
    hdr = Path(str(dst) + '.hdr')
    if not hdr.exists():
        hdr = Path(str(dst).rsplit('.', 1)[0] + '.hdr')
    h = {a.strip(): b.strip() for a, b in (l.split('=', 1) for l in hdr.read_text().splitlines() if '=' in l)}
    assert int(h['samples']) == NX and int(h['lines']) == NY, h
    return np.fromfile(dst, dtype=dt).reshape(NY, NX)                                              # row 0 = the northern edge


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    pd = warp(DL / 'SOM_power-density_100m.tif', td / 'pd.bin', 'bilinear', 'Float32', 'nan', 'nan', 'EPSG:4326')
    lm = warp(LAND, td / 'land.bin', 'near', 'UInt16', '65535', '65535')
land = lm != 65535
ok = land & np.isfinite(pd)
xy = to_xy(list(TOWNS.values()))
xc = X0 + (np.arange(NX) + 0.5) * CELL; yc = Y1 - (np.arange(NY) + 0.5) * CELL
XX, YY = np.meshgrid(xc, yc)
cell_km2 = CELL * CELL / 1e6
towns_log = {}
for (name, _), (x, y) in zip(TOWNS.items(), xy):
    col, row = int((x - X0) // CELL), int((Y1 - y) // CELL)
    assert 0 <= col < NX and 0 <= row < NY, name
    on_land = bool(ok[row, col])
    near = np.hypot(XX - x, YY - y)
    other = near[(land != land[row, col]) & (near < 40000)]                                        # nearest cell of the opposite kind (sea or neighbouring country for a land point)
    d10 = pd[ok & (near <= 10000)]
    towns_log[name] = {'on_land_with_wind_value': on_land, 'distance_to_nearest_opposite_cell_km': round(float(other.min()) / 1000, 1) if other.size else None,
                       'land_cells_within_10_km': int(d10.size), 'median_w_m2': round(float(np.median(d10)), 0), 'p10_w_m2': round(float(np.percentile(d10, 10)), 0), 'p90_w_m2': round(float(np.percentile(d10, 90)), 0),
                       'share_at_or_above_300_pct': round(100 * float((d10 >= 300).mean()), 1), 'share_at_or_above_600_pct': round(100 * float((d10 >= 600).mean()), 1)}
    if name in COASTAL:
        assert towns_log[name]['distance_to_nearest_opposite_cell_km'] is not None and towns_log[name]['distance_to_nearest_opposite_cell_km'] < 6, (name, towns_log[name])
v = pd[ok]
log = {'inputs_sha256': {p.name: h for p, h in SHAS.items()}, 'projection': PROJ, 'grid': {'x_m': [X0, X1], 'y_m': [Y0, Y1], 'cell_m': CELL, 'size': [NX, NY], 'window_km': [W_KM, H_KM], 'centre_lon_lat': CENTRE},
       'land_cells': int(land.sum()), 'land_km2': round(float(land.sum()) * cell_km2, 1), 'land_cells_with_wind_value': int(ok.sum()), 'land_cells_without_wind_value': int((land & ~ok).sum()),
       'power_density_land_w_m2': {'min': round(float(v.min()), 1), 'median': round(float(np.median(v)), 1), 'p90': round(float(np.percentile(v, 90)), 1), 'max': round(float(v.max()), 1)},
       'towns': towns_log, 'town_positions_lon_lat': {k: list(t) for k, t in TOWNS.items()}}
np.savez_compressed(DATA / 'zoom_coast.npz', pd=pd, land=land, frame=np.array([X0, X1, Y0, Y1, CELL]), towns_xy=xy, towns=np.array(list(TOWNS)))
(DATA / 'zoom_coast_log.json').write_text(json.dumps(log, indent=1) + '\n', encoding='utf-8')
print(json.dumps({k: log[k] for k in ('grid', 'land_km2', 'land_cells_without_wind_value', 'power_density_land_w_m2')}, indent=1))
for k, t in towns_log.items():
    print(f"{k:9s} on land {t['on_land_with_wind_value']!s:5s} coast {t['distance_to_nearest_opposite_cell_km']} km  within 10 km: median {t['median_w_m2']:.0f}, p10 {t['p10_w_m2']:.0f}, p90 {t['p90_w_m2']:.0f}, >=300 {t['share_at_or_above_300_pct']}%, >=600 {t['share_at_or_above_600_pct']}%")
