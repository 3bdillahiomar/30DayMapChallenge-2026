"""Day 30 (How many times must the pen leave the paper?): the reproducibility test.   ../../.venv/bin/python -I repro_test.py   (no network, a few seconds)
Runs prepare_pen.py twice (pen_plan.npz content, pen_log.json and the SVG byte-identical), validate_pen.py again (6 of 6), then make_map.py twice at 300, 600 and 1200 dpi (PNG and key numbers byte-identical). Writes data/repro_log.json."""
import hashlib, json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent; DATA, OUT = ROOT / 'data', ROOT / 'outputs'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(n, env=None): r = subprocess.run(['nice', sys.executable, '-I', n], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-400:] + r.stdout[-400:]
def prep():
    run('prepare_pen.py'); z = np.load(DATA / 'pen_plan.npz'); h = hashlib.sha256()
    for k in sorted(z.files): h.update(k.encode()); h.update(np.ascontiguousarray(z[k]).tobytes())
    return {'pen_log.json': sha(DATA / 'pen_log.json'), 'pen_plan.npz(content)': h.hexdigest(), 'Hargeisa_One_Pen_Plan.svg': sha(OUT / 'Hargeisa_One_Pen_Plan.svg')}
a, b = prep(), prep(); assert a == b, [k for k in a if a[k] != b[k]]
res = {'prepare_pen_twice': {'files_compared': 3, 'identical': True, **a}}
run('validate_pen.py'); V = json.loads((DATA / 'validation_log.json').read_text(encoding='utf-8')); assert V['passed'] and V['checks_done'] == 6; res['validate_pen_after_rerun'] = {'checks_done': 6, 'passed': True}
for dpi in (300, 600, 1200):
    png = OUT / ('Hargeisa_One_Pen_Day30_Pen_And_Paper_v1.png' if dpi == 300 else f'Hargeisa_One_Pen_Day30_Pen_And_Paper_v1_{dpi}dpi.png'); hs = []
    for i in (1, 2): run('make_map.py', {'MAP_DPI': str(dpi)}); hs.append({'png': sha(png), 'key_numbers': sha(OUT / 'Hargeisa_One_Pen_Key_numbers.json')})
    assert hs[0] == hs[1], (dpi, hs); res[f'make_map_twice_{dpi}dpi'] = {'png_sha256': hs[0]['png'], 'identical': True}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
