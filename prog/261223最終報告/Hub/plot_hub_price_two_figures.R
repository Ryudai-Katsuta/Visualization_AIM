library(ggplot2)
out <- "output/hub_price_two_figures"
dir.create(out, showWarnings = FALSE, recursive = TRUE)
price <- read.csv("output/hub_report_corrected/price_2050.csv")
fuels <- c("Crude oil","Oil products","Natural gas","City gas","Coal","Coal products")
scenarios <- c("BaU_Shock","BaU_Shock2050","Miti","Miti_Shock","Miti_Shock_2050")
labels <- setNames(c("BaU_\nShock","BaU_\nShock2050","Miti","Miti_\nShock",
                     "Miti_\nShock_2050"),scenarios)
for (baseline in c("bau","miti")) {
  cases <- if (baseline == "bau") scenarios else tail(scenarios, 2)
  d <- subset(price, item %in% fuels & case %in% cases)
  stopifnot(nrow(d) == 17L * 6L * length(cases), !anyDuplicated(d[c("R","item","case")]))
  d$case <- factor(d$case, levels = cases)
  d$R <- factor(d$R, levels = rev(unique(price$R)))
  d$item <- factor(d$item, levels = fuels)
  d$pct <- d[[if (baseline == "bau") "bau_pct" else "policy_pct"]]
  stopifnot(all(d$value[which(d$pct < -100)] < 0))
  d$pct[d$value < 0] <- NA_real_
  d$display <- ifelse(is.na(d$pct), "NA", sprintf("%.1f", d$pct))
  d$fill <- pmax(-100, pmin(100, d$pct))
  p <- ggplot(d, aes(case, R, fill = fill)) +
    geom_tile(colour = "white", linewidth = .23) +
    geom_text(aes(label = display), size = 2.43, colour = "#172A36") +
    facet_wrap(vars(item), ncol = 2) +
    scale_x_discrete(labels = labels, expand = c(0,0)) +
    scale_y_discrete(expand = c(0,0)) +
    scale_fill_gradient2(low="#79A9CF",mid="#FAFAFA",high="#E89169",
                         limits=c(-100,100),na.value="#DCE0E4",
                         name="Change (%)") +
    labs(x=NULL,y=NULL) +
    theme_minimal(base_size=9) +
    theme(panel.grid=element_blank(), strip.text=element_text(face="bold"),
          panel.spacing=grid::unit(2.2,"mm"), axis.text.x=element_text(size=6.3,lineheight=.88),
          axis.text.y=element_text(size=6.6),legend.position="bottom",
          plot.margin=margin(3,4,2,4))
  for (ext in c("png","pdf")) {
    ggsave(file.path(out,paste0("fuel_prices_",baseline,".",ext)),p,
           width=5.9,height=8.43,dpi=400,bg="white")
  }
}
for (id in c("Miti","BaU_Shock2050","Miti_Shock_2050")) {
  x <- subset(price, case==id & item %in% fuels)
  print(id)
  print(round(aggregate(cbind(bau_pct,policy_pct)~item,x,range)[-1],2))
}

