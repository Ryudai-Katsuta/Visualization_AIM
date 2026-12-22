# Run from the project root: Rscript prog/plot_hub_report.R [data_dir] [output_dir]
# Requires ggplot2, dplyr, tidyr, data.table, and GAMS gdxdump (or GDXDUMP env var).
library(ggplot2)
library(dplyr)
library(tidyr)

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "data"
out <- if (length(args) >= 2) args[2] else "output/hub_report_baseline"
dir.create(out, showWarnings = FALSE, recursive = TRUE)
dump_candidates <- c(Sys.getenv("GDXDUMP"), Sys.which("gdxdump"),
                     "C:/GAMS/39/gdxdump.exe", ".runtime/gamspy_base/gdxdump.exe")
dump <- normalizePath(dump_candidates[file.exists(dump_candidates)][1],
                      mustWork = TRUE)

scenarios <- c(
  BaU = "SSP2_BaU_FixTrade_NoCC_No",
  BaU_Shock = "SSP2_BaU_FossilRent100pFT_NoCC_No",
  BaU_Shock2050 = "SSP2_BaU_FossilRent100pFT2050_NoCC_No",
  Miti = "SSP2_400C_2030CP_NoCC_No",
  Miti_Shock = "SSP2_400C_2030CP_FossilRent_NoCC_No",
  Miti_Shock_2050 = "SSP2_400C_2030CP_FossilRent2050_NoCC_No"
)
regions <- c("USA","XE25","XER","TUR","XOC","CHN","IND","JPN","XSE",
             "XSA","CAN","BRA","XLM","CIS","XME","XNF","XAF")
fuel_codes <- c(COM_OIL = "Crude oil", COM_GAS = "Natural gas", COM_COA = "Coal",
                COM_P_P = "Oil products", COM_GDT = "City gas",
                COM_COP = "Coal products", COM_ELY = "Electricity")
shock_cases <- names(scenarios)[c(2, 3, 5, 6)]
case_colors <- c(BaU = "#8F99A3", BaU_Shock = "#C46B28", BaU_Shock2050 = "#A03B17",
                 Miti = "#456A9F", Miti_Shock = "#288579", Miti_Shock_2050 = "#005E57")

read_symbol <- function(path, symbol) {
  csv <- tempfile(fileext = ".csv")
  on.exit(unlink(csv))
  status <- system2(dump, c(shQuote(path), paste0("Symb=", symbol),
                           "Format=csv", paste0("Output=", shQuote(csv))),
                    stdout = FALSE)
  if (status != 0L || !file.exists(csv)) stop("Cannot read ", symbol, " from ", path)
  d <- data.table::fread(csv, data.table = FALSE)
  d$Val[d$Val == "EPS"] <- 0
  d$Val <- as.numeric(d$Val)
  stopifnot(!anyNA(d$Val))
  d
}

analysis <- function(symbol, selected_regions = regions) {
  d <- read_symbol(file.path(data_dir, "analysis.gdx"), symbol) |>
    filter(SCENARIO %in% scenarios, R %in% selected_regions, between(Y, 2030, 2050)) |>
    mutate(case = names(scenarios)[match(SCENARIO, scenarios)])
  stopifnot(setequal(d$case, names(scenarios)), setequal(d$R, selected_regions))
  d
}

# Both ratios use the same year, region, and commodity or indicator.
compare <- function(d, keys) {
  stopifnot(!anyDuplicated(d[c(keys, "case")]))
  wide <- pivot_wider(d, names_from = case, values_from = Val)
  stopifnot(all(names(scenarios) %in% names(wide)))
  pct <- function(value, base) ifelse(base > 0, 100 * (value / base - 1), NA_real_)
  bind_rows(lapply(names(scenarios), function(id) {
    base <- if (startsWith(id, "Miti")) wide$Miti else wide$BaU
    wide[keys] |> mutate(case = id, value = wide[[id]], bau_base = wide$BaU,
                         policy_base = base, bau_pct = pct(value, bau_base),
                         policy_pct = pct(value, policy_base))
  }))
}

save_csv <- function(d, name) {
  write.csv(d, file.path(out, paste0(name, ".csv")), row.names = FALSE)
}
save_figure <- function(p, name, width, height) {
  p <- p + theme(plot.title = element_blank(), plot.subtitle = element_blank(),
                 plot.caption = element_blank(), plot.tag = element_blank())
  ggsave(file.path(out, paste0(name, ".png")), p, width = width, height = height,
         dpi = 300, bg = "white")
  ggsave(file.path(out, paste0(name, ".pdf")), p, width = width, height = height,
         bg = "white")
}
theme_set(theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(), plot.title = element_text(face = "bold"),
        legend.position = "bottom", strip.text = element_text(face = "bold")))

