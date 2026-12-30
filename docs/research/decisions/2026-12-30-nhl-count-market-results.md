# How representative are the 68 archived NHL Over 6.5 markets?

December 30, 2026 · 1:12:03 a.m. Central start. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) began at a154acc545b6e4f0ce3f3210688ca2dba81b27ff. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress](nhl-plan-a-current-progress.md).

**The archive overstates the 2023–24 improvement for all four count models.** Only 68 of 2,798 games have a comparable captured 6.5 contract. Just one is a playoff game. Even after accounting for that imbalance, performance on the selected games differed from the full schedule. All four models had lower average error than the market in both samples, but removing one covered week at a time reversed each 2024–25 comparison. This evidence cannot establish a market advantage.

## Evidence and chronology

Applied the [fixed coverage plan](2026-12-30-nhl-count-market-protocol.md) ce3d45c891ff202a6914a358a4f8bb22f662d2c255596be748186ed960bb0edd. Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced five chronological fits and all 18 original summaries within 5.1e−11 from package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reproduced the [phase tables](2026-12-30-nhl-count-phase-results.md) and [2,798 predictions](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf. Both clubs’ official records agreed on IDs, teams, dates, starts and outcomes. All games including overtime and shootouts remained in the full sample.

Reverified raw responses, both archived sides, IDs, captures and feature clocks behind the [326 matched contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419. Used the 68 OU rows only. ML and PL do not establish a totals price. Compared both lines with 6.5 and required capture strictly before cutoff. Removed margin proportionally by dividing implied Over probability by the sum for both sides. All fair prices agreed to 1e−14. First diagnostic stopped on EVEN. Added explicit +100 handling and a regression test. All 13 affected contracts remain. No synthetic quotes or inferred issuance. The 2,730 remaining games include other lines and games lacking a verified price at 6.5.

| Season | Full | Matched | Distinct dates / weeks | Response hashes | Overs on matched | Overs on full |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | 1,400 | 41 (2.93%) | 13 / 8 | 10 | 17 (41.46%) | 633 (45.21%) |
| 2024–25 | 1,398 | 27 (1.93%) | 13 / 7 | 11 | 12 (44.44%) | 599 (42.85%) |

The first set of archive captures spans November 28, 2023 to March 10, 2024 UTC. The second spans October 2, 2024 to May 7, 2025 UTC. All 41 earlier games were regular season. The later set contains 26 regular-season games and Edmonton at Vegas in the playoffs. The first playoff estimate is unavailable. The second is one observation and becomes unavailable when its week is removed. Neither supports a playoff conclusion.

## Selection relative to the full schedule

For each game, subtract Brier error from using the preceding season’s Over 6.5 rate for the same phase from the model’s error. Negative favors the model. The first season uses 2022–23 rates and serves as forward validation (development in the market master). The second uses 2023–24 rates and was the original 2025 final test. Both have been inspected. NHL-COUNT-STRUCT and NHL-COUNT-TIE v1 were fit through the preceding season, expanding from 2021–22 (EXP) or using only the prior season (ONE). Anchor_probability is the original descriptive comparator. These later count estimates do not represent issued Day-0 or V15 predictions.

| Season | Model | Full | Matched | Remaining | Gap due to phase mix | Gap within phases |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | STRUCT EXP | −0.001049 | −0.006479 | −0.000885 | −0.000036 | −0.005394 |
| | STRUCT ONE | −0.001550 | −0.006658 | −0.001396 | −0.000088 | −0.005019 |
| | TIE EXP | −0.000961 | −0.004507 | −0.000854 | −0.000210 | −0.003336 |
| | TIE ONE | −0.001206 | −0.004502 | −0.001107 | −0.000249 | −0.003047 |
| 2024–25 | STRUCT EXP | −0.001532 | −0.002656 | −0.001510 | +0.000152 | −0.001276 |
| | STRUCT ONE | −0.001574 | −0.001600 | −0.001573 | +0.000012 | −0.000039 |
| | TIE EXP | −0.000706 | −0.002523 | −0.000671 | +0.000263 | −0.002079 |
| | TIE ONE | −0.001280 | −0.001754 | −0.001271 | +0.000141 | −0.000615 |

Reweight full regular and playoff means to matched shares. The change isolates the effect of phase mix. The remaining gap reflects differences inside phases, which may include chance and other selection effects. Both identities, including recovery of full differences from game-weighted matched and remaining groups, held within 1e−13. For STRUCT ONE the 2023–24 apparent gain was 4.3 times the full-schedule gain. In 2024–25 this model’s matched estimate was close to the full estimate.

## Paired error versus Bovada on the 68 matches

Market fair Over probabilities averaged 49.76% and 48.80%. Market Brier scores were 0.251374 and 0.249330. Differences below subtract market error. The last column counts reversals among the seven covered weeks in 2024–25 for each score.

| Forecast | 2023–24 Brier | Log loss | 2024–25 Brier | Log loss | Reversals |
|---|---:|---:|---:|---:|---:|
| Anchor | −0.003804 | −0.007675 | +0.007098 | +0.014260 | 0 |
| STRUCT EXP | −0.009786 | −0.019693 | −0.001918 | −0.003848 | 4 |
| STRUCT ONE | −0.009965 | −0.020043 | −0.000862 | −0.001635 | 4 |
| TIE EXP | −0.007814 | −0.015680 | −0.001785 | −0.003584 | 2 |
| TIE ONE | −0.007809 | −0.015662 | −0.001016 | −0.001993 | 4 |

Removed each of 38 and 37 Monday weeks with probabilities and benchmarks fixed. Only 8 and 7 omissions changed the matched populations. STRUCT ONE’s Brier range versus market was −0.021842 to −0.004735 in 2023–24 and −0.010232 to +0.005947 in 2024–25. A separate calculation using squared-error factorization and log probability ratios reproduced all 20 paired comparisons and sign counts. Weeks are sensitivity blocks. Sparse, selected observations and previously inspected outcomes preclude independent validation. No new significance tests, multiplicity family, selections or cash P&L.

## Reproduction and decision

| Evidence | Rows | SHA-256 |
|---|---:|---|
| [Forecasts, error and coverage by group](../reproduction/nhl-2026-12-04/count_market_scores.csv) | 90 | 92b5d225be85d496b22c2df4627480d6787d5f68ee9bf4a3e93f359e6ab1d346 |
| [Weighted contributions and phase mix](../reproduction/nhl-2026-12-04/count_market_gaps.csv) | 770 | 5ac83d46e9790591faedf7a3de721cceba2be91f6b9507d68f7e4239afcafaba |
| [Weekly sensitivity and unavailable cells](../reproduction/nhl-2026-12-04/count_market_ranges.csv) | 300 | 56b92b882ae103b8c0924eb44f606c691b5a05a1d67eb13412c783a75abf1d8b |

[Prospective check](2026-12-29-nhl-prospective-watch.md). All 21 pairs remain sealed. SQLite SHA-256 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb unchanged from the 2,100-object inventory. Reproduced the original 2,080-object audit. Missing v0.1 rules and issuance continue to block replay and dependent discovery. Keep Day-0, sizing, operational app and existing authorizations unchanged. Next [compare December 30 external editions before puck drop](2026-12-30-nhl-external-editions-protocol.md).

The following passed from docs/research/reproduction/nhl-2026-12-04 with the private archives. Seven focused tests preceded the new results.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python count_ranking.py --save
python count_frequency.py --save
python count_phase.py --save
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_count_market -q
python count_market.py --save
```

At 07:18:01.915252 UTC the [PuckCast game-day page](https://puckcast.ai/predictions) still showed December 29. Kept this separate from the five dated preliminary forecasts. Private NHL_DEC30_GAMEDAY_20261230T071801Z/receipts.json 26131fde7e5921213d4e25a0de0213bf0a445068fffb41d2ead5618703aca7f0, page b7d33609114ad0c748f5c801e75c5280238964fe78536ac779acd7042f78d94f, official score receipt 07:18:02.671903 UTC 2d52f4677ddfb539975063555f06d66e3ce761fb60306eb00d301f701ccd22ed. No game-day match admitted.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 939 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:18 a.m. Central.
