# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa, made in R with rayshader. Step 3: the 3D picture (rayshader 0.41 and its path tracer rayrender), without a window. No network.
#   ../../.r-env/bin/Rscript --vanilla render_scene.R          (about 10 minutes at full size)
#   RENDER_SCALE=0.25 MESH_STEP=2 RENDER_PREFIX=/some/folder/draft ../../.r-env/bin/Rscript --vanilla render_scene.R     a quick draft somewhere else (the checks need not have run)
#
# Reads data/strip_heights.bin, strip.json, places.csv (prepare_terrain.R) and data/validation_log.json (validate_terrain.py: all five checks must have passed).
# The scene
#   - the strip of 195.3 x 110 km as a surface, every cell 100 m, heights drawn 5 times too high (vertical exaggeration x5), on a solid block;
#   - colour by height from 0 to 2,000 m (the ramp of the QGIS map); the sea (cells at or under 0.5 m) flat and pale blue;
#   - seen from above the sea end, looking along the line Berbera - Hargeisa (towards the south-west): camera 42 degrees above the horizon, field of view 25 degrees. Left in the picture is south-east, right is north-west;
#   - light: one lamp 35 degrees up from the left and a little behind the viewer (in true bearings: from the east-south-east), plus an even grey sky. It is chosen to show the form; it is not the sun at any hour;
#   - path traced (128 samples a pixel), background transparent.
# Two renders with the same camera
#   A. the picture: data/scene.png (7,200 x 6,280 px: the picture area of the page, 12 x 10.4667 in, at 600 dpi);
#   B. the markers, a quarter of that size: the same surface painted black with small glowing balls, to find where points of the strip fall in the picture:
#        Berbera and Hargeisa (on the ground), the tail and the head of a north arrow lying on the sea (12 km apart), and four balls in the air 3,000 m up on the line Berbera - Hargeisa at 0, 50, 100 km and at its end
#        (for the cross-ratio check in check_scene.py). Two renders of four balls each (data/markers_1.png, markers_2.png); the positions found (centre of each ball's pixels) go to data/scene_points.csv
#        as fractions of the picture's width and height.
# Writes data/scene.png, data/scene_half.png (the picture at half size, each pixel the mean of 2 x 2), data/markers_1.png, data/markers_2.png, data/scene_points.csv, data/render_log.json.
options(rgl.useNULL = TRUE)
suppressPackageStartupMessages({library(rayshader); library(jsonlite); library(png)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data")
SCALE <- as.numeric(Sys.getenv("RENDER_SCALE", "1")); STEP <- as.integer(Sys.getenv("MESH_STEP", "1")); PREFIX <- Sys.getenv("RENDER_PREFIX", ""); DRAFT <- PREFIX != ""
if (!DRAFT) { stopifnot(SCALE == 1, STEP == 1); V <- fromJSON(file.path(DATA, "validation_log.json")); stopifnot(isTRUE(V$passed), V$checks_done == 5) }
out <- function(name) if (DRAFT) paste0(PREFIX, "_", name) else file.path(DATA, name)
S <- fromJSON(file.path(DATA, "strip.json")); P <- read.csv(file.path(DATA, "places.csv"), stringsAsFactors = FALSE)
NS <- S$rows_along; NT <- S$columns_across; CELL <- S$cell_m; BEFORE <- S$before_berbera_m; HALF <- S$half_width_m; LEN <- S$line_length_grid_m
h <- matrix(readBin(file.path(DATA, "strip_heights.bin"), "numeric", n = NS * NT, size = 4, endian = "little"), nrow = NS, ncol = NT, byrow = TRUE)      # h[row along from the sea end, column across from left to right]
if (STEP > 1) { ns2 <- NS %/% STEP; nt2 <- NT %/% STEP; hs <- matrix(0, ns2, nt2); for (a in 1:STEP) for (b in 1:STEP) hs <- hs + h[seq(a, by = STEP, length.out = ns2), seq(b, by = STEP, length.out = nt2)]; h <- hs / STEP^2 }
M <- t(h)[, nrow(h):1]                                    # rayshader's matrix: first index = left to right, second index = far end first (so the sea end is nearest the camera at theta = 0)
# ---- parameters of the picture
EX <- 5; THETA <- 0; PHI <- 42; FOV <- 25; ZOOM <- as.numeric(Sys.getenv("RENDER_ZOOM", "0.67")); LIGHT_DIR <- 250; LIGHT_ALT <- 35; LIGHT_INT <- 380; SKY <- "#5A616B"; SAMPLES <- 128
W <- round(7200 * SCALE); HGT <- round(6280 * SCALE); WM <- round(W / 4); HM <- round(HGT / 4)                   # the picture is the full width of the page (12 in) and 10.4667 in tall, at 600 dpi
RAMP <- c("#EFE9D8", "#E6D9B8", "#DCC799", "#CFAE7C", "#BF925F", "#AB7650", "#94583F", "#7B3F34"); RAMP_AT <- c(0, 250, 500, 750, 1000, 1300, 1600, 2000); SEA <- "#C9DADD"; BLOCK <- "#B9A98C"
pal <- character(0); for (k in 1:7) pal <- c(pal, colorRampPalette(RAMP[k:(k + 1)])(round((RAMP_AT[k + 1] - RAMP_AT[k]) / 5) + 1)[-1]); pal <- c(RAMP[1], pal)          # 401 colours, one per 5 m from 0 to 2,000 m
stopifnot(length(pal) == 401)
tex <- height_shade(M, texture = pal, range = c(0, 2000)); sea <- t(M == 0); sc <- col2rgb(SEA) / 255
for (k in 1:3) { ch <- tex[, , k]; ch[sea] <- sc[k]; tex[, , k] <- ch }
zs <- CELL * STEP / EX; ext <- c(0, 2 * HALF, 0, NS * CELL)                # the strip as a "map": x = metres across from the left edge, y = metres along from the sea end
SHIFT <- as.numeric(Sys.getenv("RENDER_SHIFT", "-110")) / STEP                    # the viewpoint is moved down by this much (in cells of the surface) so that the block sits in the middle of the picture
scene <- function(texture) { plot_3d(texture, M, zscale = zs, theta = THETA, phi = PHI, fov = FOV, zoom = ZOOM, solid = TRUE, solidcolor = BLOCK, solidlinecolor = BLOCK, shadow = FALSE, background = "white", windowsize = c(WM, HM))
  if (SHIFT != 0) render_camera(shift_vertical = SHIFT) }
# ---- A. the picture
set.seed(27); t0 <- Sys.time(); scene(tex)
render_highquality(out("scene.png"), samples = SAMPLES, width = W, height = HGT, lightdirection = LIGHT_DIR, lightaltitude = LIGHT_ALT, lightintensity = LIGHT_INT, ambient_light = TRUE, backgroundhigh = SKY, backgroundlow = SKY,
                   transparent_background = TRUE, preview = FALSE, progress = FALSE)
tA <- as.numeric(difftime(Sys.time(), t0, units = "secs")); rgl::close3d()
# ---- the same picture at half size (for the 300 dpi page): every pixel the mean of 2 x 2, colours weighted by their opacity
if (W %% 2 == 0 && HGT %% 2 == 0) {
  a <- readPNG(out("scene.png")); stopifnot(dim(a) == c(HGT, W, 4)); r1 <- seq(1, HGT, 2); c1 <- seq(1, W, 2); box <- function(z) (z[r1, c1] + z[r1 + 1, c1] + z[r1, c1 + 1] + z[r1 + 1, c1 + 1]) / 4
  half <- array(0, c(HGT / 2, W / 2, 4)); al <- a[, , 4]; a2 <- box(al); for (k in 1:3) { v <- box(a[, , k] * al); half[, , k] <- ifelse(a2 > 0, v / pmax(a2, 1e-12), 0) }
  half[, , 4] <- a2; writePNG(half, out("scene_half.png")); rm(a, half, al, a2); invisible(gc())
}
# ---- B. the markers
sea_at <- function(along, across) h[max(1, min(nrow(h), round((along + BEFORE) / (CELL * STEP) + 0.5))), max(1, min(ncol(h), round((across + HALF) / (CELL * STEP) + 0.5)))] == 0
ARROW <- c(along = -14000, across = 36000, length = 12000); un <- c(S$unit_along[2], S$unit_across_right[2])                 # grid north (0, 1) in strip coordinates: its part along the line and its part across
pts <- data.frame(name = c("Berbera", "Hargeisa", "arrow_tail", "arrow_head", "air_0", "air_50", "air_100", "air_end"),
                  along_m = c(0, LEN, ARROW["along"], ARROW["along"] + ARROW["length"] * un[1], 0, 50000, 100000, LEN), across_m = c(0, 0, ARROW["across"], ARROW["across"] + ARROW["length"] * un[2], 0, 0, 0, 0),
                  altitude_m = c(P$height_strip[P$name == "Berbera"], P$height_strip[P$name == "Hargeisa"], 0, 0, 3000, 3000, 3000, 3000),
                  colour = rep(c("#FF0000", "#0000FF", "#00FF00", "#FFFFFF"), 2), pass = rep(1:2, each = 4), stringsAsFactors = FALSE)       # two passes of four balls, so that a ball in the air never hides one on the ground
stopifnot(sea_at(pts$along_m[3], pts$across_m[3]), sea_at(pts$along_m[4], pts$across_m[4]))                                    # the north arrow lies on the sea
black <- tex; black[, , 1:3] <- 0; pts$x_frac <- NA; pts$y_frac <- NA; pts$pixels <- 0
for (ps in 1:2) {
  q <- pts[pts$pass == ps, ]; set.seed(27); scene(black)
  render_points(extent = ext, heightmap = M, zscale = zs, long = q$across_m + HALF, lat = q$along_m + BEFORE, altitude = q$altitude_m, offset = 0, size = 1, color = q$colour)                 # with point_radius below: balls of 1.2 km radius
  render_highquality(out(sprintf("markers_%d.png", ps)), samples = 16, width = WM, height = HM, light = FALSE, ambient_light = FALSE, transparent_background = TRUE, point_radius = 12 / STEP, point_material = rayrender::light,
                     point_material_args = list(intensity = 1), bloom = FALSE, denoise = FALSE, preview = FALSE, progress = FALSE)
  rgl::close3d()
  m <- readPNG(out(sprintf("markers_%d.png", ps))); stopifnot(dim(m)[1] == HM, dim(m)[2] == WM); on <- m[, , 1:3] > 0.5                     # a ball's colour is told by which of red, green, blue are on
  for (i in which(pts$pass == ps)) {
    want <- as.vector(col2rgb(pts$colour[i]) > 127); hit <- (on[, , 1] == want[1]) & (on[, , 2] == want[2]) & (on[, , 3] == want[3])
    idx <- which(hit, arr.ind = TRUE); stopifnot(nrow(idx) >= (if (DRAFT) 3 else 40))             # every ball must be seen
    pts$pixels[i] <- nrow(idx); pts$x_frac[i] <- (mean(idx[, 2]) - 0.5) / WM; pts$y_frac[i] <- (mean(idx[, 1]) - 0.5) / HM       # fractions from the left and from the TOP of the picture
    stopifnot(max(idx[, 2]) - min(idx[, 2]) < 0.06 * WM, max(idx[, 1]) - min(idx[, 1]) < 0.06 * HM)                                  # one compact ball, not two of a colour
  }
}
write.csv(pts, out("scene_points.csv"), row.names = FALSE)
log <- list(scale = SCALE, mesh_step = STEP, picture_px = c(W, HGT), markers_px = c(WM, HM), vertical_exaggeration = EX, camera = list(theta = THETA, phi = PHI, fov = FOV, zoom = ZOOM, shift_vertical = SHIFT * STEP),
            light = list(direction_in_the_scene = LIGHT_DIR, altitude = LIGHT_ALT, intensity = LIGHT_INT, sky = SKY, true_bearing_of_the_lamp_deg = round((atan2(S$unit_along[1], S$unit_along[2]) * 180 / pi + LIGHT_DIR) %% 360, 1)),
            looking_towards_bearing_deg = round((atan2(S$unit_along[1], S$unit_along[2]) * 180 / pi) %% 360, 1), samples = SAMPLES, ramp = as.list(setNames(RAMP, RAMP_AT)), sea_colour = SEA, north_arrow = as.list(ARROW),
            seconds_picture = round(tA), versions = list(R = as.character(getRversion()), rayshader = as.character(packageVersion("rayshader")), rayrender = as.character(packageVersion("rayrender")), rayimage = as.character(packageVersion("rayimage")), rgl = as.character(packageVersion("rgl"))))
write_json(log, out("render_log.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
print(pts[, c("name", "x_frac", "y_frac", "pixels")]); cat("picture", W, "x", HGT, "in", round(tA), "s\n")
