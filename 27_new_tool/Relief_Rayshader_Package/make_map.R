# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa. Version 1 of the rayshader map (a second Day 27 map; the QGIS map is in ../Relief_QGIS_Package/). Step 5: the page, drawn in R (ragg). No network.
#   ../../.r-env/bin/Rscript --vanilla make_map.R          MAP_DPI=600 for the large PNG (7200 x 8400 px); default 300 (3600 x 4200 px)
#   MAP_PREVIEW=1 MAP_PREVIEW_OUT=... [MAP_SCENE=... MAP_POINTS=...] draws a draft before the checks have run (never used for the packaged files).
#
# The page of the series (12 x 14 in): title band, the 3D picture across the full width (render_scene.R: data/scene.png at 600 dpi, data/scene_half.png at 300 dpi, placed pixel for pixel), the key and the sources.
# On the picture: Berbera and Hargeisa (dots where render_scene.R found them, data/scene_points.csv), the straight line between them, the name of the sea, and a north arrow lying on the sea (its two ends are found the same way).
# The numbers in the labels come from the data: Hargeisa's height from data/places.csv (the 30 m tiles at Natural Earth's point, rounded to 10 m), the distance from data/validation_log.json (Vincenty, rounded to 1 km).
# No country or area is named and no border is drawn. Typeface: DejaVu Sans, the files that ship with matplotlib in the series' Python folder (the typeface of the other maps).
# Writes outputs/Relief_Rayshader_Day27_NewTool_v1.png (or _600dpi.png) and outputs/Relief_Rayshader_Key_numbers.json.
suppressPackageStartupMessages({library(ragg); library(systemfonts); library(png); library(jsonlite)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data"); OUT <- file.path(ROOT, "outputs"); dir.create(OUT, showWarnings = FALSE)
DPI <- as.integer(Sys.getenv("MAP_DPI", "300")); PREVIEW <- Sys.getenv("MAP_PREVIEW") == "1"; stopifnot(DPI %in% c(300, 600)); STEM <- "Relief_Rayshader_Day27_NewTool_v1"
outfile <- if (PREVIEW) Sys.getenv("MAP_PREVIEW_OUT") else file.path(OUT, paste0(STEM, if (DPI == 300) "" else "_600dpi", ".png"))
env_or <- function(k, d) if (PREVIEW && nzchar(Sys.getenv(k))) Sys.getenv(k) else d
scene_file <- env_or("MAP_SCENE", file.path(DATA, if (DPI == 600) "scene.png" else "scene_half.png")); points_file <- env_or("MAP_POINTS", file.path(DATA, "scene_points.csv")); render_log <- env_or("MAP_RENDER_LOG", file.path(DATA, "render_log.json"))
V <- fromJSON(file.path(DATA, "validation_log.json")); stopifnot(isTRUE(V$passed), V$checks_done == 5)
if (!PREVIEW) { C <- fromJSON(file.path(DATA, "scene_check.json")); stopifnot(isTRUE(C$passed), C$checks_done == 5) }
S <- fromJSON(file.path(DATA, "strip.json")); P <- read.csv(file.path(DATA, "places.csv"), stringsAsFactors = FALSE); Q <- read.csv(points_file, stringsAsFactors = FALSE); R <- fromJSON(render_log)
PAL <- list(band = "#FBF8F1", ink = "#182A36", muted = "#6A6556", teal = "#1E788A", sea_ink = "#4D7480")
ttf <- Sys.glob(file.path(ROOT, "..", "..", ".venv", "lib", "python3*", "site-packages", "matplotlib", "mpl-data", "fonts", "ttf"))[1]; stopifnot(file.exists(file.path(ttf, "DejaVuSans.ttf")))
register_font("SeriesSans", plain = file.path(ttf, "DejaVuSans.ttf"), bold = file.path(ttf, "DejaVuSans-Bold.ttf"), italic = file.path(ttf, "DejaVuSans-Oblique.ttf"), bolditalic = file.path(ttf, "DejaVuSans-BoldOblique.ttf"))
# ---- numbers for the labels
height_h <- round(P$height_30m[P$name == "Hargeisa"], -1); height_b <- P$height_30m[P$name == "Berbera"]; dist_km <- round(V$checks$`2`$berbera_to_hargeisa_ellipsoid_km); EX <- R$vertical_exaggeration
stopifnot(height_h == 1260, height_b < 20, dist_km == 142, EX == 5); fmt <- function(v) format(v, big.mark = ",", trim = TRUE)
strip_km <- c(S$columns_across, S$rows_along) * S$cell_m / 1000
# ---- the page
PW <- 12; PH <- 14; CAN_H <- 6280 / 600; Y_TOP <- PH - 1.30; Y_BOT <- Y_TOP - CAN_H                      # the picture: full width, from 1.30 in below the top edge
agg_png(outfile, width = PW * DPI, height = PH * DPI, units = "px", res = DPI, background = PAL$band)
par(mar = c(0, 0, 0, 0), xaxs = "i", yaxs = "i", family = "SeriesSans", lend = "butt"); plot.new(); plot.window(c(0, PW), c(0, PH))
img <- readPNG(scene_file, native = TRUE); if (!PREVIEW) stopifnot(dim(img)[2] == PW * DPI, dim(img)[1] == round(CAN_H * DPI))
rasterImage(img, 0, Y_BOT, PW, Y_TOP, interpolate = PREVIEW)
texts <- list()
TXT <- function(x, y, s, pt, col = PAL$ink, font = 1, adj = c(0, 0.5), halo = NULL) {
  cex <- pt / 12; w <- strwidth(s, units = "inches", cex = cex, font = font); h <- strheight(s, units = "inches", cex = cex, font = font)
  if (!is.null(halo)) for (rr in c(0.011, 0.006)) for (a in seq(0, 2 * pi, length.out = 25)[-25]) text(x + rr * cos(a), y + rr * sin(a), s, cex = cex, col = halo, font = font, adj = adj)      # a thin light edge so that the words read on the brown land
  text(x, y, s, cex = cex, col = col, font = font, adj = adj)
  texts[[length(texts) + 1]] <<- list(s = s, x0 = x - adj[1] * w, x1 = x + (1 - adj[1]) * w, y0 = y - adj[2] * h, y1 = y + (1 - adj[2]) * h)
}
spaced <- function(s) paste(strsplit(s, "")[[1]], collapse = " ")
# ---- title band
TXT(PW / 2, PH - 0.36, "#30DAYMAPCHALLENGE 2026  ·  DAY 27  ·  NEW TOOL", 11, PAL$teal, 2, c(0.5, 0.5))
TXT(PW / 2, PH - 0.80, spaced("THE CLIMB FROM THE SEA TO HARGEISA"), 16, PAL$ink, 2, c(0.5, 0.5))
TXT(PW / 2, PH - 1.14, "The land between Berbera and Hargeisa as a 3D model, seen from above the sea, looking south-west. Made in R with rayshader.", 10, PAL$muted, 1, c(0.5, 0.5))
# ---- on the picture
pos <- function(nm) c(PW * Q$x_frac[Q$name == nm], Y_TOP - CAN_H * Q$y_frac[Q$name == nm])
b <- pos("Berbera"); hg <- pos("Hargeisa"); at <- pos("arrow_tail"); ah <- pos("arrow_head")
segments(b[1], b[2], hg[1], hg[2], col = adjustcolor(PAL$ink, 0.75), lwd = 1.1, lty = "63")                # the straight line Berbera - Hargeisa
points(c(b[1], hg[1]), c(b[2], hg[2]), pch = 21, bg = PAL$band, col = PAL$ink, cex = 1.15, lwd = 1.5)
TXT(hg[1] + 0.16, hg[2] + 0.02, "Hargeisa", 11, PAL$ink, 2, c(0, 0), halo = "#F0E2C8")
TXT(hg[1] + 0.16, hg[2] - 0.16, sprintf("about %s m above the sea", fmt(height_h)), 8.8, PAL$ink, 1, c(0, 0.5), halo = "#F0E2C8")
TXT(hg[1] + 0.16, hg[2] - 0.34, sprintf("%d km from Berbera in a straight line", dist_km), 8.8, PAL$ink, 1, c(0, 0.5), halo = "#F0E2C8")
TXT(b[1] + 0.16, b[2] + 0.02, "Berbera", 11, PAL$ink, 2, c(0, 0))
TXT(b[1] + 0.16, b[2] - 0.16, "near sea level", 8.8, PAL$ink, 1, c(0, 0.5))
GULF <- c(0.705, 0.685); TXT(PW * GULF[1], Y_TOP - CAN_H * GULF[2], spaced("Gulf of Aden"), 10, PAL$sea_ink, 3, c(0.5, 0.5))
arrows(at[1], at[2], ah[1], ah[2], length = 0.09, angle = 24, lwd = 1.7, col = PAL$ink); d <- (ah - at) / sqrt(sum((ah - at)^2)); TXT(ah[1] + 0.17 * d[1], ah[2] + 0.17 * d[2], "N", 9.5, PAL$ink, 2, c(0.5, 0.5))
# ---- key: colour by height
RAMP <- unlist(R$ramp); RAMP_AT <- as.numeric(names(RAMP)); KX <- 0.63; KW <- 3.2; KY <- 2.02; KH <- 0.17
TXT(KX, KY + KH + 0.20, "height above the sea, m", 8.8, PAL$ink, 2)
n <- 400; hv <- seq(0, 2000, length.out = n + 1); mid <- (hv[-1] + hv[-(n + 1)]) / 2; cr <- colorRamp(RAMP, space = "rgb")                                                # the same straight-line colour ramp as the picture's texture
seg <- findInterval(mid, RAMP_AT, rightmost.closed = TRUE); fr <- (mid - RAMP_AT[seg]) / (RAMP_AT[seg + 1] - RAMP_AT[seg]); c0 <- col2rgb(RAMP[seg]); c1 <- col2rgb(RAMP[seg + 1]); cols <- rgb(t(c0 + (c1 - c0) * rep(fr, each = 3)), maxColorValue = 255)
rect(KX + KW * hv[-(n + 1)] / 2000, KY, KX + KW * hv[-1] / 2000 + 0.002, KY + KH, col = cols, border = NA); rect(KX, KY, KX + KW, KY + KH, col = NA, border = PAL$muted, lwd = 0.6)
for (v in c(0, 500, 1000, 1500, 2000)) { x <- KX + KW * v / 2000; segments(x, KY - 0.05, x, KY, col = PAL$ink, lwd = 0.9); TXT(x, KY - 0.17, fmt(v), 8.2, PAL$ink, 1, c(0.5, 0.5)) }
SEAK <- KX + KW + 0.45; rect(SEAK, KY, SEAK + 0.34, KY + KH, col = R$sea_colour, border = PAL$muted, lwd = 0.6); TXT(SEAK + 0.44, KY + KH / 2, "sea", 8.2)
# ---- note and sources
NOTE <- sprintf("Heights are drawn %d times too high. The view is in perspective, so no single scale fits: the block is %d km wide and %d km long. Left is south-east, right is north-west. The light is placed to show the form of the land; it is not the sun at any hour. The colours of the key are before shading.", EX, round(strip_km[1]), round(strip_km[2]))
ln <- strwrap(NOTE, width = 96); NX <- 5.55; for (k in seq_along(ln)) TXT(NX, KY + KH + 0.20 - 0.17 * (k - 1), ln[k], 7.8, PAL$muted)
SOURCES <- list(c("Elevation", "Copernicus GLO-30 DEM, 30 m (produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved); averaged to cells of 100 m along a strip from Berbera to Hargeisa, the sea set flat."),
                c("Places, tools", sprintf("Places: Natural Earth (public domain). Terrain, 3D picture and page made in R %s with terra, rayshader %s (path traced with rayrender %s) and ragg.", R$versions$R, R$versions$rayshader, R$versions$rayrender)))
SY <- 1.42; TXT(0.63, SY, "SOURCES", 8.4, PAL$teal, 2); yy <- SY - 0.23; last <- yy
for (src in SOURCES) { TXT(0.63, yy, src[1], 8.5, PAL$ink, 2); for (l in strwrap(src[2], width = 138)) { TXT(1.72, yy, l, 8.5, PAL$muted); last <- yy; yy <- yy - 0.18 }; yy <- yy - 0.06 }
invisible(dev.off())
# ---- layout checks
for (t in texts) { stopifnot(t$x0 > 0.4, t$x1 < PW - 0.4, t$y0 > 0.15, t$y1 < PH - 0.1); if (grepl("\\b(Somali\\w*|Ethiopia\\w*|Djibouti\\w*|Kenya\\w*|Yemen\\w*)\\b", t$s, perl = TRUE)) stop("a country is named: ", t$s) }
stopifnot(last > 0.2, all(c(b, hg, at, ah) > 0), b[2] > Y_BOT, hg[2] < Y_TOP, at[2] > Y_BOT, ah[2] > Y_BOT, ah[1] > at[1], ah[2] < at[2])                    # north points to the lower right of the picture
ov <- function(a, b) !(a$x1 <= b$x0 || b$x1 <= a$x0 || a$y1 <= b$y0 || b$y1 <= a$y0)
for (i in seq_along(texts)) for (j in seq_along(texts)) if (i < j && ov(texts[[i]], texts[[j]])) stop("two texts overlap: ", texts[[i]]$s, " | ", texts[[j]]$s)
cat("saved", outfile, "\n"); cat(sprintf("picture %.2f to %.2f in from the bottom; last source line at %.2f in; %d texts\n", Y_BOT, Y_TOP, last, length(texts)))
if (!PREVIEW) write_json(list(title = "The climb from the sea to Hargeisa (R, rayshader)", hargeisa_height_m = P$height_30m[P$name == "Hargeisa"], hargeisa_height_label_m = height_h, berbera_height_m = height_b, distance_km = V$checks$`2`$berbera_to_hargeisa_ellipsoid_km,
  distance_label_km = dist_km, strip_km_wide_long = strip_km, vertical_exaggeration = EX, camera = R$camera, looking_towards_bearing_deg = R$looking_towards_bearing_deg, light = R$light, ramp = R$ramp, versions = R$versions, picture_px_600dpi = R$picture_px,
  label_positions_in = list(Berbera = b, Hargeisa = hg, arrow_tail = at, arrow_head = ah, gulf = c(PW * GULF[1], Y_TOP - CAN_H * GULF[2]))), file.path(OUT, "Relief_Rayshader_Key_numbers.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
