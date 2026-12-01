"""Day 27 (Kalqoray dam film): the reproducibility test.   ../../.venv/bin/python -I repro_film.py   (no network; about 4 minutes)
1. prepare_water.py is run twice: water_timeseries.csv, film_dates.csv, water_frequency.npy and prepare_log.json must be byte-identical to each other and to the files already there.
2. film_frames.R draws five of the pictures again in a temporary folder (the first, the first wet one, one in the middle, one in 2026 and the last): each must be byte-identical to the picture already there.
3. encode_video.py makes the MP4 again: byte-identical. Writes data/repro_log.json."""
import csv, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent; DATA = ROOT / 'data'; RS = str(ROOT.parent.parent / '.r-env' / 'bin' / 'Rscript'); sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd, env=None): r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env={**os.environ, **(env or {})}); assert r.returncode == 0, r.stderr[-500:]
F = ('water_timeseries.csv', 'film_dates.csv', 'water_frequency.npy', 'prepare_log.json'); before = {f: sha(DATA / f) for f in F}; res = {}
for k in (1, 2): run([sys.executable, '-I', 'prepare_water.py']); now = {f: sha(DATA / f) for f in F}; assert now == before, [f for f in F if now[f] != before[f]]
res['prepare_water_twice'] = {'files_compared': len(F), 'identical': True, **before}
plan = list(csv.DictReader(open(DATA / 'film_plan.csv', newline='', encoding='utf-8'))); N = len(plan); ks = sorted({1, next(i for i, p in enumerate(plan, 1) if p['date'] >= '2025-05-13'), N // 2, next(i for i, p in enumerate(plan, 1) if p['date'] >= '2026-03-17'), N})
with tempfile.TemporaryDirectory() as td:
    run([RS, '--vanilla', 'film_frames.R'], {'FRAMES_OUT': td, 'ONLY': ','.join(map(str, ks))}); same = {k: sha(Path(td) / f'f_{k:04d}.png') == sha(ROOT / 'frames' / f'f_{k:04d}.png') for k in ks}; assert all(same.values()), same
res['pictures_drawn_again'] = {'pictures': ks, 'identical': True}
m0 = sha(ROOT / 'outputs' / 'Kalqoray_Dam_Film_v1.mp4'); run([sys.executable, '-I', 'encode_video.py']); assert sha(ROOT / 'outputs' / 'Kalqoray_Dam_Film_v1.mp4') == m0; res['mp4_encoded_again'] = {'identical': True, 'mp4_sha256': m0}
(DATA / 'repro_log.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8'); print(json.dumps(res, indent=1))
