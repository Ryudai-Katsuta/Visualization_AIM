library(ggplot2)
receipt <- function(case) {
  path <- file.path(".runtime/results_charts", paste0("sam_", case, ".csv"))
  d <- read.csv(path, na.strings = "EPS")
  x <- subset(d, Dim1 == 2050 & Dim2 == "XME" & Dim3 == "HURB" &
                Dim4 %in% c("RES", "LAB", "CAP", "NCAP"))
  stopifnot(nrow(x) == 4, !anyNA(x$Val))
  setNames(x$Val, x$Dim4)
}
delta <- (receipt("s") - receipt("b")) / 1000
x <- data.frame(income = factor(c("Resource income", "Labour income", "Capital income"),
           levels = rev(c("Resource income", "Labour income", "Capital income"))),
           change = unname(c(delta["RES"], delta["LAB"], sum(delta[c("CAP","NCAP")]))))
stopifnot(identical(round(x$change, 1), c(233.3, -47.5, -186.5)))
g <- ggplot(x, aes(change, income)) +
  geom_vline(xintercept = 0, color = "grey38", linewidth = .4) +
  geom_col(aes(fill = change >= 0), width = .54, show.legend = FALSE) +
  geom_text(aes(label = sprintf("%+.1f", change), hjust = ifelse(change > 0, -.18, 1.18)), size = 3.5) +
  scale_fill_manual(values = c("TRUE" = "#20618E", "FALSE" = "#B85A29")) +
  scale_x_continuous(expand = expansion(mult = c(.21, .25))) +
  labs(x = "Change (billion USD)", y = NULL) +
  theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(), panel.grid.major.y = element_blank())
ggsave(".runtime/results_charts/fig52_factor_income.png", g, width = 6.4, height = 2.35, dpi = 300, bg = "white")
