# NHL structural adjustments against their original baselines

December 29, 2026, from 4:21 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 5f005b4461809c442af642293e833ff6368a8bc5. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The historical moneyline model beat the prior season's home-win rate, but no structural adjustment reliably improved its underlying game forecast.** The previous [market comparison](2026-12-29-nhl-structural-calibration-results.md) covered 326 matching Bovada contracts. This run adds the full post-selection sample of 2,798 games, with no price filter. The rate comparison does not establish a market advantage or a reason to replace Day-0.

## Original model and chronology

Revisited the [Gambling project cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Followed the [fixed protocol](2026-12-29-nhl-structural-anchor-protocol.md), SHA-256 f13aa7541f9a559f0e0f045663a6d4c028cb4f42ae3321b07388bf4d788fe93b. The [October source package](../results/2026-12-22-nhl-segment-archive-identity.json) has SHA-256 cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. No later repaired market columns entered any fit.

- Rebuilt 1,200 warmup games and five annual fits. Re-executed only the reviewed functions from model_nhl.py (e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa) and segment_nhl.py (daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657). Rechecked the raw schedule (79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8), base history (efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b) and prediction file (d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902). All 39 fields on 6,551 base records reproduced within 5 × 10⁻¹⁰.
- The unadjusted forecast uses standardized logistic regression (C=0.1) for home win with prior-fold logistic calibration (C=10). Margin and goals use standardized ridge (penalty 10) and earlier-fold residual bias and spread. Integer normal masses give home −1.5 and Over 6.5 probabilities. Nonzero margins are reweighted to match win probability. The constant rate is the immediately preceding season's actual frequency, including playoffs.
- The structural adjustment adds the archived prior-fold residual estimate (schema 1 for moneyline, schema 0 otherwise). Verified the original [outcome reproduction](../reproduction/nhl-2026-12-04/structural_calibration_reproduction.csv), including the 2022–23 schema selection season, then excluded that whole season from comparisons. Excluded every price track. These are the archived outcome models. They do not execute the missing v0.1 router.
- Calibration used 3,753 earlier games before 2023–24 and 5,153 before 2024–25. Model coefficients and structural corrections do not update within the target season. Team form, rest, league strength and seven-day rating differences use earlier dates only. Checked both clubs' scores, inputs, official IDs, prior dates and the [three close turnarounds](../reproduction/nhl-2026-12-04/gs_count_reports.csv) within 12 hours of the next slate. This supports calendar chronology. Historical issue times and availability of every published result at prediction time remain unverified.

## Scores

Natural binary log loss, lower is better. Each market uses all 1,400 games in forward validation (232 dates, 38 weeks) and all 1,398 games in the previously inspected historical test (224 dates, 37 weeks). No missing games. No prospective results accessed.

| Season | Outcome | Adjusted | Unadjusted | Prior rate | Predicted / observed, adjusted |
|---|---|---:|---:|---:|---:|
| 2023–24 | Home win | 0.66936 | 0.66630 | 0.69097 | 51.61% / 53.71% |
| 2023–24 | Home −1.5 | 0.62131 | 0.62020 | 0.63575 | 31.60% / 33.14% |
| 2023–24 | Over 6.5 | 0.69143 | 0.68978 | 0.69045 | 48.30% / 45.21% |
| 2024–25 | Home win | 0.66843 | 0.66938 | 0.68623 | 52.85% / 56.51% |
| 2024–25 | Home −1.5 | 0.64483 | 0.64359 | 0.65359 | 32.70% / 35.77% |
| 2024–25 | Over 6.5 | 0.68600 | 0.68806 | 0.68401 | 44.86% / 42.85% |

All 18 summaries' mean probabilities, observed frequencies, Brier scores and log losses matched NHL_CHAMPION_CHALLENGER_COMPARISONS.csv (SHA-256 d4d5c47f78b5c9928e53ad8fdd001b8952ba668d4966496c6c5c893ba4aa7b95) within 5.1 × 10⁻¹¹. The adjusted 2024–25 calibration slopes were 0.927, 0.749 and −0.247 respectively. The totals slope changed sign from +0.276, and the constant prior rate had lower totals loss in both seasons. Constant predictors lack identifiable joint intercept and slope.

### Paired 2024–25 differences

Negative favors the adjusted model. Each physical game contributes one difference per comparison. Preserve whole dates and games in Monday weeks. Use game-weighted averages, G/(G−1) variance correction, individual two-sided 95% t intervals (36 degrees of freedom), Holm adjustment over all six tests and deletion of each week in turn. No contrast changed sign when omitting a week. That sensitivity check cannot establish significance.

| Market | Baseline | Difference | 95% interval | Holm p |
|---|---|---:|---:|---:|
| ML | Unadjusted | −0.00095 | [−0.00366, +0.00175] | 0.9580 |
| ML | Prior rate | −0.01780 | [−0.02972, −0.00588] | 0.0271 |
| PL | Unadjusted | +0.00124 | [−0.00299, +0.00548] | 0.9580 |
| PL | Prior rate | −0.00875 | [−0.02080, +0.00329] | 0.7462 |
| OU | Unadjusted | −0.00206 | [−0.00534, +0.00122] | 0.7462 |
| OU | Prior rate | +0.00199 | [−0.00094, +0.00492] | 0.7462 |

## Reproduction and decision

From docs/research/reproduction/nhl-2026-12-04 run [the analysis](../reproduction/nhl-2026-12-04/structural_anchor.py) with `python structural_anchor.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"`. Three runs returned the same hashes, including the final reconciliation to the archived comparison file. [Five independent checks](../reproduction/nhl-2026-12-04/test_structural_anchor.py) passed via `python -m unittest test_structural_anchor -v`. They cover official outcomes and prior rates, all 326 original matched contracts, calibration equations, independent week calculations and Holm, and outcome boundaries.

| File | SHA-256 |
|---|---|
| [Annual fits](../reproduction/nhl-2026-12-04/structural_anchor_folds.csv) | ffa82eea3908c5c3224fdf79b9ddb9e0bb83999b0cc679b3a6661e44ba02d66e |
| [Game forecasts](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) | 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237 |
| [Calibration summary](../reproduction/nhl-2026-12-04/structural_anchor_summary.csv) | 7ee95b18a2303eccc596481baf441301e6b72f6c558c0af51af08e258df1d5e4 |
| [Paired inference](../reproduction/nhl-2026-12-04/structural_anchor_tests.csv) | 54624f98b174f7775b11e741bbed3bce932083ec33f32fa2becddc0b615c72d3 |

The [pre-2023 publisher check](2026-12-29-nhl-publisher-orientation.md) added full master coverage and one publisher final discrepancy, with zero original repairs. The [4:21 a.m. pregame check](2026-12-29-nhl-prospective-watch.md) found no new eligible pairs. Keep the five previously enrolled pairs sealed. First start 6 p.m. Central. v0.1 replay and subsequent discovery remain blocked pending the dated original complete registry, range endpoints, missing-input handling, dispatch order and verified pre-quote forecast issuance. No changes to probability authority, authorizations, daily behavior, tiers or sizing. Cash and hypothetical returns were outside this analysis. Next [test prior and current-season calibration](2026-12-29-nhl-anchor-season-protocol.md).

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 233 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Verification completed at 4:32 a.m. Central. No analysis or test failures.
