# Grand Salami full goal distribution comparison v1

December 29, 2026, 3:36 a.m. Central. Historical protocol fixed before computing aggregate distributions. Read the [original Gambling source map](2026-12-29-nhl-original-training-sources.md) first. The [earlier ordered study](2026-12-19-nhl-gs-ordered-totals.md) used a market sum and scored two thresholds. Here compare complete integer distributions from structural game forecasts without a betting line.

## Frozen inputs and chronology

Reproduce the [expanding historical means and tie adjustment](../reproduction/nhl-2026-12-04/count_tie_predictions.csv), SHA-256 fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78. Use original prior-only fitting and pre-date feature rules, no seasonal multiplier. Reconcile both clubs' final scores and schedules to physical game IDs, dates, phases, and original roles as in the [single-game study](2026-12-29-nhl-count-recency-results.md). Use season ending 2023 for history. Evaluate season ending 2024 development and 2025 previously inspected historical holdout separately and together. Expect 2,798 games across 456 league dates. Stop on incomplete or conflicting membership. Include all games on each official league date, regular season and playoffs. Report any mixed dates separately within phase breakdowns.

Score the sum of official final goals including any shootout decision goal. This is a research target. The [nine archived boards](../reproduction/nhl-2026-12-04/gs_recency_sides.csv) lack verified settlement and native issuance. No price, wager or settlement evaluation. No V13/V14 equivalence claim. This exercise cannot restore the original model or create an independent holdout.

## Three fixed distributions

1. Poisson with mean equal to the sum of EXP game means.
2. Independent convolution of each game's existing EXP tie-adjusted integer probabilities, preserving the same mean.
3. Independent convolution of one empirical per-game final-goal distribution repeated for the slate size. Use all regular and playoff games from the immediately preceding completed season, equally weighted with no smoothing.

Verify nonnegativity, normalization, expectation and variance against sums of constituent moments. Bound omitted probability below 1e-12 per slate. Cross-check probabilities by a second computation. Measure the observed squared aggregate error less the sum of individual squared errors for EXP as a descriptive cross-game residual diagnostic. Bias and shared forecast errors can also affect this quantity.

## Evaluation

One row per date, equal date weights. Primary score is the unnormalized ranked probability score, the sum over all nonnegative integer thresholds of squared CDF errors. Lower is better. Use a single Holm family at 5% for tie minus Poisson, empirical minus Poisson, and tie minus empirical. Use Monday-start calendar weeks with dates intact, G/(G−1) cluster variance and two-sided t intervals with G−1 degrees of freedom. Report leave-one-week-out ranges. Treat fewer than 12 weeks as fragile. Nonestimable comparisons count as p=1 for correction.

Also report signed mean error (forecast minus actual), average variance and squared error, 5th–95th inclusive integer interval coverage and width, expected and observed odd-total frequency and separate tail misses. Show descriptive season, phase and size (1–3, 4–7, 8+ games) results. No additional subgroup tests or tuning. Keep prospective outcomes sealed and all production decisions unchanged.