heatmap <- function(d, title, limit) {
  d <- d |> mutate(case = factor(case, levels = names(scenarios)),
                   R = factor(R, levels = rev(regions)),
                   color_value = pmax(-limit, pmin(limit, pct)),
                   label = ifelse(is.na(pct), "NA", sprintf("%+.1f", pct)))
  ggplot(d, aes(case, R, fill = color_value)) +
    geom_tile(colour = "white", linewidth = 0.25) +
    geom_text(aes(label = label), size = 2.55) +
    facet_wrap(vars(item), ncol = 2) +
    scale_fill_gradient2(low = "#77ACD3", mid = "#FAFAFA", high = "#EB9771",
                         limits = c(-limit, limit), na.value = "#E4E5E7",
                         name = "Change (%)") +
    labs(title = title, x = NULL, y = NULL,
         caption = paste0("Colour capped at +/-", limit,
                          "%. Labels show uncapped values. NA = unavailable ratio.")) +
    theme(panel.grid = element_blank(),
          axis.text.x = element_text(angle = 25, hjust = 1, size = 8))
}

prices <- analysis("Domestic_Price_ctx") |>
  filter(Y == 2050, Dim4 %in% names(fuel_codes)) |>
  transmute(R, case, item = unname(fuel_codes[Dim4]), Val) |>
  compare(c("R", "item"))
stopifnot(nrow(prices) == 17 * 7 * 6)
save_csv(prices, "price_2050")
# Oil is shown twice so the absolute reference does not obscure shock transmission.
for (reference in c("bau", "policy")) {
  d <- prices |> filter(item != "Electricity") |>
    mutate(item = factor(item, levels = unname(fuel_codes)),
           pct = .data[[paste0(reference, "_pct")]])
  if (reference == "policy") d <- filter(d, case %in% shock_cases)
  else d <- filter(d, case != "BaU")
  title <- if (reference == "bau") "Domestic prices in 2050 | relative to no-shock BaU" else
    "Domestic prices in 2050 | relative to each policy's no-shock case"
  save_figure(heatmap(d, title, 100), paste0("01_price_", reference), 11.8, 12.6)
}

sam <- bind_rows(lapply(names(scenarios), function(id) {
  path <- file.path(data_dir, "cbnal0", paste0("global_17_", scenarios[id], ".gdx"))
  bind_rows(lapply(c("PSAM_volume", "PSAM_value"), function(symbol) {
    read_symbol(path, symbol) |>
      filter(Dim1 == 2050, Dim2 %in% regions,
             (Dim3 %in% names(fuel_codes)[1:3] & Dim4 == "ROW") |
             (Dim3 == "ROW" & Dim4 == "COM_OIL") |
             (Dim3 == "RES" & Dim4 %in% c("OIL","GAS","COA")) |
             (Dim3 == "HURB" & Dim4 == "RES")) |>
      transmute(case = id, R = Dim2, row = Dim3, col = Dim4, symbol, Val)
  }))
}))
stopifnot(setequal(sam$case, names(scenarios)))
production <- analysis("OUTPUTC") |> filter(Y == 2050, C == "COM_OIL") |>
  transmute(R, case, item = "Production", Val)
trade <- sam |> filter(symbol == "PSAM_volume",
                       (row == "COM_OIL" & col == "ROW") |
                       (row == "ROW" & col == "COM_OIL")) |>
  transmute(R, case, item = ifelse(row == "ROW", "Imports", "Exports"), Val)
oil_base <- bind_rows(production, trade) |>
  complete(R = regions, case = names(scenarios),
           item = c("Production","Imports","Exports"), fill = list(Val = 0))
oil <- compare(oil_base, c("R", "item"))
save_csv(oil, "oil_trade_2050")
save_figure(heatmap(mutate(filter(oil, case %in% shock_cases), pct = policy_pct),
                    "Crude oil volumes in 2050 | relative to each policy's no-shock case", 65),
            "02_oil_trade", 9.8, 8.8)

