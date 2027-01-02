# Day-0 and V3 on common regular-season moneylines, protocol v1

December 29, 2026 at 07:08 UTC. Defined after [the Day-0 training-window comparison](2026-12-29-nhl-day0-training-window-results.md) and [V3 annual validation](2026-12-29-nhl-v3-ml-validation.md). Model results on related populations are known. This comparison is exploratory. No new holdout or promotion decision.

## Scope

Match the V3 October 7 moneyline edition to both October Day-0 research windows on the original 2023-24 forward validation season. Evaluate only regular season games. V3 included playoffs in its annual summaries and the Day-0 cohorts did not. Preserve all earlier fit choices including their actual training populations. Use forecasts fitted through the season ending 2023. Leave the V3 2024-25 test results and native Day-0/V15 watch outcomes out of the comparison. Do not infer timely Bovada availability from the historical source.

Verify the previous Day-0 replays and original V3 walk-forward, master, selected book, price snapshot, manifest and release digests. Align by NHL game ID, league date, season, analysis week, ordered teams, both ML prices, source and home outcome. Verify the no-vig market from the price pair within 1e-8 of the archive. Use the unmodified archived home forecast from each path and show coverage exclusions. Require a one-to-one match on all 1,310 eligible regular games. Stop on unresolved mismatches.

## Tests and interpretation

The primary quantity is per-game home natural log loss. Take four signed contrasts, each V3 forecast minus each Day-0 forecast. V3 uses its primary OffsetLinear challenger and the archived SegmentChampion path. Day-0 uses the shorter and expanded training windows. Negative favors V3. Test all four in one Holm family at 5%. Compare each forecast descriptively with the same no-vig market. Use binary Brier, observed and mean predicted home rates, bias, unpenalized logistic calibration intercept and slope when estimable, and natural log loss.

Keep all games from the same calendar week together, starting Monday, with one observation per physical game. Weight games equally. Estimate paired intervals using centered weekly sums, G/(G-1) variance correction, two-sided t tests and pointwise 95% intervals with G-1 degrees of freedom. Use p=1 for a non-estimable test in Holm adjustment and label it. Report the range after leaving out individual weeks, individual selected books and opening fallbacks, plus separate descriptive results for weeks 1-7 and later regular weeks. No refit, pooling of opposite sides, formula edits, subgroup selection or probability repair. No claim that V3 SegmentChampion is a specific Week 8 delivery without release identity. Keep frozen v0.1, tiers, authorization, cash and sizing separate.
