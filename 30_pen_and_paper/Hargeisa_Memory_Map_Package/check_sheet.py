"""Day 30 (Hargeisa from memory): checks of the blank sheet.   ../../.venv/bin/python -I check_sheet.py   (PROJ's gdaltransform)
The PDF is A4 landscape; 1 km is 16.667 mm at 1:60,000; the grid lines are 1 km apart; the four black squares are centred on the corners of the frame; the airport and the independence monument (OpenStreetMap positions through Nominatim, 2026-12-01) lie inside the frame."""
import json, re, shutil, subprocess
from pathlib import Path
R = Path(__file__).resolve().parent; spec = json.loads((R / 'sheet' / 'sheet_spec.json').read_text(encoding='utf-8')); pdf = (R / 'sheet' / 'Hargeisa_Memory_Map_Sheet_A4.pdf').read_bytes()
mb = [float(v) for v in re.search(rb'/MediaBox \[ ?([^\]]+)\]', pdf).group(1).split()]; assert abs(mb[2] - 841.89) < 0.1 and abs(mb[3] - 595.28) < 0.1, mb
km = 1e6 / spec['scale']; assert abs(spec['km_on_sheet_mm'] - km) < 1e-3 and abs(spec['frame_mm']['w'] / km - 16.2) < 1e-9 and abs(spec['frame_mm']['h'] / km - 10.44) < 1e-9
f = spec['frame_mm']; c = spec['fiducials_mm']['centres']; assert c['top_left'] == [f['x0'], f['y0_from_top']] and c['bottom_right'] == [f['x0'] + f['w'], f['y0_from_top'] + f['h']] and c['top_right'][0] - c['top_left'][0] == f['w']
lat0, lon0 = spec['centre_lat_lon']; env = {'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}; res = {}
for name, lat, lon in (('airport', 9.5126191, 44.0798539), ('independence monument', 9.5468366, 44.0749356)):
    o = subprocess.run([shutil.which('gdaltransform', path=env['PATH']), '-s_srs', 'EPSG:4326', '-t_srs', f'+proj=laea +lat_0={lat0} +lon_0={lon0} +datum=WGS84 +units=m'], input=f'{lon!r} {lat!r}\n', capture_output=True, text=True, env=env, check=True).stdout.split(); e, n = float(o[0]) / 1000, float(o[1]) / 1000
    assert abs(e) < f['w'] / km / 2 and abs(n) < f['h'] / km / 2, (name, e, n); res[name] = {'km_east': round(e, 2), 'km_north': round(n, 2)}
print('sheet checks passed: A4 landscape, 1 km = %.3f mm, frame 16.2 x 10.44 km, fiducials on the frame corners, inside the frame:' % km, res)
