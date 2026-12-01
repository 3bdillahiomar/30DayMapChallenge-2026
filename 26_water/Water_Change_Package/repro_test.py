"""Day 26 (Water): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (about 4 minutes, no network)

Runs prepare_water.py twice and compares the content of every file it writes (the arrays of the .npz files, the bytes of the CSV and JSON files), then runs make_map.py twice at 300 dpi and twice at 600 dpi and compares the PNG and the two tables byte for byte.
Writes data/repro_log.json. Leaves the package as it was (the data files are rewritten with the same content).
"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'outputs'
PY = sys.executable
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def content_digest():
    d = {}
    for p in sorted(DATA.iterdir()):
        if p.name in ('validation_log.json', 'repro_log.json') or not p.is_file(): continue
        if p.suffix == '.npz':
            z = np.load(p); h = hashlib.sha256()
            for k in sorted(z.files): a = z[k]; h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(np.ascontiguousarray(a).tobytes())
            d[p.name] = h.hexdigest()
        else: d[p.name] = sha(p)
    return d
def run(args, env=None):
    r = subprocess.run([PY, '-I', *args], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-600:]
runs = []
for i in (1, 2): run(['prepare_water.py']); runs.append(content_digest())
assert runs[0] == runs[1], [k for k in runs[0] if runs[0][k] != runs[1].get(k)]
res = {'prepare_water_twice': {'files_compared': len(runs[0]), 'identical': True}}
for dpi in (300, 600):
    png = OUT / ('Water_Change_Day26_Water_v1.png' if dpi == 300 else 'Water_Change_Day26_Water_v1_600dpi.png'); hs = []
    for i in (1, 2):
        run(['make_map.py'], {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'key_numbers': sha(OUT / 'Water_Change_Key_numbers.json'), 'patches': sha(OUT / 'Water_Change_Largest_Patches.csv')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