regional <- bind_rows(
  analysis("GDP") |> transmute(Y, R, case, item = "Real GDP", Val),
  analysis("GDP_s") |> filter(INS_MCR == "HURB") |>
    transmute(Y, R, case, item = "Real household consumption", Val),
  analysis("TFC") |> transmute(Y, R, case, item = "Final energy use", Val)
)
stopifnot(nrow(regional) == length(seq(2030, 2050, 5)) * length(regions) * length(scenarios) * 3)
global <- bind_rows(
  analysis("GDP", "WLD") |> transmute(Y, case, item = "Real GDP", Val),
  analysis("GDP_s", "WLD") |> filter(INS_MCR == "HURB") |>
    transmute(Y, case, item = "Real household consumption", Val),
  analysis("TFC", "WLD") |> transmute(Y, case, item = "Final energy use", Val)
) |> compare(c("Y", "item"))
save_csv(global, "world_macro")
macro <- global |> filter(item != "Final energy use") |>
  pivot_longer(c(bau_pct, policy_pct), names_to = "reference", values_to = "pct") |>
  filter(case != "BaU", reference != "policy_pct" | case != "Miti",
         !grepl("2050$", case) | Y == 2050) |>
  mutate(reference = recode(reference, bau_pct = "Vs. no-shock BaU",
                            policy_pct = "Vs. own no-shock case"))
p <- ggplot(macro, aes(Y, pct, colour = case)) +
  geom_hline(yintercept = 0, colour = "#8A939B", linewidth = .35) +
  geom_line(data = filter(macro, !grepl("2050$", case)), linewidth = .85) +
  geom_point(data = filter(macro, grepl("2050$", case)), shape = 18, size = 3) +
  facet_grid(item ~ reference, scales = "free_y") +
  scale_colour_manual(values = case_colors) +
  labs(title = "World real GDP and household consumption",
       x = NULL, y = "Change (%)", colour = NULL,
       caption = "Diamonds show shocks introduced in 2050 only. Each row uses a common scale.")
save_figure(p, "03_world_macro", 10.6, 6.1)

rent <- sam |> filter(symbol == "PSAM_value", row == "RES") |>
  group_by(R, case) |> summarise(Val = sum(Val), .groups = "drop") |>
  complete(R = regions, case = names(scenarios), fill = list(Val = 0)) |>
  compare("R")
reg2050 <- regional |> filter(Y == 2050) |> select(-Y) |> compare(c("R", "item"))
save_csv(reg2050, "regional_macro_2050")
gdp <- reg2050 |> filter(item == "Real GDP") |> select(R, case, ref_gdp = policy_base)
rent <- rent |> left_join(gdp, by = c("R","case")) |>
  mutate(rent_pct_gdp = (value - policy_base) / ref_gdp * 100)
save_csv(rent, "regional_rent_2050")
xme <- sam |> filter(symbol == "PSAM_value", R == "XME",
                     row == "HURB" | (row == "COM_OIL" & col == "ROW")) |>
  mutate(item = ifelse(row == "HURB", "Household resource income", "Crude export receipts")) |>
  select(case, item, Val) |> compare("item")
save_csv(xme, "xme_nominal_income_2050")
rent_plot <- bind_rows(
  reg2050 |> filter(item != "Final energy use") |> select(R, case, item, pct = policy_pct),
  rent |> transmute(R, case, item = "Fossil rents / baseline GDP", pct = rent_pct_gdp)
)
save_figure(heatmap(filter(rent_plot, case %in% shock_cases),
                    "Regional macroeconomic impacts and fossil rents in 2050", 5),
            "04_regional_macro_rents", 9.8, 8.8)

power <- analysis("POWER") |> filter(Y == 2050) |>
  mutate(group = case_when(
    APOW %in% c("E_COL","EC_COL") ~ "Coal",
    APOW %in% c("E_GAS","EC_GAS") ~ "Gas",
    APOW %in% c("E_OIL","EC_OIL") ~ "Oil",
    APOW %in% c("E_WIN","E_WIF") ~ "Wind",
    APOW == "E_SPV" ~ "Solar",
    APOW == "E_HYD" ~ "Hydro",
    APOW == "E_NUC" ~ "Nuclear",
    TRUE ~ "Other"
  )) |> group_by(R, case, group) |> summarise(Val = sum(Val), .groups = "drop")
generation <- analysis("ELY_PRD") |> filter(Y == 2050) |> select(R, case, Val)
electricity <- analysis("TFC_sec_f_all") |>
  filter(Y == 2050, ENE_F == "EB_F_ELY",
         ENE_S %in% c("EB_TIN","EB_TRS","EB_RSD","EB_SER","EB_AGR","EB_NEU")) |>
  group_by(R, case) |> summarise(Val = sum(Val), .groups = "drop")
