"""Day 24 (Network), the seismometers of East Africa (version 3): make the Facebook image and copy the two posting photos and the post text next to this package.

Reads outputs/Seismic_Network_East_Africa_Day24_Network_v3.png (300 dpi) and outputs/..._600dpi.png (both made by make_map.py; the second with MAP_DPI=600) and writes
  outputs/Seismic_Network_East_Africa_Day24_Network_v3_facebook.jpg   1755 x 2048 px, JPEG quality 90, 4:4:4, from the 300 dpi PNG
and copies
  ../seismic_network_linkedin maps/   the 600 dpi PNG (7200 x 8400 px) and Post_Day24_East_Africa_v3_LinkedIn.txt
  ../seismic_network_facebook maps/   the JPEG
The two posting folders held earlier files of Day 24: version 1 (the Somalia map, originals in ../Seismic_Network_Package/) and version 2 (this package's first East Africa map, which printed country names; originals in outputs/ and
Post_Day24_East_Africa_v2_LinkedIn.txt). Each was replaced at the author's request, so an earlier file in a posting folder is removed, but only if it is byte-identical to its original (checked by SHA-256); otherwise the script stops.
The originals are never touched. A version 3 file that already exists in a posting folder is never overwritten if it differs. Needs Pillow (installed with matplotlib).
"""
import hashlib, shutil, sys
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'
STEM = 'Seismic_Network_East_Africa_Day24_Network_v3'
PNG300, PNG600, JPG = OUT / f'{STEM}.png', OUT / f'{STEM}_600dpi.png', OUT / f'{STEM}_facebook.jpg'
POST = ROOT / 'Post_Day24_East_Africa_v3_LinkedIn.txt'
V1 = ROOT.parent / 'Seismic_Network_Package'
LI, FB = ROOT.parent / 'seismic_network_linkedin maps', ROOT.parent / 'seismic_network_facebook maps'
OLD = ((LI, 'Seismic_Network_Day24_Network_v1_600dpi.png', V1 / 'outputs' / 'Seismic_Network_Day24_Network_v1_600dpi.png'), (LI, 'Post_Day24_Seismic_LinkedIn.txt', V1 / 'Post_Day24_Seismic_LinkedIn.txt'),
       (FB, 'Seismic_Network_Day24_Network_v1_facebook.jpg', V1 / 'outputs' / 'Seismic_Network_Day24_Network_v1_facebook.jpg'),
       (LI, 'Seismic_Network_East_Africa_Day24_Network_v2_600dpi.png', OUT / 'Seismic_Network_East_Africa_Day24_Network_v2_600dpi.png'), (LI, 'Post_Day24_East_Africa_LinkedIn.txt', ROOT / 'Post_Day24_East_Africa_v2_LinkedIn.txt'),
       (FB, 'Seismic_Network_East_Africa_Day24_Network_v2_facebook.jpg', OUT / 'Seismic_Network_East_Africa_Day24_Network_v2_facebook.jpg'))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Image.open(PNG600).size == (7200, 8400), Image.open(PNG600).size
im = Image.open(PNG300).convert('RGB'); assert im.size == (3600, 4200), im.size
im.resize((1755, 2048), Image.LANCZOS).save(JPG, quality=90, subsampling=0, optimize=True)
print(f'made {JPG.name}: 1755 x 2048 px, {JPG.stat().st_size / 1e6:.2f} MB')
for folder, name, original in OLD:                                             # earlier versions leave the posting folders (their originals stay where they are)
    f = folder / name
    if f.exists():
        assert original.exists() and sha(f) == sha(original), f'STOP: {f} is not a byte-identical copy of {original}; not removed.'
        f.unlink(); print('   removed the earlier copy', f.relative_to(ROOT.parent), '(original kept in', original.relative_to(ROOT.parent).parent, ')')
for folder, files in ((LI, (PNG600, POST)), (FB, (JPG,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src):
            sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists():
            shutil.copyfile(src, dst)
        assert sha(dst) == sha(src)
        print('  ', dst.relative_to(ROOT.parent))
