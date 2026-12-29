# Regulation ties improved, with no reliable edge at the posted total

December 29, 2026 from 8:40:53 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 49395eb8fce37ca1242873977aae22a887b1686f. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md) · [October formula recovery](2026-12-29-nhl-october-expected.md).

**The calibrated model predicted 20.41% regulation ties versus 20.69% observed. The parent predicted 16.51%.** Only the tie Brier improvement survived correction across six comparisons. Exact count and Over 6.5 scores worsened slightly. No change to Day-0, production probabilities, tiers, sizing or the daily betsheet.

## How the forecasts were made

Revisited the [original training sources](2026-12-29-nhl-original-training-sources.md). The [fixed protocol](2026-12-29-nhl-tie-offset-protocol.md) was recorded before fitting after earlier results were known. SHA-256 3d62c9132a9b37a6bccaeacc32fe0d42932f4605313763a93597da2fc9cd4a9a. This exploratory season-forward study uses the original historical development and previously inspected 2024–25 holdout. No live holdout outcomes accessed.

Verified both clubs' dates, scores and finish types on 4,198 games. Reproduced NHL-COUNT-TIE-EXP-v1 with the expanding structural means, SHA-256 d12a5aadd7b451a8dadeca47fa6d97f493a6b71735d5a48b52ac8e8e6cab345d. For completed games in the **preceding** season only, subtract one from the final total when regulation was tied. At positive even regulation totals, estimate one offset to the conditional tie log odds. A zero total is always tied. An odd regulation total cannot be tied. These forced cases do not enter estimation.

[Fit ledger](../reproduction/nhl-2026-12-04/tie_offset_fits.csv) for research version NHL-COUNT-TIE-OFFSET-v1

| Training season | All games | Positive even regulation totals | Tied among those | Log odds offset | Forecast season |
|---|---:|---:|---:|---:|---|
| 2022–23 | 1,400 | 759 | 321 | +0.42236 | 2023–24 |
| 2023–24 | 1,400 | 727 | 285 | +0.25844 | 2024–25 |

At prediction, integrate over every possible regulation total through 80 and transfer each tied score to the next odd count. Solve for the regulation rate that preserves the parent's expected final goals. No target result enters the calculation. Normalization and mean errors were below 1e−10 and omitted mass and first moment below 1e−12. Zero offset reproduced the parent.

## Full schedules

[Forecasts](../reproduction/nhl-2026-12-04/tie_offset_forecasts.csv) · [Season and phase metrics](../reproduction/nhl-2026-12-04/tie_offset_schedule.csv)

| Group | Games | Actual ties | Parent | Adjusted |
|---|---:|---:|---:|---:|
| 2023–24 | 1,400 | 20.57% | 16.47% | 21.34% |
| 2024–25 | 1,398 | 20.82% | 16.54% | 19.47% |
| Regular seasons | 2,624 | 20.69% | 16.50% | 20.40% |
| Playoffs | 174 | 20.69% | 16.59% | 20.50% |

There were 579 ties in 2,798 games. Brier fell from 0.16582 to 0.16419. But six goals occurred 11.51% of the time against 11.02% predicted by the parent and 9.78% by the adjustment. Seven occurred 19.37% against 19.01% and 20.17%. The adjustment moved too much mass away from six. Over 6.5 occurred 44.03% against 46.18% and 46.80%. The early-season underprediction did not generalize to the full schedule.

## Archived market comparison

Rechecked 1,308 sides across 218 games, original team and league timing screens and the last prior-season official game report before each included capture. The [original selection](2026-12-29-nhl-count-tie-market-results.md) excludes 43 games with pending inputs and 12 season-ending 2023 games outside this comparison. [Retained 163 quotes](../reproduction/nhl-2026-12-04/tie_offset_quotes.csv) from 27 responses captured November 28, 2023 to May 31, 2025 UTC. Seven pushes leave 156 decisions. No issued forecast is inferred from the retrospective pairing.

| Conditional Over | Forecast | Brier | Log loss |
|---|---:|---:|---:|
| Bovada proportional no-vig | 50.12% | 0.25105 | 0.69526 |
| Parent | 50.35% | 0.25077 | 0.69473 |
| Adjusted | 50.45% | 0.25073 | 0.69463 |

[Market detail](../reproduction/nhl-2026-12-04/tie_offset_market.csv) shows a 49.36% actual Over rate. Expected pushes fell from 8.46 to 7.72. [Market bands](../reproduction/nhl-2026-12-04/tie_offset_reliability.csv) show the candidate still overpredicts in the highest band, 52.39% versus 42.50% across 40 decisions.

## Uncertainty and decision

[Six paired tests](../reproduction/nhl-2026-12-04/tie_offset_tests.csv), candidate minus comparator, with negative differences favoring the candidate. One observation per game, Monday-based weekly blocks, joining market weeks with shared response hashes. Intervals are individual 95% cluster t intervals. Holm applies to the six two-sided tests.

| Score | Blocks | Difference | Interval | Holm p |
|---|---:|---:|---:|---:|
| Regulation tie Brier vs parent | 75 | −0.001637 | −0.002648 to −0.000625 | 0.0113 |
| Exact goals log loss vs parent | 75 | +0.002298 | −0.000566 to +0.005162 | 0.4564 |
| Over 6.5 Brier vs parent | 75 | +0.000284 | +0.000049 to +0.000518 | 0.0914 |
| Over, Under and push log loss vs parent | 19 | −0.000674 | −0.005500 to +0.004153 | 1.0000 |
| Conditional log loss vs parent | 19 | −0.000097 | −0.002183 to +0.001988 | 1.0000 |
| Conditional log loss vs market | 19 | −0.000631 | −0.013942 to +0.012681 | 1.0000 |

Omitting any one block preserved the tie improvement. The market comparison changed sign depending on the omitted block. The historical sample has been revisited and the correction covers this run only. Keep the offset as a tie research candidate. Next examine the regulation count distribution separately from tie conversion. No cash P&L, wagers, promotion, registry replay or segment discovery.

## Verification

Ran [python tie_offset.py](../reproduction/nhl-2026-12-04/tie_offset.py) twice from the reproduction folder. Requires the original local Gambling archives and response caches, including NHL_ADAPTIVE_ARCHIVE_20261229T131617Z and NHL_V2_PRIOR_20261229T125830Z. Seven ledgers reproduced by hash. Forecast SHA-256 0f2f6d0942a2b6d1ae6fd6e5abf664f4a1a8c740c1a58d5873b65126b41138e7. Market SHA-256 6f8ff4bed18945c6732d804cfc3035a8530b9aead42a72aafc547b310ed43317. [Eight focused tests](../reproduction/nhl-2026-12-04/test_tie_offset.py) passed using `python -m unittest test_tie_offset -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 403 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:49 a.m. Central.
