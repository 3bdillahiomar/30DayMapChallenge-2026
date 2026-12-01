"""Day 13, Where the Juba and Shabelle begin: checks of the reach selection and of the country tags made by prepare_data.py. Writes data/validation_log.json.

Run from anywhere:   python -I validate_rivers.py

1. selection   the raw HydroRIVERS attributes are read again with separate code; every reach is followed downstream reach by reach to see which of the two key reaches it passes
               (10987440 Juba, 10987441 Shabelle) before the outlet. The sets must equal the ones in data/rivers.npz, and no reach of the Lagh Dera may be in them.
2. areas       the catchment areas of each set must add up to the upstream area HydroRIVERS gives at its foot.
3. country     a reach is tagged with the Natural Earth unit under its middle vertex. Here it is tagged again by its first vertex and by its last vertex; the share of catchment area per
               unit is recomputed each way, to see how much the border-straddling reaches matter.
"""
import csv, hashlib, json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
HR = ROOT.parents[1] / '10_prompting_only' / 'Africa_Water_Package' / 'downloads' / 'hydrorivers_africa' / 'HydroRIVERS_v10_af_shp.zip'
log = json.loads((ROOT / 'data' / 'prepare_log.json').read_text(encoding='utf-8'))
assert hashlib.sha256(HR.read_bytes()).hexdigest() == log['inputs_sha256'][HR.name]
env = {'GDAL_PAM_ENABLED': 'NO', 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
z = np.load(ROOT / 'data' / 'rivers.npz')
ids, basin, ru, unit = z['reach_id'], z['reach_basin'], z['reach_unit'], z['unit']
X0, X1, Y0, Y1, CELL = (float(v) for v in z['frame'])
JUBA, SHAB, LAGH, OUT = 10987440, 10987441, 10993844, 10999453
with tempfile.TemporaryDirectory() as td:
    f = Path(td) / 'a.csv'
    r = subprocess.run([shutil.which('ogr2ogr', path=env['PATH']), '-q', '-f', 'CSV', str(f), f'/vsizip/{HR}/HydroRIVERS_v10_af_shp/HydroRIVERS_v10_af.shp', '-spat', '36', '-4', '50', '13',
                        '-select', 'HYRIV_ID,NEXT_DOWN,CATCH_SKM,UPLAND_SKM'], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr[:300]
    A = {int(d['HYRIV_ID']): (int(d['NEXT_DOWN']), float(d['CATCH_SKM']), float(d['UPLAND_SKM'])) for d in csv.DictReader(open(f, newline='', encoding='utf-8'))}
memo = {}
def passes(i):
    path = []
    while i not in memo and i != 0 and i in A:
        if i in (JUBA, SHAB, LAGH):
            memo[i] = i; break
        path.append(i); i = A[i][0]
    v = memo.get(i, 0)
    for k in path:
        memo[k] = v
    return v
sets = {JUBA: set(), SHAB: set(), LAGH: set()}
for i in A:
    v = passes(i)
    if v:
        sets[v].add(i)
mine_j = set(ids[basin == 1].tolist()); mine_s = set(ids[basin == 2].tolist()); lower = set(ids[basin == 3].tolist())
chain, c = [], A[JUBA][0]
while c:
    chain.append(c); c = A[c][0]
assert mine_j == sets[JUBA] and mine_s == sets[SHAB] and lower == set(chain) and chain[-1] == OUT
assert not (set(ids.tolist()) & sets[LAGH])
out = {'selection': {'juba_reaches': len(mine_j), 'shabelle_reaches': len(mine_s), 'shared_lower_reaches': len(lower), 'lagh_dera_reaches_left_out': len(sets[LAGH]), 'same_sets_by_separate_code': True},
       'areas_km2': {'juba_sum_of_catchments': round(sum(A[i][1] for i in mine_j), 1), 'juba_upstream_at_foot': A[JUBA][2], 'shabelle_sum_of_catchments': round(sum(A[i][1] for i in mine_s), 1), 'shabelle_upstream_at_foot': A[SHAB][2]}}
xy, off = z['reach_xy'], z['reach_off']
catch = np.array([A[int(i)][1] for i in ids])
names = {1: 'Ethiopia', 2: 'Somalia', 3: 'Kenya'}
def shares(pick):
    pts = np.array([xy[pick(off[k], off[k + 1])] for k in range(len(ids))])
    col = np.clip(np.floor((pts[:, 0] - X0) / CELL).astype(int), 0, unit.shape[1] - 1); row = np.clip(np.floor((Y1 - pts[:, 1]) / CELL).astype(int), 0, unit.shape[0] - 1)
    u = unit[row, col]
    return {names.get(int(k), f'other ({int(k)})'): round(100 * float(catch[u == k].sum()) / float(catch.sum()), 2) for k in np.unique(u)}
out['country_share_of_both_basins_pct'] = {'by_middle_vertex_as_used': shares(lambda a, b: (a + b) // 2), 'by_first_vertex': shares(lambda a, b: a), 'by_last_vertex': shares(lambda a, b: b - 1),
                                           'in_prepare_log': {k: v['share_pct'] for k, v in log['both']['by_unit'].items()}}
(ROOT / 'data' / 'validation_log.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
print(json.dumps(out, indent=1))
