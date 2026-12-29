# Does adding this season’s results improve Day-0 moneylines?

December 29, 2026 · Started 12:07:11 p.m. Central · D0-ML-SEASON-01 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 7b28d0ba5b620096aa3eceb2c620b7a83fe9bf31 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Keep Day-0 unchanged.** Weekly updates reduced loss relative to the prior-season adjustment alone in both evaluation seasons. Against normalized Day-0 and the market, the weekly method lost ground in 2023–24 and gained in 2024–25. None of the five comparisons established a reliable improvement.

## What changed

Followed the [committed protocol](2026-12-29-nhl-day0-seasonal-protocol.md), LF SHA-256 7d591af59a58be5da9a89c2cdc155b52d1db00d3d3272ab58885418b881cf1cb. Kept each [normalized historical forecast](2026-12-29-nhl-day0-pair-results.md) fixed as the starting point. Each research variant adds one common intercept to the log odds of a home win, retaining slope one. The fitted sum of home probabilities equals the observed home wins in the allowed history to within 1e−8. Away probability is the complement.

- **A, D0-ML-SEASON-01A.** Fit once using only the immediately preceding season.
- **B, D0-ML-SEASON-01B.** Start with the same games, then add each eligible current-season game with equal weight. Freeze every Monday using league dates strictly earlier than the previous Monday. This leaves one full calendar week between current-season inputs and evaluation.

## Results on 2,622 regular-season games

Lower log loss and Brier scores are better. Bias equals the average home forecast minus the observed home win rate of 55.15%, in percentage points. Ideal calibration intercept and slope are zero and one.

| Historical method | Log loss | Brier | Bias | Intercept | Slope |
|---|---:|---:|---:|---:|---:|
| Normalized Day-0 | .657519 | .232875 | −2.06 | .096 | .934 |
| V13 no-vig market | .657470 | .232798 | −1.73 | .067 | 1.059 |
| A, prior season | .657833 | .233002 | −2.36 | .109 | .925 |
| B, weekly update | .657366 | .232794 | −1.92 | .091 | .928 |

B had the lowest pooled loss. Its improvement over normalized Day-0 was .000153, and the market had less average home-win bias. B's improvement over A was concentrated in 2023–24, when the prior-only correction moved home probabilities in the wrong direction. The earlier 2022–23 home forecasts had been high, so A lowered them in 2023–24 even though the unadjusted normalized forecasts were already 1.29 percentage points low. B reduced that downward correction during the season. Both methods raised forecasts for 2024–25.

| Season ending | Historical role | Games | Normalized | Market | A | B |
|---|---|---:|---:|---:|---:|---:|
| 2024 | Development | 1,310 | .656205 | .656242 | .658051 | .657192 |
| 2025 | Previously inspected test | 1,312 | .658830 | .658697 | .657615 | .657539 |

[Calibration and scores](../reproduction/nhl-2026-12-04/day0_seasonal_metrics.csv) · [Paired estimates and season omissions](../reproduction/nhl-2026-12-04/day0_seasonal_contrasts.csv) · [Per-game losses](../reproduction/nhl-2026-12-04/day0_seasonal_games.csv)

## Uncertainty and sensitivity

Negative loss differences favor the first method. One home result per game. Cluster centered paired differences over 56 Monday weeks, with 56/55 variance adjustment and a Student reference with 55 degrees of freedom. Intervals are pointwise. Holm controls the family of five two-sided tests at 5%. Weekly fits use overlapping training samples, so dependence can extend beyond a week. Earlier results were known. This is a historical sensitivity analysis.

| Difference | Mean | 95% interval | Raw p | Holm p | Range omitting one week |
|---|---:|---:|---:|---:|---:|
| A − normalized | +.000314 | −.000950 to +.001578 | .621 | 1.000 | +.000129 to +.000526 |
| B − normalized | −.000153 | −.001120 to +.000814 | .753 | 1.000 | −.000338 to +.000074 |
| A − market | +.000362 | −.001718 to +.002442 | .729 | 1.000 | +.000048 to +.000667 |
| B − market | −.000105 | −.001961 to +.001751 | .910 | 1.000 | −.000429 to +.000111 |
| B − A | −.000467 | −.001019 to +.000085 | .096 | .478 | −.000592 to −.000374 |

[All week omissions](../reproduction/nhl-2026-12-04/day0_seasonal_weeks.csv) keep the original fits fixed. Dropping either evaluation season leaves B ahead of A, by .000859 in 2023–24 or .000076 in 2024–25. The small pooled advantage over normalized Day-0 or the market changes sign under some week omissions.

## Chronology and verification

Reopened [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md), and [NHL Bet Model Old](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f). Replayed the expanded October folds and all six [normalization outputs](../reproduction/nhl-2026-12-04/day0_pair.py) before fitting. Verified 66 prior-season fits, 9,236 side forecasts, original V13 ML prices, team identity, official historical dates and final status, no pushes and 3,933 unique regular-season ML games. Excluded playoffs and all other markets. Used 1,311 games ending 2023 only for initial calibration, with no 2023 grading in this study. No substitutions from the Bovada coverage ledger. Archive dates establish the historical order only. Pregame forecast issue times remain unverified.

- [Weekly fit history](../reproduction/nhl-2026-12-04/day0_seasonal_history.csv) records all cutoffs and counts. Both methods coincide for the first two weeks of each evaluation season. B finishes with 1,234 current games plus 1,311 prior in 2024 and 1,228 plus 1,310 in 2025. A's fitted intercepts were −.082191 and +.055963. B ended at −.019202 and +.093271. The largest absolute fit residual was below 1e−12.
- [Time leakage checks](../reproduction/nhl-2026-12-04/day0_seasonal_checks.csv) flipped one January 1 result in a separate copy for each year. A stayed unchanged for every week of the corresponding season. The first changes in B occurred January 15, 2024 and January 13, 2025, exactly when those outcomes became eligible. No earlier forecast changed.
- [Pregame watch](2026-12-29-nhl-prospective-watch.md) at 12:07:26 p.m. Central reverified 44 inputs and all 11 December 29 pairs for NHL_V11_BETSHEET_AUTHORITY_20261128. First scheduled starts remain 6 p.m. Central. All 16 Day-0 OU V1/V15 Conditional Count V6 pairs across two dates remain sealed. Monitoring continues through January 17.
- SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The [2,043-object registry screen](2026-12-29-nhl-market-coverage.md) reproduced unchanged. Still missing the original v0.1 release, precise ranges, missing-input rules and dispatch order. No replay, dependent discovery, promotion, tier changes, sizing, cash or app changes.

From [the reproduction directory](../reproduction/nhl-2026-12-04/day0_seasonal.py), ran `python day0_seasonal.py` twice. The six output digests matched. `python -m unittest test_day0_seasonal -q` passed [seven focused tests](../reproduction/nhl-2026-12-04/test_day0_seasonal.py), including independent interval and multiplicity calculations. Ran `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite`. From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

Next [apply the same calibration rules to the historical market](2026-12-29-nhl-day0-market-control-protocol.md) to separate any gain from seasonal adjustment from the contribution of Day-0.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 557 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:12 p.m. Central.
