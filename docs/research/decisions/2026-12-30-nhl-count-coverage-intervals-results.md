# Does game-specific information reliably improve historical totals forecasts?

December 30, 2026 · Started 6:12:07 a.m. Central. Morning follow-up after the overnight window. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at dcb27a7f6969d1d87f9162408dd0cd9e42209866. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and previous night](nhl-plan-a-current-progress.md).

**All 24 simultaneous 95% intervals include zero.** Training on just the preceding season yielded a larger estimated benefit from differentiating games than expanding the training history in each paired comparison. None of those eight differences excluded zero even before the multiple-comparison adjustment. The [overnight omission checks](2026-12-30-nhl-count-market-coverage-results.md) described stability under removal of individual weeks. They did not establish that one weighting policy is superior. Leave Day-0 unchanged.

## Evidence and sample

Applied the [fixed interval protocol](2026-12-30-nhl-count-coverage-intervals-protocol.md) 7f5c78691e9587c3d2c73b24326cc1468157861acb8a6ac81dbba48c73cfc444. Reopened [the requested Gambling conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced five chronological fits and 18 summaries within 5.1e−11 from archive cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reverified [326 historical contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419 and [2,798 game predictions](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf. Reproduced all three parent coverage reports against their published pins before computing intervals.

The NHL-COUNT-STRUCT-EXP-v1 and NHL-COUNT-TIE-EXP-v1 series expand from 2021–22. NHL-COUNT-STRUCT-ONE-v1 and NHL-COUNT-TIE-ONE-v1 train only on the prior season. TIE includes the frozen regulation-tie adjustment. All form inputs use earlier dates. Verified previous-season training boundaries. The later cohort retains its original holdout_2025 label and was previously inspected. These are chronological research reconstructions, separate from issued Day-0 or final V15 V6 forecasts.

| Season | Original role | Fit through | Full games / dates | Other dates games / dates | Weeks per group |
|---|---|---|---:|---:|---:|
| 2023–24 | Development | 2022–23 | 1,400 / 232 | 1,298 / 219 | 38 |
| 2024–25 | Previously inspected holdout | 2023–24 | 1,398 / 224 | 1,298 / 211 | 37 |

Full samples include every game. Other dates omit entire NHL dates with at least one verified archived Bovada 6.5 total, so 102 and 100 games were removed respectively. No line or price was assumed for any omitted or retained game. Over 6.5 means seven or more goals with overtime and shootouts included. No odds, profitability or actual issuance inference. All prospective outcomes remain sealed.

## Method and findings

For each model subtract the squared error of its own same-date group mean prediction from its individual game squared error. Average by game and retain singletons at zero. Negative values favor game-specific forecasts. The two paired differences subtract the expanding model’s contribution from the prior-season model’s contribution for each game. These measure the incremental value of differentiating games, separate from a comparison of absolute model errors.

Sum centered game differences within each of W league weeks. The standard error is the square root of W/(W−1) times the sum of squared week sums, divided by the number of games after taking the square root. Used Student t quantiles with W−1 degrees of freedom. Pointwise intervals use 0.025 per tail. Bonferroni simultaneous intervals use 0.025/24 per tail across all four models, two paired contrasts, two samples and two seasons. No missing denominators.

Six of 24 pointwise intervals excluded zero, all in 2023–24. These were all four full-season model contributions and both ONE variants on other dates. No 2024–25 pointwise interval excluded zero. No interval excluded zero after adjustment. Each full-season sample contains its other-date subset. The intervals account for dependence within weeks, assume sufficiently independent weeks and cannot remove prior inspection or dependence across weeks from shared teams and training data. No independent new holdout or model selection.

### Estimates and uncertainty

All values below are Brier differences multiplied by 1,000. Paired rows use ONE minus EXP. The [unrounded results](../reproduction/nhl-2026-12-04/count_coverage_intervals.csv) include standard errors, degrees of freedom and both critical values.

**2023-24 / all dates**

| Contrast | Estimate | Week-cluster SE | Pointwise 95% | Simultaneous 95% |
|---|---:|---:|---:|---:|
| STRUCT EXP | -0.7494 | 0.3232 | -1.4042 to -0.0946 | -1.8193 to +0.3205 |
| STRUCT ONE | -0.9877 | 0.4052 | -1.8086 to -0.1667 | -2.3291 to +0.3538 |
| TIE EXP | -0.7569 | 0.3270 | -1.4195 to -0.0943 | -1.8397 to +0.3259 |
| TIE ONE | -0.9980 | 0.4098 | -1.8284 to -0.1677 | -2.3548 to +0.3588 |
| STRUCT ONE minus EXP | -0.2383 | 0.2565 | -0.7579 to +0.2814 | -1.0874 to +0.6109 |
| TIE ONE minus EXP | -0.2411 | 0.2595 | -0.7668 to +0.2846 | -1.1001 to +0.6179 |

**2023-24 / other dates**

| Contrast | Estimate | Week-cluster SE | Pointwise 95% | Simultaneous 95% |
|---|---:|---:|---:|---:|
| STRUCT EXP | -0.6308 | 0.3310 | -1.3015 to +0.0399 | -1.7267 to +0.4651 |
| STRUCT ONE | -0.8997 | 0.4346 | -1.7802 to -0.0192 | -2.3385 to +0.5391 |
| TIE EXP | -0.6365 | 0.3350 | -1.3152 to +0.0422 | -1.7455 to +0.4724 |
| TIE ONE | -0.9088 | 0.4396 | -1.7995 to -0.0181 | -2.3641 to +0.5465 |
| STRUCT ONE minus EXP | -0.2689 | 0.2685 | -0.8129 to +0.2751 | -1.1579 to +0.6200 |
| TIE ONE minus EXP | -0.2723 | 0.2716 | -0.8226 to +0.2780 | -1.1715 to +0.6269 |

**2024-25 / all dates**

| Contrast | Estimate | Week-cluster SE | Pointwise 95% | Simultaneous 95% |
|---|---:|---:|---:|---:|
| STRUCT EXP | -0.1279 | 0.3520 | -0.8418 to +0.5860 | -1.2958 to +1.0400 |
| STRUCT ONE | -0.2249 | 0.2650 | -0.7623 to +0.3126 | -1.1041 to +0.6543 |
| TIE EXP | -0.1276 | 0.3570 | -0.8515 to +0.5964 | -1.3119 to +1.0567 |
| TIE ONE | -0.2270 | 0.2692 | -0.7730 to +0.3190 | -1.1202 to +0.6662 |
| STRUCT ONE minus EXP | -0.0970 | 0.1461 | -0.3932 to +0.1993 | -0.5816 to +0.3876 |
| TIE ONE minus EXP | -0.0994 | 0.1480 | -0.3996 to +0.2007 | -0.5905 to +0.3916 |

**2024-25 / other dates**

| Contrast | Estimate | Week-cluster SE | Pointwise 95% | Simultaneous 95% |
|---|---:|---:|---:|---:|
| STRUCT EXP | -0.0188 | 0.3395 | -0.7074 to +0.6698 | -1.1453 to +1.1077 |
| STRUCT ONE | -0.1036 | 0.2709 | -0.6530 to +0.4459 | -1.0024 to +0.7953 |
| TIE EXP | -0.0166 | 0.3443 | -0.7150 to +0.6817 | -1.1591 to +1.1258 |
| TIE ONE | -0.1039 | 0.2754 | -0.6625 to +0.4546 | -1.0176 to +0.8098 |
| STRUCT ONE minus EXP | -0.0848 | 0.1391 | -0.3668 to +0.1972 | -0.5461 to +0.3766 |
| TIE ONE minus EXP | -0.0873 | 0.1409 | -0.3730 to +0.1984 | -0.5546 to +0.3800 |

## Reproduction and decision

[Implementation](../reproduction/nhl-2026-12-04/count_coverage_intervals.py) and [tests](../reproduction/nhl-2026-12-04/test_count_coverage_intervals.py). SQLite 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the pinned 2,080-object registry audit. [Pregame checks](2026-12-29-nhl-prospective-watch.md) cover all five December 30 games. Keep all 21 pairs sealed. Missing dispatch and historical issuance keep v0.1 and dependent discovery blocked. No model, tier, sizing, authorization or daily app change. Next [trace the Adjusted Kelly return convention, required inputs and approval evidence](2026-12-30-nhl-kelly-inputs-protocol.md).

| Output | Rows | SHA-256 |
|---|---:|---|
| [Interval estimates](../reproduction/nhl-2026-12-04/count_coverage_intervals.csv) | 24 | 5d78a4e613ef5e7a8276de578b60df94d3139b03587f6e0f62178d1e39538aae |
| [Week totals and omissions](../reproduction/nhl-2026-12-04/count_coverage_weeks.csv) | 900 | c069c2ef451b6f974b474147d59874b3d69ac51e30c252bb3c46cc8de95f1f17 |

From docs/research/reproduction/nhl-2026-12-04 with private sources and SciPy 1.15.3, these commands passed. Eight focused tests preceded saving the new outputs. Independently recovered each centered week sum from the prior omitted-week estimates, checked all 900 weekly entries and verified each interval endpoint and tail area.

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
python count_market.py --save
python count_market_dates.py --save
python count_market_variance.py --save
python count_market_coverage.py --save
python -m unittest test_count_coverage_intervals -q
python count_coverage_intervals.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 1014 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:17 a.m. Central.
