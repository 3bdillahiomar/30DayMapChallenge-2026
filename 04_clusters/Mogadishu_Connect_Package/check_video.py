"""Check the finished MP4 with the ffmpeg that imageio-ffmpeg bundles: codec, pixel format, size, frame rate, frame count and duration, and
that the last decoded frame matches the last frame make_animation.py drew (they differ slightly because H.264 is lossy). Writes
outputs/video_check.txt and stops if a check fails. Needs numpy, Pillow and imageio-ffmpeg.
"""
import re, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
MP4 = OUT / 'Mogadishu_Connect_Day04_Clusters.mp4'
LAST = OUT / 'Mogadishu_Connect_Day04_Clusters_last_frame.png'
FF = imageio_ffmpeg.get_ffmpeg_exe()

info = subprocess.run([FF, '-hide_banner', '-i', str(MP4)], capture_output=True, text=True).stderr
stream = next(line.strip() for line in info.splitlines() if 'Video:' in line)
duration = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info)
seconds = int(duration[1]) * 3600 + int(duration[2]) * 60 + float(duration[3])
counted = subprocess.run([FF, '-hide_banner', '-i', str(MP4), '-map', '0:v:0', '-c', 'copy', '-f', 'null', '-'], capture_output=True, text=True).stderr
frames = int(re.findall(r'frame=\s*(\d+)', counted)[-1])
with tempfile.TemporaryDirectory() as td:
    png = Path(td) / 'last.png'
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-i', str(MP4), '-vf', f'select=eq(n\\,{frames - 1})', '-fps_mode', 'passthrough',
                    '-frames:v', '1', str(png)], check=True)
    decoded = np.asarray(Image.open(png).convert('RGB')).astype(float)
drawn = np.asarray(Image.open(LAST).convert('RGB')).astype(float)
assert decoded.shape == drawn.shape == (1350, 1080, 3), (decoded.shape, drawn.shape)
diff = np.abs(decoded - drawn)

checks = [('codec is H.264', 'h264' in stream), ('pixel format is yuv420p', 'yuv420p' in stream), ('size is 1080x1350', '1080x1350' in stream),
          ('15 frames per second', ' 15 fps' in stream), ('255 frames', frames == 255), ('duration 17.00 s', abs(seconds - 17.0) < 0.01),
          ('last decoded frame close to the drawn frame (mean difference under 5 of 255)', diff.mean() < 5)]
lines = [f'file: {MP4.name} ({MP4.stat().st_size} bytes)', f'ffmpeg: {imageio_ffmpeg.get_ffmpeg_version()}', f'stream: {stream}',
         f'frames counted: {frames}; duration {seconds:.2f} s',
         f'last decoded frame vs the frame the script drew: mean absolute difference {diff.mean():.2f}, 99.9th percentile {np.percentile(diff, 99.9):.0f}, '
         f'maximum {diff.max():.0f} (of 255)', ''] + [f'{"PASS" if ok else "FAIL"}  {name}' for name, ok in checks]
(OUT / 'video_check.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines))
assert all(ok for _, ok in checks)
