"""Day 4 posting files: make the Facebook still and copy what is to be posted into the folders next to this package.

Reads the finished files in outputs/ (made by make_animation.py and make_still.py) and writes:
  outputs/Mogadishu_Connect_Day04_Clusters_still_facebook.jpg   1755 x 2048 px JPEG (quality 90, 4:4:4), made from the 600 dpi still
  ../day4_linkedin maps/   the MP4, the 300 dpi still and the 600 dpi still
  ../day4_facebook maps/   the MP4 (the same file; 4:5 suits both feeds) and the Facebook still

A file that already exists in a posting folder is never overwritten: if the new file differs, the script stops and says so (make a new
version instead). Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None                       # the 600 dpi still is 60 megapixels
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
LINKEDIN = ROOT.parent / 'day4_linkedin maps'
FACEBOOK = ROOT.parent / 'day4_facebook maps'
MP4 = OUT / 'Mogadishu_Connect_Day04_Clusters.mp4'
STILL300 = OUT / 'Mogadishu_Connect_Day04_Clusters_still.png'
STILL600 = OUT / 'Mogadishu_Connect_Day04_Clusters_still_600dpi.png'
FB_JPG = OUT / 'Mogadishu_Connect_Day04_Clusters_still_facebook.jpg'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for p in (MP4, STILL300, STILL600):
    assert p.exists(), f'missing {p.name}: run make_animation.py and make_still.py (MAP_DPI=300 and 600) first'

im = Image.open(STILL600).convert('RGB')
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


for f in (MP4, STILL300, STILL600):
    place(f, LINKEDIN)
for f in (MP4, FB_JPG):
    place(f, FACEBOOK)
