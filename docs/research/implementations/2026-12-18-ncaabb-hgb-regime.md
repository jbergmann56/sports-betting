# December 18, 2026 | 22:00 Chicago | A11-R1 and R2

[Opening plan](2026-12-18-ncaabb-night-plan.md) committed a6bf706 before analysis. No changes to plan. Inspected main 8a35d1e, PR 78 starting a9bc726, common base 56f331b. The frozen Total HistGradientBoosting calibration improved on the historical rate within each stored regime on average. No interval excluded zero. Combining all earlier regimes for one historical frequency gave a lower pooled Brier than either approach.

## Evidence and reproducibility

Call compare(package) from scripts/research/ncaabb/hgb_regime.py with a Path to NCAABB_V4_COMPLETE_PACKAGE.zip, saved libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Export via to_csv(index=False). [Cache members and SHA-256](2026-12-17-ncaabb-hgb-fit.md). Read the rebuilt 2021–25 master, Total core out-of-fold and walk-forward predictions. Use the V4 through-2025 historical fold probabilities, not the final all-season fit. No refitting or live V5 comparison. Python 3.12.16, pandas 2.2.3, NumPy 2.3.5, sklearn 1.8.0.

Require D1 pair, safe model week, both pregame SRS values, total line and verified pre-tip quote. All 24,714 snapshots precede scheduled tip. All no-future flags pass, but 511 missing maximum result dates limit verification. Initial 2,017 games precede February 7, 2021. Remaining 22,697 games matched on ID, season, date, outcome and push. Exclude 252 pushes. Use the first 1,089 decisions from partial 2021 for initial Over frequencies (870 early, 160 established, 59 postseason). Each 2022–25 season uses all earlier out-of-fold decisions only, fixed before that season. Use stored early flag first, then postseason, otherwise established. [Week convention limitations](2026-12-16-ncaabb-2021-week-anchor.md). Of 21,592 walk-forward rows from November 9, 2021 to April 6, 2025, 236 pushes excluded, all 21,356 decisions supported. No price screen.

## Paired results

[Season and pooled data](2026-12-18-ncaabb-hgb-regime.csv). Differences are archived minus regime frequency. Game-weighted means, lower better. Whole-date percentile intervals resample dates within the displayed population 10,000 times with seed 27052025. Omission tests keep forecasts fixed.

| Regime | Games / dates | Archived Brier | Regime rate Brier | Global rate Brier | Delta Brier [95%] | Delta log loss |
|---|---:|---:|---:|---:|---|---:|
| Early | 9454 / 246 | .249958 | .250035 | .249994 | −.000077 [−.000260, .000099] | −.000154 |
| Established | 11510 / 263 | .249972 | .250063 | .249907 | −.000091 [−.000250, .000064] | −.000183 |
| Postseason | 392 / 71 | .249901 | .251397 | .250002 | −.001497 [−.009649, .006726] | −.003040 |
| All | 21356 / 580 | .249965 | .250076 | .249947 | −.000111 [−.000304, .000083] | −.000223 |

No single date omission reversed the Brier direction. Early season omissions ranged from −0.000126 to −0.000027. Omitting 2023 changed established to +0.000013. In 2023 established games the observed rate was 54.14% versus a 49.83% historical rate and 50.33% archived average. Postseason is descriptive only. Pooled natural log loss was 0.693076 archived, 0.693299 regime and 0.693042 global. No regime meets the follow-up criterion. These previously examined chronological folds have repeated teams, possible adjacent-date dependence and only four evaluation seasons. No independent validation, prospective, price return, cash or Kelly conclusion. No role or authorization change.

## Validation and continuation

Matched both prior pooled Briers within 1e-12. Identical CSV on repeat and 90 sklearn metric checks passed across three regimes, five time summaries, three methods and two losses. NCAABB unittest discovery 38 passed, two initially skipped. Rechecked both external input hashes from libfile_9f19703d4d988191ab1d661129f15713 and separately passed the frozen November 1 board replay test. External database append test left out of scope. Six path-guard tests passed. Frozen gambling audit integrity OK, zero foreign-key errors. [Earlier exact 365 × 8 prior replay](2026-12-14-ncaabb-prior-rating-reproduction.md) remains distinct from live SRS.

- Script SHA-256 ddb2c2b791dc9327a5ce4d986b91e8af61d63a57c4ed755eda74220f03feef76
- CSV SHA-256 0d5b217adae0d28cf1a7f160a68530000ae0883d698f0ed0e6c60ce88fe478bc

Next A11-R3. Split Brier differences into mean-rate errors, forecast variance and outcome covariance by season and regime. Remove partial 2021 from frequency history for a matched 2023–25 sensitivity check. A7/A12 still need original build times, as-of results and native quote lineage.
