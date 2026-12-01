# #30DayMapChallenge 2026 | Day 27: New tool | The climb from the sea to Hargeisa (rayshader): the FILM. Step V3: every frame of the film, drawn in R (ragg): the picture of the block, the marks on it, the title and the credits. No network.
#   ../../.r-env/bin/Rscript --vanilla compose_frames.R
#   COMPOSE_TEST=/some/folder/test COMPOSE_ONLY=1,150,630 ...   a few test frames from test pictures (render_frames.R with VIDEO_PREFIX)
#
# The film is 21 seconds at 30 frames a second, 1080 x 1350 px (630 frames), from the 451 pictures of render_frames.R:
#   frames   1 to  60   (2 s)  the view from straight above (picture 1);
#   frames  61 to 240   (6 s)  the tilt (pictures 2 to 181);
#   frames 241 to 510   (9 s)  the swing (pictures 182 to 451);
#   frames 511 to 630   (4 s)  the view of the still map (picture 451); the lines under the two names fade in during the first second.
# On every frame: the picture (1080 x 1000 px, placed pixel for pixel), the straight line Berbera - Hargeisa, the two towns, the name of the sea and the north arrow, each at the place that render_frames.R worked out for that picture
# (video/camera_path.csv; the formulas are tested by check_camera.R). Title, key and credits do not move. No country or area is named.
# The script stops, on any frame, if two labels would overlap, if a label is not wholly on the block (6 px from its edge), if a label comes within 4 px of the dashed line, or if a dot or the north arrow is off the block.
# The labels of Hargeisa and Berbera stand right of their dots and move right when the dashed line slants towards them; the distance stands left of the line's middle. The numbers (1,260 m, 142 km) fade in during the last hold.
# Writes video/composed/c_0001.png ... c_0630.png and video/compose_log.json.
suppressPackageStartupMessages({library(ragg); library(systemfonts); library(png); library(jsonlite)})
args <- commandArgs(FALSE); ROOT <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)][1]))); DATA <- file.path(ROOT, "data"); VID <- file.path(ROOT, "video")
TESTP <- Sys.getenv("COMPOSE_TEST", ""); TEST <- TESTP != ""; ONLY <- Sys.getenv("COMPOSE_ONLY", "")
V <- fromJSON(file.path(DATA, "validation_log.json")); stopifnot(isTRUE(V$passed), V$checks_done == 5)
if (!TEST) { CC <- fromJSON(file.path(VID, "camera_check.json")); stopifnot(isTRUE(CC$passed), CC$checks_done == 4) }
P <- read.csv(file.path(DATA, "places.csv"), stringsAsFactors = FALSE); R <- fromJSON(file.path(DATA, "render_log.json")); path <- read.csv(if (TEST) paste0(TESTP, "_camera_path.csv") else file.path(VID, "camera_path.csv"))
NK <- nrow(path); stopifnot(NK == 451); pic_file <- function(k) if (TEST) sprintf("%s_f_%04d.png", TESTP, k) else file.path(VID, "frames", sprintf("f_%04d.png", k))
dir.create(file.path(VID, "composed"), showWarnings = FALSE); out_file <- function(i) if (TEST) sprintf("%s_c_%04d.png", TESTP, i) else file.path(VID, "composed", sprintf("c_%04d.png", i))
PAL <- list(band = "#FBF8F1", ink = "#182A36", muted = "#6A6556", teal = "#1E788A", sea_ink = "#4D7480")
ttf <- Sys.glob(file.path(ROOT, "..", "..", ".venv", "lib", "python3*", "site-packages", "matplotlib", "mpl-data", "fonts", "ttf"))[1]; stopifnot(file.exists(file.path(ttf, "DejaVuSans.ttf")))
register_font("SeriesSans", plain = file.path(ttf, "DejaVuSans.ttf"), bold = file.path(ttf, "DejaVuSans-Bold.ttf"), italic = file.path(ttf, "DejaVuSans-Oblique.ttf"), bolditalic = file.path(ttf, "DejaVuSans-BoldOblique.ttf"))
height_h <- round(P$height_30m[P$name == "Hargeisa"], -1); dist_km <- round(V$checks$`2`$berbera_to_hargeisa_ellipsoid_km); EX <- R$vertical_exaggeration; stopifnot(height_h == 1260, dist_km == 142, EX == 5); fmt <- function(v) format(v, big.mark = ",", trim = TRUE)
# ---- the timeline: which picture each frame shows
FPS <- 30; HOLD_A <- 60; HOLD_D <- 120; NFR <- HOLD_A + (NK - 1) + HOLD_D; stopifnot(NFR == 630); pic_of <- c(rep(1, HOLD_A), 2:NK, rep(NK, HOLD_D)); FADE_FROM <- HOLD_A + NK; FADE_LEN <- 30
# ---- the frame: 1080 x 1350 px; all measures below are pixels, y counted from the TOP
FW <- 1080; FH <- 1350; PIC_TOP <- 170; PW <- 1080; PHT <- 1000; Y <- function(y) FH - y
spaced <- function(s) paste(strsplit(s, "")[[1]], collapse = " ")
RAMP <- unlist(R$ramp); RAMP_AT <- as.numeric(names(RAMP)); n <- 200; hv <- seq(0, 2000, length.out = n + 1); mid <- (hv[-1] + hv[-(n + 1)]) / 2
seg <- findInterval(mid, RAMP_AT, rightmost.closed = TRUE); fr <- (mid - RAMP_AT[seg]) / (RAMP_AT[seg + 1] - RAMP_AT[seg]); c0 <- col2rgb(RAMP[seg]); c1 <- col2rgb(RAMP[seg + 1]); KEYCOLS <- rgb(t(c0 + (c1 - c0) * rep(fr, each = 3)), maxColorValue = 255)
CREDIT <- strwrap("Elevation: Copernicus GLO-30 DEM (produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved), modified. Places: Natural Earth. Made in R with rayshader.", width = 132)
todo <- if (ONLY != "") as.integer(strsplit(ONLY, ",")[[1]]) else 1:NFR; worst_gap <- Inf; cache_k <- -1; img <- NULL; alpha_m <- NULL; MARGIN <- 6; LINE_GAP <- 4; worst_line_gap <- Inf
alpha_at <- function(xs, ys) { r <- round(ys - PIC_TOP) + 1; cc <- round(xs) + 1; ok <- r >= 1 & r <= PHT & cc >= 1 & cc <= PW; v <- rep(0L, length(xs)); v[ok] <- alpha_m[cbind(r[ok], cc[ok])]; v }          # x, y in frame pixels (y from the top)
on_block <- function(x0, x1, y0, y1, m) { xs <- seq(x0 - m, x1 + m, by = 2); ys <- seq(y0 - m, y1 + m, by = 2)                    # is the rectangle, grown by m px, wholly on the block? (its edge is tested every 2 px)
  all(alpha_at(c(xs, xs, rep(x0 - m, length(ys)), rep(x1 + m, length(ys))), c(rep(y0 - m, length(xs)), rep(y1 + m, length(xs)), ys, ys)) >= 128L) }
