# Whole-number totals push calibration, December 14–18

Base 10d922a9ea38f46d5e514c9b92ab17b2336e99ae. Use the same 35 retrospective games and editions as the [five-date ordered totals study](2026-12-26-nhl-v11-retrospective-totals.md). For all 21 half-goal contracts both models assigned zero push probability. Of 14 whole-goal contracts, one game landed on its line (7.14%). Day-0 OU V1 expected 1.439 pushes (10.28%) and V15 Conditional Count V6 expected 2.221 (15.86%).

| Eligible contracts | Day-0 push Brier | V15 push Brier | V15 minus Day-0 | Descriptive 95% date-block interval |
|---|---:|---:|---:|---:|
| 14 whole-goal totals | .066925 | .073715 | +.006790 | [−.015054, +.013738] |

The higher V15 push mass exceeded the observed rate by 8.72 percentage points in this sample. Only one push occurred. The evidence does not support a calibration adjustment. Half-goal rows are retained for the support check and excluded from the comparison of push frequencies.

To replay, start with the selected game, line and run_id in the prior 35-game fixture. Resolve both per-model CSVs through the [edition hashes](../results/2026-12-26-nhl-v11-output-identities.csv). Reassemble the registered SQLite chunks and verify each digest. Use the official ID-to-team-date mapping from the pinned official schedule. Match OU rows for the exact releases, game and numerical line. Require one Over and one Under, equal push probabilities within 1e-9 and probabilities in [0,1]. Compare official total goals with the line to obtain the push indicator. Count each physical game once. The [35-game probability fixture](../results/2026-12-26-nhl-native-push-calibration.csv) supplies the full comparison. On whole lines, average squared probability errors and resample complete date blocks in all 3,125 ordered draws of five dates. Take inclusive percentile limits. This exploratory retrospective component check uses no prospective outcomes, price, P&L, multiple-testing decision or promotion. Independently timestamped pregame forecasts remain needed. All 34 scoped NHL research tests passed.
