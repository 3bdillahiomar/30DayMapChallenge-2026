# #30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | A SAMPLE: a low-CPU fly-along film of one area with a profile chart.   ../../.r-env/bin/Rscript --vanilla film_sample.R daalo
#   NFR=30 STEP=1 ONLY=1,15,30 LIFT=1500 AHEAD=14000 ../../.r-env/bin/Rscript --vanilla film_sample.R daalo       (settings are environment variables)
# Shadows are baked once into the texture (ray_shade + ambient_shade); every frame is drawn by the software renderer of rayshader (rayvertex): no ray tracing, no window. The camera flies along the line from A to B.
# Each frame (1080 x 1350 px): title, the 3D picture (972 x 900), the profile of the line with a dot at the camera's place, counters, credits. camera_math.R is a copy of the file of ../Relief_Rayshader_Package (only strip_to_scene() is used).
# Reads data/<name>/ (prepare_strip.R) and config_<name>.json. Writes samples/<name>/frames/f_0001.png ...
options(rgl.useNULL = TRUE); suppressPackageStartupMessages({library(rayshader); library(jsonlite); library(png); library(ragg); library(systemfonts)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); nm <- commandArgs(TRUE)[1]; stopifnot(!is.na(nm)); source(file.path(ROOT, "camera_math.R"))
cfg <- fromJSON(file.path(ROOT, paste0("config_", nm, ".json")), simplifyVector = TRUE); DATA <- file.path(ROOT, "data", nm); OUT <- file.path(ROOT, "samples", nm, "frames"); dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
S <- fromJSON(file.path(DATA, "strip.json")); NS <- S$rows_along; NT <- S$columns_across; CELL <- S$cell_m; BEFORE <- S$before_m; HALF <- S$half_width_m; LEN <- S$line_length_grid_m; EX <- cfg$exaggeration
STEP <- as.integer(Sys.getenv("STEP", "1")); NFR <- as.integer(Sys.getenv("NFR", "30")); LIFT <- as.numeric(Sys.getenv("LIFT", "2200")); AHEAD <- as.numeric(Sys.getenv("AHEAD", "16000")); END_M <- as.numeric(Sys.getenv("END_KM", "56")) * 1000; FOV <- as.numeric(Sys.getenv("FOV", "60")); PW <- 972; PHT <- 900; FW <- 1080; FH <- 1350
ids <- as.integer(strsplit(Sys.getenv("ONLY", ""), ",")[[1]]); todo <- if (length(ids) && !is.na(ids[1])) ids else seq_len(NFR); tm <- function(label, t0) cat(sprintf("%-30s %6.1f s\n", label, as.numeric(difftime(Sys.time(), t0, units = "secs"))))
h1 <- matrix(readBin(file.path(DATA, "strip_heights.bin"), "numeric", n = NS * NT, size = 4, endian = "little"), nrow = NS, ncol = NT, byrow = TRUE)
ns2 <- NS %/% STEP; nt2 <- NT %/% STEP; h <- matrix(0, ns2, nt2); for (a in 1:STEP) for (b in 1:STEP) h <- h + h1[seq(a, by = STEP, length.out = ns2), seq(b, by = STEP, length.out = nt2)]; h <- h / STEP^2
M <- t(h)[, nrow(h):1]; zs <- CELL * STEP / EX; ext <- c(0, 2 * HALF, 0, NS * CELL); HMAX <- 2500
RAMP <- c("#EFE9D8", "#E6D9B8", "#DCC799", "#CFAE7C", "#BF925F", "#AB7650", "#94583F", "#7B3F34"); RAMP_AT <- c(0, 250, 500, 750, 1000, 1300, 1600, 2000) * HMAX / 2000          # the ramp of the Berbera - Hargeisa maps, stretched to 0 - 2,500 m
ramp_col <- function(v) { v <- pmin(pmax(v, 0), HMAX); seg <- pmin(findInterval(v, RAMP_AT), 7); fr <- (v - RAMP_AT[seg]) / (RAMP_AT[seg + 1] - RAMP_AT[seg]); c0 <- col2rgb(RAMP[seg]); c1 <- col2rgb(RAMP[seg + 1]); rgb(t(c0 + (c1 - c0) * rep(fr, each = 3)), maxColorValue = 255) }
pal <- ramp_col(seq(0, HMAX, by = 5)); tex <- height_shade(M, texture = pal, range = c(0, HMAX)); sea <- t(M == 0); sc <- col2rgb("#C9DADD") / 255; for (k in 1:3) { ch <- tex[, , k]; ch[sea] <- sc[k]; tex[, , k] <- ch }
t0 <- Sys.time(); fwd_bearing <- (atan2(S$unit_along[1], S$unit_along[2]) * 180 / pi) %% 360; SUNANGLE <- 250; SUNALT <- 35                                       # the lamp: 35 degrees up, from the left and a little towards the viewer (true bearing = forward bearing + 250)
sh <- ray_shade(M, sunaltitude = SUNALT, sunangle = SUNANGLE, zscale = zs, lambert = TRUE, multicore = FALSE); am <- ambient_shade(M, zscale = zs, maxsearch = 40, sunbreaks = 12, multicore = FALSE); tex <- tex |> add_shadow(sh, 0.45) |> add_shadow(am, 0.25); tm("baked shadows (once)", t0)
plot_3d(tex, M, zscale = zs, theta = 0, phi = 42, fov = 25, zoom = 0.67, solid = TRUE, solidcolor = "#B9A98C", solidlinecolor = "#B9A98C", shadow = FALSE, background = "#FBF8F1", windowsize = c(PW, PHT)); rgl::par3d(FOV = FOV)
# ---- the flight
prof <- read.csv(file.path(DATA, "profile.csv")); ground <- function(s) approx(prof$along_m, prof$height_m, xout = s, rule = 2)$y; env <- function(s, r = 5000) max(prof$height_m[abs(prof$along_m - s) <= r])
tt <- seq(0, 1, length.out = 241); s_c <- tt * END_M;                                                                                           # the camera flies from A to END_KM along the line (default 56 km: just past the top of the escarpment)
 gs <- sapply(seq_along(s_c), function(i) { j <- max(1, i - 10):min(length(s_c), i + 10); mean(sapply(s_c[j], env)) })      # highest ground within 5 km, smoothed: the camera stays above the ridges
pick <- round(seq(1, 241, length.out = NFR)); bb <- rgl::par3d()$bbox; ctr <- c(mean(bb[1:2]), mean(bb[3:4]), mean(bb[5:6])); across_c <- 3500 * sin(2 * pi * tt[pick] * 0.5)
cam_xyz <- strip_to_scene(s_c[pick], across_c, gs[pick] + LIFT, M, ext, zs, BEFORE, HALF) - matrix(ctr, NFR, 3, byrow = TRUE)
look_s <- s_c[pick] + AHEAD; look_xyz <- strip_to_scene(look_s, rep(0, NFR), sapply(look_s, function(s) mean(prof$height_m[abs(prof$along_m - s) <= 2500])) + 100, M, ext, zs, BEFORE, HALF) - matrix(ctr, NFR, 3, byrow = TRUE)
# ---- the page
PAL <- list(band = "#FBF8F1", ink = "#182A36", muted = "#6A6556", teal = "#1E788A", ochre = "#C68A0C"); ttf <- Sys.glob(file.path(ROOT, "..", "..", ".venv", "lib", "python3*", "site-packages", "matplotlib", "mpl-data", "fonts", "ttf"))[1]
register_font("SeriesSans", plain = file.path(ttf, "DejaVuSans.ttf"), bold = file.path(ttf, "DejaVuSans-Bold.ttf"), italic = file.path(ttf, "DejaVuSans-Oblique.ttf"), bolditalic = file.path(ttf, "DejaVuSans-BoldOblique.ttf"))
fmt <- function(v) format(round(v), big.mark = ",", trim = TRUE); spaced <- function(s) paste(strsplit(s, "")[[1]], collapse = " "); Y <- function(y) FH - y
CX0 <- 130; CX1 <- 1010; CY0 <- 1236; CYS <- 112 / HMAX; LEND <- LEN; xs <- seq(0, LEND, length.out = CX1 - CX0 + 1); bh <- ground(xs); bsm <- stats::filter(bh, rep(1 / 15, 15), sides = 2); bsm[is.na(bsm)] <- bh[is.na(bsm)]; bcol <- ramp_col(as.numeric(bsm))
coast <- S$coast_along_m_on_the_middle_line; top <- which.max(bh); CREDIT <- strwrap("Elevation: Copernicus GLO-30 DEM (produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved), modified. Place: Natural Earth. Made in R with rayshader.", width = 132)
tx <- function(x, y, s_, px, col = PAL$ink, font = 1, adj = c(0, 0.5)) text(x, Y(y), s_, cex = px / 12, col = col, font = font, adj = adj)
for (i in todo) {
  t0 <- Sys.time(); tmp <- tempfile(fileext = ".png"); render_snapshot(tmp, software_render = TRUE, width = PW, height = PHT, camera_location = cam_xyz[i, ], camera_lookat = look_xyz[i, ]); img <- readPNG(tmp, native = TRUE); unlink(tmp); sd <- s_c[pick][i]
  agg_png(file.path(OUT, sprintf("f_%04d.png", i)), width = FW, height = FH, units = "px", res = 72, background = PAL$band); par(mar = c(0, 0, 0, 0), xaxs = "i", yaxs = "i", family = "SeriesSans", lend = "butt"); plot.new(); plot.window(c(0, FW), c(0, FH))
  rasterImage(img, (FW - PW) / 2, Y(170 + PHT), (FW - PW) / 2 + PW, Y(170), interpolate = FALSE)
  tx(FW / 2, 46, "#30DAYMAPCHALLENGE 2026  ·  DAY 27  ·  NEW TOOL  ·  SAMPLE", 22, PAL$teal, 2, c(0.5, 0.5)); tx(FW / 2, 98, spaced(cfg$title), 30, PAL$ink, 2, c(0.5, 0.5)); tx(FW / 2, 142, sprintf("The land from the coast of the Gulf of Aden to %s as a 3D model. Heights are drawn %s times too high.", cfg$b$name, EX), 18, PAL$muted, 1, c(0.5, 0.5))
  rect(CX0 + 0:(CX1 - CX0), Y(CY0), CX0 + 1:(CX1 - CX0 + 1), Y(CY0 - bh * CYS), col = bcol, border = NA); lines(CX0 + 0:(CX1 - CX0), Y(CY0 - bh * CYS), col = PAL$ink, lwd = 1.6); segments(CX0, Y(CY0), CX1, Y(CY0), col = PAL$muted, lwd = 1.2)
  for (v in c(500, 1000, 1500, 2000)) { segments(CX0 - 5, Y(CY0 - v * CYS), CX0, Y(CY0 - v * CYS), col = PAL$ink, lwd = 1.2); tx(CX0 - 9, CY0 - v * CYS, fmt(v), 15, PAL$ink, 1, c(1, 0.5)) }; tx(CX0 - 9, CY0, "0", 15, PAL$ink, 1, c(1, 0.5))
  for (km in seq(0, 70, by = 10)) { x <- CX0 + (CX1 - CX0) * km * 1000 / LEND; segments(x, Y(CY0), x, Y(CY0 + 5), col = PAL$ink, lwd = 1.2); tx(x, CY0 + 17, paste(km), 15, PAL$ink, 1, c(0.5, 0.5)) }; tx(CX1 + 4, CY0 + 17, "km", 15, PAL$ink, 1, c(0, 0.5))
  xc <- CX0 + (CX1 - CX0) * coast / LEND; segments(xc, Y(CY0), xc, Y(CY0 - 18), col = PAL$teal, lwd = 2); tx(xc + 5, CY0 - 25, "coast", 15, PAL$teal, 2); tx(CX1, CY0 - bh[length(bh)] * CYS - 12, S$name_b %||% cfg$b$name, 15, PAL$ink, 2, c(1, 0.5)); tx(CX0 + (top - 1), CY0 - bh[top] * CYS - 12, paste(fmt(bh[top]), "m"), 15, PAL$ink, 2, c(0.5, 0.5))
  sdc <- min(max(sd, 0), LEND); cx <- CX0 + (CX1 - CX0) * sdc / LEND; hv <- ground(sdc); segments(cx, Y(CY0), cx, Y(CY0 - hv * CYS), col = PAL$ochre, lwd = 2.4); points(cx, Y(CY0 - hv * CYS), pch = 21, bg = PAL$ochre, col = PAL$ink, cex = 2.1, lwd = 2.2)
  tx(FW / 2, 1098, if (sd < coast) "over the sea" else sprintf("%s km from the coast   ·   %s m above the sea", fmt((sd - coast) / 1000), fmt(hv)), 26, PAL$ink, 2, c(0.5, 0.5))
  for (j in seq_along(CREDIT)) tx(54, 1296 + 17 * (j - 1), CREDIT[j], 12.5, PAL$muted)
  invisible(dev.off()); if (i %in% todo[1:2]) tm(sprintf("frame %d", i), t0)
}
cat("done", length(todo), "frames\n")
