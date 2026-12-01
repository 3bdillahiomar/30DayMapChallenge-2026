"""#30DayMapChallenge 2026 | Day 23: Taste | Fetch the FAOSTAT bulk file "Crops and livestock products". Needs the network.   python -I fetch_faostat.py

Source: https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip (open, no login; FAO database terms read 2026-11-18: CC BY 4.0 with the attribution format FAO gives, and no suggestion of FAO endorsement).
The zip is saved in downloads/faostat/production_crops_livestock/ with the answer's headers and the time of the request (request.txt), and unpacked into the separate, new directory downloads/faostat/extracted_production/ (only the five expected files, plain names).
A file that is already there is not fetched again; its SHA-256 is compared with the one the map was built from (the file of 2025-12-23 / last modified 2025-12-31). If FAO has published a newer file the check says so, and prepare_data.py refuses to read it.
The request carries the generic User-Agent personal-map-script/1.0 and nothing else about the sender.
"""
import hashlib, time, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = 'https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip'
ZIP_DIR, OUT_DIR = ROOT / 'downloads' / 'faostat' / 'production_crops_livestock', ROOT / 'downloads' / 'faostat' / 'extracted_production'
ZIP = ZIP_DIR / 'Production_Crops_Livestock_E_All_Data_(Normalized).zip'
SHA = 'c5835418c18f9322e7decbd6800f93a216eaae3cdfa31acb08f0518c0c6d6853'
NAMES = ['Production_Crops_Livestock_E_All_Data_(Normalized).csv', 'Production_Crops_Livestock_E_AreaCodes.csv', 'Production_Crops_Livestock_E_Elements.csv', 'Production_Crops_Livestock_E_Flags.csv', 'Production_Crops_Livestock_E_ItemCodes.csv']
ZIP_DIR.mkdir(parents=True, exist_ok=True)
if not ZIP.exists():
    req = urllib.request.Request(URL, headers={'User-Agent': 'personal-map-script/1.0'})
    with urllib.request.urlopen(req, timeout=300) as r:
        (ZIP_DIR / 'headers.txt').write_text(''.join(f'{k}: {v}\n' for k, v in r.headers.items()), encoding='utf-8'); ZIP.write_bytes(r.read())
    (ZIP_DIR / 'request.txt').write_text(URL + '\n' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + '\n', encoding='utf-8'); print('downloaded', ZIP.name, ZIP.stat().st_size, 'bytes')
else:
    print('already fetched:', ZIP.name, ZIP.stat().st_size, 'bytes')
h = hashlib.sha256(ZIP.read_bytes()).hexdigest()
print('SHA-256', h, '(the file the map was built from)' if h == SHA else '(DIFFERENT from the file the map was built from: prepare_data.py will refuse it)')
OUT_DIR.mkdir(parents=True, exist_ok=True)
if not any(OUT_DIR.iterdir()):
    with zipfile.ZipFile(ZIP) as z:
        assert sorted(z.namelist()) == sorted(NAMES), z.namelist()
        for n in NAMES: z.extract(n, OUT_DIR)
    print('unpacked into', OUT_DIR.relative_to(ROOT))
else:
    print('already unpacked:', sorted(p.name for p in OUT_DIR.iterdir()) == sorted(NAMES))
