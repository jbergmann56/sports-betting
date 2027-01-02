# Grand Salami distributions with the same expected goals

December 29, 2026, from 3:56 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 4b637506479684bea15c2e011bfe552264a9b206 and main a49a4a255f3df1a775e8b55cc466081980d8decd.

**NHL-GS-EMP-MEAN-v1 narrowed the forecast intervals but left the scoring bias unchanged.** The average ranked probability score improved slightly against both structural benchmarks and trailed the simple prior-season distribution. No difference was significant after correction. Do not promote this variant.

## Population and design

Consulted the [original Gambling data cleanup, progress and archived NHL Model conversations](2026-12-29-nhl-original-training-sources.md). Applied the [fixed protocol](2026-12-29-nhl-gs-empirical-mean-protocol.md), SHA-256 85d455af8cdf45b9137b719d446860492d4e7125ed0c5b9ba13025a48c8331c9. Reproduced [the parent comparison](2026-12-29-nhl-gs-count-results.md) including the 456-date ledger, SHA-256 2525b099d70e33fda8fb819d66cdc528cc29ea75445492122c60565dec8066d7, two score summaries, prior-date timing and three short-turnaround reports. Retained all 2,798 physical games, including playoffs, from October 10, 2023 to June 17, 2025. No exclusions. Both clubs' official goals include shootout decisions. Season ending 2023 supplies history. The original 2024 development and previously inspected 2025 test roles remain intact. Earlier results informed this exploratory study.

For each game, start with the distribution of final goals in the immediately preceding completed season (1,400 games each time). Reweight positive frequencies exponentially until their average equals that game's frozen expanding mean. Preserve unobserved score counts at zero. Combine the game distributions assuming independence. No subgroup refitting, same-season offset or new mean. The outcome is the complete date total under official scoring. No inference about a sportsbook line, settlement, V13/V14 authority or native holdout.

## Performance

Each league date has equal weight. Lower ranked probability score (RPS) is better. Interval width is the inclusive 5th–95th percentile interval's upper endpoint minus its lower endpoint.

| Distribution | RPS | Bias in goals | Variance | Mean squared error | Width | Coverage | Low / high misses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Independent Poisson | 2.909923 | +.834 | 38.52 | 30.44 | 19.07 | 94.96% | 19 / 4 |
| Tie-adjusted EXP | 2.906485 | +.834 | 37.29 | 30.44 | 18.65 | 94.74% | 20 / 4 |
| Mean-matched empirical | 2.900588 | +.834 | 32.19 | 30.44 | 17.27 | 92.98% | 26 / 6 |
| Unadjusted prior empirical | 2.884728 | +.815 | 32.18 | 29.97 | 17.31 | 93.64% | 23 / 6 |

Observed average 37.684 goals versus forecast 38.518. The new method assigned 51.87% to odd totals versus 55.26% observed. Compared with the tie adjustment, the interval narrowed by 1.38 goals and missed eight additional dates, six on the low side. The imbalance persisted despite reducing forecast variance.

| New RPS minus baseline | Difference | Pointwise 95% interval | Holm p | Leave one week out |
|---|---:|---:|---:|---:|
| Tie-adjusted | −.00590 | −.01539 to +.00360 | .440 | −.00713 to −.00441 |
| Poisson | −.00933 | −.02071 to +.00204 | .319 | −.01079 to −.00761 |
| Prior empirical | +.01586 | −.01281 to +.04453 | .440 | +.00999 to +.01953 |

Kept physical games within dates, grouped dates in 75 Monday-start weeks and used G/(G−1) variance correction, t intervals with 74 degrees of freedom and a single three-test Holm family. No single week reversed a comparison. All three intervals include zero.

The difference against the unadjusted empirical benchmark moved from −.00163 on 232 development dates to +.03397 on 224 inspected test dates. The new method lagged by .02319 on 361 regular dates and led by .01200 on 95 playoff dates. Differences for 1–3, 4–7 and 8+ games were −.01003, +.01014 and +.04578. These overlapping descriptions do not justify a slate-size rule.

## Reproduction and follow-up

Ran [the distribution study](../reproduction/nhl-2026-12-04/gs_empirical_mean.py) twice via `python gs_empirical_mean.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs`. All output hashes repeated. [Independent tests](../reproduction/nhl-2026-12-04/test_gs_empirical_mean.py) used bisection on the unnormalized moment equation, log-ratio slopes, exact support checks, goal totals from both clubs, variance arithmetic, a distance identity for RPS and separate cluster and multiplicity calculations. `python -m unittest test_gs_empirical_mean -v` passed three tests.

| Artifact | SHA-256 |
|---|---|
| [Game probabilities](../reproduction/nhl-2026-12-04/gs_empirical_mean_games.csv) | 70a5f771c72b8f5271de7c7b6f672c6f646cdea074ed66ae6707a45969bb188a |
| [Date scores](../reproduction/nhl-2026-12-04/gs_empirical_mean_dates.csv) | 18563caa164a6b849c97ae625d13dc77a64c45ce8cecb9a542645bdde2af1a11 |
| [All summaries](../reproduction/nhl-2026-12-04/gs_empirical_mean_summary.csv) | d5f1dc84024178156d30a88dd952591699db7b122fa637a40d98105d50bcc294 |
| [Paired tests](../reproduction/nhl-2026-12-04/gs_empirical_mean_tests.csv) | e07e3641bdf296a08860355dc21b70ecb84b34e76811ea6674c3f03024114a09 |

[Workbook and chronology audit](2026-12-29-nhl-workbook-formula-chronology.md) separated 22 ambiguous inputs from valid totals and checked 13,604 forecast records. [Next calibration protocol](2026-12-29-nhl-structural-calibration-protocol.md) fixes the 326 post-selection contracts. [3:56 a.m. watch](2026-12-29-nhl-prospective-watch.md) found zero new native pairs. Prospective outcomes stay sealed. The dated v0.1 release with dispatch, boundaries and missing-value handling and historical pre-quote forecast receipts are still absent. No frozen segment replay, discovery, pricing authority, production, sizing, P&L or daily application changes.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 217 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. All final checks passed after the documented correction to the independent timing test. Verification completed at 4:09 a.m. Central.
