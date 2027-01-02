# Historical NHL total-goal distribution calibration v1

December 29, 2026, 2:54 a.m. Central. Fixed after the [218-board screen](2026-12-29-nhl-count-forward-results.md), before the full-schedule distribution comparison. This is an exploratory follow-up to the observed push shortfall. The same seasons have been inspected. Do not describe them as untouched validation.

## Question and population

Do NHL-COUNT-STRUCT-EXP-v1 and NHL-COUNT-STRUCT-ONE-v1 assign too much unconditional mass to six and seven total goals across the full schedule? Does either predict the full score distribution better than a constant-rate Poisson? A full-schedule goal frequency is distinct from the chance of pushing at a selected bookmaker line.

Use the same V13 master, official club finals, prior-season training memberships, transforms and coefficients as the [historical protocol](2026-12-29-nhl-count-forward-protocol.md). Preserve the input hashes from that study and verify the predictions on the overlap. Use all regular-season and playoff games with verified pregame features for season ends 2023 to 2025. Account for all 4,198 targets. Verify prior team form and rest and reproduce strength by league date. Use only games on prior league dates and the previous season where indicated. No quote or receipt-time availability claim. Exclude and report unresolved inputs or finals. Do not use prices, inferred lines, December live outcomes or betting returns.

## Fixed comparisons

Keep season end 2023 descriptive. Pool 2024 and 2025 for primary comparisons, retaining one row per game. The baseline Poisson has a constant rate within each season equal to the arithmetic mean total goals over the expanding training games. No tuning, calibration adjustment or truncation. Report mean and variance of totals, average rates, mean squared residual divided by rate (average the individual ratios), exact count log loss, predicted and actual six- and seven-goal frequencies. Show by season and regular season versus playoffs descriptively.

Use one family of six two-sided tests. For each structural method compare game-level log loss with baseline (model minus baseline) and compare the model probabilities of exactly six and exactly seven goals with the respective indicators (model minus observed). Use calendar weeks beginning Monday with intact games and dates, game-weighted means, G/(G−1) finite-sample correction, t intervals with G−1 degrees of freedom, leave-one-week-out ranges, Holm at 5% and p=1 for adjustment only on nonestimable tests. Flag fewer than twelve weeks. An independent arithmetic check should verify probability mass, scores and uncertainty. No promotion, segment, probability or sizing decisions.
