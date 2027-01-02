# Day-0 season-forward results against the historical market

December 29, 2026, 12:57-1:02 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at d3cdea5e61e75d7732055445ceadae185fb78222, main a49a4a255f3df1a775e8b55cc466081980d8decd. Followed the [predeclared protocol](2026-12-29-nhl-day0-forward-protocol.md) for the October 2026 expanded Day-0 research forecasts.

**No market cleared the three-test threshold.** The home moneyline adjustment slightly worsened log loss in both comparison seasons. Puck line and totals had lower losses on much smaller samples. Both results are too dependent on a few dates and sources to support promotion. Keep current releases, probabilities, daily sheets and original authorizations unchanged.

## Paired results

Each game contributes once per market. Use home ML, home PL and Over conditional on a decisive result. Difference is Day-0 minus archived no-vig market natural log loss. Negative favors Day-0. Intervals are pointwise 95% with Monday-start week clusters. Holm adjusts the three pooled two-sided tests at 5%.

| 2023-24 and 2024-25 pooled | Games / decisive | Dates / weeks | Day-0 | Market | Difference (95% interval) | Raw p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| Moneyline | 2,622 / 2,622 | 360 / 56 | .657828 | .657470 | +.000358 (-.001278 to +.001994) | .6630 | .8958 |
| Puck line | 12 / 12 | 3 / 2 | .821748 | .822847 | -.001099 (-.001784 to -.000414) | .0312 | .0936 |
| Totals | 72 / 67 | 14 / 4 | .685870 | .689617 | -.003747 (-.017439 to +.009945) | .4479 | .8958 |

The nominal PL interval excludes zero but has only one degree of freedom. Both PL and OU are below the protocol's 12-week reliability flag. The comparison measures predictive performance at historical inputs. It cannot establish a betting return or verified availability at a Bovada quote.

| Season ending | ML difference | PL difference | OU difference |
|---|---:|---:|---:|
| 2023, descriptive | -.000846 | -.000741 | +.000735 |
| 2024, development | +.000661 | No sample | -.013346 |
| 2025, earlier master holdout | +.000054 | -.001099 | -.001436 |

[Full metrics](../reproduction/nhl-2026-12-04/day0_forward_metrics.csv) include sample counts, binary Brier scores, bias, logistic calibration intercepts and slopes. Pooled ML Brier was .232998 versus .232798, PL .311676 versus .312157 and OU .246357 versus .248227. Home ML forecasts understated the observed home win rate by 2.00 percentage points versus 1.73 for the market. The pooled ML calibration slope was .926 versus 1.059, where ideal is 1. PL and OU slopes are unstable given sparse coverage.

## What changes with exclusions?

- Removing one week at a time left the pooled ML difference between +.000083 and +.000615. The PL range was -.001422 to -.001070 and the OU range was -.006268 to -.001034. This diagnostic does not overcome the small number of clusters.
- No PL forecast exists for the season ending 2024. Removing eleven formula-dependent PL lines leaves one game. Requiring ML and PL to have the same source and source row leaves zero. All 12 were October 14-23, 2024.
- March 2, 2024 accounts for all 13 totals in that season. Removing this SportsbookReview date reduces the pooled OU advantage to .001436 on 54 decisive games across three weeks. Separately omitting the Buffalo at Pittsburgh 9.5 leaves a difference of -.003818 on 66 decisive games.
- [Evaluation-only exclusions](../reproduction/nhl-2026-12-04/day0_forward_sensitivity.csv) preserve training. The Seattle at Vegas 2021 mixed-source Under remains part of the expanded fit. No prices were filled or replaced.

## Probability checks on the archived research forecasts

The two ML sides were estimated separately. In all 2,622 comparison games the sum differed from one by more than 0.000001. Mean absolute discrepancy was 1.038 percentage points. Sums ranged from 95.088% to 103.902%. Of those games 1,562 were below one and 1,060 above. PL probabilities summed to one and OU conditional sums differed by at most 0.000000103 in the pooled comparisons.

