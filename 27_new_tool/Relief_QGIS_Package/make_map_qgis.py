"""#30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa. Version 1, made in QGIS 4.0.3.

Run with the PyQGIS that ships in the QGIS app, without a window:
  QT_QPA_PLATFORM=offscreen /Applications/QGIS-final-4_0_3.app/Contents/MacOS/python -I make_map_qgis.py      (or: python3 -I run_make_map.py, which sets the environment)

QGIS builds everything here: the project and its layers (elevation tint, multidirectional hillshade, contour lines with labels, main roads, three places), their styles (a colour ramp, a Multiply blend mode for the shading, rule-based symbols and labels, labels that read the height out of the
elevation raster with raster_value()), and the page: a print layout of 12 x 14 in (the series' page) with the map, the title and source bands, a colour bar, a scale bar and a north arrow, exported by QGIS's own layout exporter (QgsLayoutExporter) to PNG at 300 dpi (3600 x 4200 px), or at 600 dpi.
The project is also saved as Relief_QGIS_Day27.qgz with relative paths, so that it opens in QGIS with the same layers, styles and layout.
Reads data/ (made by process_terrain.py). Writes outputs/Relief_QGIS_Day27_NewTool_v1.png (MAP_DPI=600 for the large one), ../Relief_QGIS_Day27.qgz and outputs/Relief_QGIS_Key_numbers.json.
MAP_PREVIEW=1 draws a draft (80 dpi, or MAP_DPI) to MAP_PREVIEW_OUT and writes no project and no tables.
"""
import json, math, os, sys
from pathlib import Path
from qgis.core import (Qgis, QgsApplication, QgsColorRampShader, QgsContrastEnhancement, QgsCoordinateReferenceSystem, QgsFillSymbol, QgsLayoutExporter, QgsLayoutItemLabel, QgsLayoutItemMap, QgsLayoutItemPicture, QgsLayoutItemScaleBar,
                       QgsLayoutItemShape, QgsLayoutMeasurement, QgsLayoutPoint, QgsLayoutSize, QgsLineSymbol, QgsMarkerSymbol, QgsPalLayerSettings, QgsPrintLayout, QgsProject, QgsRasterLayer, QgsRasterShader, QgsRectangle, QgsRuleBasedLabeling,
                       QgsRuleBasedRenderer, QgsSingleBandGrayRenderer, QgsSingleBandPseudoColorRenderer, QgsSingleSymbolRenderer, QgsTextBufferSettings, QgsTextFormat, QgsVectorLayer, QgsReadWriteContext, QgsPointXY, QgsPoint)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont, QPainter

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'outputs'; OUT.mkdir(exist_ok=True)
DPI = int(os.environ.get('MAP_DPI', '300')); PREVIEW = os.environ.get('MAP_PREVIEW') == '1'
STEM = 'Relief_QGIS_Day27_NewTool_v1'
PNG = Path(os.environ['MAP_PREVIEW_OUT']) if PREVIEW else OUT / f"{STEM}{'' if DPI == 300 else f'_{DPI}dpi'}.png"
if PREVIEW: DPI = int(os.environ.get('MAP_DPI', '80'))
PAL = dict(bg='#F0E9DF', band='#FBF8F1', ink='#182A36', muted='#6A6556', teal='#1E788A', rule='#D8CFBC', terra='#C05436')
SEAC, FONT = '#DCE7E9', 'Helvetica Neue'
RAMP = [(0, '#EFE9D8'), (250, '#E6D9B8'), (500, '#DCC799'), (750, '#CFAE7C'), (1000, '#BF925F'), (1300, '#AB7650'), (1600, '#94583F'), (2000, '#7B3F34')]      # metres, colour
EXTENT = QgsRectangle(345000, 1000000, 585000, 1210000)
if not PREVIEW:
    V = json.loads((DATA / 'terrain_validation_log.json').read_text(encoding='utf-8')); assert V['passed']

