# V13 Grand Salami home-margin bias and shared errors

December 29, 2026, 1:39-1:46 a.m. Central including the [historical clock audit](2026-12-29-nhl-club-clock.md). [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base a94df8095c7f0a82086d33a28ddf4ce128b1ec35, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Retain the frozen model.** Home teams outscored the V13 expectation by 0.739 goals per date. The point estimate remained positive after removing any one week, but the weekly uncertainty interval includes zero. There is insufficient evidence to shift the mean, narrow the distribution or use a dependence adjustment in sizing.

## Findings

Followed the [three-test protocol](2026-12-29-nhl-gs-dependence-protocol.md). One observation per date, equal date weights. Errors are official home-minus-away margin minus predicted margin. V is the sum of the constituent game variances. The relative squared error is the squared sum of errors divided by V. Its benchmark is one. The other two tests use zero as their benchmark. [Test results](../reproduction/nhl-2026-12-04/gs_v13_dependence_tests.csv).

| V13 test | Mean | 95% interval | Omit one week range | Raw p | Holm p |
|---|---:|---|---|---:|---:|
| Home margin error, goals | +0.7388 | -0.1793 to +1.6569 | +0.5519 to +0.8651 | .1103 | .3178 |
| Relative squared error minus one | -0.1448 | -0.3224 to +0.0328 | -0.1845 to -0.1165 | .1059 | .3178 |
| Cross-game contribution | -0.0722 | -0.2454 to +0.1011 | -0.1054 to -0.0448 | .4003 | .4003 |

The [178-date decomposition](../reproduction/nhl-2026-12-04/gs_v13_dependence_dates.csv) covers 5,563 unordered pairs of games. Nine single-game dates contribute zero cross-game terms. Every constituent mean and variance sum matched the convolved aggregate. The sum of individual squared errors divided by V averaged 0.9274. The cross-game term lowered this by 0.0722 to 0.8552. This is consistent with less aggregate error than the model variance predicts, with substantial uncertainty. The cross term also reflects shared mean errors. It cannot identify true correlation.

| Descriptive comparison | Mean forecast | Home margin error | Mean V | Individual | Cross-game | Relative squared error |
|---|---:|---:|---:|---:|---:|---:|
| Reconstructed V13 | 1.6207 | +0.7388 | 48.3039 | .9274 | -.0722 | .8552 |
| Pooled histogram | 1.5017 | +0.8578 | 51.6017 | .9333 | -.1070 | .8263 |

[Full comparison](../reproduction/nhl-2026-12-04/gs_v13_dependence_summary.csv). Relative errors use each model's own variance. They measure agreement with one. The [primary distribution scores](2026-12-29-nhl-gs-margin-results.md) provide the direct model comparison. No additional pooled or subgroup tests.

## Data and method

Reopened the three [original cleanup, progress and modeling threads](2026-12-29-nhl-original-training-sources.md). Replayed both clubs' schedules, all 3,936 original master rows in scope, 3,933 selected historical ML observations, 178 daily forecasts and three primary tests. All previous CSVs reproduced. SHA-256 for the V13 input is ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12. [Original input hashes and exceptions](2026-12-29-nhl-gs-margin-results.md) remain in force. This protocol's SHA-256 is 46672cd0a350bd4f7b7f525a2e35b802f12a75e8db42b18ad434d73d1bbfa32a.

Fit the unchanged five-bin histograms on 2,621 eligible regular games from October 7, 2022 to April 18, 2024. Three missing ML games remain excluded. The February 26, 2023 source-start discrepancy remains flagged. Evaluated every regular game from October 4, 2024 through April 17, 2025, 1,312 games over 178 dates. Included overtime and official shootout goals. No playoff games, timing substitutes or refits. The October 7 direct SportsbookReview inputs lack verified first-start availability. The newly checked Bovada records are separate and did not enter these estimates.

This exploratory study reuses the previously examined historical holdout. Cluster the sums of centered date-level statistics by 28 Monday-start calendar weeks, apply 28/27 variance correction and report pointwise two-sided t intervals with 27 degrees of freedom. Holm controls the three tests in this follow-up. Omitting a week is a sensitivity check. Prospective outcomes remain sealed. No frozen v0.1 replay, dependent discovery, tier, probability, cash, staking or application changes.

## Verification

[Calculations](../reproduction/nhl-2026-12-04/gs_v13_dependence.py) and [six tests](../reproduction/nhl-2026-12-04/test_gs_v13_dependence.py). Independently checked raw clipped first and second moments, twice the sum of pair products, the week membership matrix, intercept-only least squares, omitted weeks and Holm adjustment. Date quantities agreed within 1e-10 and inference within 1e-12. The initial optional statsmodels import was unavailable. The [saved verification](../reproduction/nhl-2026-12-04/gs_v13_dependence_check.py) uses NumPy and SciPy. A missing datetime import in the supplemental SQL check was corrected before saving any clock results. Reproduced all six outputs. From docs/research/reproduction/nhl-2026-12-04, then from the repository root for unittest discovery, respectively.

```text
python gs_v13_dependence_check.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

119 reproduction tests and 34 scoped research tests passed. LF SHA-256 for dates, summary and tests respectively.

```text
8a55b8f516400a7ea7976446ef075cc58df37498cd373483b6b154fefa3d6800
e106bdc9e16cc4ff689549a05f93199bfec3808885f2f7d776ffd2c2a23f9677
92554c4e5f2609e767957594333c39938e2cc065e4605be03d80911d07526a0b
```

Next, [measure sensitivity to archived pre-first-start Bovada inputs](2026-12-29-nhl-gs-bovada-protocol.md) on the 13 eligible dates. [Current native watch](2026-12-29-nhl-prospective-watch.md).
