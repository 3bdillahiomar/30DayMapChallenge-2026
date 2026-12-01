"""Day 24 (towers): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network, about 1 minute)
Runs prepare_towers.py twice (towers.csv and towers_log.json byte-identical, the arrays of towers.npz identical) and make_map.py twice at 300 dpi and twice at 600 dpi (PNG and both tables byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run([sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-400:]
def prep():
    run('prepare_towers.py'); z = np.load(DATA / 'towers.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(np.ascontiguousarray(z[k]).tobytes())
    return {'towers.csv': sha(DATA / 'towers.csv'), 'towers_log.json': sha(DATA / 'towers_log.json'), 'towers.npz(content)': h.hexdigest()}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_towers_twice': {'files_compared': 3, 'identical': True}}
for dpi in (300, 600):
    png = OUT / ('Telecom_Towers_East_Africa_Day24_Network_v1.png' if dpi == 300 else 'Telecom_Towers_East_Africa_Day24_Network_v1_600dpi.png'); hs = []
    for i in (1, 2): run('make_map.py', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'by_unit': sha(OUT / 'Telecom_Towers_by_Unit.csv'), 'key_numbers': sha(OUT / 'Telecom_Towers_Key_numbers.json')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
