# NHL V3 prior-to-current strength protocol v1

December 29, 2026, 06:17 UTC. Base 58a5c7e4f2a0600f4c4ef547d1e52903e99b2c65. Freeze before variant scoring. Prior [phase results](2026-12-29-nhl-v3-phase-calibration.md), [week sensitivity](2026-12-29-nhl-v3-training-sensitivity.md) and a [different base model's 50% blend](2026-12-06-nhl-feature-parity-and-weighting.md) were inspected. Treat this as exploratory.

Does introducing regularized current strength earlier improve home win log loss over the original V3 paths and historical no-vig market? Compare BaseStructural and OffsetLinear in the October 7 V3 edition. Preserve all original training labels, prices and inclusion. Use only features computed before each league date. Check the archived fits to 1e−8 first. Change only strength and its derived predictions. Preserve recorded week for all other variables, including form, slopes and phase indicators.

- HIST uses previous regular-season ratings for analysis weeks 1–7 and current ratings thereafter.
- R5 uses the existing pregame rating from the first game. Its regular-season least-squares fit already includes five units of prior weight per team. The effective weight also depends on the opponent schedule.
- R49 uses a convex combination of the prior and R5 during regular play. The current fraction is elapsed days since that season's first game divided by 49, capped at 1. Playoffs use R5. This schedule uses dates available in advance. It is independent of the workbook week labels.

Apply each method to all seasons including the 2019–20 warmup, preserving the original zero goal-difference prior for missing teams or warmup. Rebuild each structural path from preceding seasons, then fit each linear overlay through 2022–23. No weight search. One home outcome per eligible game. Evaluate the fixed 1,398 games of 2023–24 and its 326-game original early phase. Use neither 2024–25 outcomes nor prospective data to train or score.

For each new path and population compare natural log loss with its own HIST and MarketAnchor. Use 16 two-sided tests with Holm family-wise correction at 5%. Use game-weighted within-game differences, Monday–Sunday calendar clusters, G/(G−1) correction, t reference with G−1 degrees of freedom and pointwise 95% intervals. Flag fewer than 12 weeks as fragile. Repeat with consecutive two-week blocks starting with the first Monday. Describe Brier, forecast bias and mean absolute movement. Report every result.

Separately check all 42 early games among the 218 archived Bovada boards for availability of preceding league regular-season results under R5 and R49, using official game ends for scheduled starts within 24 hours of capture or later. Require the reported end minute to have elapsed. Assume earlier starts finished within 24 hours. Flag missing reports. Use only timing metadata for this check. No retrospective pairing of the V3 market with Bovada, price replacement, segment decisions, sizing, issuance or model change.
