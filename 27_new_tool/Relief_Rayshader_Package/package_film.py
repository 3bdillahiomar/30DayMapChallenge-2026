"""Day 27 (New tool), The climb from the sea to Hargeisa (rayshader), the FILM: copy the MP4 and its post text into the posting folders of the rayshader map.   ../../.venv/bin/python -I package_film.py

Reads outputs/Relief_Rayshader_Day27_NewTool_film_v1.mp4 (encode_video.py, checked by check_video.py) and copies
  ../relief_rayshader_linkedin maps/   the MP4 and Post_Day27_Relief_Rayshader_Film_LinkedIn.txt
  ../relief_rayshader_facebook maps/   the MP4 (4:5 suits both feeds)
A file that already exists in a posting folder is never overwritten if it differs. The still map's files there are not touched."""
import hashlib, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent; OUT = ROOT / 'outputs'; MP4 = OUT / 'Relief_Rayshader_Day27_NewTool_film_v1.mp4'; POST = ROOT / 'Post_Day27_Relief_Rayshader_Film_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
chk = (OUT / 'video_check.txt').read_text(encoding='utf-8'); assert MP4.name in chk and 'FAIL' not in chk and str(MP4.stat().st_size) in chk, 'run encode_video.py and check_video.py first'
for folder, files in ((ROOT.parent / 'relief_rayshader_linkedin maps', (MP4, POST)), (ROOT.parent / 'relief_rayshader_facebook maps', (MP4,))):
    assert folder.is_dir(), folder
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.1f} MB')
