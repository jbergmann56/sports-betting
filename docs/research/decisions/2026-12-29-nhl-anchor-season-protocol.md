# Seasonal recalibration of original NHL game forecasts v1

December 29, 2026, 4:30 a.m. Central. [The baseline comparison](2026-12-29-nhl-structural-anchor-results.md) showed no reliable benefit from the historical structural adjustment over the original game forecasts. This follow-up tests the unadjusted forecasts' calibration, independent of the unavailable segment router. Outcomes have been inspected. Treat this as exploratory research. No quote, bet, P&L, sizing, release or tier decision.

## Freeze before calculation

Revisit the [historical conversations and original editions](2026-12-29-nhl-original-training-sources.md). Reproduce the original unadjusted Anchor_probability for ML home win, PL home −1.5 and OU Over 6.5 from the same pinned archive. Verify the [game forecasts](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) SHA-256 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237, original fit cutoffs, prior team histories and results from both clubs. Use 2022–23 as initialization only. Keep 1,400 games in 2023–24 forward validation and 1,398 in 2024–25 inspected test separate. Same regular-season and playoff games for every comparison. No training on price tracks or on the adjusted schema forecasts.

For each outcome fit a single intercept to the original log odds with slope fixed at one. Solve the weighted equation sum of observed minus adjusted probabilities equals zero. Require finite, interior probabilities. Retain the original forecast unchanged as reference. Use two new research identifiers.

- **NHL-ANCHOR-PRIOR-v1** uses equal weight on every game from the immediately preceding season, including playoffs, and no current results.
- **NHL-ANCHOR-UPDATE-v1** starts with that same prior season scaled to total weight 100 (the archived adjustment's shrinkage count). Add unit weight on current games whose official league date is at least seven calendar days before the target date. Refit once per date, using the same cutoff for all games that day. Reset each season. Verify the most recent training date and count, the opening forecasts' equality and invariance to changes in later outcomes. Time of historical publication remains unverified.

## Evaluation

Report mean predictions, observed rates, bias, Brier score, natural binary log loss, calibration intercept and slope by market and year. Document adjustment sizes and dates. Nine paired log loss tests on 2024–25 only, each variant minus original and update minus prior for each market. Negative favors the first forecast. Use game-weighted differences, intact games and dates in Monday weeks, G/(G−1) variance correction, two-sided t intervals with G−1 degrees of freedom, and leave-one-week-out ranges. Holm across all nine at 5%. Flag fewer than 12 weeks and use p=1 only for adjustment if a contrast is unavailable. Report 2023–24 descriptively. No selection of lag, weights, markets or subgroups from results. Verify probabilities and comparisons independently. Reserve market comparisons for a separate protocol using the exact historical clocks.
