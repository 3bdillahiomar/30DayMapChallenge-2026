"""Shared geometry of the Gulf of Aden chart (imported by prepare_chart.py, validate_chart.py and make_chart.py): the frame, the Mercator transform to page pixels, and the pen wobble."""
import math
import numpy as np
LON0, LON1, LAT0, LAT1 = 41.0, 55.0, 4.0, 17.2                 # the chart (degrees)
CLIP = (40.5, 3.5, 55.5, 17.7)                                 # land is cut a little wider than the chart
PAGE_W, PAGE_H = 3600, 4200                                    # page in pixels at 300 dpi
CX0, CY0, CW = 300, 560, 3000                                  # inner chart box: left, top, width (px at 300 dpi)
R = 6378137.0                                                  # sphere of the Mercator plane (m)
SX = CW / math.radians(LON1 - LON0)                            # px per radian of longitude
merc = lambda lat: np.log(np.tan(np.pi / 4 + np.radians(np.asarray(lat, float)) / 2))
MY1 = float(merc(LAT1)); CH = SX * (MY1 - float(merc(LAT0)))   # chart height (px)
def to_px(lon, lat): return CX0 + SX * np.radians(np.asarray(lon, float) - LON0), CY0 + SX * (MY1 - merc(lat))
def km_per_px(lat): return R * math.cos(math.radians(lat)) / SX / 1000
WOBBLE_AMP = 1.3                                               # px at 300 dpi; the largest possible displacement is 2.6 x this (3.4 px, about 1.7 km)
def arclen(P): return np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
def wobble(P, seed, amp=WOBBLE_AMP):
    """Pen wobble: a smooth displacement along the line made of three sines (wavelengths 140, 47 and 17 px); returns the displaced points."""
    P = np.asarray(P, float); s = arclen(P); rng = np.random.default_rng(seed); out = P.copy()
    for wl, a in ((140.0, 1.0), (47.0, 0.55), (17.0, 0.30)):
        ph = rng.uniform(0, 2 * np.pi, 2); out[:, 0] += amp * a * np.sin(2 * np.pi * s / wl + ph[0]); out[:, 1] += amp * a * np.sin(2 * np.pi * s / (wl * 1.13) + ph[1])
    return out
def densify(P, step=6.0):
    P = np.asarray(P, float); s = arclen(P); n = max(2, int(s[-1] / step) + 1); t = np.linspace(0, s[-1], n); return np.column_stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])])
ROSES = [(45.8, 11.7, 0.62), (52.6, 7.6, 1.25)]                # compass roses (lon, lat, radius in degrees of longitude), both at sea