tfc <- regional |> filter(Y == 2050, item == "Final energy use") |> select(R, case, Val)
shares <- power |> left_join(rename(generation, total = Val), by = c("R","case")) |>
  mutate(share = Val / total * 100)
save_csv(shares, "power_mix_2050")
world_mix <- shares |> group_by(case, group) |> summarise(Val = sum(Val), .groups = "drop") |>
  left_join(generation |> group_by(case) |> summarise(total = sum(Val), .groups = "drop"),
            by = "case") |> mutate(share = Val / total * 100)
pal <- c(Coal = "#64534E", Gas = "#AD765B", Oil = "#D99A78", Wind = "#4488AB",
         Solar = "#E9B74C", Hydro = "#6AB4BA", Nuclear = "#8174A4", Other = "#BCC5CB")
mix_plot <- function(d, title) {
  ggplot(d, aes(share, factor(case, levels = rev(names(scenarios))), fill = group)) +
    geom_col(width = .72) + scale_fill_manual(values = pal) +
    labs(title = title, x = "Share of total generation (%)", y = NULL, fill = NULL)
}
save_figure(mix_plot(shares, "Electricity generation mix by region in 2050") +
              facet_wrap(vars(R), ncol = 4), "05_power_mix", 13, 10)
save_figure(mix_plot(world_mix, "World electricity generation mix in 2050"),
            "05_power_mix_world", 9.4, 4.2)

energy <- bind_rows(mutate(tfc, item = "Final energy"), mutate(electricity, item = "Final electricity"),
                   mutate(generation, item = "Total generation"),
                   mutate(analysis("ELY_fire") |> filter(Y == 2050) |> select(R, case, Val),
                          item = "Fossil generation")) |>
  group_by(case, item) |> summarise(Val = sum(Val), .groups = "drop") |> compare("item")
world_electrification <- energy |> select(case, item, value) |>
  pivot_wider(names_from = item, values_from = value) |>
  mutate(electrification_pct = 100 * `Final electricity` / `Final energy`)
save_csv(world_electrification, "world_electrification_2050")
save_csv(energy, "world_electricity_2050")
delta <- world_mix |> filter(group %in% c("Coal","Gas","Oil")) |>
  select(case, group, Val) |> compare("group") |>
  mutate(twh = (value - policy_base) * 0.01163)
save_csv(delta, "world_fossil_generation_2050")
a <- filter(energy, case %in% shock_cases) |>
  transmute(case, item, change = policy_pct, panel = "Energy and electricity (%)")
b <- filter(delta, case %in% shock_cases) |>
  transmute(case, item = group, change = twh, panel = "Fossil generation by fuel (TWh)")
p <- ggplot(bind_rows(a, b), aes(change, item, fill = case)) +
  geom_vline(xintercept = 0, colour = "#8A939B", linewidth = .35) +
  geom_col(position = position_dodge(width = .76), width = .7) +
  facet_wrap(vars(panel), scales = "free") + scale_fill_manual(values = case_colors) +
  labs(title = "World electricity response in 2050",
       subtitle = "Changes relative to each policy's no-shock case",
       x = NULL, y = NULL, fill = NULL)
save_figure(p, "06_electricity_response", 10.4, 4.8)

oil_price <- prices |>
  filter(item == "Oil products", case != "BaU") |>
  pivot_longer(c(bau_pct, policy_pct), names_to = "reference", values_to = "pct") |>
  filter(reference != "policy_pct" | case != "Miti") |>
  mutate(R = factor(R, levels = rev(regions)),
         reference = recode(reference, bau_pct = "Vs. no-shock BaU",
                            policy_pct = "Vs. own no-shock case"))
p <- ggplot(oil_price, aes(pct, R, colour = case)) +
  geom_vline(xintercept = 0, colour = "#8A939B", linewidth = .35) +
  geom_point(position = position_dodge(width = .68, orientation = "y"), size = 1.9) +
  facet_wrap(vars(reference), scales = "free_x") +
  scale_colour_manual(values = case_colors, breaks = names(scenarios)[-1]) +
  labs(title = "Domestic oil product prices in 2050", x = "Change (%)", y = NULL, colour = NULL,
       caption = "Horizontal scales differ between panels.")
save_figure(p, "01_oil_products_main", 10.4, 6.4)





