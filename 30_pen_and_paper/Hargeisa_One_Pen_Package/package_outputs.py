"""Day 30 (Pen and paper), How many times must the pen leave the paper?: make the Facebook image and copy the posting files next to this package.   ../../.venv/bin/python -I package_outputs.py
Reads outputs/Hargeisa_One_Pen_Day30_Pen_And_Paper_v1.png (300 dpi), ..._600dpi.png (7200 x 8400 px) and ..._1200dpi.png (14400 x 16800 px), writes outputs/..._facebook.jpg (1755 x 2048 px, quality 90, 4:4:4, from the 300 dpi PNG) and copies
  ../hargeisa_one_pen_linkedin maps/   the 600 dpi PNG and Post_Day30_One_Pen_LinkedIn.txt
  ../hargeisa_one_pen_facebook maps/   the JPEG
  ../hargeisa_one_pen_highres maps/    the 1200 dpi PNG and the SVG plan (for print and zooming; the plan is what a pen plotter would draw)
A file that already exists in a posting folder is never overwritten if it differs."""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; STEM = 'Hargeisa_One_Pen_Day30_Pen_And_Paper_v1'
PNG300, PNG600, PNG1200, JPG, SVG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_1200dpi.png', OUT / f'{STEM}_facebook.jpg', OUT / 'Hargeisa_One_Pen_Plan.svg'; POST = ROOT / 'Post_Day30_One_Pen_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400) and Image.open(PNG1200).size == (14400, 16800); im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200)
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True); print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'hargeisa_one_pen_linkedin maps', (PNG600, POST)), (ROOT.parent / 'hargeisa_one_pen_facebook maps', (JPG,)), (ROOT.parent / 'hargeisa_one_pen_highres maps', (PNG1200, SVG))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
