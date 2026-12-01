# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in R with rayshader. Step 1: the terrain, in R (package terra). No network.
#   ../../.r-env/bin/Rscript --vanilla prepare_terrain.R
#
# Reads (SHA-256 asserted against the list of the QGIS package, ../Relief_QGIS_Package/downloads/copernicus_dem/tiles.csv; nothing is downloaded again)
#   the six Copernicus GLO-30 tiles N09 and N10 by E043, E044, E045 (1 arc second, about 30 m): four in ../Relief_QGIS_Package/downloads/copernicus_dem/, two in the Day 5 package
#   ../Relief_QGIS_Package/data/places.gpkg   the Natural Earth points of Berbera and Hargeisa (longitude, latitude)
# What it does
#   1. joins the six tiles and averages them in blocks of 3 x 3 (3 arc seconds, about 92 m), so that the 100 m cells below are not single 30 m samples;
#   2. lays a STRIP along the straight line from Berbera to Hargeisa in EPSG:32638 (WGS 84 / UTM zone 38N): it starts 25 km before Berbera (out at sea), ends 28 km past Hargeisa, and is 110 km wide (55 km to each side);
#      cells of 100 m, 1,953 along by 1,100 across. Each cell centre is turned back into longitude and latitude (PROJ, through terra) and the averaged model is read there by bilinear interpolation;
#   3. the sea: every cell at or under 0.5 m is set to 0 and flagged (the rule of the QGIS map);
#   4. the height at the two places, read from the 30 m tiles (bilinear) at Natural Earth's points, and their positions in the strip.
# Writes data/strip_heights.bin (32-bit floats, little endian, row = step along the line from the sea end, column = step across from left to right when looking towards Hargeisa),
#        data/strip.json (the geometry of the strip), data/places.csv, data/terrain_log.json.
suppressPackageStartupMessages({library(terra); library(jsonlite)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1])))
QGIS <- file.path(ROOT, "..", "Relief_QGIS_Package"); SERIES <- file.path(ROOT, "..", ".."); DATA <- file.path(ROOT, "data"); dir.create(DATA, showWarnings = FALSE)
tiles <- read.csv(file.path(QGIS, "downloads", "copernicus_dem", "tiles.csv"), stringsAsFactors = FALSE); stopifnot(nrow(tiles) == 6)
tiles$full <- ifelse(startsWith(tiles$path, "downloads/"), file.path(QGIS, tiles$path), file.path(SERIES, tiles$path))
for (i in seq_len(nrow(tiles))) stopifnot(file.exists(tiles$full[i]), unname(tools::sha256sum(tiles$full[i])) == tiles$sha256[i])
dem30 <- merge(sprc(lapply(tiles$full, rast)))                                   # 10,800 x 7,200 cells of 1 arc second, 43 to 46 E, 9 to 11 N
stopifnot(all(dim(dem30)[1:2] == c(7200, 10800)), abs(res(dem30) - 1 / 3600) < 1e-12, global(is.na(dem30), "sum")[1, 1] == 0)
dem90 <- aggregate(dem30, fact = 3, fun = "mean")
# ---- the two places and the line between them
pl <- as.data.frame(vect(file.path(QGIS, "data", "places.gpkg"))); pl <- pl[pl$name %in% c("Berbera", "Hargeisa"), c("name", "longitude", "latitude")]; pl <- pl[match(c("Berbera", "Hargeisa"), pl$name), ]
xy <- project(as.matrix(pl[, c("longitude", "latitude")]), from = "EPSG:4326", to = "EPSG:32638"); B <- xy[1, ]; H <- xy[2, ]
len <- sqrt(sum((H - B)^2)); u <- (H - B) / len; v <- c(-u[2], u[1]) * -1                # u: along the line towards Hargeisa; v: to the RIGHT of that direction (north-west)
CELL <- 100; BEFORE <- 25000; AFTER <- 28000; HALF <- 55000
ns <- round((BEFORE + len + AFTER) / CELL); nt <- round(2 * HALF / CELL); stopifnot(ns == 1953, nt == 1100)
s <- -BEFORE + (seq_len(ns) - 0.5) * CELL; t <- -HALF + (seq_len(nt) - 0.5) * CELL        # cell centres: metres along from Berbera, metres across (negative = left = south-east)
gx <- B[1] + outer(s, t, function(a, b) a * u[1] + b * v[1]); gy <- B[2] + outer(s, t, function(a, b) a * u[2] + b * v[2])
ll <- project(cbind(as.vector(gx), as.vector(gy)), from = "EPSG:32638", to = "EPSG:4326")
stopifnot(min(ll[, 1]) > 43.01, max(ll[, 1]) < 45.99, min(ll[, 2]) > 9.01, max(ll[, 2]) < 10.99)   # the whole strip lies inside the six tiles
h <- extract(dem90, ll, method = "bilinear")[, 1]; stopifnot(!anyNA(h)); h <- matrix(h, nrow = ns, ncol = nt)
sea <- h <= 0.5; h[sea] <- 0
# ---- the places: height from the 30 m tiles, position in the strip
pl$x <- xy[, 1]; pl$y <- xy[, 2]; pl$along_m <- as.vector((xy - matrix(B, 2, 2, byrow = TRUE)) %*% u); pl$across_m <- as.vector((xy - matrix(B, 2, 2, byrow = TRUE)) %*% v)
pl$height_30m <- extract(dem30, as.matrix(pl[, c("longitude", "latitude")]), method = "bilinear")[, 1]
pl$row <- (pl$along_m + BEFORE) / CELL + 0.5; pl$col <- (pl$across_m + HALF) / CELL + 0.5                # position in the matrix, in cells (1 = centre of the first cell)
pl$height_strip <- sapply(seq_len(nrow(pl)), function(i) h[round(pl$row[i]), round(pl$col[i])])
con <- file(file.path(DATA, "strip_heights.bin"), "wb"); writeBin(as.vector(t(h)), con, size = 4, endian = "little"); close(con)      # written row by row
strip <- list(crs = "EPSG:32638", cell_m = CELL, rows_along = ns, columns_across = nt, berbera_xy = as.numeric(B), hargeisa_xy = as.numeric(H), line_length_grid_m = len, unit_along = as.numeric(u), unit_across_right = as.numeric(v),
              before_berbera_m = BEFORE, after_hargeisa_m = AFTER, half_width_m = HALF, sea_rule = "cells at or under 0.5 m are sea and set to 0",
              corners_xy = list(sea_left = c(gx[1, 1], gy[1, 1]), sea_right = c(gx[1, nt], gy[1, nt]), far_left = c(gx[ns, 1], gy[ns, 1]), far_right = c(gx[ns, nt], gy[ns, nt])),
              corners_lon_lat = lapply(list(sea_left = c(1, 1), sea_right = c(1, nt), far_left = c(ns, 1), far_right = c(ns, nt)), function(k) as.numeric(ll[(k[2] - 1) * ns + k[1], ])))
write_json(strip, file.path(DATA, "strip.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
write.csv(pl, file.path(DATA, "places.csv"), row.names = FALSE)
land <- h[!sea]
log <- list(tiles = tiles$tile, tiles_sha256_checked = nrow(tiles), model_cells_30m = dim(dem30)[1:2], averaged_cells = dim(dem90)[1:2], strip_cells = c(ns, nt), strip_km = c(ns, nt) * CELL / 1000, line_length_grid_km = len / 1000,
            sea_cells = sum(sea), sea_share_pct = round(100 * mean(sea), 2), highest_m = round(max(h), 1), land_median_m = round(median(land), 1), land_mean_m = round(mean(land), 1),
            places = pl[, c("name", "longitude", "latitude", "along_m", "across_m", "height_30m", "height_strip")], versions = list(R = as.character(getRversion()), terra = as.character(packageVersion("terra")), gdal = terra::gdal(), proj = terra::libVersion()$PROJ))
write_json(log, file.path(DATA, "terrain_log.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
cat(toJSON(log[c("strip_cells", "strip_km", "line_length_grid_km", "sea_share_pct", "highest_m", "land_median_m", "places")], auto_unbox = TRUE, digits = 6, pretty = TRUE), "\n")
