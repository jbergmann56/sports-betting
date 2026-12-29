# Prior-season scoring frequencies improved the estimate at six but overshot seven

December 29, 2026 · Started 8:51 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) · starting head c22ddb49b36c0393ee9fddd1f0a0ace0fa1d215c · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Keep Day-0 in place.** NHL-COUNT-REG-SHAPE-v1 failed to improve the market comparison. No promotion, probability, sizing, authorization or daily application changes. No cash P&L or wagers. [Early PL input audit](2026-12-29-nhl-october-rest.md) verified 3,936 team records but left the original v0.1 missing-input rules unresolved. Replay and discovery remain blocked.

## What changed

Followed the [fixed design](2026-12-29-nhl-regulation-shape-protocol.md), SHA-256 c0012094af3efff773a3dda41f9d1f91090a13f3e0b8e351c269d1128ae69337. Reproduced the [offset parent](2026-12-29-nhl-tie-offset-results.md) and its 163 posted-line comparisons by hash. Consulted the [Gambling training sources](2026-12-29-nhl-original-training-sources.md). These data include the previously examined 2024–25 holdout, so the exercise is exploratory. No prospective results used.

Each [training distribution](../reproduction/nhl-2026-12-04/regulation_shape_histogram.csv) uses 1,400 prior-season games. Train on 2022–23 for 2023–24, then 2023–24 for 2024–25. Use official final goals minus one for OT or shootout finishes. Add a single Poisson pseudo-game spread across regulation totals. Adjust the probabilities for each game to keep the existing final scoring mean and conditional tie rule. The Poisson control reproduced the parent within 1e−10. No target outcome was used in the adjustment. No team or line was chosen by performance.

## Where the totals miss arose

[Game forecasts](../reproduction/nhl-2026-12-04/regulation_shape_forecasts.csv) · [Season and phase breakdowns](../reproduction/nhl-2026-12-04/regulation_shape_schedule.csv) · 2,624 regular and 174 playoff games

| Event | Actual | Offset parent | Empirical shape |
|---|---:|---:|---:|
| Exactly six in regulation | 18.01% | 16.04% | 18.49% |
| Exactly seven in regulation | 12.87% | 13.92% | 14.00% |
| Seven or more in regulation | 37.53% | 40.55% | 39.83% |
| 3–3 after regulation | 6.50% | 6.26% | 7.21% |
| Exactly six final | 11.51% | 9.78% | 11.28% |
| Exactly seven final | 19.37% | 20.17% | 21.21% |
| Final Over 6.5 | 44.03% | 46.80% | 47.04% |

Of 1,232 games finishing above 6.5, 1,050 were already over after regulation and 182 crossed on the deciding goal. The empirical distribution reduced the regulation overestimate by 0.72 percentage points, then added 0.96 points through extra 3–3 probability. Final count log loss improved from 2.1780 to 2.1729 in 2023–24 and worsened from 2.2041 to 2.2125 in 2024–25. Both methods preserved a mean of 6.277 against 6.142 observed. Forecast means were high in both seasons by 0.109 and 0.163 goals. That shared bias is a separate testable question.

## At historical Bovada prices

[Quote pairs and clocks](../reproduction/nhl-2026-12-04/regulation_shape_quotes.csv) · [Market scores](../reproduction/nhl-2026-12-04/regulation_shape_market.csv) · [Reliability](../reproduction/nhl-2026-12-04/regulation_shape_reliability.csv)

The same 163 exact totals pass the inherited timing checks. Price observations are archived and forecast issuance remains unverified. Seven pushes count in three-way scoring. On 156 decisions, the actual Over rate was 49.36%. The no-vig market, offset and shape estimates averaged 50.12%, 50.45% and 51.31%. Conditional log losses were 0.69526, 0.69463 and 0.69622 respectively. The two models expected 7.72 and 8.80 pushes. In the highest market band the shape forecast averaged 53.56% versus 42.50% observed across only 40 decisions.

[Paired tests](../reproduction/nhl-2026-12-04/regulation_shape_tests.csv). Lower favors the candidate. Each game counts once. Calendar weeks are linked across shared quote responses. Intervals are pointwise 95% cluster t intervals. Holm adjusts the seven two-sided tests in this run only.

| Loss compared with offset unless indicated | Blocks | Change | 95% interval | Holm p |
|---|---:|---:|---:|---:|
| Regulation count | 75 | +0.004566 | −0.005295 to +0.014427 | 1.000 |
| Final count | 75 | +0.001661 | −0.006780 to +0.010102 | 1.000 |
| Tie Brier | 75 | +0.000268 | −0.000153 to +0.000689 | 1.000 |
| Over 6.5 Brier | 75 | +0.000116 | +0.000004 to +0.000227 | 0.292 |
| Posted three-way | 19 | +0.002676 | −0.003384 to +0.008735 | 1.000 |
| Conditional | 19 | +0.001589 | −0.001928 to +0.005106 | 1.000 |
| Conditional versus market | 19 | +0.000958 | −0.014573 to +0.016490 | 1.000 |

All seven point estimates were worse. None survived correction. Omitting one block at a time changed the sign against the market. Next isolate the common mean error with a prior-season calibration check. Keep all prospective games sealed. [Pregame ledger](2026-12-29-nhl-prospective-watch.md) confirms 11/11 pairs. The first snapshot comparison used the wrong folder timestamp. Rechecking the saved receipt against the actual 14:40:59 UTC folder confirmed unchanged schedule data after excluding odds. No duplicate pull or quote substitution.

## Verification

Ran [python regulation_shape.py](../reproduction/nhl-2026-12-04/regulation_shape.py) twice from the reproduction directory with the parent study's original local archives and response caches. All seven outputs reproduced exactly. Forecast SHA-256 a09060900fe55b056f31c20903e0c99d2ef1cc311fa47890ba70504bcf0a67b9, quote SHA-256 7f64614764d00c7f56be6d18b739a83b41b41484d1775e5c4adcfa0d8ad05660. [Nine focused tests](../reproduction/nhl-2026-12-04/test_regulation_shape.py) passed with `python -m unittest test_regulation_shape -q`.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 412 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:59 a.m. Central.
