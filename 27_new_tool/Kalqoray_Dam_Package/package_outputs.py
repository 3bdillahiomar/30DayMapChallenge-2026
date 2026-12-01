"""Day 27 (Kalqoray dam film): copy the MP4 and its post text into the posting folders next to this package.   ../../.venv/bin/python -I package_outputs.py
Reads outputs/Kalqoray_Dam_Film_v1.mp4 (encode_video.py, checked by check_video.py) and copies
  ../kalqoray_dam_linkedin maps/   the MP4 and Post_Kalqoray_Dam_Film_LinkedIn.txt
  ../kalqoray_dam_facebook maps/   the MP4 (4:5 suits both feeds)
A file that already exists in a posting folder is never overwritten if it differs."""
import hashlib, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; MP4 = OUT / 'Kalqoray_Dam_Film_v1.mp4'; POST = ROOT / 'Post_Kalqoray_Dam_Film_LinkedIn.txt'; sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
chk = (OUT / 'video_check.txt').read_text(encoding='utf-8'); assert MP4.name in chk and 'FAIL' not in chk and str(MP4.stat().st_size) in chk, 'run encode_video.py and check_video.py first'
for folder, files in ((ROOT.parent / 'kalqoray_dam_linkedin maps', (MP4, POST)), (ROOT.parent / 'kalqoray_dam_facebook maps', (MP4,))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
