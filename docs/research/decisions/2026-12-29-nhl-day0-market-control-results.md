# Does Day-0 add accuracy after giving the market the same calibration?

December 29, 2026 · Started 12:13:08 p.m. Central · D0-ML-CONTROL-01 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 121fe7482e8463accc6fd2cf72ede31d45b9b704 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**No reliable Day-0 advantage emerged.** The weekly market adjustment alone slightly exceeded the improvement previously seen for weekly Day-0 against the unadjusted market. The matched difference was tiny, reversed by season and had substantial uncertainty. Keep existing releases and probabilities unchanged. Neither market control is a production candidate.

## Matched results

Replayed the [seasonal comparison](2026-12-29-nhl-day0-seasonal-results.md) and applied its two intercept-only adjustments to the original no-vig market, following the [fixed comparison protocol](2026-12-29-nhl-day0-market-control-protocol.md), SHA-256 6acbc32d7e9cf1e7a9bd57cd7b602ec97897f7bcaf4fe69d7c7ca006c85a0edb. A uses only the preceding season. B appends current-season results weekly, leaving a full intervening week. M-A and M-B use those same histories with only the market as predictor. Each fit holds slope one. The table shows measured calibration on the subsequent games. Lower loss is better. Bias is predicted home frequency minus actual in percentage points.

| Method | 2023–24 loss | 2024–25 loss | Pooled loss | Brier | Bias | Intercept | Slope |
|---|---:|---:|---:|---:|---:|---:|---:|
| Market, no adjustment | .656242 | .658697 | .657470 | .232798 | −1.73 | .067 | 1.059 |
| Day-0 A | .658051 | .657615 | .657833 | .233002 | −2.36 | .109 | .925 |
| Market M-A | .657283 | .657917 | .657600 | .232847 | −2.09 | .083 | 1.055 |
| Day-0 B | .657192 | .657539 | .657366 | .232794 | −1.92 | .091 | .928 |
| Market M-B | .656910 | .657761 | .657336 | .232730 | −1.74 | .068 | 1.056 |

[Full metrics](../reproduction/nhl-2026-12-04/day0_market_control_metrics.csv) · [Per-game losses](../reproduction/nhl-2026-12-04/day0_market_control_games.csv) · [Arithmetic by season](../reproduction/nhl-2026-12-04/day0_market_control_decomposition.csv)

The weekly Day-0 difference against the unadjusted market was −.000105. It decomposes into **+.000030** against the weekly market control plus **−.000135** from adjusting the market alone. With prior season only, the +.000362 difference comprises +.000232 versus the corresponding control and +.000130 from adjusting the market. Verified both identities game by game. The historical comparison cannot attribute the small pooled gain to a distinct Day-0 signal. It also cannot establish equivalence.

## Statistical checks

The first method minus the second on paired home-win natural log loss. Negative favors the first. The 1,310 games ending 2024 remain development and the 1,312 ending 2025 remain the previously inspected test. All four contrasts reverse by season. No untouched holdout. Each physical game contributes one paired difference. Center week sums over 56 Monday weeks with 56/55 variance adjustment and 55 Student degrees of freedom. Pointwise 95% intervals and one two-sided Holm family at 5%. Consecutive fits share training history and inference is exploratory.

| Contrast | Mean | 95% interval | Raw p | Holm p | Omitting each week |
|---|---:|---:|---:|---:|---:|
| A − M-A | +.000232 | −.001361 to +.001826 | .771 | 1.000 | −.000056 to +.000440 |
| B − M-B | +.000030 | −.001528 to +.001587 | .970 | 1.000 | −.000259 to +.000253 |
| M-A − market | +.000130 | −.000813 to +.001072 | .784 | 1.000 | −.000016 to +.000309 |
| M-B − market | −.000135 | −.000892 to +.000623 | .723 | 1.000 | −.000281 to +.000045 |

[Contrasts](../reproduction/nhl-2026-12-04/day0_market_control_contrasts.csv) · [Omissions](../reproduction/nhl-2026-12-04/day0_market_control_weeks.csv) · [Cutoffs, input hashes and coefficients](../reproduction/nhl-2026-12-04/day0_market_control_history.csv) · [Independence checks](../reproduction/nhl-2026-12-04/day0_market_control_checks.csv)

Rechecked [Gambling cleanup, progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md) plus the original NHL Bet Model. Reproduced 66 earlier-season fits, 9,236 side predictions, six normalization tables and six seasonal tables. Verified the original V13 prices and source against the October controls, V13 SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12. The historical moneyline reference uses SportsbookReview selected pairs. No inference of timely Bovada availability. Excluded playoffs, pushes, other markets and all prospective games.

Used 1,311 games ending 2023 only for initial calibration. Each Monday B and M-B used only games dated strictly before the previous Monday. The history ledger hashes sorted game IDs separated by LF, without a trailing LF. Changing Day-0 inputs left every market control forecast unchanged. Flipping a January 1 result in each test copy first affected M-B on January 15, 2024 and January 13, 2025. All earlier forecasts were identical.

## Historical market recovery

A separate [URL exclusion audit](../reproduction/nhl-2026-12-04/archived_event_scope.csv) reconciled eight contiguous archived event-index windows from July 1, 2020 through June 30, 2025. The 1,285 distinct successful index entries include all 18 [earlier](../reproduction/nhl-2026-12-04/prior_coupons_sources.csv) and 46 [later](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv) candidate responses by original URL, capture and digest. The other 1,221 were screened by URL only. These comprise 529 live-only requests, 180 player-prop schedules, five navigation or stream requests, 500 other categories and seven other hockey competitions (three AHL and one each for NCAA, SHL, Czech Extraliga and Kazakhstan). This accounts for the recorded query results only. No new NHL board or missing field qualified. No source was overwritten.

## Verification and next action

[December 29 watch](2026-12-29-nhl-prospective-watch.md) at 12:13:21 p.m. Central confirmed all 11 pairs and 44 source records under NHL_V11_BETSHEET_AUTHORITY_20261128. First scheduled starts remain 6 p.m. Central. Keep 16 native Day-0 OU V1/V15 Conditional Count V6 pairs across two dates sealed. Monitoring continues through January 17.

Read-only SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The [registry screen](2026-12-29-nhl-market-coverage.md) reproduced unchanged. The original v0.1 release, interval definitions, missing-input rules and dispatch remain unavailable. Replay and dependent discovery stay blocked. No changes to tiers, daily operation, cash, sizing or model authority. Next [reconcile overlapping Week 8 and Day-0 editions](2026-12-29-nhl-week8-editions-protocol.md) on common scoring scales.

From [the reproduction directory](../reproduction/nhl-2026-12-04/day0_market_control.py) ran `python day0_market_control.py` and `python archived_event_scope.py` twice. All eight output hashes repeated. Ran `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite`. Seven [focused tests](../reproduction/nhl-2026-12-04/test_day0_market_control.py) passed via `python -m unittest test_day0_market_control -q`, including independent interval and Holm checks. From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 564 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:19 p.m. Central.
