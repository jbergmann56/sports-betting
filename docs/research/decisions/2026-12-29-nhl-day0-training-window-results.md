# Did two more seasons improve Day-0 forecasts?

December 29, 2026, 1:04-1:08 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 9e5a80c372d9bbea7121fc8265919c154a2009c3, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep the current training policy.** The expanded history had slightly lower pooled loss for all three markets. None of the three improvements was reliable. One disputed total reversed the direction of the totals comparison. Both moneyline fits trailed the historical market.

## Paired comparison

Followed the [training window protocol](2026-12-29-nhl-day0-training-window-protocol.md). Match the original October 25 shorter fit and the October expanded research fit across 2,622 physical games and 2,706 game-market pairs. Use home for ML and PL and Over for OU. Five totals pushes are excluded from directional loss. Each game counts once per market. Negative differences favor expanded training.

| Test market | Decisive / weeks | Short log loss | Expanded | Market | Expanded minus short (95% interval) | Raw p | Holm p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML | 2,622 / 56 | .657980 | .657828 | .657470 | -.000152 (-.001151 to +.000847) | .7615 | 1.000 |
| PL | 12 / 2 | .822743 | .821748 | .822847 | -.000995 (-.019498 to +.017507) | .6183 | 1.000 |
| OU | 67 / 4 | .686342 | .685870 | .689617 | -.000471 (-.012352 to +.011410) | .9076 | 1.000 |

| Season ending | ML games / difference | PL games / difference | OU decisive / difference |
|---|---:|---:|---:|
| 2024 | 1,310 / -.000153 | No observations | 13 / +.000773 |
| 2025 | 1,312 / -.000152 | 12 / -.000995 | 54 / -.000771 |

Use stored win divided by one minus stored push against the same archived no-vig market. For each paired natural log loss difference, sum centered observations within Monday-start calendar weeks, apply G/(G-1) to the variance and use t with G-1 degrees of freedom. Intervals are pointwise. Holm covers the three pooled tests at 5%. PL and OU fall below the 12-week reliability threshold. The single date in 2024 OU has no estimable interval. [Paired results and week checks](../reproduction/nhl-2026-12-04/day0_window_paired.csv)

### What drives the differences?

- **ML.** Expanded training reduced average underprediction of home wins from 2.62 to 2.00 percentage points. The market underpredicted by 1.73 points. The calibration slope moved from .981 to .926 versus 1.059 for the market. The paired difference ranged from -.000349 to +.000016 when omitting each week. Only removing the week starting October 9, 2023 reversed its sign.
- **PL.** Only three dates contributed. Omitting each week left differences from -.009733 to -.000201. Removing eleven formula-dependent lines leaves just one game. Requiring PL and ML to share a source and row leaves none.
- **OU.** All 13 games in the earlier season came from March 2, 2024. Omitting that single SportsbookReview date leaves -.000771. Separately excluding Buffalo at Pittsburgh on October 16, 2024 changes the pooled result to +.000322 across 66 decisive games. That game's raw 9.5 line contributed -.052791 by itself. The raw line remains unchanged. The week omission range was -.003737 to +.002624. Only omitting the week of October 14, 2024 reversed the sign.

The [source exclusions](../reproduction/nhl-2026-12-04/day0_window_sensitivity.csv) affect evaluation only. Pooled Brier scores for short / expanded / market were .233063 / .232998 / .232798 for ML, .312122 / .311676 / .312157 for PL, and .246580 / .246357 / .248227 for OU. [Forecast means via observed rate and bias, calibration, loss and Brier](../reproduction/nhl-2026-12-04/day0_window_market.csv)

### Why more history changed the offsets

The original fit starts in the season ending 2023. The expanded fit starts in 2021. Each predicts the 2024 and 2025 seasons using strictly earlier years. Both use the same market, side and group formulas with K=200. Only the training windows differ for the matched predictions. Early seasons include different books and source types, so any difference combines calendar and source effects.

| Direction | Short decisive training games for 2024 / 2025 | Added to each | Expanded for 2024 / 2025 |
|---|---:|---:|---:|
| Home ML | 1,311 / 2,621 | 2,178 | 3,489 / 4,799 |
| Home PL | 300 / 300 | 2,177 | 2,477 / 2,477 |
| Over | 287 / 300 | 1,199 | 1,486 / 1,499 |

The offset equals the sum of decisive outcome minus no-vig probability divided by the decisive count plus 200. The [44 group comparisons](../reproduction/nhl-2026-12-04/day0_window_groups.csv) separate the retained and added residual sums over the expanded denominator. They also show how much each historical mean is shrunk toward zero.

