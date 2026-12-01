"""Day 28 (hot ground): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network, about 2 minutes)
Runs prepare_lst.py twice (lst_log.json byte-identical, the arrays of lst.npz identical) and make_map.py twice at 300 dpi and twice at 600 dpi (PNG and the key numbers byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run([sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-400:]
def prep():
    run('prepare_lst.py'); z = np.load(DATA / 'lst.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(np.ascontiguousarray(z[k]).tobytes())
    return {'lst_log.json': sha(DATA / 'lst_log.json'), 'lst.npz(content)': h.hexdigest()}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_lst_twice': {'files_compared': 2, 'identical': True, **a}}
for dpi in (300, 600):
    png = OUT / ('Hot_Ground_Day28_Feeling_v1.png' if dpi == 300 else 'Hot_Ground_Day28_Feeling_v1_600dpi.png'); hs = []
    for i in (1, 2): run('make_map.py', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'key_numbers': sha(OUT / 'Hot_Ground_Key_numbers.json')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