All 40 half-goal totals were assigned a positive push probability despite integer scoring. They sum to 0.748 expected pushes, with zero possible. Historical low and high bands pooled whole and half lines. For example, in training before the 2025 fold, one push at 5 entered the 502-game low band and ten at 7 entered the 451-game high band. Consequently 5.5 and 6.5 inherited these rates. On the 32 whole totals the model expected 3.393 pushes (10.60%) versus five observed (15.63%). The directional comparison uses stored win divided by one minus stored push. No paired normalization or correction was applied.

Across all three folds including descriptive 2023, these issues affect 3,933 ML games and 225 half-goal totals. The later router contains separate coherence and half-line handling. These historical findings do not establish a live defect. [Diagnostics by season](../reproduction/nhl-2026-12-04/day0_forward_diagnostics.csv)

## Verification and chronology

Revisited [Gambling cleanup and modeling handoffs and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Verified [price sources, training roles and editions](2026-12-29-nhl-day0-price-lineage.md) before using the November 17 benchmark's expanded rolling archive. The later production fit used the 2025 data. The historical 2025 forecast generator used only earlier seasons. This is a retrospective comparison on previously studied seasons. No native holdout outcomes entered the analysis.

- Rechecked all 20,470 control sides against the catalog, golden fixture, V13 raw markets, ordered teams, dates, weeks, segment rules and official final scores in the historical schedule. Matched 66 fitted groups and 9,236 side forecasts at stored precision, representing 4,618 game-market pairs. No discrepancies. [Fit counts](../reproduction/nhl-2026-12-04/day0_forward_replay.csv)
- Train on seasons ending 2021 and 2022 initially. For each subsequent test season through 2025 require training dates before all test dates. Use average decisive residual times n/(n+200), clip to [.001, .999], then apply the earlier group's empirical OU push rate. Check six decimal places for offsets and seven for probability components. Retain both sides in verification, one direction in evaluation.
- For paired uncertainty sum centered game differences by week, scale squared cluster sums by G/(G-1) and divide by squared game count. Use t with G-1 degrees of freedom. A second calculation using observed-class log ratios, ISO calendar weeks and the existing paired estimator matched all three differences, intervals and p-values. No interval for a single week.
- The [replay and estimator](../reproduction/nhl-2026-12-04/day0_forward.py) pin the [benchmark and rolling archive](2026-12-19-nhl-day0-2025-fold-coverage.md), predictions 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741, schedule 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8 and protocol b55f55b5d8770c1278e1f11d05cb79f5de8604bb31ee600a0e4c6a938d96d806. An auxiliary line breakdown initially missed the V13 byte-order mark. Reading UTF-8 with signature fixed that query. The main replay already handled it.

Run in docs/research/reproduction/nhl-2026-12-04 with the original private inputs.

```python
from pathlib import Path
from day0_forward import inputs, replay, render
root = Path.home() / 'Documents/ChatGPT/Gambling/outputs'
counts, sample = replay(*inputs(Path('C:/Github/Sports-Betting/data/gambling.sqlite'),
                               Path.home()/'Downloads', root/'NHL_RESEARCH_20261205_RECOVERED'))
for name, body in render(counts, sample).items():
    assert Path(name).read_text(encoding='utf8') == body
```

All four reports reproduced. LF SHA-256 values in replay, metrics, diagnostics and sensitivity order.

```text
a7bf641367aa95988d1ef6a89704d4dcd0dcacb233d0726c0b3313b5d28b11d2
faaf440e3c2428ba34b3a9a386a47e819af1c9ac5fe20d5dec39db647fa952c7
bad0bffa16c1a41cee3cb0f13781a97c056de82abf83ae933196b093fa13fd70
129379a92cb2cb3f1a4c42265b38973b56ad884e7d49921c9afc320e26048e37
```

[Tests](../reproduction/nhl-2026-12-04/test_day0_forward.py) cover training cutoffs, score orientation, rounding, clustering, separation and push handling. Both commands passed at the PR root, 80 and 34 tests respectively.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next compare [the shorter and expanded training windows](2026-12-29-nhl-day0-training-window-protocol.md) with identical evaluation games. Continue the [native watch](2026-12-29-nhl-prospective-watch.md). Original v0.1 definitions, conventions, dispatch and dated forecast issuance remain unresolved. No dependent discovery, promotion, tier, sizing, cash or daily application changes.
