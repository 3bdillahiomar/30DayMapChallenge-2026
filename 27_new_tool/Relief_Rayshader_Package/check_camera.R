# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): the FILM. Step V2: are the marks where the camera formulas say? Tested against the path tracer itself. No network.
#   ../../.r-env/bin/Rscript --vanilla check_camera.R        (about 3 minutes; needs the pictures of render_frames.R)
#
# The film's labels are placed by formulas (camera_math.R), not by looking at the pictures. Four checks; compose_frames.R refuses to run unless all four passed (video/camera_check.json).
#  1. The same scene, the same numbers: the scene is built again here; for all 451 pictures the camera is set from video/camera_path.csv and the places of the five marks and the box of the block are worked out again.
#     They must equal the table (to 1e-9).
#  2. Formulas against the renderer: at six moments (straight above, half way down the tilt, the end of the tilt, the two ends of the swing, the last picture) the scene is rendered black with glowing balls that SIT ON the surface
#     at the five marks (their centres one radius above the ground, so the whole ball shows). The centre of each ball in the picture must be within 1.5 px of where the formulas put that point. 30 comparisons.
#  3. Nothing hides the towns: at the same six moments, balls with their centres AT ground level (half buried) at Berbera and Hargeisa must still show at least a quarter of the pixels of the ball sitting on the surface.
#  4. The pictures themselves, all 451: every picture is 1080 x 1000 px with transparent corners; the block (its opaque pixels) lies inside the box that the formulas give (to 1.5 px); and in every picture in which the camera
#     stands in front of the block's near face (the camera's horizontal distance along the face's normal, R cos(phi) cos(theta), is more than 1.02 times the half-length of the block) the lowest pixel of the block is the near bottom
#     edge of its base and must lie within 1.5 px of the lowest corner of the box. (From straight above the near face is not seen, so the lowest pixel there is the surface's own edge, a little higher than the box's corner: first
#     version of this check asked for the match in every picture and failed on the 60 near-vertical ones; the condition above is the geometry that separates them, and the result lists both groups.)
options(rgl.useNULL = TRUE)
suppressPackageStartupMessages({library(rayshader); library(jsonlite); library(png)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data"); VID <- file.path(ROOT, "video"); source(file.path(ROOT, "camera_math.R"))
S <- fromJSON(file.path(DATA, "strip.json")); P <- read.csv(file.path(DATA, "places.csv"), stringsAsFactors = FALSE); RL <- fromJSON(file.path(DATA, "render_log.json")); FL <- fromJSON(file.path(VID, "frames_log.json")); path <- read.csv(file.path(VID, "camera_path.csv"))
NS <- S$rows_along; NT <- S$columns_across; CELL <- S$cell_m; BEFORE <- S$before_berbera_m; HALF <- S$half_width_m; LEN <- S$line_length_grid_m; STEP <- 2; W <- 1080; H <- 1000; NF <- nrow(path); stopifnot(NF == 451, FL$pictures == NF, FL$mesh_cell_m == CELL * STEP)
h1 <- matrix(readBin(file.path(DATA, "strip_heights.bin"), "numeric", n = NS * NT, size = 4, endian = "little"), nrow = NS, ncol = NT, byrow = TRUE)
ns2 <- NS %/% STEP; nt2 <- NT %/% STEP; h <- matrix(0, ns2, nt2); for (a in 1:STEP) for (b in 1:STEP) h <- h + h1[seq(a, by = STEP, length.out = ns2), seq(b, by = STEP, length.out = nt2)]; h <- h / STEP^2
M <- t(h)[, nrow(h):1]; EX <- RL$vertical_exaggeration; FOV <- RL$camera$fov; zs <- CELL * STEP / EX; ext <- c(0, 2 * HALF, 0, NS * CELL)
black <- array(0, c(ncol(M), nrow(M), 4)); black[, , 4] <- 1
scene <- function() plot_3d(black, M, zscale = zs, theta = 0, phi = RL$camera$phi, fov = FOV, zoom = 0.67, solid = TRUE, solidcolor = "black", solidlinecolor = "black", shadow = FALSE, background = "white", windowsize = c(W, H))
set_cam <- function(k) render_camera(theta = path$theta[k], phi = path$phi[k], zoom = path$zoom[k], fov = FOV, shift_vertical = path$shift[k] / STEP)
marks <- film_marks(S, P, LEN)
log <- list(checks_done = 0, passed = FALSE, checks = list())
done <- function(n, name, ...) { log$checks[[as.character(n)]] <<- c(list(name = name), list(...)); log$checks_done <<- n; cat(sprintf("check %d passed: %s\n", n, name)); print(unlist(list(...))[1:min(12, length(unlist(list(...))))]); flush(stdout()) }
# ---------------------------------------------------------------- 1. the same scene, the same numbers
scene(); mp <- strip_to_scene(marks$along_m, marks$across_m, marks$altitude_m, M, ext, zs, BEFORE, HALF); worst <- 0
for (k in 1:NF) { set_cam(k); cm <- cam(); pr <- project(mp, cm, W / H); bb <- cm$box; bx <- project(as.matrix(expand.grid(x = bb[1:2], y = bb[3:4], z = bb[5:6])), cm, W / H)
  tab <- c(as.vector(t(as.matrix(path[k, as.vector(t(outer(marks$name, c("x", "y"), paste, sep = "_")))]))), path$x0[k], path$x1[k], path$y0[k], path$y1[k]); worst <- max(worst, abs(c(as.vector(t(pr[, 1:2])), min(bx[, 1]), max(bx[, 1]), min(bx[, 2]), max(bx[, 2])) - tab)) }
stopifnot(worst < 1e-9); done(1, "the scene built again gives the table's numbers", pictures = NF, largest_difference = worst)
# ---------------------------------------------------------------- 2 and 3. glowing balls against the formulas
RADIUS <- 6; lift_m <- RADIUS * zs                                             # a ball of 6 scene units (1.2 km); lifting its centre by one radius is 240 m of height before exaggeration
KS <- c(1, 90, 181, which.max(path$theta), which.min(path$theta), NF); cols <- c("#FF0000", "#0000FF", "#00FF00", "#FFFFFF")
ball_pass <- function(k, rows, alt, file) {                                      # renders up to four balls, returns the centre and the pixel count of each
  scene(); set_cam(k); render_points(extent = ext, heightmap = M, zscale = zs, long = marks$across_m[rows] + HALF, lat = marks$along_m[rows] + BEFORE, altitude = alt, offset = 0, size = 1, color = cols[seq_along(rows)])
  set.seed(27); render_highquality(file, samples = 16, width = W, height = H, light = FALSE, ambient_light = FALSE, transparent_background = TRUE, point_radius = RADIUS, point_material = rayrender::light, point_material_args = list(intensity = 1), bloom = FALSE, denoise = FALSE, preview = FALSE, progress = FALSE)
  rgl::close3d(); m <- readPNG(file); on <- m[, , 1:3] > 0.5; out <- NULL
  for (i in seq_along(rows)) { want <- as.vector(col2rgb(cols[i]) > 127); idx <- which((on[, , 1] == want[1]) & (on[, , 2] == want[2]) & (on[, , 3] == want[3]), arr.ind = TRUE)
    out <- rbind(out, data.frame(name = marks$name[rows[i]], x = if (nrow(idx)) mean(idx[, 2]) - 0.5 else NA, y = if (nrow(idx)) mean(idx[, 1]) - 0.5 else NA, pixels = nrow(idx))) }
  out
}
tmp <- file.path(VID, "camera_check_balls"); dir.create(tmp, showWarnings = FALSE); cmp <- NULL; vis <- NULL
for (k in KS) {
  on_top <- rbind(ball_pass(k, 1:4, marks$altitude_m[1:4] + lift_m, file.path(tmp, sprintf("on_surface_a_%04d.png", k))), ball_pass(k, 5, marks$altitude_m[5] + lift_m, file.path(tmp, sprintf("on_surface_b_%04d.png", k))))
  scene(); set_cam(k); calc <- project(strip_to_scene(marks$along_m, marks$across_m, marks$altitude_m + lift_m, M, ext, zs, BEFORE, HALF), cam(), W / H); rgl::close3d()
  cmp <- rbind(cmp, data.frame(picture = k, theta = round(path$theta[k], 2), phi = round(path$phi[k], 2), name = on_top$name, pixels = on_top$pixels, dx_px = round(on_top$x - calc[, 1] * W, 2), dy_px = round(on_top$y - calc[, 2] * H, 2)))
  buried <- ball_pass(k, 1:2, marks$altitude_m[1:2], file.path(tmp, sprintf("at_ground_%04d.png", k))); vis <- rbind(vis, data.frame(picture = k, name = buried$name, pixels_at_ground = buried$pixels, pixels_on_surface = on_top$pixels[1:2], share = round(buried$pixels / on_top$pixels[1:2], 2)))
}
stopifnot(!anyNA(cmp$dx_px), cmp$pixels >= 40, abs(cmp$dx_px) <= 1.5, abs(cmp$dy_px) <= 1.5)
done(2, "ball centres in the rendered pictures against the formulas", comparisons = nrow(cmp), largest_dx_px = max(abs(cmp$dx_px)), largest_dy_px = max(abs(cmp$dy_px)), mean_abs_px = round(mean(sqrt(cmp$dx_px^2 + cmp$dy_px^2)), 2), table = cmp)
stopifnot(vis$share >= 0.25); done(3, "the towns are not hidden: half-buried balls still show", smallest_share = min(vis$share), table = vis)
write.csv(cmp, file.path(VID, "camera_check_balls.csv"), row.names = FALSE)
# ---------------------------------------------------------------- 4. the pictures themselves
scene(); worst_front <- 0; worst_out <- 0; front <- logical(NF); above_top_down <- NULL
for (k in 1:NF) { a <- readPNG(file.path(VID, "frames", sprintf("f_%04d.png", k))); stopifnot(dim(a) == c(H, W, 4)); al <- a[, , 4] > 0.5; rw <- which(rowSums(al) > 0); cl <- which(colSums(al) > 0)
  stopifnot(length(rw) > 0, !al[1, 1], !al[H, W], !al[1, W], !al[H, 1])                                                           # the corners of the picture are transparent
  top <- min(rw) - 1; bottom <- max(rw); left <- min(cl) - 1; right <- max(cl)                                                 # edges of the block in pixels
  set_cam(k); cm <- cam(); half_len <- (cm$box[6] - cm$box[5]) / 2; front[k] <- cm$observer * cospi(path$phi[k] / 180) * cospi(path$theta[k] / 180) > 1.02 * half_len
  worst_out <- max(worst_out, path$x0[k] * W - left, right - path$x1[k] * W, path$y0[k] * H - top, bottom - path$y1[k] * H)
  if (front[k]) worst_front <- max(worst_front, abs(bottom - path$y1[k] * H)) else above_top_down <- c(above_top_down, path$y1[k] * H - bottom) }
stopifnot(worst_out <= 1.5, worst_front <= 1.5, sum(front) >= 300, sum(!front) >= 1, all(above_top_down >= -1.5))
done(4, "all pictures: the block lies inside the box of the formulas; where the near face is seen, its bottom edge is where the formulas put it", pictures = NF, pictures_with_the_near_face_seen = sum(front), first_such_picture = which(front)[1],
     largest_difference_of_the_bottom_edge_px = round(worst_front, 2), largest_overshoot_of_the_box_px = round(worst_out, 2), pictures_from_nearly_straight_above = sum(!front), their_bottom_edge_above_the_box_corner_px = round(range(above_top_down), 2))
log$passed <- TRUE; write_json(log, file.path(VID, "camera_check.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE); cat("ALL 4 CHECKS PASSED\n")
