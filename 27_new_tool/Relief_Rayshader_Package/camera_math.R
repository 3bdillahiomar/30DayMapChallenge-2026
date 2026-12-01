# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): where a point of the scene falls in the picture, worked out from the camera.
# Sourced by render_frames.R and check_camera.R. It repeats, step by step, what rayshader 0.41.2 does inside render_highquality() to place the camera of the path tracer (read from the package's own code):
#   - the camera looks at the middle of the scene's box (moved by any vertical shift), from a distance that rgl calls the observer's distance, in the direction given by theta and phi;
#   - the angle of view comes from rgl's projection matrix (it holds the zoom);
#   - the whole scene is moved so that this middle is at zero, and turned half round the vertical axis.
# cam() reads these values from the open rgl scene; project() is the plain pinhole camera: a point's place as fractions of the picture's width (from the left) and height (from the top), and its distance in front of the camera.
# check_camera.R tests these formulas against glowing balls rendered by the path tracer itself.
cam <- function() {
  um <- rgl::par3d()$userMatrix; rot <- rayshader:::rot_to_euler(um); pm <- rgl::par3d()$projMatrix; phi <- rot[1]; if (90 - abs(phi) < 0.001) phi <- -phi
  if (0.001 > abs(abs(rot[3]) - 180)) { theta <- -rot[2] + 180; mv <- rgl::rotationMatrix(-rot[2] * pi / 180, 0, 1, 0) %*% rgl::rotationMatrix(-phi * pi / 180, 1, 0, 0) %*% um[, 4]
  } else { theta <- rot[2]; mv <- rgl::rotationMatrix(rot[3] * pi / 180, 0, 0, 1) %*% rgl::rotationMatrix(rot[2] * pi / 180, 0, 1, 0) %*% rgl::rotationMatrix(-phi * pi / 180, 1, 0, 0) %*% um[, 4] }
  mv <- mv[1:3]; R <- rgl::par3d()$observer[3]; bb <- rgl::par3d()$bbox; th <- theta + 180
  list(lookfrom = R * c(cospi(phi / 180) * sinpi(th / 180), sinpi(phi / 180), cospi(phi / 180) * cospi(th / 180)), fov = 2 * atan(1 / pm[2, 2]), centre = c(mean(bb[1:2]), mean(bb[3:4]), mean(bb[5:6])) - mv, phi = phi, theta = theta, observer = R, box = bb)
}
project <- function(p, cm, aspect) {                       # p: matrix with one row of rgl scene coordinates (x, y, z) per point; aspect = width / height of the picture
  p <- matrix(p, ncol = 3); q <- cbind(-(p[, 1] - cm$centre[1]), p[, 2] - cm$centre[2], -(p[, 3] - cm$centre[3]))
  L <- cm$lookfrom; w <- L / sqrt(sum(L^2)); u <- c(w[3], 0, -w[1]); u <- u / sqrt(sum(u^2)); v <- c(w[2] * u[3] - w[3] * u[2], w[3] * u[1] - w[1] * u[3], w[1] * u[2] - w[2] * u[1])       # u = up x w with up = (0, 1, 0); v = w x u
  d <- sweep(q, 2, L); xc <- as.vector(d %*% u); yc <- as.vector(d %*% v); zc <- -as.vector(d %*% w); tn <- tan(cm$fov / 2)
  cbind(x = 0.5 + XSIGN * xc / (zc * tn * aspect) / 2, y = 0.5 - yc / (zc * tn) / 2, depth = zc)
}
XSIGN <- 1                                                 # set by the test in check_camera.R: which way the picture's left-to-right runs
strip_to_scene <- function(along_m, across_m, altitude_m, M, ext, zs, before_m, half_m) rayshader:::transform_into_heightmap_coords(ext, M, lat = along_m + before_m, long = across_m + half_m, altitude = altitude_m, offset = 0, zscale = zs)

# The marks of the film, defined once for render_frames.R, check_camera.R and (through camera_path.csv) compose_frames.R.
# Berbera and Hargeisa are the two towns. The north arrow (9 km long, pointing to grid north) and the anchor of the sea's name are at places that were chosen by trying a grid of candidates and keeping one that, in ALL 451 pictures,
# keeps the arrow with its "N" and the name at least 30 px inside the block (in pictures of 1080 x 1000 px), and the name at least 40 px from the labels of Berbera, the arrow and the distance (6 arrow candidates; 24, then 42, places for the name; the first choice for the name came within 5.5 px of Berbera's label in the swing). The still map's arrow (12 km, closer to the front edge) would leave the block or touch its base in many pictures of the swing.
FILM_ARROW <- list(tail_along = -4000, tail_across = 31000, length = 9000)
FILM_GULF <- c(along = 26000, across = 30000)
film_marks <- function(S, P, LEN) {
  un <- c(S$unit_along[2], S$unit_across_right[2])
  data.frame(name = c("Berbera", "Hargeisa", "arrow_tail", "arrow_head", "gulf"), along_m = c(0, LEN, FILM_ARROW$tail_along, FILM_ARROW$tail_along + FILM_ARROW$length * un[1], unname(FILM_GULF["along"])),
             across_m = c(0, 0, FILM_ARROW$tail_across, FILM_ARROW$tail_across + FILM_ARROW$length * un[2], unname(FILM_GULF["across"])), altitude_m = c(P$height_strip[P$name == "Berbera"], P$height_strip[P$name == "Hargeisa"], 0, 0, 0), stringsAsFactors = FALSE)
}
