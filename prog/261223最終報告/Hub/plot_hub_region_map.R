# Run from the project root: Rscript prog/plot_hub_region_map.R
# Or run from the extracted bundle: Rscript plot_hub_region_map.R
# Packages: ggplot2, jsonlite, countrycode.
library(ggplot2)

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1L) args[[1L]] else "data"
out_dir <- if (length(args) >= 2L) args[[2L]] else "output/hub_region_map"
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

# AIM-Hub/tools/iiasa_data_submission/data/RegionMappingISO.txt
mapping <- read.csv(file.path(data_dir, "hub_region_iso.csv"))
stopifnot(!anyDuplicated(mapping$iso3))
region_by_iso <- setNames(mapping$region, mapping$iso3)

# Natural Earth 1:110m via world-atlas 2.0.2 (public domain).
# https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json
topology <- jsonlite::fromJSON(file.path(data_dir, "countries-110m.json"),
                              simplifyVector = FALSE)
scale <- unlist(topology$transform$scale)
offset <- unlist(topology$transform$translate)
arcs <- lapply(topology$arcs, function(arc) {
  xy <- matrix(unlist(arc), ncol = 2, byrow = TRUE)
  cbind(cumsum(xy[, 1]) * scale[1] + offset[1],
        cumsum(xy[, 2]) * scale[2] + offset[2])
})

decode_ring <- function(ids) {
  parts <- lapply(unlist(ids), function(id) {
    if (id >= 0) return(arcs[[id + 1L]])
    arc <- arcs[[-id]]
    arc[rev(seq_len(nrow(arc))), , drop = FALSE]
  })
  do.call(rbind, parts)
}

# Close the two sides of an antimeridian-crossing ring independently.
split_dateline <- function(xy) {
  jumps <- which(abs(diff(xy[, 1])) > 180)
  if (!length(jumps)) return(list(xy))
  starts <- jumps + 1L
  ends <- c(jumps[-1L], jumps[1L])
  Map(function(start, end) {
    rows <- if (start <= end) seq.int(start, end) else
      c(seq.int(start, nrow(xy)), seq_len(end))
    part <- xy[rows, , drop = FALSE]
    stopifnot(abs(part[1L, 1] - part[nrow(part), 1]) < 180)
    part
  }, starts, ends)
}

countries <- topology$objects$countries$geometries
ids <- vapply(countries, function(g) {
  if (is.null(g$id)) NA_integer_ else as.integer(g$id)
}, integer(1))
iso <- countrycode::countrycode(ids, "iso3n", "iso3c", warn = FALSE)
country_names <- vapply(countries, function(g) g$properties$name, character(1))
# Combine geometries missing from the model lookup with adjacent model members.
fallback_iso <- c("N. Cyprus" = "CYP", "Somaliland" = "SOM",
                  "Kosovo" = "SRB", "S. Sudan" = "SDN")
fallback <- country_names %in% names(fallback_iso)
iso[fallback] <- unname(fallback_iso[country_names[fallback]])
plot_countries <- which(iso != "ATA" | is.na(iso))
stopifnot(all(iso[plot_countries] %in% mapping$iso3))

world <- do.call(rbind, lapply(plot_countries, function(i) {
  g <- countries[[i]]
  polygons <- if (g$type == "Polygon") list(g$arcs) else g$arcs
  do.call(rbind, lapply(seq_along(polygons), function(j) {
    rings <- polygons[[j]]
    do.call(rbind, lapply(seq_along(rings), function(k) {
      xy <- decode_ring(rings[[k]])
      polygon_iso <- iso[i]
      # World Atlas stores French Guiana as a polygon of France.
      if (iso[i] == "FRA" && all(xy[, 1] < -45)) polygon_iso <- "GUF"
      parts <- split_dateline(xy)
      do.call(rbind, lapply(seq_along(parts), function(part) {
        data.frame(lon = parts[[part]][, 1], lat = parts[[part]][, 2],
                   polygon = paste(i, j, sep = "_"),
                   ring = paste(k, part, sep = "_"),
                   region = unname(region_by_iso[polygon_iso]))
      }))
    }))
  }))
}))

regions <- read.table(text = "
CAN|Canada| -107| 57| -107| 57|#F2C04C
USA|United States| -100| 39| -100| 39|#40A9BB
XLM|Rest of Latin America| -65| -29| -65| -29|#D6AE80
BRA|Brazil| -52| -9| -52| -9|#E17D88
XE25|EU25| 11| 48| 11| 48|#F4A65D
XER|Rest of Europe| -11| 67| 10| 62|#A8D5E8
CIS|Former Soviet Union| 92| 63| 92| 63|#6493CB
TUR|Turkey| 45| 46| 35| 39|#A7A458
XME|Middle East| 48| 25| 48| 25|#83A167
XNF|North Africa| 16| 27| 16| 27|#B6CF58
XAF|Sub-Saharan Africa| 22| -3| 22| -3|#8B79C6
IND|India| 79| 20| 79| 20|#F68B48
XSA|Rest of Asia| 61| 38| 69| 31|#B693D3
CHN|China| 103| 34| 103| 34|#F4E288
JPN|Japan| 155| 38| 138| 36|#75C59C
XSE|East and Southeast Asia| 111| 5| 111| 5|#D98BC5
XOC|Australia and New Zealand| 134| -25| 134| -25|#D46B53
", sep = "|", strip.white = TRUE, comment.char = "",
col.names = c("code", "name", "lon", "lat", "anchor_lon", "anchor_lat", "color"))
stopifnot(setequal(world$region, regions$code))
leaders <- subset(regions, lon != anchor_lon | lat != anchor_lat)

p <- ggplot(world, aes(lon, lat)) +
  geom_polygon(aes(group = polygon, subgroup = ring, fill = region),
               color = "#52616C", linewidth = 0.11, rule = "evenodd") +
  geom_segment(data = leaders,
               aes(xend = anchor_lon, yend = anchor_lat),
               color = "#334552", linewidth = 0.26) +
  geom_label(data = regions, aes(label = code),
             color = "#1E2C36", fill = "white", fontface = "bold", size = 3.2,
             linewidth = 0.18, label.padding = grid::unit(0.12, "lines"),
             label.r = grid::unit(0.12, "lines")) +
  scale_fill_manual(values = setNames(regions$color, regions$code),
                    breaks = regions$code,
                    labels = paste(regions$code, regions$name, sep = "  ")) +
  guides(fill = guide_legend(nrow = 5, byrow = FALSE)) +
  coord_fixed(xlim = c(-181, 181), ylim = c(-58, 85), expand = FALSE) +
  theme_void(base_size = 11) +
  theme(
    plot.margin = margin(15, 17, 13, 17),
    legend.position = "bottom",
    legend.direction = "horizontal",
    legend.title = element_blank(),
    legend.key.size = grid::unit(4.3, "mm"),
    legend.spacing.x = grid::unit(2.5, "mm"),
    legend.text = element_text(size = 10, color = "#1E2C36")
  )

ggsave(file.path(out_dir, "AIM-Hub_R17_map.png"), p, width = 12,
       height = 6.55, dpi = 350, bg = "white")
ggsave(file.path(out_dir, "AIM-Hub_R17_map.pdf"), p, width = 12,
       height = 6.55, bg = "white")

