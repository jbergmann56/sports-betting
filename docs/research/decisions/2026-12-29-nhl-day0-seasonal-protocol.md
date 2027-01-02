# Seasonal calibration of historical Day-0 moneylines

December 29, 2026 · Research study D0-ML-SEASON-01. Fixed after the [moneyline normalization results](2026-12-29-nhl-day0-pair-results.md). Past mean calibration and season results have been inspected. This is an exploratory chronological comparison on known historical seasons. No untouched test or authorization to adjust the live model.

## Scope and cutoffs

Revisit [the Gambling training evidence](2026-12-29-nhl-original-training-sources.md). Reproduce the expanded October folds, [normalization study](2026-12-29-nhl-day0-pair-protocol.md), market references and all saved output hashes. Require the original V13 paired ML prices, no pushes, regular-season outcomes and both sides at archived precision. Stop on mismatch. Use one home win per physical game. The historical expansion and normalization are fixed inputs.

Use the 1,311 games in the season ending 2023 solely as initial calibration history. Keep the 1,310 games ending 2024 and 1,312 ending 2025 in their original development and previously inspected test roles. Keep the prior-season model fits. Never import a prediction from a model trained on the evaluation game. Include neither the prospective watch nor other markets.

## Two research variants

For forecast p estimate a single intercept b, holding slope 1. Solve sum of logistic(logit(p) + b) minus sum of home outcomes equal to zero on the eligible history. Use an unpenalized fit with a finite root and verify the residual to 1e-8. No odds, vig or Kelly transformation after this step. Keep both sides complementary.

1. D0-ML-SEASON-01A uses every matched prediction in the immediately preceding season only, frozen for the full following year.
2. D0-ML-SEASON-01B begins with the same history and appends eligible current-season games, weighting every game equally. Freeze b each Monday for all games in that league week. Current-season inputs must have a league date strictly before the previous Monday, leaving a full intervening week for completion. Verify historical final status and prior date using the pinned schedule. Record the latest included date, number of games from each season and fitted b. The date rule alone does not prove original data delivery time.

Use the existing normalized home forecast and no-vig market as fixed comparators. Do not choose a lag, weight or cutoff by evaluating performance. Test with a deliberately changed later outcome to demonstrate earlier weeks are unaffected.

## Comparisons

Pool 2,622 earlier-season-trained observations. Five predeclared comparisons of natural log loss are A versus normalized, B versus normalized, A versus market, B versus market and B versus A. Negative favors the first method. Report two-sided p-values adjusted together by Holm at 5%, pointwise 95% Student intervals, and ranges after omitting each Monday week. Use paired game differences with centered sums by week, G/(G−1) scaling and G−1 degrees of freedom. Require 12 or more weeks. Shared training across weeks limits interpretation. As a descriptive sensitivity, show the gap omitting each evaluation season in turn.

Report mean prediction minus frequency, Brier score, logistic calibration intercept and slope for each method and season and overall. Separate the effect of adding current-season history from adjusting the prior season alone. No subgroup selection or tier changes. Keep original releases, Day-0 authority, pre-bet records, sizing and the daily application unchanged. Continue pregame monitoring through January 17 and keep v0.1 replay and dependent discovery blocked.
