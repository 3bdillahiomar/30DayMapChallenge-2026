"""Day 22 (Projections), Zooming out from Hargeisa: check the finished MP4 with the ffmpeg that imageio-ffmpeg bundles.   ../../.venv/bin/python -I check_video.py

Codec, pixel format, size, frame rate, frame count and duration; the nine key frames decoded from the MP4 against the frames make_video.py drew (H.264 is lossy, so a small difference is expected); and the change from one frame to the next over the whole
film (the largest jump between two frames must be small: nothing pops in or out). Writes outputs/video_check.txt and stops if a check fails. Needs numpy, Pillow and imageio-ffmpeg.
"""
import re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
OUT, DATA = ROOT / 'outputs', ROOT / 'data'
MP4 = OUT / 'Hargeisa_Zoom_Out_Day22_Projections.mp4'
FF = imageio_ffmpeg.get_ffmpeg_exe()
info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr
stream = next(line.strip() for line in info.splitlines() if 'Video:' in line)
d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); seconds = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr
frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
Z = np.load(DATA / 'check_frames.npz'); ids, drawn = Z['ids'], Z['frames'].astype(float)
diffs = []
with tempfile.TemporaryDirectory() as td:
    for k, i in enumerate(ids):
        png = Path(td) / f'f{i}.png'
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', f'select=eq(n\\,{int(i)})', '-fps_mode', 'passthrough', '-frames:v', '1', str(png)], check=True)
        dec = np.asarray(Image.open(png).convert('RGB')).astype(float); assert dec.shape == drawn[k].shape == (1350, 1080, 3), dec.shape
        diffs.append((int(i), float(np.abs(dec - drawn[k]).mean()), float(np.abs(dec - drawn[k]).max())))
    # the film as a stream of small grey frames: the change between neighbouring frames
    small = subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', 'scale=270:338,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
g = np.frombuffer(small, np.uint8).reshape(-1, 338, 270).astype(float); assert len(g) == frames, (len(g), frames)
step = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); jump = int(step.argmax())
checks = [('codec is H.264', 'h264' in stream), ('pixel format is yuv420p', 'yuv420p' in stream), ('size is 1080x1350', '1080x1350' in stream), ('30 frames per second', ' 30 fps' in stream), ('780 frames', frames == 780), ('duration 26.00 s', abs(seconds - 26.0) < 0.01),
          ('nine decoded key frames close to the drawn frames (mean difference under 3 of 255)', max(m for _, m, _ in diffs) < 3), ('no jump between two neighbouring frames (mean change under 3 of 255 at 270 x 338 px)', float(step.max()) < 3)]
lines = [f'file: {MP4.name} ({MP4.stat().st_size} bytes)', f'ffmpeg: {imageio_ffmpeg.get_ffmpeg_version()}', f'stream: {stream}', f'frames counted: {frames}; duration {seconds:.2f} s',
         'decoded vs drawn key frames (frame, mean abs difference, maximum): ' + '; '.join(f'{i}: {m:.2f} / {mx:.0f}' for i, m, mx in diffs),
         f'change between neighbouring frames (mean over 270 x 338 grey pixels): largest {step.max():.2f} between frames {jump} and {jump + 1}; mean {step.mean():.2f}; frames with no change at all: {int((step == 0).sum())}', ''] + [f'{"PASS" if ok else "FAIL"}  {n}' for n, ok in checks]
(OUT / 'video_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8'); print('\n'.join(lines)); assert all(ok for _, ok in checks)
