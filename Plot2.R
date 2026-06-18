library(tidyverse)

effect_df <- tibble(
  Variable = c(
    "Mental health burden",
    "Social functioning",
    "Literacy",
    "Stress",
    "Loneliness",
    "Fatigue",
    "PM2.5",
    "Temperature anomaly",
    "Blizzard exposure"
  ),
  Effect = c(
    0.1140,
    0.1020,
    0.0820,
    0.0570,
    0.0530,
    0.0130,
    0.0016,
    0.0004,
    0.0003
  ),
  Domain = c(
    rep("Psychosocial", 6),
    rep("Environmental", 3)
  )
)

effect_df <- effect_df %>%
  arrange(Effect) %>%
  mutate(
    Variable = factor(
      Variable,
      levels = Variable
    )
  )

p <- ggplot(
  effect_df,
  aes(
    x = Effect,
    y = Variable,
    color = Domain
  )
) +
  geom_segment(
    aes(
      x = min(Effect)/2,
      xend = Effect,
      y = Variable,
      yend = Variable
    ),
    linewidth = 1.1
  ) +
  geom_point(size = 4) +
  scale_x_log10() +
  labs(
    x = "Absolute Association Magnitude (|β|, log scale)",
    y = NULL,
    title = "Psychosocial factors exhibit larger associations"
  ) +
  theme_bw(base_size = 14) +
  theme(
    legend.position = "top",
    panel.grid.minor = element_blank(),
    plot.title = element_text(face = "bold"),
    axis.text.y = element_text(size = 12)
  )

ggsave(
  "Figure2_EffectSizeRanking.pdf",
  p,
  width = 8,
  height = 5
)

ggsave(
  "Figure2_EffectSizeRanking.png",
  p,
  width = 8,
  height = 5,
  dpi = 600
)

p

ggsave(
  "Figure2_EffectSizeRanking.pdf",
  p,
  width = 8,
  height = 5
)

