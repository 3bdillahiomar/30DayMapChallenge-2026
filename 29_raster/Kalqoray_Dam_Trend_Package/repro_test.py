"""Day 29 (the Kalqoray dam, month by month): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network, about two minutes)
Runs prepare_trend.py twice (picks.csv and trend_log.json byte-identical, the arrays of panels.npz identical), then validate_trend.py (all seven checks again on the new files), then make_map.py twice at 300 dpi, twice at 600 dpi and twice at 1200 dpi
(PNG and the key numbers byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run(['nice', sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-400:] + r.stdout[-400:]
def prep():
    run('prepare_trend.py'); z = np.load(DATA / 'panels.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(k.encode()); h.update(np.ascontiguousarray(z[k]).tobytes())
    return {'picks.csv': sha(DATA / 'picks.csv'), 'trend_log.json': sha(DATA / 'trend_log.json'), 'panels.npz(content)': h.hexdigest()}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_trend_twice': {'files_compared': 3, 'identical': True, **a}}
run('validate_trend.py'); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 7; res['validate_trend_after_rerun'] = {'checks_done': 7, 'passed': True}
for dpi in (300, 600, 1200):
    png = OUT / ('Kalqoray_Dam_Trend_Day29_Raster_v1.png' if dpi == 300 else f'Kalqoray_Dam_Trend_Day29_Raster_v1_{dpi}dpi.png'); hs = []
    for i in (1, 2): run('make_map.py', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'key_numbers': sha(OUT / 'Kalqoray_Dam_Trend_Key_numbers.json')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
