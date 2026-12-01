# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): the FILM. Step V1: the camera path and the pictures of the 3D block for every moment of the film. No network.
#   ../../.r-env/bin/Rscript --vanilla render_frames.R        (451 pictures; it can be stopped and started again: pictures already made are kept)
#   VIDEO_ONLY=1,100,451 VIDEO_PREFIX=/some/folder/test ../../.r-env/bin/Rscript --vanilla render_frames.R     a few test pictures somewhere else
#   VIDEO_PATH_ONLY=1 ...                                      only works out the camera path and writes video/camera_path.csv
#
# The same scene as the still map (render_scene.R): the strip of 195.3 x 110 km, heights x5, the same colours, lamp and sky. Only two things differ: the surface is built from cells of 200 m (the mean of 2 x 2 cells of 100 m;
# a film frame is 1080 px wide, so finer cells would not show), and the picture is 1080 x 1000 px.
# The camera (451 different pictures, 30 a second in the film):
#   1          straight above the strip (89.5 degrees above the horizon), the sea end at the bottom: the land looks like a flat map;
#   2 to 181   the camera tilts down to 42 degrees, the view of the still map (6 seconds, eased);
#   182 to 451 the camera swings 15 degrees to one side, back through the middle to 15 degrees on the other side, and back (9 seconds, eased), ending exactly on the view of the still map.
# For every picture the zoom and the vertical shift are chosen so that the block's box fills the same part of the frame (worked out with camera_math.R, no rendering needed).
# For every picture the places of the marks are worked out with camera_math.R: Berbera, Hargeisa, the two ends of the north arrow and the anchor of the sea's name (video/camera_path.csv, as fractions of the picture); see film_marks() there.
# The lamp and the sky are fixed to the land, not to the camera, so the shadows do not move when the camera does.
# Writes video/frames/f_0001.png ... f_0451.png (transparent background), video/camera_path.csv, video/frames_log.json.
options(rgl.useNULL = TRUE)
suppressPackageStartupMessages({library(rayshader); library(jsonlite); library(png)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data"); VID <- file.path(ROOT, "video"); dir.create(file.path(VID, "frames"), recursive = TRUE, showWarnings = FALSE)
source(file.path(ROOT, "camera_math.R"))
ONLY <- Sys.getenv("VIDEO_ONLY", ""); PREFIX <- Sys.getenv("VIDEO_PREFIX", ""); PATH_ONLY <- Sys.getenv("VIDEO_PATH_ONLY", "") == "1"; SPP <- as.integer(Sys.getenv("VIDEO_SAMPLES", "128")); TEST <- ONLY != ""
V <- fromJSON(file.path(DATA, "validation_log.json")); stopifnot(isTRUE(V$passed), V$checks_done == 5)
S <- fromJSON(file.path(DATA, "strip.json")); P <- read.csv(file.path(DATA, "places.csv"), stringsAsFactors = FALSE); RL <- fromJSON(file.path(DATA, "render_log.json"))
NS <- S$rows_along; NT <- S$columns_across; CELL <- S$cell_m; BEFORE <- S$before_berbera_m; HALF <- S$half_width_m; LEN <- S$line_length_grid_m; STEP <- 2
h1 <- matrix(readBin(file.path(DATA, "strip_heights.bin"), "numeric", n = NS * NT, size = 4, endian = "little"), nrow = NS, ncol = NT, byrow = TRUE)
ns2 <- NS %/% STEP; nt2 <- NT %/% STEP; h <- matrix(0, ns2, nt2); for (a in 1:STEP) for (b in 1:STEP) h <- h + h1[seq(a, by = STEP, length.out = ns2), seq(b, by = STEP, length.out = nt2)]; h <- h / STEP^2
M <- t(h)[, nrow(h):1]
# ---- the look: the values of the still map, read from its log
EX <- RL$vertical_exaggeration; FOV <- RL$camera$fov; PHI_END <- RL$camera$phi; LIGHT_DIR <- RL$light$direction_in_the_scene; LIGHT_ALT <- RL$light$altitude; LIGHT_INT <- RL$light$intensity; SKY <- RL$light$sky
RAMP <- unlist(RL$ramp); RAMP_AT <- as.numeric(names(RAMP)); SEA <- RL$sea_colour; BLOCK <- "#B9A98C"; W <- 1080; H <- 1000
pal <- character(0); for (k in 1:7) pal <- c(pal, colorRampPalette(RAMP[k:(k + 1)])(round((RAMP_AT[k + 1] - RAMP_AT[k]) / 5) + 1)[-1]); pal <- c(RAMP[1], pal); stopifnot(length(pal) == 401, EX == 5)
tex <- height_shade(M, texture = pal, range = c(0, 2000)); sea <- t(M == 0); sc <- col2rgb(SEA) / 255; for (k in 1:3) { ch <- tex[, , k]; ch[sea] <- sc[k]; tex[, , k] <- ch }
zs <- CELL * STEP / EX; ext <- c(0, 2 * HALF, 0, NS * CELL)
plot_3d(tex, M, zscale = zs, theta = 0, phi = PHI_END, fov = FOV, zoom = 0.67, solid = TRUE, solidcolor = BLOCK, solidlinecolor = BLOCK, shadow = FALSE, background = "white", windowsize = c(W, H))
# ---- the camera path
N_TILT <- 180; N_SWING <- 270; NF <- 1 + N_TILT + N_SWING; PHI_TOP <- 89.5; SWING <- 15
smoother <- function(f) f^3 * (f * (6 * f - 15) + 10); smooth <- function(f) f^2 * (3 - 2 * f)
path <- data.frame(k = 1:NF, theta = 0, phi = PHI_END)
path$phi[1] <- PHI_TOP; path$phi[2:(1 + N_TILT)] <- PHI_TOP + (PHI_END - PHI_TOP) * smoother((1:N_TILT) / N_TILT); path$theta[(2 + N_TILT):NF] <- SWING * sin(2 * pi * smooth((1:N_SWING) / N_SWING))
path$theta[NF] <- 0                                                        # the last picture is exactly the view of the still map
set_cam <- function(theta, phi, zoom, shift) render_camera(theta = theta, phi = phi, zoom = zoom, fov = FOV, shift_vertical = shift / STEP)
box_of <- function() { cm <- cam(); bb <- cm$box; pr <- project(as.matrix(expand.grid(x = bb[1:2], y = bb[3:4], z = bb[5:6])), cm, W / H); c(min(pr[, 1]), max(pr[, 1]), min(pr[, 2]), max(pr[, 2])) }
FIT_X <- 0.90; FIT_Y <- 0.905; MID_Y <- 0.4885                              # the box of the block stays inside the middle 90 % of the width and fills 90.5 % of the height, whichever binds first, a little above the middle: as on the still map
fill_of <- function(b) ((2 * (0.5 - b[1]) / FIT_X)^16 + (2 * (b[2] - 0.5) / FIT_X)^16 + ((b[4] - b[3]) / FIT_Y)^16)^(1 / 16)      # how full the frame is: the box's reach to the left and to the right of the middle, and its height, blended smoothly (1 = just full)
fit <- function(theta, phi, zoom = 0.7, shift = -100) {
  for (it in 1:12) {
    set_cam(theta, phi, zoom, shift); b0 <- box_of(); set_cam(theta, phi, zoom, shift + 20); b1 <- box_of(); dmid <- ((b1[3] + b1[4]) - (b0[3] + b0[4])) / 2 / 20      # how the middle moves with the shift
    shift <- shift + (MID_Y - (b0[3] + b0[4]) / 2) / dmid; set_cam(theta, phi, zoom, shift); b <- box_of()
    fill <- fill_of(b); zoom <- zoom * fill
  }
  zoom <- unname(zoom); shift <- unname(shift); set_cam(theta, phi, zoom, shift); b <- unname(box_of()); c(zoom = zoom, shift = shift, x0 = b[1], x1 = b[2], y0 = b[3], y1 = b[4], fill = fill_of(b))
}
# ---- the marks: Berbera, Hargeisa, the two ends of the north arrow and an anchor for the sea's name (defined in camera_math.R)
sea_far <- function(along, across, r = 5000) { i <- round((along + BEFORE) / (CELL * STEP) + 0.5); j <- round((across + HALF) / (CELL * STEP) + 0.5); n <- ceiling(r / (CELL * STEP)); i0 <- max(1, i - n); i1 <- min(nrow(h), i + n); j0 <- max(1, j - n); j1 <- min(ncol(h), j + n); all(h[i0:i1, j0:j1] == 0) }
marks <- film_marks(S, P, LEN)
stopifnot(sapply(3:5, function(i) sea_far(marks$along_m[i], marks$across_m[i])), sea_far(mean(marks$along_m[3:4]), mean(marks$across_m[3:4])), marks$along_m[4] > -BEFORE + 9000, marks$across_m[4] < HALF - 9000)      # the arrow and the name are on open sea (5 km on every side) and 9 km from the edges of the block
mp <- strip_to_scene(marks$along_m, marks$across_m, marks$altitude_m, M, ext, zs, BEFORE, HALF)
fz <- numeric(NF); fs <- numeric(NF); z <- 0.7; s <- -100
for (k in 1:NF) { f <- fit(path$theta[k], path$phi[k], z, s); z <- unname(f["zoom"]); s <- unname(f["shift"]); fz[k] <- z; fs[k] <- s }
# The fitted zoom and shift have corners where another edge of the box starts to bind (above all when the swing passes the middle). They are smoothed along the path (a bell-shaped running mean, 8 pictures wide),
# leaving the first and the last picture exactly as fitted, so that the camera never jerks; the box is then tested again against the frame.
soften <- function(v, sd = 8) { n <- length(v); pad <- 4 * sd; e <- c(rep(v[1], pad), v, rep(v[n], pad)); wt <- dnorm(-pad:pad, sd = sd); wt <- wt / sum(wt); sm <- sapply(seq_len(n), function(i) sum(e[i:(i + 2 * pad)] * wt))
  keep <- smooth(pmin(1, pmin(seq_len(n) - 1, n - seq_len(n)) / 30)); keep * sm + (1 - keep) * v }
path$zoom <- soften(fz); path$shift <- soften(fs); res <- NULL
for (k in 1:NF) {
  set_cam(path$theta[k], path$phi[k], path$zoom[k], path$shift[k]); b <- unname(box_of()); pr <- project(mp, cam(), W / H)
  res <- rbind(res, c(x0 = b[1], x1 = b[2], y0 = b[3], y1 = b[4], fill = unname(fill_of(b)), setNames(as.vector(t(pr[, 1:2])), as.vector(t(outer(marks$name, c("x", "y"), paste, sep = "_")))), setNames(pr[, 3], paste0(marks$name, "_depth"))))
}
path <- cbind(path, as.data.frame(res)); rownames(path) <- NULL; path$zoom_fitted <- fz; path$shift_fitted <- fs
stopifnot(path$x0 > 0.025, path$x1 < 0.975, path$y0 > 0.025, path$y1 < 0.975, path$fill < 1.06, abs(path$zoom[c(1, NF)] - fz[c(1, NF)]) < 1e-9, abs(path$shift[c(1, NF)] - fs[c(1, NF)]) < 1e-9)
d2 <- function(v) max(abs(diff(v, differences = 2)))
stopifnot(max(abs(diff(path$zoom))) < 0.01, d2(path$zoom) < 0.0012, max(abs(diff(path$theta))) < 0.6, max(abs(diff(path$phi))) < 0.6)                    # no jumps and no jerks from one picture to the next
out_csv <- if (TEST) paste0(PREFIX, "_camera_path.csv") else file.path(VID, "camera_path.csv"); write.csv(path, out_csv, row.names = FALSE)
cat(sprintf("camera path: %d pictures; zoom %.3f (top) to %.3f (end), largest %.3f; shift %.1f to %.1f; end pose zoom %.4f shift %.2f (the still map: %.2f, %.0f)\n", NF, path$zoom[1], path$zoom[NF], max(path$zoom), path$shift[1], path$shift[NF], path$zoom[NF], path$shift[NF], RL$camera$zoom, RL$camera$shift_vertical))
if (PATH_ONLY) quit(save = "no")
# ---- the pictures
todo <- if (TEST) as.integer(strsplit(ONLY, ",")[[1]]) else 1:NF; t0 <- Sys.time(); made <- 0
for (k in todo) {
  f <- if (TEST) sprintf("%s_f_%04d.png", PREFIX, k) else file.path(VID, "frames", sprintf("f_%04d.png", k)); if (file.exists(f) && !TEST) next
  set_cam(path$theta[k], path$phi[k], path$zoom[k], path$shift[k]); set.seed(27); tmp <- paste0(f, ".part.png")
  render_highquality(tmp, samples = SPP, width = W, height = H, lightdirection = LIGHT_DIR, lightaltitude = LIGHT_ALT, lightintensity = LIGHT_INT, ambient_light = TRUE, backgroundhigh = SKY, backgroundlow = SKY,
                     transparent_background = TRUE, cache_scene = TRUE, preview = FALSE, progress = FALSE)
  file.rename(tmp, f); made <- made + 1
  if (made %% 10 == 0 || TEST) cat(sprintf("picture %d (%d made, %.1f s each)\n", k, made, as.numeric(difftime(Sys.time(), t0, units = "secs")) / made)); flush(stdout())
}
if (!TEST) { stopifnot(all(file.exists(file.path(VID, "frames", sprintf("f_%04d.png", 1:NF)))))
  write_json(list(pictures = NF, size_px = c(W, H), samples = SPP, mesh_cell_m = CELL * STEP, tilt_pictures = N_TILT, swing_pictures = N_SWING, phi_from_to = c(PHI_TOP, PHI_END), swing_degrees = SWING, fit = list(width = FIT_X, height = FIT_Y, middle = MID_Y),
                  marks = marks, end_pose = list(zoom = path$zoom[NF], shift = path$shift[NF]), versions = RL$versions), file.path(VID, "frames_log.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE) }
cat("done:", made, "pictures made\n")