QgsApplication.setPrefixPath('/Applications/QGIS-final-4_0_3.app/Contents/MacOS', True)
app = QgsApplication([], False); app.initQgis()
project = QgsProject.instance(); project.setCrs(QgsCoordinateReferenceSystem('EPSG:32638')); project.setTitle('Day 27: the climb from the sea to Hargeisa (QGIS 4)')
hexq = lambda h, a=255: QColor(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)

# ---------------------------------------------------------------- layers
dem_all = QgsRasterLayer(str(DATA / 'dem_utm38n_30m.tif'), 'dem_all'); dem = QgsRasterLayer(str(DATA / 'dem_land_utm38n_30m.tif'), 'Elevation'); hill = QgsRasterLayer(str(DATA / 'hillshade_multidirectional.tif'), 'Hillshade')
cont = QgsVectorLayer(str(DATA / 'contours_100m.gpkg'), 'Contours', 'ogr'); roads = QgsVectorLayer(str(DATA / 'roads_main.gpkg'), 'Main roads', 'ogr'); places = QgsVectorLayer(str(DATA / 'places.gpkg'), 'Places', 'ogr')
for l in (dem_all, dem, hill, cont, roads, places): assert l.isValid(), l.name()
# the tint: an interpolated colour ramp (the sea is NoData and stays clear)
shader = QgsRasterShader(); ramp = QgsColorRampShader(); ramp.setColorRampType(QgsColorRampShader.Type.Interpolated)
ramp.setColorRampItemList([QgsColorRampShader.ColorRampItem(float(v), hexq(c), f'{v} m') for v, c in RAMP]); shader.setRasterShaderFunction(ramp)
dem.setRenderer(QgsSingleBandPseudoColorRenderer(dem.dataProvider(), 1, shader))
# the shading: grey values 40 to 177 stretched, multiplied over the tint at 55 per cent
gr = QgsSingleBandGrayRenderer(hill.dataProvider(), 1); ce = QgsContrastEnhancement(hill.dataProvider().dataType(1)); ce.setContrastEnhancementAlgorithm(QgsContrastEnhancement.ContrastEnhancementAlgorithm.StretchToMinimumMaximum)
ce.setMinimumValue(40); ce.setMaximumValue(177); gr.setContrastEnhancement(ce); hill.setRenderer(gr); hill.setBlendMode(QPainter.CompositionMode.CompositionMode_Multiply); hill.setOpacity(0.55)
# contours: a thin line every 100 m, a stronger one every 500 m, labelled
thin = QgsLineSymbol.createSimple({'color': '107,91,69,95', 'width': '0.10', 'capstyle': 'round', 'joinstyle': 'round'}); idx = QgsLineSymbol.createSimple({'color': '107,91,69,200', 'width': '0.26', 'capstyle': 'round', 'joinstyle': 'round'})
root = QgsRuleBasedRenderer.Rule(None); root.appendChild(QgsRuleBasedRenderer.Rule(thin, filterExp='"ELEV" % 500 != 0', label='every 100 m')); root.appendChild(QgsRuleBasedRenderer.Rule(idx, filterExp='"ELEV" % 500 = 0', label='every 500 m'))
cont.setRenderer(QgsRuleBasedRenderer(root))
def text_format(size, color, bold=False, buffer_mm=0.0, buffer_color=PAL['band']):
    f = QgsTextFormat(); qf = QFont(FONT); qf.setBold(bold); f.setFont(qf); f.setSize(size); f.setSizeUnit(Qgis.RenderUnit.Points); f.setColor(hexq(color))
    if buffer_mm > 0:
        b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(buffer_mm); b.setSizeUnit(Qgis.RenderUnit.Millimeters); b.setColor(hexq(buffer_color)); f.setBuffer(b)
    return f
