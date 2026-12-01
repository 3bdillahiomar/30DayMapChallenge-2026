"""#30DayMapChallenge 2026 | one figure for all 30 maps.   ../.venv/bin/python -I make_overview.py   (Pillow and matplotlib's DejaVu fonts; no network)
Reads ../film_30_days/manifest.csv (the map chosen for each day, a neutral short title) and the Facebook image of each map; writes All_30_Maps.png: 3600 x 4250 px, six columns by five rows, each map with its day, theme and title. No city or country is named in the text added here."""
import csv, hashlib, json, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import matplotlib
ROOT = Path(__file__).resolve().parent; REPO = ROOT.parent; FD = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'; font = lambda n, s: ImageFont.truetype(str(FD / n), s)
BG, INK, TEAL, MUTED = (251, 248, 241), (24, 42, 54), (30, 120, 138), (106, 101, 86)
MODE = os.environ.get('FILM_MODE', 'full'); rows = list(csv.DictReader(open(REPO / 'film_30_days' / 'manifest.csv', newline='', encoding='utf-8'))); assert len(rows) == 30
if MODE == 'repo':                                                                             # the public repository: no map that uses an imagery basemap (a substitute, or an empty frame)
    for r in rows: r['file'] = r['repo_file']; r['title'] = r['repo_title'] or r['title']
shown = [r for r in rows if r['file'] and (REPO / r['file']).exists()]; assert MODE == 'repo' or len(shown) == 30
W, H, M, G = 3600, 4250, 120, 36; TW = (W - 2 * M - 5 * G) // 6; TH = round(TW * 2048 / 1755); LH = 96; CELL = TH + LH
page = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(page)
def center(y, text, f, fill): d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
center(96, '#30DAYMAPCHALLENGE  2026', font('DejaVuSans-Bold.ttf', 44), TEAL); center(168, '30 DAYS IN THE WORLD OF MAPS AND GEOSPATIAL DATA', font('DejaVuSans-Bold.ttf', 78), INK); center(280, '30 maps, one a day' if len(shown) == 30 else f'{len(shown)} of the 30 maps', font('DejaVuSans.ttf', 44), MUTED)
Y0 = 400; used = {}
for i, r in enumerate(rows):
    day = int(r['day']); assert day == i + 1; x = M + (i % 6) * (TW + G); y = Y0 + (i // 6) * (CELL + G)
    if r['file'] and (REPO / r['file']).exists(): im = Image.open(REPO / r['file']).convert('RGB').resize((TW, TH), Image.LANCZOS); page.paste(im, (x, y)); used[day] = hashlib.sha256((REPO / r['file']).read_bytes()).hexdigest()
    else: d.text((x + 24, y + 24), 'not shown here', font=font('DejaVuSans.ttf', 30), fill=MUTED); d.text((x + 24, y + 70), 'the map uses an imagery basemap', font=font('DejaVuSans.ttf', 24), fill=MUTED)
    d.rectangle([x - 1, y - 1, x + TW, y + TH], outline=(200, 194, 178), width=2)
    d.text((x, y + TH + 14), f'DAY {day}', font=font('DejaVuSans-Bold.ttf', 30), fill=TEAL); d.text((x + d.textlength(f'DAY {day}', font=font('DejaVuSans-Bold.ttf', 30)) + 14, y + TH + 14), r['theme'].upper(), font=font('DejaVuSans-Bold.ttf', 30), fill=INK)
    d.text((x, y + TH + 56), r['title'], font=font('DejaVuSans.ttf', 28), fill=MUTED); assert d.textlength(f"DAY {day} {r['theme'].upper()}", font=font('DejaVuSans-Bold.ttf', 30)) < TW + 20 and d.textlength(r['title'], font=font('DejaVuSans.ttf', 28)) < TW, r['title']
assert Y0 + 5 * CELL + 4 * G + 80 <= H
NAME = 'All_30_Maps.png' if MODE == 'full' else 'Overview.png'; page.save(ROOT / NAME, optimize=True); (ROOT / ('overview_log.json' if MODE == 'full' else 'overview_repo_log.json')).write_text(json.dumps({'size_px': [W, H], 'maps': len(shown), 'thumbnail_px': [TW, TH], 'images_sha256': used, 'manifest_sha256': hashlib.sha256((REPO / 'film_30_days' / 'manifest.csv').read_bytes()).hexdigest()}, indent=1) + '\n', encoding='utf-8')
print('saved', NAME, round((ROOT / NAME).stat().st_size / 1e6, 1), 'MB;', TW, 'x', TH, 'thumbnails')
