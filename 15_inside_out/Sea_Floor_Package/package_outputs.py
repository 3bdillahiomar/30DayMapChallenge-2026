"""Day 15 (Inside out), The sea floor off the Horn of Africa: make the Facebook image and copy the posting photos, the film and the post text next to this package.

Reads outputs/Sea_Floor_Day15_InsideOut_v1.png (300 dpi) and outputs/..._600dpi.png (both made by make_map.py; the second with MAP_DPI=600) and
outputs/Sea_Floor_Day15_InsideOut_zoom_v1.mp4 (made by make_animation.py), and writes
  outputs/Sea_Floor_Day15_InsideOut_v1_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../sea_floor_linkedin maps/   the 600 dpi PNG (7200 x 8400 px), the MP4 and Post_Day15_LinkedIn_v2.txt (the post text that also covers the film)
  ../sea_floor_facebook maps/   the JPEG and the MP4
A file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
STEM = 'Sea_Floor_Day15_InsideOut_v1'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'
POST = ROOT / 'Post_Day15_LinkedIn_v2.txt'
MP4 = OUT / 'Sea_Floor_Day15_InsideOut_zoom_v1.mp4'
assert MP4.exists(), 'run make_animation.py first'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400), Image.open(PNG600).size
im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200), im.size
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True)
print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'sea_floor_linkedin maps', (PNG600, MP4, POST)), (ROOT.parent / 'sea_floor_facebook maps', (JPG, MP4))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src):
            sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists():
            shutil.copyfile(src, dst)
        assert sha(dst) == sha(src)
        print('  ', dst.relative_to(ROOT.parent))
