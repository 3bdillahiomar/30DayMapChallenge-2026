"""Day 14, Hargeisa down to one to one: check the finished MP4 with the ffmpeg that imageio-ffmpeg bundles: codec, pixel format, size, frame rate, frame count and duration, and that the
last decoded frame matches the last frame make_animation.py drew (they differ slightly because H.264 is lossy). Also decodes six frames spread through the zoom into one sheet for looking at.
Writes outputs/video_check.txt and outputs/..._zoom_decoded_sheet.png and stops if a check fails. Needs numpy, Pillow and imageio-ffmpeg.
"""
import json, os, re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
STEM = os.environ.get('VIDEO_STEM', 'Hargeisa_One_To_One_Day14_Borgesian_zoom_v5')                 # VIDEO_STEM=Hargeisa_One_To_One_Day14_Borgesian_zoom checks the first video
MP4, LAST = OUT / f'{STEM}.mp4', OUT / f'{STEM}_last_frame.png'
key = json.loads((OUT / f'{STEM}_Key_numbers.json').read_text(encoding='utf-8'))
FF = imageio_ffmpeg.get_ffmpeg_exe()
info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr
stream = next(line.strip() for line in info.splitlines() if 'Video:' in line)
d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info); seconds = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr
frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
def grab(n, td):
    png = Path(td) / f'{n}.png'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', f'select=eq(n\\,{n})', '-fps_mode', 'passthrough', '-frames:v', '1', str(png)], check=True)
    return np.asarray(Image.open(png).convert('RGB'))
with tempfile.TemporaryDirectory() as td:
    decoded = grab(frames - 1, td).astype(float)
    picks = [60, 130, 200, 270, 340, 410]
    sheet = np.concatenate([np.asarray(Image.fromarray(grab(n, td)).resize((360, 450), Image.LANCZOS)) for n in picks], axis=1)
Image.fromarray(sheet).save(OUT / f'{STEM}_decoded_sheet.png')
drawn = np.asarray(Image.open(LAST).convert('RGB')).astype(float)
assert decoded.shape == drawn.shape == (1350, 1080, 3), (decoded.shape, drawn.shape)
diff = np.abs(decoded - drawn)
checks = [('codec is H.264', 'h264' in stream), ('pixel format is yuv420p', 'yuv420p' in stream), ('size is 1080x1350', '1080x1350' in stream), ('24 frames per second', ' 24 fps' in stream),
          (f"{key['frames']} frames", frames == key['frames']), (f"duration {key['seconds']} s", abs(seconds - key['seconds']) < 0.05),
          ('last decoded frame close to the drawn frame (mean difference under 5 of 255)', diff.mean() < 5)]
lines = [f'file: {MP4.name} ({MP4.stat().st_size} bytes)', f'ffmpeg: {imageio_ffmpeg.get_ffmpeg_version()}', f'stream: {stream}', f'frames counted: {frames}; duration {seconds:.2f} s',
         f'last decoded frame vs the frame the script drew: mean absolute difference {diff.mean():.2f}, 99.9th percentile {np.percentile(diff, 99.9):.0f}, maximum {diff.max():.0f} (of 255)',
         f'decoded frames {picks} saved as {STEM}_decoded_sheet.png', ''] + [f'{"PASS" if ok else "FAIL"}  {name}' for name, ok in checks]
(OUT / 'video_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
assert all(ok for _, ok in checks)