lab = QgsPalLayerSettings(); lab.fieldName = "format_number(\"ELEV\", 0) || ' m'"; lab.isExpression = True; lab.placement = Qgis.LabelPlacement.Curved; lab.setFormat(text_format(7.5, '#4F4434', False, 0.6, '#EAE2CF'))
lab.repeatDistance = 90.0; lab.repeatDistanceUnit = Qgis.RenderUnit.Millimeters; lab.labelPerPart = False; lab.priority = 4
lroot = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings()); lroot.appendChild(QgsRuleBasedLabeling.Rule(lab, filterExp='"ELEV" % 500 = 0 AND "ELEV" > 0', description='every 500 m'))
cont.setLabeling(QgsRuleBasedLabeling(lroot)); cont.setLabelsEnabled(True)
# main roads
roads.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'color': '#33291D', 'width': '0.30', 'capstyle': 'round', 'joinstyle': 'round'})))
# the three places: a dot, the name and the height read from the elevation raster at the point
pm = QgsMarkerSymbol.createSimple({'name': 'circle', 'color': PAL['terra'], 'outline_color': PAL['ink'], 'outline_width': '0.35', 'size': '3.2'})
places.setRenderer(QgsSingleSymbolRenderer(pm))
EXPR = ("\"name\" || '\\n' || CASE WHEN raster_value('dem_all', 1, $geometry) < 15 THEN 'near sea level' ELSE format_number(round(raster_value('dem_all', 1, $geometry), -1), 0) || ' m' END")
proot = QgsRuleBasedLabeling.Rule(QgsPalLayerSettings())
for name, quad, dist in (('Hargeisa', Qgis.LabelQuadrantPosition.Right, 3.6), ('Berbera', Qgis.LabelQuadrantPosition.AboveLeft, 3.4), ('Burco', Qgis.LabelQuadrantPosition.Below, 3.4)):
    s = QgsPalLayerSettings(); s.fieldName = EXPR; s.isExpression = True; s.placement = Qgis.LabelPlacement.OverPoint; s.quadOffset = quad; s.dist = dist; s.distUnits = Qgis.RenderUnit.Millimeters; s.priority = 10; s.setFormat(text_format(12.5, PAL['ink'], True, 0.9))
    proot.appendChild(QgsRuleBasedLabeling.Rule(s, filterExp=f'"name" = \'{name}\'', description=name))
places.setLabeling(QgsRuleBasedLabeling(proot)); places.setLabelsEnabled(True)
for l in (places, roads, cont, hill, dem, dem_all): project.addMapLayer(l, False)
tree = project.layerTreeRoot()
for l in (places, roads, cont, hill, dem, dem_all): tree.addLayer(l)                      # top of the list first: the map follows the layer tree, so the project stores no absolute path in the layout
tree.findLayer(dem_all.id()).setItemVisibilityChecked(False)                               # the elevation with the sea is only read by the labels (raster_value), not drawn

# ---------------------------------------------------------------- the page (12 x 14 in, the series' page), in millimetres
IN = 25.4; PW, PH = 304.8, 355.6                                                              # 12 x 14 in exactly (12 * 25.4 in floating point is 304.79999999999995 mm: 3599 px at 300 dpi)
layout = QgsPrintLayout(project); layout.initializeDefaults(); layout.setName('Day 27 page')
layout.pageCollection().page(0).setPageSize(QgsLayoutSize(PW, PH, Qgis.LayoutUnit.Millimeters))
page_fill = QgsFillSymbol.createSimple({'color': PAL['bg'], 'outline_style': 'no'}); layout.pageCollection().page(0).setPageStyleSymbol(page_fill)
U = Qgis.LayoutUnit.Millimeters
def place(item, x, y, w, h): item.attemptMove(QgsLayoutPoint(x, y, U)); item.attemptResize(QgsLayoutSize(w, h, U)); layout.addLayoutItem(item); return item
def rect(x, y, w, h, color, line=None):
    s = QgsLayoutItemShape(layout); s.setShapeType(QgsLayoutItemShape.Shape.Rectangle)
    sym = QgsFillSymbol.createSimple({'color': color, 'outline_style': 'no'} if line is None else {'color': color, 'outline_color': line, 'outline_width': '0.2'}); s.setSymbol(sym); return place(s, x, y, w, h)
