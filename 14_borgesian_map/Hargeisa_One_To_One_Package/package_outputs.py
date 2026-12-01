"""Day 14 (Borgesian map), Hargeisa down to one to one: make the Facebook image and copy the two posting photos and the post text next to this package.

Reads outputs/Hargeisa_One_To_One_Day14_Borgesian_v6.png (300 dpi) and outputs/..._600dpi.png (both made by make_map_v6.py: as v5 but without the Esri credit line on the image; the second with MAP_DPI=600) and writes
  outputs/Hargeisa_One_To_One_Day14_Borgesian_v6_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../hargeisa_one_to_one_linkedin maps/   the 600 dpi PNG (7200 x 8400 px) and Post_Day14_LinkedIn.txt
  ../hargeisa_one_to_one_facebook maps/   the JPEG
The zoom video (make_animation.py) is copied to both folders as well. A file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
STEM = 'Hargeisa_One_To_One_Day14_Borgesian_v6'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'
POST = ROOT / 'Post_Day14_LinkedIn.txt'
MP4 = OUT / 'Hargeisa_One_To_One_Day14_Borgesian_zoom_v5.mp4'                                            # made by make_animation_v5.py; copied to both posting folders
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400), Image.open(PNG600).size
im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200), im.size
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True)
print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'hargeisa_one_to_one_linkedin maps', (PNG600, MP4, POST)), (ROOT.parent / 'hargeisa_one_to_one_facebook maps', (JPG, MP4))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src):
            sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists():
            shutil.copyfile(src, dst)
        assert sha(dst) == sha(src)
        print('  ', dst.relative_to(ROOT.parent))
