"""Shared settings for the Day 27 scripts: where QGIS 4 is, and how to run qgis_process and the bundled Python without a window."""
import os, subprocess
from pathlib import Path
APP = Path('/Applications/QGIS-final-4_0_3.app/Contents')
QGIS_PROCESS, QGIS_PYTHON = APP / 'MacOS' / 'qgis_process', APP / 'MacOS' / 'python'
ENV = {**os.environ, 'QT_QPA_PLATFORM': 'offscreen', 'PROJ_DATA': str(APP / 'Resources' / 'qgis' / 'proj'), 'PATH': '/opt/homebrew/bin:/usr/bin:/bin'}
def qgis_version():
    out = subprocess.run([str(QGIS_PROCESS), '--version'], capture_output=True, text=True, env=ENV).stdout
    return {l.split(' version')[0] if ' version' in l else l.split(' ')[0]: l for l in out.splitlines() if l.strip()}
def run_algorithm(alg, **params):
    """qgis_process run <alg> - with the parameters as JSON on stdin (lists work for layers); returns the text it printed (stops if it fails)"""
    import json
    body = json.dumps({'inputs': {k: (str(v) if isinstance(v, Path) else v) for k, v in params.items()}})
    r = subprocess.run([str(QGIS_PROCESS), 'run', alg, '-'], input=body, capture_output=True, text=True, env=ENV); assert r.returncode == 0 and '"results"' in r.stdout, (alg, r.stdout[-800:], r.stderr[-600:]); return r.stdout