for (i in todo) {
  k <- pic_of[i]; if (k != cache_k) { img <- readPNG(pic_file(k), native = TRUE); stopifnot(dim(img)[2] == PW, dim(img)[1] == PHT); cache_k <- k
    alpha_m <- round(readPNG(pic_file(k))[, , 4] * 255) }                                # opacity of every pixel of the picture (255 = the block, 0 = background), read from the picture as numbers (the native raster above is only for drawing)
  fade <- max(0, min(1, (i - FADE_FROM + 1) / FADE_LEN))                                     # 0 before the last hold, 1 one second into it
  agg_png(out_file(i), width = FW, height = FH, units = "px", res = 72, background = PAL$band)
  par(mar = c(0, 0, 0, 0), xaxs = "i", yaxs = "i", family = "SeriesSans", lend = "butt"); plot.new(); plot.window(c(0, FW), c(0, FH))
  rasterImage(img, 0, Y(PIC_TOP + PHT), PW, Y(PIC_TOP), interpolate = FALSE)
  boxes <- list()
  TXT <- function(x, y, s, px, col = PAL$ink, font = 1, adj = c(0, 0.5), halo = NULL, alpha = 1, group = NULL) {
    cex <- px / 12; w <- strwidth(s, cex = cex, font = font); hh <- strheight(s, cex = cex, font = font)
    if (alpha > 0) { if (!is.null(halo)) for (rr in c(2.4, 1.3)) for (a in seq(0, 2 * pi, length.out = 25)[-25]) text(x + rr * cos(a), Y(y) + rr * sin(a), s, cex = cex, col = adjustcolor(halo, alpha), font = font, adj = adj)
      text(x, Y(y), s, cex = cex, col = adjustcolor(col, alpha), font = font, adj = adj) }
    boxes[[length(boxes) + 1]] <<- list(s = s, group = group, x0 = x - adj[1] * w, x1 = x + (1 - adj[1]) * w, y0 = y - (1 - adj[2]) * hh, y1 = y + adj[2] * hh)
  }
  # title band
  TXT(FW / 2, 46, "#30DAYMAPCHALLENGE 2026  ·  DAY 27  ·  NEW TOOL", 22, PAL$teal, 2, c(0.5, 0.5))
  TXT(FW / 2, 98, spaced("THE CLIMB FROM THE SEA TO HARGEISA"), 34, PAL$ink, 2, c(0.5, 0.5))
  TXT(FW / 2, 142, "The land between Berbera and Hargeisa as a 3D model. Made in R with rayshader.", 20, PAL$muted, 1, c(0.5, 0.5))
  # the marks, where the camera puts them on this picture
  at <- function(nm) c(PW * path[k, paste0(nm, "_x")], PIC_TOP + PHT * path[k, paste0(nm, "_y")]); b <- at("Berbera"); hg <- at("Hargeisa"); a0 <- at("arrow_tail"); a1 <- at("arrow_head"); g <- at("gulf")
  line_x <- function(y) b[1] + (y - b[2]) * (hg[1] - b[1]) / (hg[2] - b[2])                    # the dashed line's x at height y (it slants when the camera swings)
  segments(b[1], Y(b[2]), hg[1], Y(hg[2]), col = adjustcolor(PAL$ink, 0.75), lwd = 2.2, lty = "63")
  points(c(b[1], hg[1]), Y(c(b[2], hg[2])), pch = 21, bg = PAL$band, col = PAL$ink, cex = 1.9, lwd = 2.6)
  hx <- max(hg[1] + 20, line_x(hg[2] + 62) + 14)                                               # right of the dot, and at least 14 px clear of the dashed line
  TXT(hx, hg[2] - 2, "Hargeisa", 24, PAL$ink, 2, c(0, 0), halo = "#F0E2C8", group = "Hargeisa")
  TXT(hx, hg[2] + 24, sprintf("about %s m", fmt(height_h)), 19, PAL$ink, 1, c(0, 0.5), halo = "#F0E2C8", alpha = fade, group = "Hargeisa")
  TXT(hx, hg[2] + 50, "above the sea", 19, PAL$ink, 1, c(0, 0.5), halo = "#F0E2C8", alpha = fade, group = "Hargeisa")
  bx <- max(b[1] + 20, line_x(b[2] - 24) + 14)
  TXT(bx, b[2] - 2, "Berbera", 24, PAL$ink, 2, c(0, 0), group = "Berbera")
  TXT(bx, b[2] + 24, "near sea level", 19, PAL$ink, 1, c(0, 0.5), alpha = fade, group = "Berbera")
  my <- b[2] + 0.5 * (hg[2] - b[2]); mx <- min(line_x(my - 9), line_x(my + 9)) - 14                 # the distance, on the dashed line's left side at its middle
  TXT(mx, my, sprintf("%d km in a straight line", dist_km), 17, PAL$ink, 3, c(1, 0.5), halo = "#F0E2C8", alpha = fade, group = "mid")
  TXT(g[1], g[2], spaced("Gulf of Aden"), 19, PAL$sea_ink, 3, c(0.5, 0.5), group = "gulf")
  arrows(a0[1], Y(a0[2]), a1[1], Y(a1[2]), length = 0.16, angle = 24, lwd = 3.2, col = PAL$ink); d <- (a1 - a0) / sqrt(sum((a1 - a0)^2)); TXT(a1[1] + 22 * d[1], a1[2] + 22 * d[2], "N", 20, PAL$ink, 2, c(0.5, 0.5), group = "arrow")
  # key and credits
  KX <- 54; KW <- 400; KY <- 1210; KH <- 20; TXT(KX, KY - 20, "height above the sea, m", 17, PAL$ink, 2)
  rect(KX + KW * hv[-(n + 1)] / 2000, Y(KY + KH), KX + KW * hv[-1] / 2000 + 0.5, Y(KY), col = KEYCOLS, border = NA); rect(KX, Y(KY + KH), KX + KW, Y(KY), col = NA, border = PAL$muted, lwd = 1)
  for (v in c(0, 500, 1000, 1500, 2000)) { x <- KX + KW * v / 2000; segments(x, Y(KY + KH), x, Y(KY + KH + 6), col = PAL$ink, lwd = 1.4); TXT(x, KY + KH + 20, fmt(v), 16, PAL$ink, 1, c(0.5, 0.5)) }
  rect(KX + KW + 50, Y(KY + KH), KX + KW + 92, Y(KY), col = R$sea_colour, border = PAL$muted, lwd = 1); TXT(KX + KW + 102, KY + KH / 2, "sea", 16)
  TXT(640, KY - 20, sprintf("Heights are drawn %d times too high.", EX), 17, PAL$muted); TXT(640, KY + 6, "Left is south-east, right is north-west.", 17, PAL$muted); TXT(640, KY + 32, "The light is not the sun at any hour.", 17, PAL$muted)
  for (j in seq_along(CREDIT)) TXT(KX, 1284 + 19 * (j - 1), CREDIT[j], 13.5, PAL$muted)
  invisible(dev.off())
  # layout checks on this frame
  for (t in boxes) { stopifnot(t$x0 > 30, t$x1 < FW - 30, t$y0 > 12, t$y1 < FH - 8); if (grepl("\\b(Somali\\w*|Ethiopia\\w*|Djibouti\\w*|Kenya\\w*|Yemen\\w*)\\b", t$s, perl = TRUE)) stop("a country is named: ", t$s) }
  gp <- Filter(function(t) !is.null(t$group), boxes)
  for (t in gp) if (!on_block(t$x0, t$x1, t$y0, t$y1, MARGIN)) stop(sprintf("frame %d: '%s' is not wholly on the block (with %d px to spare)", i, t$s, MARGIN))                 # every label lies on the block, 6 px from its edge
  for (pt in list(b, hg)) if (!on_block(pt[1] - 10, pt[1] + 10, pt[2] - 10, pt[2] + 10, 0)) stop(sprintf("frame %d: a town's dot is not on the block", i))
  for (u in seq(0, 1, length.out = 13)) { pt <- a0 + u * (a1 - a0); if (!on_block(pt[1] - 6, pt[1] + 6, pt[2] - 6, pt[2] + 6, 0)) stop(sprintf("frame %d: the north arrow leaves the block", i)) }
  for (t in gp) { u <- seq(0, 1, length.out = 400); lx <- b[1] + u * (hg[1] - b[1]); ly <- b[2] + u * (hg[2] - b[2])                                      # the dashed line keeps clear of every label
    dx <- pmax(t$x0 - lx, 0, lx - t$x1); dy <- pmax(t$y0 - ly, 0, ly - t$y1); gap_l <- min(sqrt(dx^2 + dy^2)); if (gap_l < LINE_GAP) stop(sprintf("frame %d: the dashed line touches '%s' (%.1f px)", i, t$s, gap_l)); worst_line_gap <- min(worst_line_gap, gap_l) }
  for (p in seq_along(gp)) for (q in seq_along(gp)) if (p < q && gp[[p]]$group != gp[[q]]$group) { A <- gp[[p]]; B <- gp[[q]]
    gap <- max(A$x0 - B$x1, B$x0 - A$x1, A$y0 - B$y1, B$y0 - A$y1); if (gap < 6) stop(sprintf("frame %d: '%s' and '%s' are %.1f px apart", i, A$s, B$s, gap)); worst_gap <- min(worst_gap, gap) }
  if (i %% 100 == 0) { cat("frame", i, "\n"); flush(stdout()) }
}
if (!TEST) { stopifnot(all(file.exists(sapply(1:NFR, out_file)))); write_json(list(frames = NFR, fps = FPS, seconds = NFR / FPS, size_px = c(FW, FH), picture_top_px = PIC_TOP, hold_first = HOLD_A, hold_last = HOLD_D, fade_from_frame = FADE_FROM, fade_frames = FADE_LEN,
  smallest_gap_between_labels_px = round(worst_gap, 1), smallest_gap_from_the_dashed_line_px = round(worst_line_gap, 1), labels_inside_the_block_by_at_least_px = MARGIN, labels = list(hargeisa_height_m = height_h, distance_km = dist_km, exaggeration = EX)), file.path(VID, "compose_log.json"), auto_unbox = TRUE, pretty = TRUE) }
cat("done:", length(todo), "frames; smallest gap between labels", round(worst_gap, 1), "px; smallest gap from the dashed line", round(worst_line_gap, 1), "px\n")
