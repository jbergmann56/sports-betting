# NHL totals — prior-season and current-season recalibration protocol v1

December 29, 2026, 3:20 a.m. Central. Fixed before producing the following three rate adjustments. The [tie model study](2026-12-29-nhl-count-tie-results.md) found the expanding mean exceeded the observed final mean in the inspected 2024 and 2025 cohorts. The [Bovada study](2026-12-29-nhl-count-tie-market-results.md) found no reliable market advantage. This is an exploratory model study on those same years. No quote or trading analysis.

## Question and data

Does recent league scoring improve an expanding structural model's mean forecast, over and above the existing team form and tie adjustment? Use NHL-COUNT-TIE-EXP-v1 as the unchanged parent, [frozen forecasts](../reproduction/nhl-2026-12-04/count_tie_predictions.csv) SHA-256 fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78, prior-season fit hashes and [club finals](../reproduction/nhl-2026-12-04/gs_v13_receipts.json). Reconcile all 4,198 games. Season end 2023 supplies the initial forecast errors. Evaluate regular season and playoffs ending 2024 and 2025 in chronological order. Include each physical game once. Keep original development and inspected historical holdout labels.

## Fixed research variants

Use the same frozen structural mean m for each game. For target league date d, use one multiplier for the entire date. Historical pairs are official final goals y and frozen expanding forecast m for earlier games. Never feed adjusted forecasts back into this calculation. For eligible history H, multiply m by (600 + sum of w y) / (600 + sum of w m). The same 600 goals in both sums center the multiplier at one with roughly 100 games of prior weight. No fit, search, clipping, line selection or retuning. Only the multiplier changes. Reapply the [fixed mean-preserving tie transformation](2026-12-29-nhl-count-tie-protocol.md) at the adjusted mean.

- NHL-COUNT-TIE-PRIOR-v1 uses only games from the previous season at weight one.
- NHL-COUNT-TIE-POOL-v1 adds current season games at weight one.
- NHL-COUNT-TIE-DECAY60-v1 uses the pooled history with weights 2 raised to the power −(d minus the historical league date in days)/60. The 60-day half-life is a fixed sensitivity, with no claim of optimality.

Require a minimum three-calendar-day gap from each calibration input to the target date. This buffers late finishes. Preserve prior-date cutoffs of the parent model features. Record history through date, counts, weighted exposure, effective sample size, season shares and multipliers. Verify the entire date is sealed before adding any targets. Changes to same-day or later outcomes must leave target predictions unchanged. This is a historical date-based simulation with no claim of authenticated pre-quote delivery.

## Evaluation

Use exact final count negative log probability as the primary score. Pool the two evaluation seasons. Compare each variant minus parent, pooled minus prior and decay minus pooled in one family of five paired tests. Use game-weighted means, Monday calendar weeks with dates and games intact, G/(G−1) variance correction, two-sided t intervals with G−1 degrees of freedom, Holm at 5%, p=1 for nonestimable tests in adjustment only and leave-one-week-out ranges. Flag fewer than twelve blocks. Independently check weighted histories, probability mass, scores and uncertainty.

Report observed and predicted means, mean bias, RMSE, count log loss, calibration at six and seven, and observed versus predicted overtime or shootout rates. Show descriptive summaries by season, regular season versus playoffs and first seven analysis weeks versus later regular weeks using original week labels. No native holdout outcomes, segment discovery, promotion, cash estimates, sizing or production change.