- For 2024 moderate home ML favorites, 958 added games averaged +2.35 points relative to market. The 562 shorter-history games averaged -1.51 points. The weight on the observed mean rose from .738 to .884. The offset changed from -1.114 to +.813 points, affecting 614 forecasts. The offset also crossed zero in 2025.
- For 2025 home PL strong favorites, added history increased training from 54 to 447. The average residual was less negative, but less shrinkage moved the offset from -.951 to -1.414 points. Only two test games used that group.
- For 2025 Over at 6.5 or higher, 250 added games averaged +3.31 points versus -4.46 points for the 191 more recent games. The offset went from -2.179 to -.040 points. The expanded history retains the Seattle at Vegas mixed-source Under from the [input audit](2026-12-29-nhl-day0-price-lineage.md).

### Historical probability integrity

Neither fit had complementary ML sides within 0.000001 on any comparison game. Mean absolute sum error increased from .846 to 1.038 percentage points and the maximum increased from 3.838 to 4.912 points. PL sums were exact. Of 40 half-goal totals, the short fit assigned nonzero push probability to 33 and the expanded fit to all 40, totaling .514 and .748 expected impossible pushes. On 32 whole lines they expected 3.102 and 3.393 pushes respectively versus five observed. No probability repair or normalization of opposite sides was applied. The later operational router is outside this test. [Probability diagnostics](../reproduction/nhl-2026-12-04/day0_window_diagnostics.csv)

## Sources, reproducibility and decision

Reopened the [Gambling cleanup, progress and archived NHL Model chats](2026-12-29-nhl-original-training-sources.md) to check the master, original model roles and validation instructions. Preserved 2024 development and 2025 historical test roles. These samples have already been inspected. This comparison cannot certify a new holdout or identify historically actionable Bovada prices.

The [verifier](../reproduction/nhl-2026-12-04/day0_training_window.py) pins protocol d28fcf5a4013359682c6d2ac44ee4fb8700a0e1877f7b20b9aecc8a4947d268d and the original generator, controls, fits and prediction hashes listed in the protocol. The [expanded audit](2026-12-29-nhl-day0-forward-results.md) verifies the outer and inner November archive, original V13 raw lines and prices, official schedule outcomes, earlier training chronology and four previous reports. The two generator bodies through prediction writing match after adjusting season lists. All 9,236 shorter controls matched the common years. Reproduced all 44 short and 66 expanded fits, 5,412 short and 9,236 expanded side predictions at stored precision. No discrepancy. No EV, Kelly or profit field was used for grading.

Run in docs/research/reproduction/nhl-2026-12-04 with the original private inputs.

```python
from pathlib import Path
from day0_training_window import verify, render
root = Path.home() / 'Documents/ChatGPT/Gambling/outputs'
effects, joined = verify(Path('C:/Github/Sports-Betting/data/gambling.sqlite'),
                         Path.home()/'Downloads', root/'NHL_RESEARCH_20261205_RECOVERED')
for name, body in render(effects, joined).items():
    assert body == Path(name).read_text(encoding='utf8')
```

All five reports reproduced. A second calculation using observed-class log ratios and ISO weeks matched the three pooled differences, intervals and raw p-values within 1e-8 relative tolerance. LF SHA-256 in groups, paired, market, diagnostics and sensitivity order.

```text
7036a3d467c6d375edb026ee664f8b12de58832db121d4ecb4313bc242b7ae55
2050e5fc66d9f46d75e476f191cebfd489986d990db6eb181ffc9ecdb6588bad
6dedd1387ed9374e39fd1f23387635f7b20b1ad5a17825dfa6cd9b0abfb36516
834c5337c025ba1f5b8b1e5558989d8a3c8328a13cf02a3378e0f4994f800ead
9b1428a0807ddfe6bec76043bd0f20add1c9b9c10a9ee018ffce403a0736fae7
```

[Regression checks](../reproduction/nhl-2026-12-04/test_day0_training_window.py) cover formula identity, duplicate or shifted quotes, residual attribution, paired direction and empty exclusions. Both checkout commands passed with 85 and 34 tests and zero failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next [compare Day-0 and V3 on the same historical moneylines](2026-12-29-nhl-common-ml-protocol.md) and continue the [pregame watch](2026-12-29-nhl-prospective-watch.md). No forecast enrollment, model promotion, application, tier, sizing or cash change. The missing v0.1 definitions, original dispatch, conventions and pre-quote issuance evidence still block frozen replay and dependent discovery.
