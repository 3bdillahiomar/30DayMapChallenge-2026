"""Day 3 Mogadishu posting files: make the Facebook image and copy what is to be posted into the folders next to this package.

Reads the finished PNGs in outputs/ (made by make_map.py, run with MAP_DPI unset and with MAP_DPI=600) and writes:
  outputs/Mogadishu_Buildings_Day03_Polygons_v1_facebook.jpg   1755 x 2048 px JPEG (quality 90, 4:4:4), made from the 600 dpi PNG
  ../day3_linkedin maps/   the 300 dpi PNG and the 600 dpi PNG
  ../day3_facebook maps/   the Facebook JPEG

A file that already exists in a posting folder is never overwritten: if the new file differs, the script stops and says so (make a
new version instead). The Hargeisa files in those folders are not touched. Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None                       # the 600 dpi PNG is 60 megapixels
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN = ROOT.parent / 'day3_linkedin maps'
FACEBOOK = ROOT.parent / 'day3_facebook maps'
PNG300 = OUT / 'Mogadishu_Buildings_Day03_Polygons_v1.png'
PNG600 = OUT / 'Mogadishu_Buildings_Day03_Polygons_v1_600dpi.png'
FB_JPG = OUT / 'Mogadishu_Buildings_Day03_Polygons_v1_facebook.jpg'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for p in (PNG300, PNG600):
    assert p.exists(), f'missing {p.name}: run make_map.py (and MAP_DPI=600 make_map.py) first'

im = Image.open(PNG600).convert('RGB')
assert im.size == (7200, 8400), im.size
im.resize((1755, 2048), Image.LANCZOS).save(FB_JPG, quality=90, subsampling=0, optimize=True)     # 6:7, long edge 2048 px
print(f'made {FB_JPG.name}: 1755 x 2048 px, {FB_JPG.stat().st_size / 1e6:.2f} MB')


def place(src, folder):
    folder.mkdir(exist_ok=True)
    dst = folder / src.name
    if dst.exists():
        if sha(dst) != sha(src):
            sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten. Make a new version instead.')
        print(f'  unchanged  {dst.relative_to(ROOT.parent)}')
    else:
        shutil.copyfile(src, dst)
        assert sha(dst) == sha(src)
        print(f'  copied     {dst.relative_to(ROOT.parent)}  ({dst.stat().st_size / 1e6:.2f} MB)')


for f in (PNG300, PNG600):
    place(f, LINKEDIN)
place(FB_JPG, FACEBOOK)
