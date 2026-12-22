library(ggplot2)
out <- "output/world_emissions_input"
d <- subset(read.csv(file.path(out,"world_co2_bau_miti.csv")), year >= 2030)
ref <- subset(d, series == "Miti (DICE input)")
miti <- subset(d, series == "Miti (AIM-Hub output)")
cap <- subset(ref, year > 2030)
cap$GtCO2_per_year <- cap$GtCO2_per_year / ref$GtCO2_per_year[ref$year == 2030] *
  miti$GtCO2_per_year[miti$year == 2030]
cap$series <- "Miti (AIM-Hub cap)"
raw <- tempfile(fileext = ".csv")
gdx <- "data/cbnal0/global_17_SSP2_400C_2030CP_NoCC_No.gdx"
stopifnot(system2(".runtime/gamspy_base/gdxdump.exe",
                  c(gdx,"Symb=ghgtot_c","Format=csv",paste0("Output=",shQuote(raw)))) == 0L)
actual <- read.csv(raw)
unlink(raw)
stopifnot(max(abs(cap$GtCO2_per_year - actual$Val[match(cap$year, actual$Dim1)] / 1e5)) < 1e-6)
plot_data <- rbind(d, cap)
write.csv(plot_data,file.path(out,"world_co2_2030_2050.csv"),row.names=FALSE)
p <- ggplot(plot_data, aes(year,GtCO2_per_year,colour=series)) +
  geom_line(data=subset(plot_data,series != "Miti (AIM-Hub output)"),
            aes(linetype=series),linewidth=.95) +
  geom_point(data=miti,shape=21,fill="white",size=2.7,stroke=1) +
  scale_colour_manual(values=c("BaU (AIM-Hub output)"="#AD502E",
    "Miti (AIM-Hub cap)"="#245E80","Miti (AIM-Hub output)"="#245E80",
    "Miti (DICE input)"="#4D8265")) +
  scale_linetype_manual(values=c("BaU (AIM-Hub output)"="solid",
    "Miti (AIM-Hub cap)"="solid","Miti (DICE input)"="dashed"), guide="none") +
  guides(colour=guide_legend(override.aes=list(
    linetype=c(1,1,0,2),shape=c(NA,NA,21,NA)))) +
  scale_x_continuous(breaks=seq(2030,2050,5)) + expand_limits(y=0) +
  labs(x="Year",y=expression("Global CO"[2]*" emissions (GtCO"[2]*"/yr)"),colour=NULL) +
  theme_minimal(base_size=11) +
  theme(legend.position="bottom",panel.grid.minor=element_blank())
for(ext in c("png","pdf"))
  ggsave(file.path(out,paste0("world_co2_2030_2050.",ext)),p,
         width=8.3,height=4.5,dpi=300,bg="white")
