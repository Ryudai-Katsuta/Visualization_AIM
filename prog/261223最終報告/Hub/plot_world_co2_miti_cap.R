library(ggplot2)

out <- "output/world_emissions_input"
data <- read.csv(file.path(out, "world_co2_2030_2050.csv"))
cap <- subset(data, series == "Miti (AIM-Hub cap)")
anchor <- subset(data, series == "Miti (AIM-Hub output)" & year == 2030)
stopifnot(identical(cap$year, 2031:2050), nrow(anchor) == 1L)
cap <- rbind(anchor, cap)
cap$role <- c("2030 calibration anchor", rep("Applied global emissions cap", 20))
write.csv(cap[c("year","GtCO2_per_year","role")],
          file.path(out,"world_co2_miti_cap.csv"),row.names=FALSE)
p <- ggplot(cap, aes(year,GtCO2_per_year)) +
  geom_line(colour="#245E80",linewidth=1) +
  geom_point(data=anchor,shape=21,fill="white",colour="#245E80",size=2.8,stroke=1) +
  scale_x_continuous(breaks=seq(2030,2050,5)) +
  expand_limits(y=0) +
  labs(x="Year",y=expression("Global CO"[2]*" emissions (GtCO"[2]*"/yr)")) +
  theme_minimal(base_size=12) +
  theme(panel.grid.minor=element_blank(),panel.grid.major.x=element_blank(),
        legend.position="none")
for (ext in c("png","pdf")) {
  ggsave(file.path(out,paste0("world_co2_miti_cap.",ext)),p,
         width=7.2,height=4.1,dpi=300,bg="white")
}
print(subset(cap,year %in% c(2030,2031,2040,2050)))
