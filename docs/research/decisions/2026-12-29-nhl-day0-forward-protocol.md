# Day-0 historical season-forward evaluation protocol v1

December 29, 2026 at 06:55 UTC, PR #80 base 8d74efc. Fixed after [source reconciliation](2026-12-29-nhl-day0-price-lineage.md) and inspecting the archived generator, counts and headers, before grading the folds in this study. Original performance summaries and earlier analyses exist. This is retrospective replication of the October 2026 expanded research folds. No newly held-out data or inference about performance at live Bovada prices.

## Eligibility and verification

Require the [November benchmark archive and original rolling tables](2026-12-19-nhl-day0-2025-fold-coverage.md). Reproduce the 66 market/side/segment/year fits and all 9,236 predictions at stored precision. Check physical game, date, ordered teams, week, prices, both directions and line via the V13 raw master, historical outcomes and pushes from final scores, unique game-side identity and strict earlier-season training. Stop comparison for any unresolved discrepancy. Use the archived K=200, conditional shrinkage and clipping, separate side forecasts and historical push rate. No price substitution, model selection, coherence repair or application changes.

Use the 2021 and 2022 season-end cohorts for initial training. Keep 2023 descriptive as specified in the generator. Report 2024 and 2025 separately using only earlier seasons for each fit. The preselected paired comparisons pool 2024 and 2025 out-of-season predictions within each market. Preserve the original master role on each row. No games from the native Day-0/V15 watch. No inference about markets without observations, including 2024 PL.

## Comparison with the archived no-vig baseline

Use one observation per physical game and market. Select home for ML and PL, Over for totals. Condition on decisive outcomes for all three using stored model win divided by one minus stored push, against the original no-vig control. Compare paired natural log loss (model minus baseline, negative favors model). Report conventional binary Brier, mean prediction minus observed, numbers of pushes and games, dates, and both probabilities' calibration intercept and slope where estimable. Separately check directional complement errors before normalization, nonzero half-line push predictions, whole-line push calibration and missing coverage. No wagering returns or cash calculations.

Cluster paired loss differences by calendar week starting Monday, with all games on a date kept together. Use game weighting, G/(G-1) correction, t intervals with G-1 degrees of freedom and two-sided p-values. Apply Holm across the three pooled market tests at 5%. Retain non-estimable tests at p=1 in the adjustment. Report fewer than 12 clusters as fragile and exploratory. Include the range from omitting one week at a time and report whether a single date supplies a whole season. All other figures are descriptive.

For sensitivity, report evaluation-only exclusions separately for the 13 later SBR totals, Buffalo at Pittsburgh's 9.5, the 11 formula-dependent PL games and all PL with different sources or workbook rows. Leave training unchanged and state when exclusions exhaust the sample. Flag the mixed-source Seattle Under in training. Defer any alternate training to a separately specified study. Preserve v0.1 and dependent discovery blocks, frozen releases, tiers and authorization.
