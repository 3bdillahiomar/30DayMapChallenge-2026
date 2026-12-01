"""Day 27 (New tool), The climb from the sea to Hargeisa: make the Facebook image and copy the posting photos and the post text next to this package.

Reads outputs/Relief_QGIS_Day27_NewTool_v1.png (300 dpi) and outputs/..._600dpi.png (both made by make_map_qgis.py; the second with MAP_DPI=600) and writes
  outputs/Relief_QGIS_Day27_NewTool_v1_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../relief_qgis_linkedin maps/   the 600 dpi PNG (7200 x 8400 px) and Post_Day27_Relief_QGIS_LinkedIn.txt
  ../relief_qgis_facebook maps/   the JPEG
A file that already exists in a posting folder is never overwritten if it differs, except a picture whose decoded pixels are identical to the new one (the bytes can differ only in PNG text chunks). Needs Pillow (installed with matplotlib)."""
import hashlib, shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; STEM = 'Relief_QGIS_Day27_NewTool_v1'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'; POST = ROOT / 'Post_Day27_Relief_QGIS_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400); im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200)
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True); print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'relief_qgis_linkedin maps', (PNG600, POST)), (ROOT.parent / 'relief_qgis_facebook maps', (JPG,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src):
            same_picture = src.suffix.lower() in ('.png', '.jpg') and Image.open(dst).size == Image.open(src).size and bool((np.asarray(Image.open(dst).convert('RGB')) == np.asarray(Image.open(src).convert('RGB'))).all())
            if not same_picture: sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
            shutil.copyfile(src, dst); print('   replaced (same pixels, only the file bytes differed: QGIS text chunks removed):', dst.name)      # my own copy from earlier in the same session, never posted
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent))
