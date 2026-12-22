library(ggplot2)
dir <- "C:/AIMPHI_fig/tmp"
read_phi <- function(symbol) {
  d <- read.csv(file.path(dir, paste0("alpha1209_", symbol, ".csv")))
  subset(d, R == "WLD" & Y == 2050 & I == "Energy")
}
refs <- read.csv(".runtime/phi_Ref.csv")$Dim1
p <- read_phi("Price")
q <- read_phi("Consumption")
response <- function(case, base, label) {
  p0 <- p$Val[p$Ref == base]
  p1 <- p$Val[p$Ref == case]
  q0 <- subset(q, Ref == base & DEC %in% as.character(1:10))
  q1 <- subset(q, Ref == case & DEC %in% as.character(1:10))
  stopifnot(nrow(q0) == 10L, nrow(q1) == 10L, !anyDuplicated(q0$DEC), !anyDuplicated(q1$DEC), length(p0) == 1L, length(p1) == 1L, p1 > p0)
  result <- merge(q0[c("DEC", "Val")], q1[c("DEC", "Val")], by = "DEC", suffixes = c("_base", "_case"))
  data.frame(decile = as.integer(result$DEC),
             ratio = (result$Val_case/result$Val_base - 1)/(p1/p0 - 1),
             scenario = label)
}
d <- rbind(response(refs[6], refs[4], "BaU_Shock2050 vs BaU"),
           response(refs[3], refs[1], "Miti_Shock2050 vs Miti"))
stopifnot(isTRUE(all.equal(round(d$ratio[d$decile == 1], 2), c(-.76, -.53))),
          isTRUE(all.equal(round(d$ratio[d$decile == 10], 2), c(-.87, -.99))))
g <- ggplot(d, aes(decile, ratio, color = scenario, shape = scenario)) +
  geom_line(linewidth = .7) +
  geom_point(size = 2.6) +
  scale_x_continuous(breaks = 1:10, labels = paste0("D", 1:10)) +
  scale_y_continuous(labels = scales::label_number(accuracy = 0.1)) +
  scale_color_manual(values = c("#20618E", "#B85A29")) +
  labs(x = "Household budget decile", y = "Quantity change / price change", color = NULL, shape = NULL) +
  theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.x = element_blank(), legend.position = "bottom")
ggsave("output/Figure_5_2_energy_demand_response.png", g, width = 6.4, height = 3.5, dpi = 300, bg = "white")
print(d)
