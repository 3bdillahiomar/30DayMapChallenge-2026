"""Day 29 (Raster), the Kalqoray dam month by month: make the Facebook image and copy the posting photos and the post text next to this package.   ../../.venv/bin/python -I package_outputs.py

Reads outputs/Kalqoray_Dam_Trend_Day29_Raster_v1.png (300 dpi, 3600 x 4200 px), ..._600dpi.png (7200 x 8400 px, 4.3 MB) and ..._1200dpi.png (14400 x 16800 px, 6.5 MB; the pictures are blocks of equal pixels, so the PNGs stay small) and writes
  outputs/Kalqoray_Dam_Trend_Day29_Raster_v1_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../kalqoray_trend_linkedin maps/   the 600 dpi PNG and Post_Day29_Kalqoray_Month_by_Month_LinkedIn.txt
  ../kalqoray_trend_facebook maps/   the JPEG
  ../kalqoray_trend_highres maps/    the 1200 dpi PNG (for print and zooming)
A file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib)."""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; STEM = 'Kalqoray_Dam_Trend_Day29_Raster_v1'
PNG300, PNG600, PNG1200, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_1200dpi.png', OUT / f'{STEM}_facebook.jpg'; POST = ROOT / 'Post_Day29_Kalqoray_Month_by_Month_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400) and Image.open(PNG1200).size == (14400, 16800); im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200)
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True); print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'kalqoray_trend_linkedin maps', (PNG600, POST)), (ROOT.parent / 'kalqoray_trend_facebook maps', (JPG,)), (ROOT.parent / 'kalqoray_trend_highres maps', (PNG1200,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
