options(encoding = "UTF-8")
folder <- ".runtime/results_charts"
read_table <- function(i) {
  read.csv(file.path(folder, sprintf("table%d.csv", i)),
           fileEncoding = "UTF-8", check.names = FALSE, colClasses = "character")
}
num <- function(x) as.numeric(sub("^約", "", x))
blue <- "#20618E"
orange <- "#B85A29"
scenario_colors <- c(BaU_Shock = blue, BaU_Shock2050 = "#61A3C6",
                     Miti_Shock = orange, Miti_Shock2050 = "#E5A579")
start_plot <- function(i, height, rows, columns) {
  png(file.path(folder, sprintf("chart%d.png", i)), width = 8, height = height,
      units = "in", res = 290, type = "cairo", bg = "white")
  par(mfrow = c(rows, columns), family = "sans",
      mar = c(2.3, 7.1, 1.45, .65), oma = c(0, 0, .45, .2), xaxs = "i",
      mgp = c(1.38, .32, 0), tcl = -.18, cex = 1.15)
}
panel <- function(values, labels, heading, colors, unit = "%", bounds = NULL, format = "%.1f") {
  values <- as.matrix(values)
  stopifnot(nrow(values) == length(labels), ncol(values) == length(colors), !anyNA(values))
  labels <- rev(labels)
  values <- values[nrow(values):1, , drop = FALSE]
  domain <- if (is.null(bounds)) range(c(0, values)) else bounds
  taps <- pretty(domain, n = 4)
  margin <- diff(range(taps)) * .065
  plot.new()
  plot.window(xlim = range(taps) + c(-margin, margin), ylim = c(.45, length(labels) + .55))
  abline(v = taps, col = "#E5EAEE", lwd = .9)
  abline(v = 0, col = "#53636D", lwd = 1)
  count <- ncol(values)
  bar_height <- .76 / count
  offsets <- ((count + 1) / 2 - seq_len(count)) * bar_height
  for (column in seq_len(count)) {
    center <- seq_along(labels) + offsets[column]
    rect(pmin(0, values[, column]), center - bar_height * .44,
         pmax(0, values[, column]), center + bar_height * .44,
         col = colors[column], border = NA)
  }
  axis(2, at = seq_along(labels), labels = labels, las = 1, tick = FALSE, cex.axis = .94)
  axis(1, at = taps, labels = sprintf(format, taps), cex.axis = .91, col = "#BAC4CB",
       col.axis = "#304350")
  title(main = heading, cex.main = 1.04, line = .24, adj = 0, font.main = 2)
  mtext(paste0("(", unit, ")"), side = 1, line = 1.18, adj = 1, cex = .87)
}
key_panel <- function(names, colors) {
  plot.new()
  legend("center", names, fill = colors, border = NA, bty = "n",
         cex = 1.02, y.intersp = 1.25)
}
extra_legend <- function(names, colors) {
  fig <- par("fig")
  par(fig = c(0, 1, 0, 1), new = TRUE, mar = rep(0, 4), oma = rep(0, 4))
  plot.new()
  legend("bottom", inset = .012, names, fill = colors, border = NA,
         bty = "n", horiz = TRUE, cex = .94, x.intersp = .6)
}

t <- read_table(1)
start_plot(1, 5.0, 2, 2)
for (j in 2:4) {
  pairs <- strsplit(t[[j]], "／", fixed = TRUE)
  values <- matrix(num(unlist(pairs)), ncol = 2, byrow = TRUE)
  panel(values, t[[1]], c("Crude oil", "Natural gas", "Coal")[j-1], c(blue, orange), bounds = c(-44, 8))
}
key_panel(c("World production", "World exports"), c(blue, orange))
dev.off()

t <- read_table(2)
start_plot(2, 3.2, 1, 2)
par(oma = c(2.3, 0, .45, .2))
panel(sapply(t[2:3], num), t[[1]], "Relative to BaU", c(blue, orange))
panel(sapply(t[4:5], num), t[[1]], "Vs. no-shock case", c(blue, orange))
extra_legend(c("Real GDP", "Real household consumption"), c(blue, orange))
dev.off()

t <- read_table(3)
start_plot(3, 4.5, 2, 2)
par(mar = c(2.3, 3.3, 1.45, .65))
headings <- c("Rent gain / BaU regional GDP", "Oil product price",
              "Real household consumption", "Real GDP")
codes <- sub(".*（([A-Z]+)）", "\\1", t[[1]])
for (j in 2:5) panel(num(t[[j]]), codes, headings[j-1], blue)
dev.off()

t <- read_table(4)
start_plot(4, 5.15, 2, 2)
par(mar = c(2.3, 3.25, 1.45, .65))
for (j in 2:4) {
  panel(sapply(t[c(j, j + 3)], num), t[[1]],
        c("Household energy price", "Household energy use", "Nominal energy expenditure")[j-1],
        c(blue, orange))
}
key_panel(c("BaU_Shock2050", "Miti_Shock2050"), c(blue, orange))
dev.off()

t <- read_table(5)
start_plot(5, 3.4, 1, 2)
par(oma = c(2.3, 0, .45, .2), mar = c(2.3, 4.2, 1.45, .65))
labels <- paste(t[[1]], t[[2]])
panel(sapply(t[c(3, 5)], num), labels, "Household energy use", c(blue, orange))
panel(sapply(t[c(4, 6)], num), labels, "Nominal energy expenditure", c(blue, orange))
extra_legend(c("BaU_Shock2050", "Miti_Shock2050"), c(blue, orange))
dev.off()

t <- read_table(6)
start_plot(6, 5.7, 2, 2)
par(mar = c(2.3, 3.95, 1.45, .65))
conditions <- c("2030", "2040", "2050")
for (j in 3:5) {
  values <- matrix(0, nrow = 3, ncol = 4)
  for (i in seq_len(nrow(t))) {
    values[match(t[i, 1], c("2030", "2040", "2050")),
           match(t[i, 2], names(scenario_colors))] <- num(t[i, j])
  }
  panel(values, conditions, paste("Below $", c("3.00", "4.20", "8.30")[j-2], sep = ""),
        scenario_colors, "million people", bounds = c(-12, 83))
}
key_panel(names(scenario_colors), scenario_colors)
dev.off()



