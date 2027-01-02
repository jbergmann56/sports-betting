# NHL tied regulation scores at archived Bovada totals

December 29, 2026, 3:08–3:14 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base e645cd3e9503dee1fa803d81b403af802a66477c, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The improvement in exact final counts did not translate into a reliable advantage over Bovada at the posted thresholds.** On 156 decisive games the expanding tie variant had a log loss of 0.69473 versus 0.69526 for the market. The difference was −0.00053 with a 95% interval from −0.01584 to +0.01477. Removing a single week could reverse the ordering. No model promotion.

## Cohort and timing

Used the [prespecified comparison](2026-12-29-nhl-count-tie-market-protocol.md) without changing the tie rule, rates, inputs or selected editions. Revisited the [Gambling cleanup and progress chats, and archived NHL Model](2026-12-29-nhl-original-training-sources.md). V13 development includes season ends 2023 and 2024. The historical 2025 holdout had already been inspected. These results are exploratory and do not use live outcomes. Original Poisson fits use season ends from 2022 to the preceding season (EXP) or preceding season only (ONE). Both tie variants preserve each mean, using equal independent team scoring rates in regulation and adding one goal to tied scores.

Reverified all 1,308 sides from 35 retained responses on 218 physical games, both teams' official records, the original clock and feature checks, six training memberships and parameters, and all [parent](../reproduction/nhl-2026-12-04/count_forward_predictions.csv) and [tie-adjusted](../reproduction/nhl-2026-12-04/count_tie_predictions.csv) files against their hashes. No proxy prices. Whole-slate dates use the first scheduled game cutoff, partial dates each game's start. The [provenance ledger](2026-12-29-nhl-selected-market-provenance.md) records market and outcome IDs and each response's capture and retrieval times. Information availability cannot establish actual historical forecast issuance.

**Correction to the [earlier table](2026-12-29-nhl-count-forward-results.md).** The 2024–25 starting counts were 91 complete-date boards and 13 partial-date boards. The earlier text said 92 and 12. The immutable source rows and 78 and 12 eligible games were correct throughout. The [recomputed flow](../reproduction/nhl-2026-12-04/count_tie_market_flow.csv) checks both counts directly. Forty-three excluded games across seasons had pending team results (7), league results (31) or both (5). The same 175 games from October 20, 2022 to June 4, 2025 remain. All 12 season-end 2023 games are descriptive.

## Market comparison

The primary set covered 163 games on 30 dates in season ends 2024 and 2025. Seven pushes leave 156 decisive observations. Actual Over frequency was 49.36%. The market estimate uses proportional no-vig probabilities from the matched prices. Binary scoring is conditional on no push. Three-way log loss scores the actual Over, Under or Push across all 163. The posted two-way prices do not identify push probability.

| Method | Mean Over | Brier | Binary log loss | Calibration intercept | Slope | Three-way log loss |
|---|---:|---:|---:|---:|---:|---:|
| Market | 50.12% | 0.25105 | 0.69526 | −0.022 | −0.739 | — |
| Expanding | 50.14% | 0.25138 | 0.69602 | −0.027 | 0.315 | 0.81545 |
| Expanding with ties | 50.35% | 0.25077 | 0.69473 | −0.030 | 0.332 | 0.80585 |
| Prior season | 49.72% | 0.25231 | 0.69791 | −0.024 | 0.170 | 0.81738 |
| Prior season with ties | 49.93% | 0.25176 | 0.69673 | −0.025 | 0.072 | 0.80781 |

[Paired tests](../reproduction/nhl-2026-12-04/count_tie_market_tests.csv) use the adjusted method minus the named comparator. Lower is better. Each physical game enters once. The 19 Monday weeks preserve intact dates, with game-weighted means, 19/18 variance correction, pointwise t intervals on 18 degrees of freedom and one Holm family of six tests. All six adjusted p-values were 1.000.

| Comparison | Difference | 95% interval | Omit one week range |
|---|---:|---:|---:|
| Expanding binary vs parent | −0.00128 | −0.00825 to +0.00568 | −0.00222 to +0.00127 |
| Expanding binary vs market | −0.00053 | −0.01584 to +0.01477 | −0.00598 to +0.00241 |
| Expanding three-way vs parent | −0.00960 | −0.02613 to +0.00693 | −0.01476 to −0.00713 |
| Prior-season binary vs parent | −0.00118 | −0.00813 to +0.00578 | −0.00215 to +0.00138 |
| Prior-season binary vs market | +0.00147 | −0.01360 to +0.01654 | −0.00356 to +0.00467 |
| Prior-season three-way vs parent | −0.00957 | −0.02605 to +0.00690 | −0.01471 to −0.00711 |

[Push counts](../reproduction/nhl-2026-12-04/count_tie_market_pushes.csv) clarify the three-way change. At six, 6 of 68 pushed. The expanding forecast went from 10.86 expected pushes to 7.50. At seven, 1 of 5 pushed, versus 0.72 before and 0.96 after. The latter sample is particularly small. On whole lines the adjusted expanding binary loss worsened from 0.69210 to 0.69272. On half lines it improved from 0.69888 to 0.69621, still behind market 0.69471.

[Full metrics](../reproduction/nhl-2026-12-04/count_tie_market_metrics.csv) show the expanding adjustment just ahead of market on complete dates (0.69506 vs 0.69655, 128 decisive games) and behind on partial dates (0.69322 vs 0.68940, 28). Season-end 2024 and 2025 results were 0.69982 and 0.69070 versus 0.70021 and 0.69134. The separate seasons and partial dates have fewer than twelve weeks and are fragile. The [market bands](../reproduction/nhl-2026-12-04/count_tie_market_bins.csv) below 48%, 48% to below 52% and 52% or more contained 36, 80 and 40 games. Actual minus market was +2.58, +2.47 and −10.24 percentage points. The adjusted expanding differences were +0.49, +0.39 and −0.33 points, respectively. These are diagnostics with no tier assignments.

## Decision and reproduction

No change to frozen probabilities, original approvals, sizing, application or model authority. No EV or P&L inference. Keep v0.1 and dependent discovery blocked. The [prospective holdout](2026-12-29-nhl-prospective-watch.md) remains sealed. Next, extend the provenance audit to the nonselected archive editions, preserving separate capture clocks and counting physical games only once.

Run [count_tie_market.py](../reproduction/nhl-2026-12-04/count_tie_market.py) with the private Gambling/outputs folder as the sole argument. Two runs reproduced all six outputs identically. [Game predictions](../reproduction/nhl-2026-12-04/count_tie_market_predictions.csv) SHA-256 3fa98901c2170d6abf0780aab03d1aa43176da7ac05fd0a2ed0f7c04178b85ba. [Independent checks](../reproduction/nhl-2026-12-04/test_count_tie_market.py) passed three tests via `python -m unittest test_count_tie_market -v`. They rederive probabilities from separate team scores, decimal prices, official finals and an independent week covariance calculation.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 183 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures.
