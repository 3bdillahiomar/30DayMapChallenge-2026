"""Day 12, Wind power in East Africa: four checks of the grid made by prepare_data.py. Writes data/validation_log.json.

Run from anywhere:   python -I validate_wind.py

1. grid against the source   6,000 random land cells (fixed seed): each cell centre is converted back to longitude and latitude and the NATIVE Atlas value there is read from the mosaic of the ten
                             country files; it is compared with the 500 m grid value (an average of the native cells in the cell). Also the share of the sample that falls in the same map class.
2. joins between countries   the ten files are separate downloads, so a wrong unit or version in one of them would show as a jump along a border. For every pair of neighbouring land cells the
                             relative difference is taken; pairs that straddle two Natural Earth units are compared with pairs inside one unit.
3. overlaps                  where two country files both have a value for the same native cell, the values are compared.
4. the Equator               the Somalia file showed a step in the Atlas at latitude 0. Here the native rows between 0.5 N and 0.5 S are averaged over the region's land (Natural Earth units, lakes
                             removed), for the whole region and for each of Somalia, Kenya and Uganda, to see how large the step is and whether it runs through all three. The row median and the means a little north and south
                             of the line show whether the whole south is lower or only a narrow strip is affected.
"""
import hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
BREAKS = [100, 200, 300, 400, 600, 800]
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
GWA = ROOT / 'downloads' / 'global_wind_atlas'
FILES = {'SOM': ROOT.parent / 'Wind_Power_Package' / 'downloads' / 'global_wind_atlas' / 'SOM_power-density_100m.tif'}
FILES.update({c: GWA / c / f'{c}_power-density_100m.tif' for c in ('DJI', 'RWA', 'BDI', 'ERI', 'UGA', 'SSD', 'KEN', 'TZA', 'ETH')})
NEC = ROOT / 'downloads' / 'natural_earth' / 'admin_0_countries' / 'ne_10m_admin_0_countries.zip'
NEL = ROOT / 'downloads' / 'natural_earth' / 'lakes' / 'ne_10m_lakes.zip'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p in list(FILES.values()) + [NEC, NEL]:
    assert sha(p) == log['inputs_sha256'][p.name], p.name


def tool(n):
    p = shutil.which(n, path=env['PATH'])
    assert p, n
    return p


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    assert r.returncode == 0, (cmd[:3], r.stderr[:600])
    return r


def info(p):
    j = json.loads(run([tool('gdalinfo'), '-json', str(p)]).stdout)
    gt = j['geoTransform']; nx, ny = j['size']
    assert abs(gt[1] - 0.0025) < 1e-12 and abs(gt[5] + 0.0025) < 1e-12
    return round((gt[0] - 0.00125) / 0.0025), round((gt[3] - 0.00125) / 0.0025), nx, ny                # column and row numbers on the common lattice (west edge, north edge)