def text(x, y, w, h, s, size, color, bold=False, align=Qt.AlignmentFlag.AlignLeft, valign=Qt.AlignmentFlag.AlignVCenter):
    t = QgsLayoutItemLabel(layout); t.setText(s); f = QFont(FONT); f.setBold(bold); f.setPointSizeF(size); t.setFont(f); t.setFontColor(hexq(color)); t.setHAlign(align); t.setVAlign(valign); t.setMargin(0); return place(t, x, y, w, h)
CEN = Qt.AlignmentFlag.AlignHCenter
TOP_H, BOT_H = 1.47 * IN, 1.32 * IN
rect(0, 0, PW, TOP_H, PAL['band']); rect(0, PH - BOT_H, PW, BOT_H, PAL['band']); rect(0, TOP_H - 0.12, PW, 0.12, PAL['rule']); rect(0, PH - BOT_H, PW, 0.12, PAL['rule'])
text(0, 0.30 * IN, PW, 0.30 * IN, '#30DAYMAPCHALLENGE 2026  ·  DAY 27  ·  NEW TOOL', 11, PAL['teal'], True, CEN)
title = '   '.join(' '.join(w) for w in 'THE CLIMB FROM THE SEA TO HARGEISA'.split()); text(0, 0.56 * IN, PW, 0.45 * IN, title, 19, PAL['ink'], True, CEN)
SUB = 'Relief map made in QGIS 4. Berbera is on the coast. Hargeisa, 142 km away in a straight line, is about 1,260 m above the sea.'
text(0, 1.04 * IN, PW, 0.30 * IN, SUB, 10.2, PAL['muted'], False, CEN)
MAP_W, MAP_H = 11.2 * IN, 11.2 * IN * 210 / 240; MAP_X = (PW - MAP_W) / 2; MAP_Y = TOP_H + (PH - TOP_H - BOT_H - MAP_H) / 2
m = QgsLayoutItemMap(layout); place(m, MAP_X, MAP_Y, MAP_W, MAP_H); m.setCrs(QgsCoordinateReferenceSystem('EPSG:32638')); m.setExtent(EXTENT); 
m.setBackgroundEnabled(True); m.setBackgroundColor(hexq(SEAC)); m.setFrameEnabled(True); m.setFrameStrokeColor(hexq(PAL['muted'])); m.setFrameStrokeWidth(QgsLayoutMeasurement(0.25, U)); m.setId('map')
m.setExtent(EXTENT)

# colour bar, scale bar and north arrow in the sea strip at the top of the map (nothing is drawn there)
bx, by, bw, bh = MAP_X + 8, MAP_Y + 10, 92.0, 5.0
def ramp_color(v):
    for (v0, c0), (v1, c1) in zip(RAMP[:-1], RAMP[1:]):
        if v0 <= v <= v1:
            t = (v - v0) / (v1 - v0); a, b = hexq(c0), hexq(c1); return QColor(round(a.red() + t * (b.red() - a.red())), round(a.green() + t * (b.green() - a.green())), round(a.blue() + t * (b.blue() - a.blue())))
    return hexq(RAMP[-1][1])
N_SEG = 240
text(bx, by - 8.2, bw + 20, 4.5, 'HEIGHT ABOVE THE SEA', 8.6, PAL['teal'], True)
for k in range(N_SEG): rect(bx + k * bw / N_SEG, by, bw / N_SEG + 0.05, bh, ramp_color(2000.0 * (k + 0.5) / N_SEG).name())
for v in (0, 500, 1000, 1500, 2000):
    xx = bx + bw * v / 2000.0; rect(xx - 0.1, by + bh, 0.2, 1.6, PAL['ink']); text(xx - 10, by + bh + 1.8, 20, 4.2, f'{v:,} m', 8.2, PAL['ink'], False, CEN)
