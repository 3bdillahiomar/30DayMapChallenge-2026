"""Run make_map_qgis.py with the PyQGIS that ships in the QGIS app (no window).   python3 -I run_make_map.py     (MAP_DPI=600 for the large PNG; MAP_PREVIEW=1 MAP_PREVIEW_OUT=draft.png for a draft)"""
import os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from qgis_env import QGIS_PYTHON, ENV
env = {**ENV, **{k: v for k, v in os.environ.items() if k in ('MAP_DPI', 'MAP_PREVIEW', 'MAP_PREVIEW_OUT')}}
r = subprocess.run([str(QGIS_PYTHON), str(Path(__file__).resolve().parent / 'make_map_qgis.py')], env=env, capture_output=True, text=True)
lines = [l for l in (r.stdout + r.stderr).splitlines() if not any(s in l for s in ('proj.db', 'error starting plugin', 'ModuleNotFoundError', 'PyQt6.QtWebEngine', 'Traceback (most recent call last):', 'NoneType: None', '_builtin_import', '^^^^', 'from PyQt6', 'File "/Applications/QGIS'))]
print('\n'.join(l for l in lines if l.strip())); sys.exit(r.returncode)
