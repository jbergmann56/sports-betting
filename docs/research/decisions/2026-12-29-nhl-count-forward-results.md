# Does a shorter training history improve NHL totals forecasts?

December 29, 2026, 2:48–2:55 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 5b1ba6f36f24c4e5bcdaf0d4e0bbb97b425a66aa, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**No reliable gain from shortening the history.** On 156 decisive games, using the preceding season alone increased average log loss by 0.00190 relative to expanding training. The 95% interval spans −0.00191 to +0.00571. Neither method reliably beat the market. Both assigned about 16% probability to a push on the 73 whole-number lines. Seven pushes occurred (9.6%). The [next study](2026-12-29-nhl-count-distribution-protocol.md) checks whether the concentration at six and seven goals persists across the full schedule.

## What was tested

Followed the [predeclared comparison](2026-12-29-nhl-count-forward-protocol.md) committed before fitting. Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model conversation](2026-12-29-nhl-original-training-sources.md). The first two are Gambling project chats. The exact-title archived chat has a different project ID. Used the original V13 master (SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12), excluding any proxy odds. The [V15 Count V6 reconstruction](2026-12-29-nhl-v15-count-training.md) used 2025 in fitting. This comparison instead refits two new research models. Historical seasons ending 2023 and 2024 were development, 2025 was originally labeled holdout. All have been inspected. These are retrospective season-forward estimates.

Reverified 35 retained Bovada response bodies and all [1,308 sides](../reproduction/nhl-2026-12-04/selected_game_boards.csv). Chose the previously selected edition per game before the first start on complete dates or individual start on partial dates. Checked the master against both official club schedules and final scores for 4,198 games. Rebuilt rolling form, rest and strength for all 218 target boards. Used [previous-game end minutes](../reproduction/nhl-2026-12-04/all_editions_previous_game_clock.csv) and the [league strength audit](../reproduction/nhl-2026-12-04/league_srs_clock.csv), including its 12-hour screen for starts far before capture. A contributing game still pending at capture excluded the board even if its estimated impact was small. Sixteen eligible boards involved at least one season opener. Missing opener inputs use training medians. Capture establishes the historical quote time only. No forecast issuance is inferred.

| Season end | Population | Boards | Team only blocked | League only blocked | Both blocked | Eligible |
|---|---|---:|---:|---:|---:|---:|
| 2023 | Complete | 4 | 0 | 0 | 0 | 4 |
| 2023 | Partial | 17 | 0 | 9 | 0 | 8 |
| 2024 | Complete | 73 | 0 | 16 | 2 | 55 |
| 2024 | Partial | 20 | 0 | 2 | 0 | 18 |
| 2025 | Complete | 92 | 6 | 4 | 3 | 78 |
| 2025 | Partial | 12 | 1 | 0 | 0 | 12 |
| Total | All | 218 | 7 | 31 | 5 | 175 |

[Game-level decisions](../reproduction/nhl-2026-12-04/count_forward_screen.csv) cover the original populations. Eligible games ran October 20, 2022 to June 4, 2025 across 36 league dates. Original complete-date membership describes the board coverage before timing exclusions.

NHL-COUNT-STRUCT-EXP-v1 trains from season end 2022 through the preceding season (1,401 / 2,801 / 4,201 games). NHL-COUNT-STRUCT-ONE-v1 trains on the preceding season (1,401 / 1,400 / 1,400 games). Both use the first ten structural Count fields, fold-specific imputation and standardization, Poisson log link, alpha 10 and unpenalized intercept. No market variables. Masked target scores in feature construction. The 2023 fits and 12 predictions match exactly. [Training IDs, parameters and input hashes](../reproduction/nhl-2026-12-04/count_forward_fits.json) and [predictions without outcomes](../reproduction/nhl-2026-12-04/count_forward_predictions.csv) identify the comparisons. Prediction SHA-256 5fc6bc93486d45f36913c17b1beb5348a8c8248d6f3e33cdb1a4709181451d86.

## Results

Primary population spans 163 games on 30 dates in season ends 2024 and 2025. Compare conditional Over given no push against proportional no-vig prices at the same line. Lower errors are better. Actual Over frequency was 49.36%.

| Forecast | Mean Over | Brier | Log loss | Calibration intercept | Slope |
|---|---:|---:|---:|---:|---:|
| Bovada no-vig | 50.12% | 0.25105 | 0.69526 | −0.022 | −0.739 |
| Expanding | 50.14% | 0.25138 | 0.69601 | −0.027 | 0.315 |
| Prior season | 49.72% | 0.25231 | 0.69791 | −0.024 | 0.170 |

The prior-season estimate came closer to the aggregate frequency but had larger game-level errors. Calibration slopes are unstable. Actual Over frequency swung from 40.6% in 69 decisive games in 2024 to 56.3% in 87 in 2025. Expanding log loss was 0.70173 and 0.69148, respectively, versus market 0.70021 and 0.69134. On complete dates expanding almost tied market (0.69656 vs 0.69655, 128 games). On partial dates it trailed (0.69352 vs 0.68940, 28 games). Those slices cover 10, 9, 17 and 7 weeks respectively. Slices below 12 weeks are particularly fragile. [All metrics and push calibration](../reproduction/nhl-2026-12-04/count_forward_metrics.csv).

| Paired log loss, first minus second | Difference | 95% interval | Omit one week range | Holm p |
|---|---:|---:|---:|---:|
| Expanding − market | +0.00075 | −0.02139 to +0.02290 | −0.00725 to +0.00463 | 1.000 |
| Prior season − market | +0.00265 | −0.01905 to +0.02435 | −0.00494 to +0.00682 | 1.000 |
| Prior season − expanding | +0.00190 | −0.00191 to +0.00571 | +0.00095 to +0.00286 | 0.929 |

[Paired tests](../reproduction/nhl-2026-12-04/count_forward_tests.csv) use one observation per physical game, 19 Monday-start weeks, game weighting, 19/18 variance correction, 18 t degrees of freedom and Holm across three comparisons. Removing any week preserves the ordering of training windows but can reverse either market comparison. In the [fixed market bands](../reproduction/nhl-2026-12-04/count_forward_bins.csv) below 48%, 48% to below 52%, and 52% or higher (36/80/40 games), actual minus market was +2.58, +2.47 and −10.24 percentage points. Expanding minus market was −0.65, +0.32 and +0.02 points. Prior season minus market was −0.74, −0.19 and −0.49 points. These are descriptive and the recovered coverage is selective.

## Decision and reproduction

No promotion, tier change, EV, Kelly or P&L inference. No daily app change. The dated original v0.1 rules, order and pre-quote forecast evidence remain missing. Replay and dependent discovery stay blocked. The [current watch](2026-12-29-nhl-prospective-watch.md) is separate and sealed.

From the [reproduction directory](../reproduction/nhl-2026-12-04/count_forward.py), run `python count_forward.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` with retained private inputs. Two runs reproduced all six files byte for byte. Four [independent checks](../reproduction/nhl-2026-12-04/test_count_forward.py) passed via `python -m unittest test_count_forward -v`, including Poisson tails, independent odds conversion, scores from club files, block covariance and Holm.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 170 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, the enrollment ledger and `git diff --cached --check` passed. No analysis or test failures.

## December 29, 3:14 a.m. Central correction

The 2025 starting board counts in the table above should read **91 complete and 13 partial**. The [verified count by population](../reproduction/nhl-2026-12-04/count_tie_market_flow.csv) and [reproduction test](../reproduction/nhl-2026-12-04/test_count_tie_market.py) confirm the previously reported 78 complete and 12 partial eligible games. No source, eligibility or prediction changed.