rect(bx - 0.2, by - 0.2, bw + 0.4, 0.2, PAL['ink']); rect(bx - 0.2, by + bh, bw + 0.4, 0.2, PAL['ink'])
sb = QgsLayoutItemScaleBar(layout); sb.setLinkedMap(m); sb.setUnits(Qgis.DistanceUnit.Kilometers); sb.setNumberOfSegments(2); sb.setNumberOfSegmentsLeft(0); sb.setUnitsPerSegment(25); sb.setUnitLabel('km'); sb.setStyle('Single Box')
sf = QFont(FONT); sf.setPointSizeF(8.5); sb.setFont(sf); sb.setFontColor(hexq(PAL['ink'])); sb.setBoxContentSpace(1.5); sb.setHeight(2.2); place(sb, MAP_X + MAP_W - 70, MAP_Y + 9.5, 60, 14)
na = QgsLayoutItemPicture(layout); na.setPicturePath('/Applications/QGIS-final-4_0_3.app/Contents/Resources/qgis/svg/arrows/NorthArrow_02.svg'); na.setLinkedMap(m); na.setSvgFillColor(hexq(PAL['ink'])); na.setSvgStrokeColor(hexq(PAL['ink'])); na.setSvgStrokeWidth(0.2); place(na, MAP_X + MAP_W - 100, MAP_Y + 7, 11, 14)
# the source band
srcs = [('Elevation', 'Copernicus GLO-30 DEM, 30 m (produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved); sea masked, shading and contours by QGIS.'),
        ('Roads, places', '© OpenStreetMap contributors (ODbL), trunk and primary roads, HOT export of 22 June 2026. Places: Natural Earth (public domain). UTM zone 38N. Made in QGIS 4.0.3.')]
text(0.63 * IN, PH - BOT_H + 0.12 * IN, 3 * IN, 0.2 * IN, 'SOURCES', 8.6, PAL['teal'], True)
yy = PH - BOT_H + 0.33 * IN
for label, t_ in srcs:
    text(0.63 * IN, yy, 1.1 * IN, 0.2 * IN, label, 8.8, PAL['ink'], True); n = 2 if len(t_) > 150 else 1
    text(1.75 * IN, yy, 9.9 * IN, 0.19 * IN * n, t_, 8.8, PAL['muted'], False, Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignTop); yy += 0.19 * IN * n + 0.07 * IN
project.layoutManager().addLayout(layout)
ex = QgsLayoutExporter(layout); st = QgsLayoutExporter.ImageExportSettings(); st.dpi = DPI
res = ex.exportToImage(str(PNG), st); assert res == QgsLayoutExporter.ExportResult.Success, res
def strip_png_text(path):
    """QGIS writes text chunks into the PNG, one of them with the time of the export; they are removed so that two exports of the same layout are byte-identical (the pixels are the same either way)"""
    import struct
    raw = Path(path).read_bytes(); assert raw[:8] == b'\x89PNG\r\n\x1a\n'; i = 8; keep = [raw[:8]]
    while i < len(raw):
        n = struct.unpack('>I', raw[i:i + 4])[0]; kind = raw[i + 4:i + 8]
        if kind not in (b'tEXt', b'zTXt', b'iTXt', b'tIME'): keep.append(raw[i:i + 12 + n])
        i += 12 + n
    Path(path).write_bytes(b''.join(keep))
strip_png_text(PNG)
print('exported', PNG, 'dpi', DPI)
if not PREVIEW:
    pts = {f['name']: f.geometry().asPoint() for f in places.getFeatures()}
    el = {n: dem_all.dataProvider().sample(QgsPointXY(p.x(), p.y()), 1)[0] for n, p in pts.items()}
    (OUT / 'Relief_QGIS_Key_numbers.json').write_text(json.dumps(dict(qgis=Qgis.version(), dem_at_the_places_m={k: round(v, 1) for k, v in el.items()}, extent_epsg32638=[EXTENT.xMinimum(), EXTENT.xMaximum(), EXTENT.yMinimum(), EXTENT.yMaximum()], page_mm=[PW, PH], ramp=RAMP), indent=2) + '\n', encoding='utf-8')
    project.setFilePathStorage(Qgis.FilePathType.Relative); qgz = ROOT / 'Relief_QGIS_Day27.qgz'; assert project.write(str(qgz)), 'project not written'; print('project', qgz)
app.exitQgis()
