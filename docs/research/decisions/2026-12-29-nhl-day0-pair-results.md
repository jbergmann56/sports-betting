# What does Day-0 moneyline normalization change?

December 29, 2026 · Started 12:01:17 p.m. Central · D0-ML-PAIR-01 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 9180bc5ff74a191aefdd5029e37fe15f92c1d5f9 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**The existing adjustment made both sides sum to 100%. It had a small, uncertain effect on accuracy and did not beat the historical market overall.** Keep Day-0 and existing authority unchanged. This isolates one calculation already present in the [later scorer](../../../legacy_models/nhl_day0/day0_production.py). No live release or scoring changes.

## Accuracy on 2,622 regular-season games

Followed the [fixed protocol](2026-12-29-nhl-day0-pair-protocol.md), SHA-256 9f50ac54b6d204b7b28e21f95804200aefae80c01800d2905963ff3e1c601723. Lower log loss and Brier are better. Mean error is forecast minus home win frequency in percentage points. Calibration intercept and slope targets are 0 and 1.

| Method | Log loss | Brier | Mean home probability | Mean error | Intercept | Slope |
|---|---:|---:|---:|---:|---:|---:|
| Original home side | .657828 | .232998 | 53.15% | −2.00 | .094 | .926 |
| Pair normalized | .657519 | .232875 | 53.09% | −2.06 | .096 | .934 |
| V13 no-vig market | .657470 | .232798 | 53.42% | −1.73 | .067 | 1.059 |

Home teams won 55.15%. Normalization brought the calibration slope a little closer to one while increasing average underprediction by 0.057 percentage points. A coherent pair can still be miscalibrated.

| Normalized loss minus | Mean | Pointwise 95% interval | Raw p | Holm p | Omitting each week in turn |
|---|---:|---:|---:|---:|---:|
| Original home side | −.000310 | −.000914 to +.000295 | .3092 | .6184 | −.000385 to −.000215 |
| No-vig market | +.000048 | −.001468 to +.001564 | .9496 | .9496 | −.000226 to +.000275 |

[Paired tests](../reproduction/nhl-2026-12-04/day0_pair_contrasts.csv) · [Weekly sensitivity](../reproduction/nhl-2026-12-04/day0_pair_weeks.csv) · [Full calibration results](../reproduction/nhl-2026-12-04/day0_pair_metrics.csv)

One paired loss difference per game. Cluster centered sums across 56 Monday weeks, multiply variance by 56/55 and use Student reference with 55 degrees of freedom. Neither of two two-sided comparisons cleared the 5% family threshold. Removing individual weeks kept the sign against the original forecasts, but removing a whole season did not. These are previously inspected historical observations. The analysis is exploratory.

## Which forecasts moved?

The original home and away probabilities missed a combined 100% by 1.038 percentage points on average in absolute terms. We called the existing enforce_pair operation with away first, then checked the home result against raw home divided by the sum of raw home and away probabilities. The mean absolute home change was 0.488 percentage points and the largest was 1.998.

Both original sides exceeded 50% on 189 games. In 131 of them the away side was already higher. All 131 home forecasts moved from above 50% to below it. The other 58 remained above 50%. **No game changed which team had the larger of the two probabilities.** No ties. The distinction matters for interpreting a “favorite change” relative to using the raw home side alone.

[Adjustment counts](../reproduction/nhl-2026-12-04/day0_pair_adjustments.csv) · [Ranking checks](../reproduction/nhl-2026-12-04/day0_pair_orientation.csv) · [Per-game differences](../reproduction/nhl-2026-12-04/day0_pair_games.csv)

| Season ending | Role | Games | Original loss | Normalized loss | Market loss | Home crossed below 50% |
|---|---|---:|---:|---:|---:|---:|
| 2023 | Descriptive selection year | 1,311 | .651609 | .651762 | .652455 | 82 |
| 2024 | Development | 1,310 | .656904 | .656205 | .656242 | 87 |
| 2025 | Previously inspected historical test | 1,312 | .658751 | .658830 | .658697 | 44 |

Only 2024 and 2025 enter the pooled tests. Normalization reduced loss in 2024 but increased it slightly in 2025. On the [184 games with archived quote coverage](2026-12-29-nhl-day0-coverage-results.md) the change versus original was −.001048 and versus market −.002450. On the other 2,438 it was −.000254 and +.000237. These comparisons are descriptive. All references are the same V13 SportsbookReview inputs as the archived research controls. No Bovada quote substitution or claim of timely model issuance.

## Reproduction and decision

Revisited [Gambling cleanup, model progress, archived NHL Model](2026-12-29-nhl-original-training-sources.md) and [NHL Bet Model Old](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f). The original V3 physical-game cleanup and the later V13 controls have different roles. Reproduced the [expanded October study](2026-12-29-nhl-day0-forward-results.md) before the new analysis. Verified 20,470 controls, 66 earlier-season fits, 9,236 side predictions and all four saved tables. Restricted to 3,933 regular-season ML games with matching game, date, teams, year, original prices, market probabilities, final results and no pushes. No missing pair or mismatch. No adjustment was fitted on the evaluation seasons.

- Archived predictions SHA-256 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741. Scorer LF SHA-256 ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579. Coverage ledger 5a86ff1af8548f3a8d2dd5fe0f9235250ba8519656a7e621a49c1bb6cd1da310.
- From [the reproduction directory](../reproduction/nhl-2026-12-04/day0_pair.py), run `python day0_pair.py` with the same local packages and catalog. All six outputs reproduced byte for byte after LF normalization. [Seven focused tests](../reproduction/nhl-2026-12-04/test_day0_pair.py) passed via `python -m unittest test_day0_pair -q`, including an independent calculation of cluster intervals and Holm corrections from the game ledger.
- Running `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite` reproduced the [2,043-object search](2026-12-29-nhl-market-coverage.md). Catalog SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The [October proposals](2026-12-22-nhl-original-chat-rule-evidence.md) lack the verified v0.1 release, exact boundaries, missing-value handling and original dispatch. Keep replay and dependent discovery blocked.
- [Pregame check](2026-12-29-nhl-prospective-watch.md) at 12:01:34 p.m. Central confirmed 11 December 29 Day-0 OU V1 and V15 Conditional Count V6 pairs and all 44 registered inputs. First starts remain 6 p.m. Central. Keep the 16 pairs across two dates sealed through January 17. No P&L inference, sizing, tier or daily application changes.

Next [test seasonal home calibration using only earlier games](2026-12-29-nhl-day0-seasonal-protocol.md). From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 550 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:06 p.m. Central.
