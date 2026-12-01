"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 5: the pictures into an MP4.   ../../.venv/bin/python -I encode_video.py   (no network)

Reads frames/f_0001.png ... (film_frames.R; 289 pictures of 1080 x 1350 px, drawn for 15 a second) and data/film_plan.csv. Every picture is written twice, so the film runs at 30 frames a second: 578 frames, 19.27 s, no sound.
H.264 (libx264, crf 18, preset medium), yuv420p, +faststart, through the ffmpeg that imageio-ffmpeg bundles (the settings of the other films of the series). Writes outputs/Kalqoray_Dam_Film_v1.mp4, outputs/Kalqoray_Dam_Film_v1_keyframes.png (six pictures) and data/check_frames.npz (the pictures used by check_video.py)."""
import csv
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; OUT.mkdir(exist_ok=True); plan = list(csv.DictReader(open(ROOT / 'data' / 'film_plan.csv', newline='', encoding='utf-8'))); N = len(plan); assert N == 289 and all((ROOT / 'frames' / f'f_{i:04d}.png').exists() for i in range(1, N + 1))
MP4 = OUT / 'Kalqoray_Dam_Film_v1.mp4'; first_wet = next(i for i, p in enumerate(plan, 1) if p['date'] >= '2025-05-13'); mar26 = next(i for i, p in enumerate(plan, 1) if p['date'] >= '2026-03-17')
KEYS = sorted({1, 17, first_wet, first_wet + 20, mar26, N}); frame = lambda i: np.asarray(Image.open(ROOT / 'frames' / f'f_{i:04d}.png').convert('RGB'))
w = imageio_ffmpeg.write_frames(str(MP4), (1080, 1350), fps=30, codec='libx264', pix_fmt_in='rgb24', pix_fmt_out='yuv420p', quality=None, macro_block_size=1, ffmpeg_log_level='error', output_params=['-crf', '18', '-preset', 'medium', '-movflags', '+faststart']); w.send(None); kept = {}
for i in range(1, N + 1):
    a = frame(i); assert a.shape == (1350, 1080, 3), (i, a.shape); b = np.ascontiguousarray(a).tobytes(); w.send(b); w.send(b)
    if i in KEYS: kept[i] = a
w.close()
np.savez_compressed(ROOT / 'data' / 'check_frames.npz', pictures=np.array(KEYS), frames=np.stack([kept[i] for i in KEYS]))
sheet = Image.new('RGB', (360 * len(KEYS) + 8 * (len(KEYS) - 1), 450), '#FFFFFF')
for j, i in enumerate(KEYS): sheet.paste(Image.fromarray(kept[i]).resize((360, 450), Image.LANCZOS), (j * 368, 0))
sheet.save(OUT / 'Kalqoray_Dam_Film_v1_keyframes.png'); print(f'wrote {MP4.name}: {MP4.stat().st_size / 1e6:.2f} MB, {2 * N} frames, {2 * N / 30:.2f} s; key pictures {KEYS}; ffmpeg {imageio_ffmpeg.get_ffmpeg_version()}')
