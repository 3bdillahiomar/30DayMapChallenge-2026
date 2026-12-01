"""Day 27: open Relief_QGIS_Day27.qgz in QGIS 4 (headless) and check it.   python3 -I check_project.py   (runs QGIS's own Python through run_check_project)
The project must load with six valid layers, its CRS must be EPSG:32638, every layer must be stored with a RELATIVE path (./data/...), the print layout 'Day 27 page' must exist with 12 x 14 in, and no text of the layout may name a country or an area (only Hargeisa, Berbera and Burco are named)."""
import json, re, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '--inner':
    from qgis.core import QgsApplication, QgsProject, QgsLayoutItemLabel
    QgsApplication.setPrefixPath('/Applications/QGIS-final-4_0_3.app/Contents/MacOS', True); app = QgsApplication([], False); app.initQgis()
    p = QgsProject(); assert p.read(str(ROOT / 'Relief_QGIS_Day27.qgz')), 'project does not open'
    layers = p.mapLayers().values(); assert len(layers) == 6 and all(l.isValid() for l in layers), [(l.name(), l.isValid()) for l in layers]
    lay = p.layoutManager().layoutByName('Day 27 page'); assert lay is not None; sz = lay.pageCollection().page(0).pageSize(); assert abs(sz.width() - 304.8) < 0.01 and abs(sz.height() - 355.6) < 0.01, (sz.width(), sz.height())
    texts = [i.text() for i in lay.items() if isinstance(i, QgsLayoutItemLabel)]
    print(json.dumps({'crs': p.crs().authid(), 'layers': sorted(l.name() for l in layers), 'valid': True, 'layout_items': len(list(lay.items())), 'texts': texts})); app.exitQgis(); sys.exit(0)
import subprocess
sys.path.insert(0, str(ROOT)); from qgis_env import QGIS_PYTHON, ENV
r = subprocess.run([str(QGIS_PYTHON), str(Path(__file__).resolve()), '--inner'], env=ENV, capture_output=True, text=True)
line = [l for l in r.stdout.splitlines() if l.startswith('{')]; assert r.returncode == 0 and line, (r.stdout[-500:], r.stderr[-500:])
info = json.loads(line[-1]); assert info['crs'] == 'EPSG:32638' and info['valid'] and len(info['layers']) == 6, info
z = zipfile.ZipFile(ROOT / 'Relief_QGIS_Day27.qgz'); qgs = z.read([n for n in z.namelist() if n.endswith('.qgs')][0]).decode('utf-8')
srcs = [s for s in re.findall(r'<datasource>(.*?)</datasource>', qgs) if s]; assert len(srcs) == 6 and all(s.startswith('./data/') for s in srcs), srcs
assert '/Users/' not in qgs, 'an absolute personal path is stored in the project'
bad = [t for t in info['texts'] if re.search(r'\b(Somali\w*|Somaliland|Ethiopia\w*|Djibouti|Yemen|Africa\w*|Kenya|Sudan)\b', t)]; assert not bad, bad
out = {'passed': True, 'qgis_loads_the_project': True, 'crs': info['crs'], 'layers': info['layers'], 'datasources': srcs, 'layout_items': info['layout_items'], 'layout_texts': info['texts']}
(ROOT / 'data' / 'project_check.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8'); print(json.dumps(out, indent=1, ensure_ascii=False))
