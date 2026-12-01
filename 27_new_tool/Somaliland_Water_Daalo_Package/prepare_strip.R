# #30DayMapChallenge 2026 | Day 27 (extra films for two areas of Somaliland) | Step 3: the terrain of one area, in R (package terra). No network.
#   ../../.r-env/bin/Rscript --vanilla prepare_strip.R daalo        (reads config_daalo.json)
#
# Reads the Copernicus GLO-30 tiles named in the config (SHA-256 asserted against downloads/copernicus_dem/tiles.csv) and does what prepare_terrain.R of ../Relief_Rayshader_Package does for Berbera - Hargeisa:
#   joins the tiles, averages 3 x 3 cells (3 arc seconds, about 92 m), lays a STRIP along the straight line from point A to point B in UTM (zone from A's longitude): it starts before_m before A, ends after_m after B, and is 2 x half_width_m wide, cells of cell_m;
#   reads the averaged model at every cell centre (bilinear); cells at or under 0.5 m are sea (set to 0); heights and positions of A, B and the named marks; the profile along the middle line.
# Writes data/<name>/strip_heights.bin (32-bit floats, little endian; row = step along the line from the start, column = step across from left to right looking along the line), strip.json, marks.csv, profile.csv, terrain_log.json.
suppressPackageStartupMessages({library(terra); library(jsonlite)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); nm <- commandArgs(TRUE)[1]; stopifnot(!is.na(nm))
cfg <- fromJSON(file.path(ROOT, paste0("config_", nm, ".json")), simplifyVector = TRUE); DATA <- file.path(ROOT, "data", nm); dir.create(DATA, recursive = TRUE, showWarnings = FALSE)
tl <- read.csv(file.path(ROOT, "downloads", "copernicus_dem", "tiles.csv"), stringsAsFactors = FALSE); stopifnot(all(cfg$tiles %in% tl$tile))
files <- sapply(cfg$tiles, function(t) { p <- strsplit(t, "_")[[1]]; f <- file.path(ROOT, "downloads", "copernicus_dem", sprintf("Copernicus_DSM_COG_10_%s_00_%s_00_DEM.tif", p[1], p[2])); stopifnot(file.exists(f), unname(tools::sha256sum(f)) == tl$sha256[tl$tile == t]); f })
dem30 <- if (length(files) > 1) merge(sprc(lapply(files, rast))) else rast(files); stopifnot(abs(res(dem30) - 1 / 3600) < 1e-12, global(is.na(dem30), "sum")[1, 1] == 0); dem90 <- aggregate(dem30, fact = 3, fun = "mean")
zone <- floor((cfg$a$lon + 180) / 6) + 1; crs <- sprintf("EPSG:326%02d", zone)
ab <- project(rbind(c(cfg$a$lon, cfg$a$lat), c(cfg$b$lon, cfg$b$lat)), from = "EPSG:4326", to = crs); A <- ab[1, ]; B <- ab[2, ]; len <- sqrt(sum((B - A)^2)); u <- (B - A) / len; v <- c(-u[2], u[1]) * -1          # v: to the RIGHT of the direction of travel
CELL <- cfg$cell_m; ns <- round((cfg$before_m + len + cfg$after_m) / CELL); nt <- round(2 * cfg$half_width_m / CELL)
s <- -cfg$before_m + (seq_len(ns) - 0.5) * CELL; t <- -cfg$half_width_m + (seq_len(nt) - 0.5) * CELL
gx <- A[1] + outer(s, t, function(a, b) a * u[1] + b * v[1]); gy <- A[2] + outer(s, t, function(a, b) a * u[2] + b * v[2])
ll <- project(cbind(as.vector(gx), as.vector(gy)), from = crs, to = "EPSG:4326"); e <- ext(dem30); stopifnot(min(ll[, 1]) > e$xmin + 0.01, max(ll[, 1]) < e$xmax - 0.01, min(ll[, 2]) > e$ymin + 0.01, max(ll[, 2]) < e$ymax - 0.01)           # the strip lies inside the tiles
hh <- extract(dem90, ll, method = "bilinear")[, 1]; stopifnot(!anyNA(hh)); hh <- matrix(hh, nrow = ns, ncol = nt); sea <- hh <= 0.5; hh[sea] <- 0
pts <- rbind(data.frame(name = cfg$a$name, lon = cfg$a$lon, lat = cfg$a$lat), data.frame(name = cfg$b$name, lon = cfg$b$lon, lat = cfg$b$lat), if (length(cfg$marks)) data.frame(name = cfg$marks$name, lon = cfg$marks$lon, lat = cfg$marks$lat))
xy <- project(as.matrix(pts[, c("lon", "lat")]), from = "EPSG:4326", to = crs); d0 <- xy - matrix(A, nrow(xy), 2, byrow = TRUE); pts$along_m <- as.vector(d0 %*% u); pts$across_m <- as.vector(d0 %*% v)
pts$height_30m <- extract(dem30, as.matrix(pts[, c("lon", "lat")]), method = "bilinear")[, 1]; pts$in_strip <- pts$along_m > -cfg$before_m & pts$along_m < len + cfg$after_m & abs(pts$across_m) < cfg$half_width_m
mid <- (nt / 2); prof <- (hh[, mid] + hh[, mid + 1]) / 2; coast <- s[which(prof > 0)[1]]; mx <- which(hh == max(hh), arr.ind = TRUE)[1, ]
con <- file(file.path(DATA, "strip_heights.bin"), "wb"); writeBin(as.vector(t(hh)), con, size = 4, endian = "little"); close(con)
write_json(list(name = nm, crs = crs, cell_m = CELL, rows_along = ns, columns_across = nt, a_xy = as.numeric(A), b_xy = as.numeric(B), line_length_grid_m = len, unit_along = as.numeric(u), unit_across_right = as.numeric(v), before_m = cfg$before_m, after_m = cfg$after_m, half_width_m = cfg$half_width_m,
                 sea_rule = "cells at or under 0.5 m are sea and set to 0", highest_cell = list(height_m = round(hh[mx[1], mx[2]], 1), along_m = s[mx[1]], across_m = t[mx[2]]), coast_along_m_on_the_middle_line = coast), file.path(DATA, "strip.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
write.csv(pts, file.path(DATA, "marks.csv"), row.names = FALSE); write.csv(data.frame(along_m = s, height_m = prof), file.path(DATA, "profile.csv"), row.names = FALSE)
log <- list(config = cfg, tiles = cfg$tiles, strip_cells = c(ns, nt), strip_km = c(ns, nt) * CELL / 1000, line_length_km = len / 1000, sea_share_pct = round(100 * mean(sea), 2), highest_m = round(max(hh), 1), coast_along_km = coast / 1000, marks = pts,
            versions = list(R = as.character(getRversion()), terra = as.character(packageVersion("terra")), gdal = terra::gdal(), proj = terra::libVersion()$PROJ)); write_json(log, file.path(DATA, "terrain_log.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
cat(toJSON(log[c("strip_cells", "strip_km", "line_length_km", "sea_share_pct", "highest_m", "coast_along_km")], auto_unbox = TRUE, digits = 6), "\n"); print(pts)
