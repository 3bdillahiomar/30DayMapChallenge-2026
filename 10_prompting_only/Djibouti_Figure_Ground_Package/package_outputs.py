"""Day 10 (Prompting only), Djibouti figure-ground map: make the Facebook image and copy the two posting photos and the caption next to this package.

Reads outputs/Djibouti_Figure_Ground_Day10_Prompting_v1.png (made by water_distance_map.py) and writes outputs/..._facebook.jpg (1600 x 2000 px, JPEG quality 90, 4:5) and copies
  ../djibouti_figure_ground_linkedin maps/   the PNG (3600 x 4500 px) and caption.txt
  ../djibouti_figure_ground_facebook maps/   the JPEG and caption.txt
A file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
STEM = 'Djibouti_Figure_Ground_Day10_Prompting_v1'
PNG, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_facebook.jpg'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
im = Image.open(PNG).convert('RGB'); assert im.size == (3600, 4500), im.size
im.resize((1600, 2000), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True)
print(f'made {JPG.name}: 1600 x 2000 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'djibouti_figure_ground_linkedin maps', (PNG, ROOT / 'caption.txt')), (ROOT.parent / 'djibouti_figure_ground_facebook maps', (JPG, ROOT / 'caption.txt'))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src):
            sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists():
            shutil.copyfile(src, dst)
        assert sha(dst) == sha(src)
        print('  ', dst.relative_to(ROOT.parent))
