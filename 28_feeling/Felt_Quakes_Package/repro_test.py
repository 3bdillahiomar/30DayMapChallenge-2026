"""Day 28: the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network, about 1 minute)
Runs prepare_felt.py twice (cells.csv, cities.csv, events_in_frame.csv and felt_log.json byte-identical, the arrays of felt.npz identical) and make_map.py twice at 300 dpi and twice at 600 dpi (PNG and the tables byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run([sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-400:]
def prep():
    run('prepare_felt.py'); z = np.load(DATA / 'felt.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(np.ascontiguousarray(z[k]).tobytes())
    return {**{f: sha(DATA / f) for f in ('cells.csv', 'cities.csv', 'events_in_frame.csv', 'felt_log.json')}, 'felt.npz(content)': h.hexdigest()}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_felt_twice': {'files_compared': len(a), 'identical': True}}
for dpi in (300, 600):
    png = OUT / ('Felt_Quakes_Day28_Feeling_v1.png' if dpi == 300 else 'Felt_Quakes_Day28_Feeling_v1_600dpi.png'); hs = []
    for i in (1, 2): run('make_map.py', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), **{f: sha(OUT / f) for f in ('Felt_Quakes_Squares.csv', 'Felt_Quakes_Events.csv', 'Felt_Quakes_Key_numbers.json')}})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
