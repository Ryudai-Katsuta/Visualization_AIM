library(ggplot2)
library(dplyr)
folder <- "output/hub_report_corrected"
scratch <- ".runtime/results_charts"
code <- readLines(file.path(folder, "plot_hub_report.R"))
region_start <- grep("^regions <-", code)
region_end <- grep("^fuel_codes <-", code) - 1L
eval(parse(text = code[region_start:region_end]))
out <- scratch
first <- grep("^save_figure <-", code)
last <- grep("^prices <-", code) - 1L
template <- code[first:last]
template <- sub('"NA", sprintf', 'intToUtf8(0x2015), sprintf', template, fixed = TRUE)
eval(parse(text = template))
oil <- read.csv(file.path(folder, "oil_trade_2050.csv"))
shock_cases <- c("BaU_Shock", "BaU_Shock2050", "Miti_Shock", "Miti_Shock_2050")
oil <- filter(oil, case %in% shock_cases) |>
  mutate(pct = policy_pct, case = sub("Miti_Shock_2050", "Miti_Shock2050", case, fixed = TRUE))
scenarios <- setNames(seq_along(shock_cases), sub("Miti_Shock_2050", "Miti_Shock2050", shock_cases, fixed = TRUE))
stopifnot(sum(is.na(oil$pct)) == 10L, all(oil$policy_base[is.na(oil$pct)] == 0))
save_figure(heatmap(oil, "", 65), "fig4_4_dash", 9.8, 8.8)
