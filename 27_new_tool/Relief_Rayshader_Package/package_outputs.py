"""Day 27 (New tool), The climb from the sea to Hargeisa, made in R with rayshader: make the Facebook image and copy the posting photos and the post text next to this package.

Reads outputs/Relief_Rayshader_Day27_NewTool_v1.png (300 dpi) and outputs/..._600dpi.png (both made by make_map.R; the second with MAP_DPI=600) and writes
  outputs/Relief_Rayshader_Day27_NewTool_v1_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../relief_rayshader_linkedin maps/   the 600 dpi PNG (7200 x 8400 px) and Post_Day27_Relief_Rayshader_LinkedIn.txt
  ../relief_rayshader_facebook maps/   the JPEG
A file that already exists in a posting folder is never overwritten if it differs. The posting folders of the QGIS map (../relief_qgis_linkedin maps, ../relief_qgis_facebook maps) are not touched. Needs Pillow."""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; STEM = 'Relief_Rayshader_Day27_NewTool_v1'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'; POST = ROOT / 'Post_Day27_Relief_Rayshader_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400); im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200)
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True); print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, files in ((ROOT.parent / 'relief_rayshader_linkedin maps', (PNG600, POST)), (ROOT.parent / 'relief_rayshader_facebook maps', (JPG,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
