"""Day 22 (Projections), Zooming out from Hargeisa: copy the video and the post text into the posting folders next to the Day 22 map's.

Reads outputs/Hargeisa_Zoom_Out_Day22_Projections.mp4 (made by make_video.py and checked by check_video.py) and copies
  ../hargeisa_zoom_out_linkedin maps/   the silent MP4, the MP4 with piano (..._piano.mp4) and Post_Day22_Zoom_Out_LinkedIn.txt
  ../hargeisa_zoom_out_facebook maps/   the same two MP4 files (4:5 suits both feeds)
A file that already exists in a posting folder is never overwritten if it differs. The Day 22 still and its posting folders (../World_From_Hargeisa_Package/, ../hargeisa_world_distances_*) are not touched.
"""
import hashlib, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'outputs'; MP4 = OUT / 'Hargeisa_Zoom_Out_Day22_Projections.mp4'; PIANO = OUT / 'Hargeisa_Zoom_Out_Day22_Projections_piano.mp4'; POST = ROOT / 'Post_Day22_Zoom_Out_LinkedIn.txt'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert MP4.exists() and PIANO.exists() and (OUT / 'video_check.txt').exists() and (OUT / 'audio_check.txt').exists(), 'run make_video.py, check_video.py, make_music.py, add_music.py and check_audio.py first'
for folder, files in ((ROOT.parent / 'hargeisa_zoom_out_linkedin maps', (MP4, PIANO, POST)), (ROOT.parent / 'hargeisa_zoom_out_facebook maps', (MP4, PIANO))):
    folder.mkdir(exist_ok=True)
    for src in files:
        dst = folder / src.name
        if dst.exists() and sha(dst) != sha(src): sys.exit(f'STOP: {dst} exists and differs from the new {src.name}; not overwritten.')
        if not dst.exists(): shutil.copyfile(src, dst)
        assert sha(dst) == sha(src); print('  ', dst.relative_to(ROOT.parent), f'{dst.stat().st_size / 1e6:.2f} MB')
