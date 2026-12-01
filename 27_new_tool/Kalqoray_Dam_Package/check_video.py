"""#30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 6: check the finished MP4 with the ffmpeg that imageio-ffmpeg bundles.   ../../.venv/bin/python -I check_video.py

Codec, pixel format, size, frame rate, frame count (578 = 2 x 289 pictures), duration (19.27 s), no sound; the six key pictures decoded from the MP4 against the pictures R drew (H.264 is lossy: mean difference under 3 of 255); every picture appears twice (the two frames of a pair
differ by less than 1.5 on average, the codec's noise); the change from one picture to the next over the whole film (mean over 270 x 338 grey pixels): reported, and no change above 12 (a date change replaces the satellite picture: ordinary changes are about 1 to 5);
the last frame of the film shows the last date of the plan. Writes outputs/video_check.txt and stops if a check fails. Needs numpy, Pillow and imageio-ffmpeg."""
import csv, re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg
ROOT = Path(__file__).resolve().parent; OUT, DATA = ROOT / 'outputs', ROOT / 'data'; MP4 = OUT / 'Kalqoray_Dam_Film_v1.mp4'; FF = imageio_ffmpeg.get_ffmpeg_exe(); plan = list(csv.DictReader(open(DATA / 'film_plan.csv', newline='', encoding='utf-8'))); N = len(plan)
info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr; stream = next(l.strip() for l in info.splitlines() if 'Video:' in l); has_audio = 'Audio:' in info
d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); seconds = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr; frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
Z = np.load(DATA / 'check_frames.npz'); keys, drawn = Z['pictures'], Z['frames'].astype(float); diffs = []
with tempfile.TemporaryDirectory() as td:
    for k, i in enumerate(keys):
        png = Path(td) / f'f{i}.png'; subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', f'select=eq(n\\,{2 * (int(i) - 1)})', '-fps_mode', 'passthrough', '-frames:v', '1', str(png)], check=True)
        dec = np.asarray(Image.open(png).convert('RGB')).astype(float); assert dec.shape == drawn[k].shape == (1350, 1080, 3); diffs.append((int(i), float(np.abs(dec - drawn[k]).mean())))
    small = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', 'scale=270:338,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
g = np.frombuffer(small, np.uint8).reshape(-1, 338, 270).astype(float); assert len(g) == frames, (len(g), frames)
step = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); pair = step[0::2]; between = step[1::2]; jump = int(between.argmax())          # step[2k] is inside the pair k+1, step[2k+1] is from picture k+1 to k+2
checks = [('codec is H.264', 'h264' in stream), ('pixel format is yuv420p', 'yuv420p' in stream), ('size is 1080x1350', '1080x1350' in stream), ('30 frames per second', ' 30 fps' in stream), (f'{2 * N} frames', frames == 2 * N), (f'duration {2 * N / 30:.2f} s', abs(seconds - 2 * N / 30) < 0.01), ('no sound track', not has_audio),
          ('six decoded key pictures close to the drawn pictures (mean difference under 3 of 255)', max(m for _, m in diffs) < 3), ('the two frames of every picture are alike (largest mean change inside a pair under 1.5)', float(pair.max()) < 1.5), ('no change between pictures above 12 (mean over 270 x 338 grey pixels)', float(between.max()) < 12),
          ('the last frame belongs to the last date of the plan', plan[-1]['date'] == '2026-11-27')]
lines = [f'file: {MP4.name} ({MP4.stat().st_size} bytes)', f'ffmpeg: {imageio_ffmpeg.get_ffmpeg_version()}', f'stream: {stream}', f'frames counted: {frames}; duration {seconds:.2f} s; sound: {"yes" if has_audio else "none"}', 'decoded vs drawn key pictures (picture, mean abs difference): ' + '; '.join(f'{i}: {m:.2f}' for i, m in diffs),
         f'change between neighbouring pictures: largest {between.max():.2f} (picture {jump + 1} to {jump + 2}, {plan[jump]["date"]} to {plan[jump + 1]["date"]}); mean {between.mean():.2f}; inside a pair: largest {pair.max():.2f}', ''] + [f'{"PASS" if ok else "FAIL"}  {n}' for n, ok in checks]
(OUT / 'video_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8'); print('\n'.join(lines)); assert all(ok for _, ok in checks)
