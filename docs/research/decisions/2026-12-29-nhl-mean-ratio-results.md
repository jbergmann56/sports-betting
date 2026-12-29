# Last season’s scoring error did not transfer consistently

December 29, 2026 · Started 8:59 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 380e6b15763f2268e75891f42548a2326e5355c7 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Retain Day-0.** The prior-season adjustment cut average overprediction from 0.136 to 0.109 goals. It made 2023–24 worse and 2024–25 better. At the exact Bovada lines it increased both three-way and conditional log loss. No comparison survived multiple-testing correction. No promotion, production probability, tier, Kelly, application or wager changes. No cash P&L estimated.

## Scope and chronology

[Protocol](2026-12-29-nhl-mean-ratio-protocol.md) SHA-256 0e014722cf7f0a4b73b357d99f1631d484f3801d9704a2544d49a3607d73d8f7. The [earlier distribution analysis](2026-12-29-nhl-regulation-shape-results.md) motivated this exploratory test. The [training sources](2026-12-29-nhl-original-training-sources.md) label the season ending 2025 as a historical holdout. It has already been examined. Prospective results remain sealed.

Verified 4,198 official results from both clubs, the expanding forecast series d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d and the [offset parent](2026-12-29-nhl-tie-offset-results.md) forecast and price files. For each season, multiply each expanding forecast mean by the previous season's total actual goals divided by its total original predictions. NHL-COUNT-MEAN-RATIO-v1 retains the same conditional tie rule and Poisson regulation distribution as NHL-COUNT-TIE-OFFSET-v1. Unit scaling reproduces the parent within 1e−12.

[Training records](../reproduction/nhl-2026-12-04/mean_ratio_fits.csv). Each training season has 1,400 games including playoffs. The final training game ended before any target game or quote. No target-season calibration or price inputs.

| Forecast season | Prior cutoff UTC | Actual prior goals | Forecast prior goals | Multiplier |
|---|---|---:|---:|---:|
| 2023–24 | Jun 14, 2023 02:56 | 8,896 | 8,819.31 | 1.008696 |
| 2024–25 | Jun 25, 2024 02:54 | 8,672 | 8,824.10 | 0.982763 |

[Game forecasts](../reproduction/nhl-2026-12-04/mean_ratio_forecasts.csv) · [Season and phase scores](../reproduction/nhl-2026-12-04/mean_ratio_schedule.csv)

| Period | Games | Actual mean | Parent | Adjusted | Parent count loss | Adjusted count loss |
|---|---:|---:|---:|---:|---:|---:|
| 2023–24 | 1,400 | 6.194 | 6.303 | 6.358 | 2.17799 | 2.17915 |
| 2024–25 | 1,398 | 6.089 | 6.252 | 6.144 | 2.20409 | 2.20235 |
| Pooled | 2,798 | 6.142 | 6.277 | 6.251 | 2.19103 | 2.19074 |

The correction moved Over 6.5 from 46.80% to 46.37%, still above 44.03% observed. It predicted 9.78% exactly six and 20.10% exactly seven against 11.51% and 19.37% observed. The mean remained 0.101 high in 2,624 regular-season games and 0.232 high in 174 playoff games. Subgroups are descriptive.

## Market comparison

[Quote and forecast pairs](../reproduction/nhl-2026-12-04/mean_ratio_quotes.csv) · [Scores and calibration](../reproduction/nhl-2026-12-04/mean_ratio_market.csv) · [Market bands](../reproduction/nhl-2026-12-04/mean_ratio_reliability.csv)

Kept the inherited 163 historical Bovada totals. Seven pushes enter three-way scoring only. Forecast issuance at capture is unverified. Both models expected about 7.73 pushes. On 156 decisions, observed Over was 49.36%, market 50.12%, parent 50.45% and adjusted 49.84%. The adjusted average moved closer but individual forecasts scored worse. Conditional log loss was 0.69898 against 0.69463 for the parent and 0.69526 for the normalized market. The fitted calibration slope changed from +0.326 to −0.258. The highest market band had only 40 decisions and 42.5% Overs versus 52.14% predicted.

[Paired tests](../reproduction/nhl-2026-12-04/mean_ratio_tests.csv). One row per game. Negative change favors adjustment. Monday calendar weeks, merging shared-response blocks in market tests, with pointwise 95% cluster t intervals. Two-sided Holm correction covers these seven tests only.

| Loss versus parent unless indicated | Blocks | Change | 95% interval | Holm p |
|---|---:|---:|---:|---:|
| Squared goal error | 75 | −0.004411 | −0.021200 to +0.012378 | 1.000 |
| Final count | 75 | −0.000291 | −0.001663 to +0.001082 | 1.000 |
| Tie Brier | 75 | −0.000027 | −0.000061 to +0.000006 | 0.550 |
| Over 6.5 Brier | 75 | −0.000211 | −0.000846 to +0.000424 | 1.000 |
| Posted three-way | 19 | +0.004154 | +0.000690 to +0.007619 | 0.150 |
| Conditional | 19 | +0.004350 | +0.000660 to +0.008040 | 0.150 |
| Conditional versus market | 19 | +0.003720 | −0.009134 to +0.016574 | 1.000 |

The loss increase versus the parent remained positive after dropping each market block in turn. Against the market, the omission range was −0.000375 to +0.006849. This comparison gives no basis for using the ratio in production.

## Verification and next step

[Earlier quote audit](2026-12-29-nhl-early-boards.md) obtained fresh receipts for four archived responses and validated 20 games. No eligible v0.1 forecasts. The dated rule payload, boundary and missing-history conventions, dispatch and time-matched forecasts remain missing. Keep replay and discovery blocked. Next check prior league-wide inputs on the three complete 2021–22 dates and distinguish training drift from differences in the posted-line sample. [Prospective watch](2026-12-29-nhl-prospective-watch.md) remains 11/11 today.

Ran [python mean_ratio.py](../reproduction/nhl-2026-12-04/mean_ratio.py) twice from the reproduction folder using the parent study's original private archives and receipts. Seven outputs matched exactly. Forecast SHA-256 89d8a228105e0ff642c24fbd72b81da787551f724094074773366a993e98298d, quote SHA-256 e0309bd3235b8631bedc0f9dc70a444f9dfd9ac2c388a3228ae5dd253797c757. [Eight focused checks](../reproduction/nhl-2026-12-04/test_mean_ratio.py) passed with `python -m unittest test_mean_ratio -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 420 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:10 a.m. Central.
