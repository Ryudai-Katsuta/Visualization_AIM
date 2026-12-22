library(ggplot2)
library(patchwork)
src <- "C:/AIMPHI_fig/tmp"
refs <- read.csv(".runtime/phi_Ref.csv")$Dim1
poverty <- subset(read.csv(file.path(src, "AnalysisExpenditure1209_PoVExp.csv")),
                  Y == 2050 & TH == "pop_3.00" & grepl("^R17", R))
price <- subset(read.csv(file.path(src, "alpha1209_Price.csv")),
                Y == 2050 & I == "Energy" & grepl("^R17", R))
macro <- subset(read.csv("output/hub_report_corrected/regional_macro_2050.csv"),
                item == "Real household consumption")
variation <- function(i, j, scenario, title) {
  p <- merge(subset(poverty, Ref == refs[i], c(R, Val)),
             subset(poverty, Ref == refs[j], c(R, Val)), by = "R")
  e <- merge(subset(price, Ref == refs[i], c(R, Val)),
             subset(price, Ref == refs[j], c(R, Val)), by = "R")
  c <- subset(macro, case == scenario)
  d <- data.frame(region = sub("^R17", "", p$R), poverty = (p$Val.y - p$Val.x)/1e6,
      consumption = c$policy_pct[match(sub("^R17", "", p$R), c$R)],
      price = 100 * (e$Val.y[match(p$R,e$R)]/e$Val.x[match(p$R,e$R)] - 1),
      comparison = title)
  stopifnot(nrow(d) == 17, !anyNA(d))
  d
}
d <- rbind(variation(4,6,"BaU_Shock2050","BaU_Shock2050 vs BaU"),
           variation(1,3,"Miti_Shock_2050","Miti_Shock2050 vs Miti"))
stopifnot(round(d$poverty[d$region=="XAF"][1],2)==4.94,
          round(sum(d$poverty[d$comparison=="BaU_Shock2050 vs BaU"]),2)==5.87,
          round(sum(d$poverty[d$comparison=="Miti_Shock2050 vs Miti"]),2)==-.46)
order <- subset(d, comparison=="BaU_Shock2050 vs BaU")
d$region <- factor(d$region, levels = order$region[order(order$poverty)])
palette <- c("#20618E", "#B85A29")
panel <- function(variable, heading, unit, show_regions = TRUE, data = d) {
  ggplot(data, aes(x = .data[[variable]], y = region, fill = comparison)) +
    geom_vline(xintercept = 0, color = "grey36", linewidth = .45) +
    geom_col(position = position_dodge(width = .74, orientation = "y"), width = .72) +
    scale_fill_manual(values = palette) +
    scale_y_discrete(drop = FALSE) +
    labs(title = heading, x = unit, y = NULL, fill = NULL) +
    theme_minimal(base_size = 12) +
    theme(plot.title = element_text(face = "bold", size = 11),
          panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
          legend.position = "bottom",
          axis.text.y = if (show_regions) element_text() else element_blank())
}
poverty <- panel("poverty", "All regions", "Change (million people)") +
  geom_text(data = subset(d, region == "XAF"),
            aes(label = sprintf("%+.2f", poverty), hjust = ifelse(poverty < 0, 1.12, -.12)),
            position = position_dodge(width = .74, orientation = "y"), size = 3.6,
            show.legend = FALSE) +
  scale_x_continuous(expand = expansion(mult = c(.12, .19)))
detail <- panel("poverty", "Detail excluding XAF", "Change (million people)",
                show_regions = FALSE, data = subset(d, region != "XAF")) +
  scale_x_continuous(breaks = seq(-.1, .3, .1), labels = scales::label_number(accuracy = .1))
p <- (poverty + detail) + plot_layout(guides = "collect") & theme(legend.position = "bottom")
c <- panel("consumption", NULL, "Change in real household consumption (%)")
e <- panel("price", NULL, "Change in household energy price (%)")
ggsave("output/Figure_5_4_regional_poverty_bars.png", p, width = 8, height = 6.5, dpi = 300, bg = "white")
ggsave("output/Figure_5_5_regional_consumption_bars.png", c, width = 6.5, height = 6.5, dpi = 300, bg = "white")
ggsave("output/Figure_5_6_regional_energy_price_bars.png", e, width = 6.5, height = 6.5, dpi = 300, bg = "white")
