# Do structural outcome forecasts describe the archived main-market contract?

On PR #80 base 8408d3937e06b8a42150ce77bb30e79a813877e9, restrict the comparison to the [25 complete dates passing the history timing check](2026-12-22-nhl-complete-slate-history-coverage.md). Across 135 games, 270 of 405 structural outcome rows described the archived side and line. All three markets use the same game denominator. The model's fixed home -1.5 puck line and Over 6.5 totals target materially reduce comparable coverage.

| Season | Games | Home moneyline matches | Home puck line matches | Over matches |
|---|---:|---:|---:|---:|
| 2022–23 | 4 | 4 | 4 | 1 |
| 2023–24 | 58 | 58 | 36 | 27 |
| 2024–25 | 73 | 73 | 46 | 21 |
| Total | 135 | 135 | 86 | 49 |

The [405-row contract ledger](../reproduction/nhl-2026-12-04/complete_slate_structural_contracts.csv) retains every mismatch and the original market ID, capture time and source hash. To replay, take the complete-slate price ledger filtered to passing dates. Verify the package and prediction CSV against the [pin record](../results/2026-12-22-nhl-segment-archive-identity.json). Select ML_outcome, PL_outcome or OU_outcome by official game ID, require a unique prediction, check both teams and date, and read the target side from the archived segment_nhl.py definitions. Compare its line to the quoted home or Over side. Require both moneyline line fields empty or exact numeric equality for PL/OU. Check the archived SegmentChampion_probability exists and lies in [0,1]. Count one result per game and market. No outcomes or holdout scores enter this audit.

The 270 comparable contracts remain retrospective candidates. Their forecast issue times are unverified. Applying an Over 6.5 probability to an integer total, or home -1.5 to home +1.5, would score a different event. Next evaluate source and release identity for price-specific forecasts independently before extending coverage. The original dated v0.1 rules remain outstanding. The December 22 Drive filename check found only the two previously inspected directories. Verification passed 34 scoped NHL research tests and 10 registry audit tests.