z = np.load(ROOT / 'data' / 'grid.npz'); pd, unit = z['pd'], z['unit']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame']); NY, NX = pd.shape
ok = np.isfinite(pd)
out = {}
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    run([tool('gdalbuildvrt'), '-q', '-srcnodata', 'nan', '-vrtnodata', 'nan', str(td / 'wind.vrt')] + [str(FILES[c]) for c in sorted(FILES)])
    # ---- 1. grid against the native value at the cell centre
    rng = np.random.default_rng(20261112)
    pick = rng.choice(np.nonzero(ok.ravel())[0], 6000, replace=False)
    r, c = np.divmod(pick, NX)
    xm, ym = X0 + (c + 0.5) * CELL, Y1 - (r + 0.5) * CELL
    ll = run([tool('gdaltransform'), '-s_srs', log['projection'], '-t_srs', '+proj=longlat +datum=WGS84'], input='\n'.join(f'{a} {b}' for a, b in zip(xm, ym)) + '\n').stdout.strip().splitlines()
    ll = np.array([[float(v) for v in line.split()[:2]] for line in ll])
    res = run([tool('gdallocationinfo'), '-valonly', '-geoloc', str(td / 'wind.vrt')], input='\n'.join(f'{a:.8f} {b:.8f}' for a, b in ll) + '\n').stdout.split('\n')[:len(ll)]
    nv = np.array([float(v) if v.strip() not in ('', 'nan') else np.nan for v in res]); gv = pd[r, c].astype(np.float64)
    good = np.isfinite(nv)
    rel = np.abs(gv[good] - nv[good]) / nv[good]
    out['grid_against_native'] = {'sample': 6000, 'native_value_available': int(good.sum()), 'relative_difference_median': round(float(np.median(rel)), 4), 'relative_difference_p90': round(float(np.percentile(rel, 90)), 4),
                                  'share_in_same_class_pct': round(100 * float((np.digitize(gv[good], BREAKS) == np.digitize(nv[good], BREAKS)).mean()), 1),
                                  'share_at_or_above_300_pct_grid': round(100 * float((gv[good] >= 300).mean()), 2), 'share_at_or_above_300_pct_native': round(100 * float((nv[good] >= 300).mean()), 2)}
    # ---- 2. joins: neighbouring land cells across two units against neighbours inside one unit
    def pairs(a, b, ua, ub):
        m = np.isfinite(a) & np.isfinite(b)
        d = np.abs(a[m] - b[m]) / np.maximum(np.minimum(a[m], b[m]), 1e-6)
        cross = ua[m] != ub[m]
        return d[cross], d[~cross]
    ce, ie = pairs(pd[:, :-1], pd[:, 1:], unit[:, :-1], unit[:, 1:]); cs, is_ = pairs(pd[:-1, :], pd[1:, :], unit[:-1, :], unit[1:, :])
    cross, inside = np.concatenate([ce, cs]), np.concatenate([ie, is_])
    out['joins_between_units'] = {'pairs_across_two_units': int(cross.size), 'relative_step_median_across': round(float(np.median(cross)), 4), 'relative_step_p90_across': round(float(np.percentile(cross, 90)), 4),
                                  'pairs_inside_one_unit': int(inside.size), 'relative_step_median_inside': round(float(np.median(inside)), 4), 'relative_step_p90_inside': round(float(np.percentile(inside, 90)), 4)}
    # ---- 3. overlaps between country files on the common lattice
    geo = {k: info(p) for k, p in FILES.items()}
    arr = {}
    def load(k):
        if k not in arr:
            run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', str(FILES[k]), str(td / f'{k}.bin')])
            arr[k] = np.fromfile(td / f'{k}.bin', '<f4').reshape(geo[k][3], geo[k][2])
        return arr[k]
    ov = {}
    keys = sorted(FILES)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            ca, ra, na, ma = geo[a]; cb, rb, nb, mb = geo[b]
            c0, c1 = max(ca, cb), min(ca + na, cb + nb); r1, r0 = min(ra, rb), max(ra - ma, rb - mb)      # rows count northwards on the lattice
            if c1 <= c0 or r1 <= r0:
                continue
            A = load(a)[ra - r1:ra - r0, c0 - ca:c1 - ca]; B = load(b)[rb - r1:rb - r0, c0 - cb:c1 - cb]
            m = np.isfinite(A) & np.isfinite(B)
            if m.any():
                d = np.abs(A[m] - B[m])
                ov[f'{a}-{b}'] = {'cells_with_a_value_in_both': int(m.sum()), 'identical': int((d == 0).sum()), 'largest_difference_w_m2': round(float(d.max()), 4)}
    out['overlaps_between_country_files'] = ov if ov else 'no native cell has a value in two files'
    # ---- 4. the Equator: native rows from 0.5 N to 0.5 S over the region's land
    te = ('28.00125', '-0.49875', '46.00125', '0.50125')
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', '-ot', 'Float32', '-projwin', te[0], te[3], te[2], te[1], str(td / 'wind.vrt'), str(td / 'strip.bin')])
    strip = np.fromfile(td / 'strip.bin', '<f4').reshape(400, 7200)
    units = {'SOM': 1, 'KEN': 2, 'UGA': 3}
    case = ' '.join(f"WHEN '{k}' THEN {v}" for k, v in units.items())
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'c.gpkg'), f'/vsizip/{NEC}/ne_10m_admin_0_countries.shp', '-clipsrc', '27', '-2', '47', '2', '-nln', 'countries', '-nlt', 'PROMOTE_TO_MULTI', '-dialect', 'SQLITE',
         '-sql', f"SELECT geometry, CAST(CASE ADM0_A3 {case} ELSE 0 END AS INTEGER) AS idx FROM ne_10m_admin_0_countries WHERE ADM0_A3 IN ('SOM','KEN','UGA')"])
    run([tool('gdal_rasterize'), '-q', '-l', 'countries', '-a', 'idx', '-init', '0', '-ot', 'Byte', '-te', *te, '-tr', '0.0025', '0.0025', '-of', 'GTiff', str(td / 'c.gpkg'), str(td / 'su.tif')])
    run([tool('ogr2ogr'), '-q', '-f', 'GPKG', str(td / 'l.gpkg'), f'/vsizip/{NEL}/ne_10m_lakes.shp', '-clipsrc', '27', '-2', '47', '2', '-nln', 'lakes', '-nlt', 'PROMOTE_TO_MULTI'])
    run([tool('gdal_rasterize'), '-q', '-l', 'lakes', '-burn', '0', str(td / 'l.gpkg'), str(td / 'su.tif')])
    run([tool('gdal_translate'), '-q', '-of', 'ENVI', str(td / 'su.tif'), str(td / 'su.bin')])
    su = np.fromfile(td / 'su.bin', np.uint8).reshape(400, 7200)
    def seam(mask):
        cols = (mask & np.isfinite(strip)).all(axis=0)                                               # columns that are land with a value in every one of the 400 rows
        sub = strip[:, cols].astype(np.float64)
        prof = sub.mean(axis=1); med = np.median(sub, axis=1)                                        # row 200 is centred on latitude 0; rows above it are north
        step = np.abs(np.diff(prof)); j = int(np.argmax(step))
        return {'land_columns_used': int(cols.sum()), 'largest_row_to_row_step_between_lat': [round(0.5 - j * 0.0025, 4), round(0.5 - (j + 1) * 0.0025, 4)],
                'row_mean_north_of_step_w_m2': round(float(prof[j]), 1), 'row_mean_south_of_step_w_m2': round(float(prof[j + 1]), 1), 'step_pct': round(100 * float(prof[j + 1] / prof[j] - 1), 1),
                'median_row_to_row_step_w_m2': round(float(np.median(step)), 3),
                'row_median_north_of_step_w_m2': round(float(med[j]), 1), 'row_median_south_of_step_w_m2': round(float(med[j + 1]), 1),
                'row_mean_0.05_deg_north_w_m2': round(float(prof[180]), 1), 'row_mean_0.02_deg_north_w_m2': round(float(prof[192]), 1), 'row_mean_0.05_deg_south_w_m2': round(float(prof[220]), 1),
                'mean_0_to_0.25_deg_north_w_m2': round(float(prof[100:200].mean()), 1), 'mean_0_to_0.25_deg_south_w_m2': round(float(prof[201:301].mean()), 1)}
    out['equator'] = {'all_three': seam(su > 0), **{k: seam(su == v) for k, v in units.items()}}
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
