# #30DayMapChallenge 2026 | Day 27 (Kalqoray dam film) | Step 4: the frames of the film. Low CPU: the shadows are baked once, every picture is drawn by the software renderer of rayshader (rayvertex), one core.
#   nice -n 19 ../../.r-env/bin/Rscript --vanilla film_frames.R              (all frames; it can be stopped and started again, frames already made are kept)
#   ONLY=1,100,200 FRAMES_OUT=/some/folder ../../.r-env/bin/Rscript --vanilla film_frames.R     a few test frames somewhere else
#
# What a frame shows (1080 x 1350 px): the title; the 3D picture (972 x 900 px) of the land round the dam, 3 x 3 km, with the Sentinel-2 true-colour picture of that day draped on the elevation model, the date and the water area in it; and below it the chart of the
# water area of the dam from January 2024 to November 2026 with a marker at that day; credits.
# The film runs 15 pictures a second (encode_video.py doubles every picture to 30 a second): 8 pictures for each of two dry "before" dates, 4 for each of the first wet dates (the filling), 2 for every other date, 20 for the last: the dates are the rows of data/film_dates.csv.
# The camera swings slowly from 35 degrees to the west of south to 35 degrees to the east of south, 38 degrees above the horizon; heights are drawn 6 times too high.
# Reads data/ (prepare_water.py) and downloads/s2/<scene>_TCI.tif, data/dem_10m_s2grid.tif; writes frames/f_0001.png ... and data/film_plan.csv (which picture shows which date).
options(rgl.useNULL = TRUE); suppressPackageStartupMessages({library(rayshader); library(terra); library(png); library(ragg); library(systemfonts); library(jsonlite)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data"); D <- file.path(ROOT, "downloads", "s2")
OUT <- Sys.getenv("FRAMES_OUT", file.path(ROOT, "frames")); dir.create(OUT, showWarnings = FALSE, recursive = TRUE); ids <- as.integer(strsplit(Sys.getenv("ONLY", ""), ",")[[1]])
if (!nzchar(Sys.getenv("FRAMES_OUT"))) { V <- fromJSON(file.path(DATA, "validation_log.json")); stopifnot(isTRUE(V$passed), V$checks_done == 7) }        # the real frames are drawn only after validate_water.py passed all seven checks
fd <- read.csv(file.path(DATA, "film_dates.csv"), stringsAsFactors = FALSE); ts <- read.csv(file.path(DATA, "water_timeseries.csv"), stringsAsFactors = FALSE); stopifnot(nrow(fd) >= 100)
# ---- the plan: which date each picture shows
per <- ifelse(fd$role == "before", 8L, ifelse(fd$date >= "2025-05-10" & fd$date <= "2025-05-30", 4L, 2L)); plan <- data.frame(date = rep(fd$date, per), scene = rep(fd$scene, per), km2 = rep(fd$water_km2_zone, per), stringsAsFactors = FALSE)
plan <- rbind(plan, plan[rep(nrow(plan), 19), ]); NP <- nrow(plan); plan$pic <- seq_len(NP); write.csv(plan, file.path(DATA, "film_plan.csv"), row.names = FALSE); cat(NP, "pictures;", NP / 15, "s at 15 a second\n")
todo <- if (length(ids) && !is.na(ids[1])) ids else seq_len(NP)
# ---- the land: elevation model and baked shadows (once)
X0 <- 256; Y0 <- 251; NC <- 300; FACT <- 1.5; EX <- 6; dem <- rast(file.path(DATA, "dem_10m_s2grid.tif")); crop_c <- function(r) r[Y0:(Y0 + NC - 1), X0:(X0 + NC - 1), drop = FALSE]
dem_c <- crop_c(dem); tmpl <- rast(ext(dem_c), nrows = round(NC * FACT), ncols = round(NC * FACT), crs = crs(dem_c)); demf <- resample(dem_c, tmpl, method = "cubic"); M <- t(as.matrix(demf, wide = TRUE)); zs <- 10 / FACT / EX
t0 <- Sys.time(); sh <- ray_shade(M, sunaltitude = 35, sunangle = 250, zscale = zs, lambert = TRUE, multicore = FALSE); am <- ambient_shade(M, zscale = zs, maxsearch = 60, sunbreaks = 12, multicore = FALSE); cat(sprintf("baked shadows %.1f s; mesh %d x %d\n", as.numeric(difftime(Sys.time(), t0, units = "secs")), nrow(M), ncol(M)))
tex_cache <- list(); tex_of <- function(scene) { if (!is.null(tex_cache[[scene]])) return(tex_cache[[scene]]); r <- crop_c(rast(file.path(D, paste0(scene, "_TCI.tif")))); stopifnot(nlyr(r) == 3, all(dim(r)[1:2] == NC)); rf <- resample(r, tmpl, method = "cubic")
  a <- array(pmin(pmax(as.array(rf), 0), 255) / 255, dim = c(nrow(rf), ncol(rf), 3)); a <- a |> add_shadow(sh, 0.55) |> add_shadow(am, 0.3); tex_cache <<- if (length(tex_cache) > 3) list() else tex_cache; tex_cache[[scene]] <<- a; a }
# ---- the page
PAL <- list(band = "#FBF8F1", ink = "#182A36", muted = "#6A6556", teal = "#1E788A", ochre = "#C68A0C", terra = "#C05436"); ttf <- Sys.glob(file.path(ROOT, "..", "..", ".venv", "lib", "python3*", "site-packages", "matplotlib", "mpl-data", "fonts", "ttf"))[1]
register_font("SeriesSans", plain = file.path(ttf, "DejaVuSans.ttf"), bold = file.path(ttf, "DejaVuSans-Bold.ttf"), italic = file.path(ttf, "DejaVuSans-Oblique.ttf"), bolditalic = file.path(ttf, "DejaVuSans-BoldOblique.ttf"))
FW <- 1080; FH <- 1350; PW <- 972; PHT <- 900; PX0 <- (FW - PW) / 2; PY0 <- 172; Y <- function(y) FH - y; spaced <- function(s) paste(strsplit(s, "")[[1]], collapse = " ")
MON <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"); fdate <- function(d) { p <- as.integer(strsplit(d, "-")[[1]]); sprintf("%d %s %d", p[3], MON[p[2]], p[1]) }
used <- ts[ts$use == 1, ]; dnum <- function(d) as.numeric(as.Date(d)); T0 <- dnum("2024-09-01"); T1 <- dnum("2026-12-01"); CX0 <- 120; CX1 <- 1020; CY0 <- 1255; CH <- 108; VMAX <- 0.35
cx_of <- function(d) CX0 + (CX1 - CX0) * (dnum(d) - T0) / (T1 - T0); cy_of <- function(v) CY0 - CH * v / VMAX
CREDIT <- strwrap("Pictures: Sentinel-2 Level-2A true colour, contains modified Copernicus Sentinel data 2024-2026 (Earth Search archive); water where the near infrared is below 0.15 and NDWI above -0.05. Elevation: Copernicus GLO-30 DEM (produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved), made before the dam was built; heights are drawn 6 times too high. Dam dates: Hargeisa Water Agency. Made in R with rayshader.", width = 150)
tx <- function(x, y, s_, px, col = PAL$ink, font = 1, adj = c(0, 0.5), halo = NULL) { if (grepl("Somali|Ethiopia|Djibouti|Kenya|Yemen|Eritrea", s_)) stop("a country or area is named: ", s_); cex <- px / 12; if (!is.null(halo)) for (rr in c(2.6, 1.4)) for (a in seq(0, 2 * pi, length.out = 25)[-25]) text(x + rr * cos(a), Y(y) + rr * sin(a), s_, cex = cex, col = halo, font = font, adj = adj); text(x, Y(y), s_, cex = cex, col = col, font = font, adj = adj) }
EVENTS <- list(list(d = "2025-05-22", s = "full: 22 May 2025"), list(d = "2025-09-04", s = "opened: 4 Sep 2025"))
for (i in todo) {
  f <- file.path(OUT, sprintf("f_%04d.png", i)); if (file.exists(f)) next; p <- plan[i, ]; fr <- (i - 1) / (NP - 1); theta <- -35 + 70 * (fr^2 * (3 - 2 * fr)); tmp <- tempfile(fileext = ".png")
  plot_3d(tex_of(p$scene), M, zscale = zs, theta = theta, phi = 38, fov = 25, zoom = 0.9, solid = TRUE, solidcolor = "#B9A98C", solidlinecolor = "#B9A98C", shadow = FALSE, background = PAL$band, windowsize = c(PW, PHT))
  render_snapshot(tmp, software_render = TRUE, width = PW, height = PHT); img <- readPNG(tmp, native = TRUE); unlink(tmp)
  agg_png(f, width = FW, height = FH, units = "px", res = 72, background = PAL$band); par(mar = c(0, 0, 0, 0), xaxs = "i", yaxs = "i", family = "SeriesSans", lend = "butt"); plot.new(); plot.window(c(0, FW), c(0, FH))
  rasterImage(img, PX0, Y(PY0 + PHT), PX0 + PW, Y(PY0), interpolate = FALSE)
  tx(FW / 2, 44, "KALQORAY DAM  ·  ABOUT 25 KM NORTH OF HARGEISA  ·  SENTINEL-2", 21, PAL$teal, 2, c(0.5, 0.5)); tx(FW / 2, 94, spaced("THE WATER BEHIND THE DAM"), 34, PAL$ink, 2, c(0.5, 0.5)); tx(FW / 2, 138, "True-colour satellite pictures of the dam, one every few days, 2024 to 2026", 19, PAL$muted, 1, c(0.5, 0.5))
  tx(PX0 + 22, PY0 + 40, fdate(p$date), 36, PAL$ink, 2, c(0, 0.5), halo = "#F7F1E4"); tx(PX0 + 22, PY0 + 82, if (p$km2 > 0.02) sprintf("water: %.2f km²", p$km2) else "no water in the basin", 24, PAL$ink, 1, c(0, 0.5), halo = "#F7F1E4")
  # chart: the water area of the dam
  segments(CX0, Y(CY0), CX1, Y(CY0), col = PAL$muted, lwd = 1.2); for (v in c(0.1, 0.2, 0.3)) { segments(CX0 - 5, Y(cy_of(v)), CX0, Y(cy_of(v)), col = PAL$ink, lwd = 1.1); tx(CX0 - 9, cy_of(v), sprintf("%.1f", v), 14, PAL$ink, 1, c(1, 0.5)) }; tx(CX0 - 9, CY0, "0", 14, PAL$ink, 1, c(1, 0.5)); tx(CX0 + 4, CY0 - CH - 17, "water area, km²", 15, PAL$muted, 1, c(0, 0.5))
  for (y in 2025:2026) { x <- cx_of(sprintf("%d-01-01", y)); segments(x, Y(CY0), x, Y(CY0 + 6), col = PAL$ink, lwd = 1.1); tx(x + 4, CY0 + 18, as.character(y), 15, PAL$ink, 2, c(0, 0.5)) }; tx(CX0 + 4, CY0 + 18, "Sep 2024", 15, PAL$ink, 2, c(0, 0.5))
  used <- used[used$date >= "2024-09-01", ]; xs <- cx_of(used$date); ys <- cy_of(used$water_km2_zone); past <- dnum(used$date) <= dnum(p$date)
  polygon(c(xs[past][1], xs[past], xs[past][sum(past)]), Y(c(CY0, ys[past], CY0)), col = adjustcolor(PAL$teal, 0.28), border = NA); lines(xs, Y(ys), col = adjustcolor(PAL$ink, 0.28), lwd = 1.6); lines(xs[past], Y(ys[past]), col = PAL$ink, lwd = 2.4)
  for (e in EVENTS) { x <- cx_of(e$d); segments(x, Y(CY0), x, Y(CY0 - CH - 6), col = adjustcolor(PAL$terra, 0.6), lwd = 1.2, lty = "52"); tx(x + (if (e$d < "2025-07-01") -5 else 5), CY0 - CH - 17, e$s, 14, PAL$terra, 2, c(if (e$d < "2025-07-01") 1 else 0, 0.5)) }
  mx <- cx_of(p$date); my <- cy_of(p$km2); segments(mx, Y(CY0), mx, Y(my), col = PAL$ochre, lwd = 2.2); points(mx, Y(my), pch = 21, bg = PAL$ochre, col = PAL$ink, cex = 1.9, lwd = 2)
  for (j in seq_along(CREDIT)) tx(54, 1296 + 15.5 * (j - 1), CREDIT[j], 11.5, PAL$muted)
  invisible(dev.off()); if (i %in% todo[1:2]) cat("frame", i, "date", p$date, "\n")
}
cat("done", length(todo), "frames\n")
