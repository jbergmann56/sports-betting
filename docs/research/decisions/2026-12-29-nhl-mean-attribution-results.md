# Why the scoring adjustment looks worse at archived totals

December 29, 2026 · Started 9:10 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 44c006fd1b351934f2d1933b9f0228c41c2446c8 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**The difference appears mainly when restricting the schedule to games with eligible archived quotes.** Holding the threshold at 6.5, the prior-season adjustment slightly improved log loss across all 2,798 games and worsened it across the 163 selected games. Moving to actual posted lines accounts for a smaller part of the change. This finding describes the historical sample. It does not demonstrate a market edge or justify changing Day-0.

## Fixed comparison

Revisited the [original training sources](2026-12-29-nhl-original-training-sources.md). Reproduced the [prior study](2026-12-29-nhl-mean-ratio-results.md) from its pinned archives, official results and two-sided Bovada quotes. The [attribution design](2026-12-29-nhl-mean-attribution-protocol.md), SHA-256 964f6b3f79123075b6a5380add4b8a5c9498e7263b09317cb0befc2320e37d8c, was fixed after seeing those aggregate results and before this decomposition. Exploratory only. The 2024–25 holdout was previously examined. No prospective outcomes accessed.

Each change is NHL-COUNT-MEAN-RATIO-v1 minus NHL-COUNT-TIE-OFFSET-v1. **Lower loss is better.** Both use expanding forecasts. The added correction used only 1,400 preceding-season games for each test season. Original training cutoffs June 14, 2023 at 02:56 UTC and June 25, 2024 at 02:54 UTC. No market data in the calibration. The fixed 6.5 outcome is an evaluation target, with no assumption that the book offered it.

[Game contributions](../reproduction/nhl-2026-12-04/mean_attribution_games.csv) · [Schedule results](../reproduction/nhl-2026-12-04/mean_attribution_schedule.csv) · [Step-by-step comparison](../reproduction/nhl-2026-12-04/mean_attribution_bridge.csv)

| Comparison | Games | Change in log loss | Difference from previous step |
|---|---:|---:|---:|
| All games at 6.5 | 2,798 | −0.000427 | — |
| Selected games at 6.5 | 163 | +0.003197 | +0.003624 |
| Remove seven posted pushes, still at 6.5 | 156 | +0.003755 | +0.000558 |
| Actual posted line, conditional on no push | 156 | +0.004350 | +0.000595 |

In this order, sample restriction accounts for 75.9% of the total change. This accounting depends on the step order. The adjusted model also lost 0.003720 relative to the no-vig market on decisions. The earlier interval against market spanned −0.009134 to +0.016574. No fresh test of that comparison was performed.

## Why the correction went the wrong way

| Season | Selected games | Parent forecast minus observed goals | Added adjustment | Other games’ parent error |
|---|---:|---:|---:|---:|
| 2023–24 | 73 | +0.552 | +0.055 | +0.084 |
| 2024–25 | 90 | −0.207 | −0.108 | +0.189 |

The first season’s adjustment raised forecasts that were already high in the selected sample. The second lowered forecasts that were already low there. The two errors partially canceled when pooled. Across selected games, the change in squared error equals twice the product of original error and forecast shift, averaged over games (+0.05151), plus the mean squared shift (+0.00773), yielding +0.05924. For the remaining 2,635 games those terms sum to −0.00835.

[Posted-line breakdown](../reproduction/nhl-2026-12-04/mean_attribution_prices.csv). The 77 Overs contributed +0.007961, 79 Unders −0.003789 and seven pushes −0.000018 to the overall three-way loss change of +0.004154. By line, the largest contribution was +0.004307 from 68 games at six. Outcome and line breakdowns describe this sample only. No segment or direction was selected.

## Same-week comparisons

Compare the change in loss on selected games with the change on other games in the same Monday calendar week. Each selected game carries equal weight. Average the other games within its week. All 163 selected games have controls, totaling 513 distinct other games in 19 weeks. Weeks sharing a response are linked, leaving 19 independent units for the cluster calculation. Repeated weights do not create additional blocks. Pointwise 95% cluster t intervals and Holm adjustment for four two-sided contrasts in this study.

[Week records](../reproduction/nhl-2026-12-04/mean_attribution_weeks.csv) · [Tests and omission ranges](../reproduction/nhl-2026-12-04/mean_attribution_tests.csv)

| Loss | Selected change | Other change, weighted | Difference | 95% interval | Holm p |
|---|---:|---:|---:|---:|---:|
| Squared error | +0.05924 | −0.01939 | +0.07864 | +0.02866 to +0.12862 | 0.0157 |
| Exact count | +0.005026 | −0.001480 | +0.006506 | +0.002231 to +0.010782 | 0.0157 |
| Over 6.5 Brier | +0.001586 | −0.000633 | +0.002218 | +0.000472 to +0.003965 | 0.0309 |
| Over 6.5 log loss | +0.003197 | −0.001284 | +0.004482 | +0.000961 to +0.008002 | 0.0309 |

The four contrasts stayed positive when omitting each week in turn. They concern the difference in adjustment performance across samples. They do not overturn the previous finding of no reliable improvement over market. The same historical data motivated the question. The correction covers this family only.

## Additional checks after inspecting the results

- [Coverage](../reproduction/nhl-2026-12-04/mean_attribution_coverage.csv). The change at 6.5 was +0.002988 across all 197 archived games and +0.001985 for the 34 outside the timing screen. These latter games contribute only to the retrospective schedule check. No price comparison used them.
- [Sensitivity](../reproduction/nhl-2026-12-04/mean_attribution_sensitivity.csv). Removing the timing exclusions from the control pool gave a weekly contrast of +0.004630. Dropping every game involving a single club in turn gave +0.003541 to +0.005876 across 32 omissions, treating Arizona and Utah together for that check. Both seasons had a positive contrast but just ten and nine weeks. Same-day comparisons covered only 37 selected and 39 other games on nine dates. Their fixed log-loss contrast was +0.001073. Squared and exact count differences reversed sign in that small subset.
- [Date accounting](../reproduction/nhl-2026-12-04/mean_attribution_dates.csv). Use the full date average, including selected games, as an intermediate reference for each selected game. Of +0.004482 in the weekly log-loss contrast, +0.004326 is the difference between those date averages and the weekly control means, and +0.000156 is the remaining within-date difference. On 21 of 30 dates all games were selected so the within-date part is zero by construction. This identity cannot establish why these dates were captured.

## Decision and reproduction

Continue to report schedule-wide and posted-line studies separately. Next compare the date coverage across the three target seasons with the original collection times and check whether complete-date requirements change the inference. [Earlier board timing](2026-12-29-nhl-earlier-league.md) flags five games with unavailable strength inputs. Keep v0.1 and dependent discovery blocked pending original rules, boundary and missing-history handling, dispatch and issued forecasts. No new segment, probability, sizing, authorization, betsheet or cash P&L change. [Pregame status](2026-12-29-nhl-prospective-watch.md) remains 11/11 today.

Ran [python mean_attribution.py](../reproduction/nhl-2026-12-04/mean_attribution.py) twice with the final diagnostics and the original private caches. Nine outputs repeated by hash. Game ledger SHA-256 20439f33e97073f3e086978f983088cdbd85cc54b36f3aa6d7bf427db45e00d6. Test ledger 92b85dfc3bf2f0298a12c966876cca299bb52be55517db00d81bd127c20c068b. [Eight focused checks](../reproduction/nhl-2026-12-04/test_mean_attribution.py) passed with `python -m unittest test_mean_attribution -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 428 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:18 a.m. Central.
