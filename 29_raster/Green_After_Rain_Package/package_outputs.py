"""Day 29 (Raster), How green the land was after the rains: make the Facebook image and copy the posting photos and the post text next to this package.

Reads outputs/Green_After_Rain_Day29_Raster_v1.png (300 dpi, 3600 x 4200 px) and writes
  outputs/Green_After_Rain_Day29_Raster_v1_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../green_after_rain_linkedin maps/   the 300 dpi PNG and Post_Day29_Green_After_Rain_LinkedIn.txt
  ../green_after_rain_facebook maps/   the JPEG
Unlike the other days, the LinkedIn folder gets the 300 dpi PNG, not the 600 dpi one: the picture is noisy satellite data, so the 600 dpi PNG weighs about 71 MB, and it holds no more detail (the data are 352 cells to the inch on the page,
so 300 dpi already shows nearly one cell per pixel). The 600 dpi PNG stays in outputs/ (make_map.py with MAP_DPI=600).
A file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib)."""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; STEM = 'Green_After_Rain_Day29_Raster_v1'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'; POST = ROOT / 'Post_Day29_Green_After_Rain_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400); im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200)
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True); print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'green_after_rain_linkedin maps', (PNG300, POST)), (ROOT.parent / 'green_after_rain_facebook maps', (JPG,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
