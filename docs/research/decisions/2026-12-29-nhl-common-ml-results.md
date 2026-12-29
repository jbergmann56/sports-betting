# Day-0 and V3 on the same 2023-24 moneylines

December 29, 2026, 1:10-1:15 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 88fb688353799965625191434a5d83e6693eb08a, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The historical no-vig market had the lowest full-season log loss and Brier score.** No V3 versus Day-0 difference was statistically reliable. Both Day-0 histories had lower loss than both V3 paths in the first seven analysis weeks. V3 had lower loss afterward, but the ordering was sensitive to the bookmaker mix. Keep current model authority and the existing calendar unchanged.

## Matched data and chronology

Reopened the [Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Used the [October 7 V3 edition](2026-12-29-nhl-v3-ml-validation.md) and [both October Day-0 historical fits](2026-12-29-nhl-day0-training-window-results.md). Each forecast uses seasons through 2022-23 only. Preserve the original V3 forward validation year and all archived training populations. V3 includes prior playoffs, while Day-0 uses regular seasons with a shorter history starting in 2022-23 or expanded history starting in 2020-21. This exploratory study compares the recorded paths. It does not equate V3 SegmentChampion with a specific Week 8 delivery.

Followed the [common moneyline protocol](2026-12-29-nhl-common-ml-protocol.md). Rechecked the 44 shorter and 66 expanded Day-0 fits and their two prediction tables, then restricted evaluation to regular-season 2023-24. No V3 test-year results or native holdout outcomes enter this comparison. Of 1,400 games, excluded 88 playoffs and two regular games with no eligible ML pair, Chicago at Buffalo on January 18 (2023020691) and New Jersey at Buffalo on March 29 (2023021164). Both price gaps stay open.

All 1,310 eligible games matched one-to-one by ID, league date, ordered teams, season, week, home label, both prices, source, bookmaker, observation ID, snapshot and source page digest. Numeric comparison reconciled decimal formatting. Verified no-vig probability within 1e-8. The SportsbookReview multi-book selection yielded DraftKings 508, FanDuel 260, BetMGM 237, Caesars 145, bet365 84 and BetRivers Colorado 76. The two opening fallbacks were bet365 on April 16 and FanDuel on April 18. These source records cannot certify a timed Bovada price or historical model issuance.

## Accuracy and calibration

One home outcome per physical game, 708 home wins (54.05%), 182 league dates and 28 Monday-start calendar weeks. Use unmodified archived home probabilities without normalizing opposite directions. Lower scores are better. Bias is predicted minus observed in percentage points. Logistic calibration estimates have ideal intercept zero and slope one.

| Forecast | Home mean | Bias | Brier | Log loss | Intercept | Slope |
|---|---:|---:|---:|---:|---:|---:|
| Market | 53.22% | -0.82 | .232289 | .656242 | .024 | 1.090 |
| V3 SegmentChampion | 52.56% | -1.49 | .232478 | .656540 | .073 | .907 |
| Day-0 expanded | 52.82% | -1.23 | .232619 | .656904 | .058 | .946 |
| V3 OffsetLinear | 52.63% | -1.42 | .232618 | .657051 | .070 | .908 |
| Day-0 shorter | 51.88% | -2.16 | .232679 | .657056 | .092 | 1.011 |

[Season and phase metrics](../reproduction/nhl-2026-12-04/common_ml_metrics.csv). Market ranks are descriptive. The four planned comparisons below measure V3 minus Day-0 natural log loss, with negative favoring V3. Cluster centered game differences by calendar week, scale variance by 28/27 and use t with 27 degrees of freedom. Intervals are pointwise 95%. All four Holm-adjusted two-sided p-values were 1.000.

| V3 minus Day-0 | Full season | 95% interval | Raw p | Weeks 1-7 | Week 8 onward |
|---|---:|---:|---:|---:|---:|
| OffsetLinear minus shorter | -.000005 | -.004772 to +.004762 | .9984 | +.002310 | -.000772 |
| OffsetLinear minus expanded | +.000148 | -.004927 to +.005223 | .9528 | +.003595 | -.000994 |
| SegmentChampion minus shorter | -.000517 | -.002316 to +.001283 | .5607 | +.000732 | -.000930 |
| SegmentChampion minus expanded | -.000364 | -.002258 to +.001530 | .6965 | +.002017 | -.001153 |

[Paired tests and omission ranges](../reproduction/nhl-2026-12-04/common_ml_comparisons.csv). The early phase had 326 games over eight calendar weeks and the later phase 984 over 21. The week beginning November 27, 2023 spans both phases and counts once in full-season inference.

## Stability

- Removing one week at a time reversed both full-season OffsetLinear comparisons at least once. SegmentChampion retained its lower loss versus both Day-0 histories on every week omission, though both intervals included zero.
- Removing BetMGM changed SegmentChampion minus expanded from -.000364 to +.000357. Excluding the two opening fallbacks together left all four directions intact. [All 140 full-season omissions](../reproduction/nhl-2026-12-04/common_ml_sensitivity.csv)
- As an additional descriptive check, repeated week and book omissions within phases. Removing DraftKings reversed three of four early comparisons. Removing Caesars reversed both later OffsetLinear comparisons. The later SegmentChampion differences retained their signs under individual book and week omissions. These checks do not isolate a bookmaker effect. [Phase sensitivity](../reproduction/nhl-2026-12-04/common_ml_phase_checks.csv)

There is no support here for switching forecasts based on the week. The [separate historical replication protocol](2026-12-29-nhl-ml-replication-protocol.md) fixes the same four paths and calendar cutoff before testing the phase differences in 2024-25. That original test season has been studied previously.

## Reproduction

The [verifier](../reproduction/nhl-2026-12-04/common_ml.py) pins protocol 92335195424b391c5dcc5277da62a018537fc6e45d3c79ea05bf7bde4bf8a9f9 and the direct reconstruction ZIP 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. The [V3 source checks](../reproduction/nhl-2026-12-04/v3_phase_calibration.py) and [V3 release pins](../reproduction/nhl-2026-12-04/v3_ml_cell_replay.py) cover the original master, selection ledger, manifest, population, release and walk-forward files. The [Day-0 checks](../reproduction/nhl-2026-12-04/day0_training_window.py) verify both histories and the SQLite control digest.

Run in docs/research/reproduction/nhl-2026-12-04 with the original private sources.

```python
from pathlib import Path
from common_ml import cohort, render
root = Path.home() / 'Documents/ChatGPT/Gambling/outputs'
folder = root / 'NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3'
rows = cohort(Path('C:/Github/Sports-Betting/data/gambling.sqlite'), Path.home()/'Downloads',
              root/'NHL_RESEARCH_20261205_RECOVERED', folder)
for name, body in render(rows).items():
    assert body == Path(name).read_text(encoding='utf8')
```

All four reports matched. A second calculation with observed-class log ratios and ISO weeks reproduced the four differences, intervals and p-values within 1e-8 relative tolerance. Separate unpenalized scikit-learn logistic regressions matched all 15 intercepts and slopes within 1e-7. That secondary check emitted penalty parameter warnings and completed successfully. LF SHA-256 in metrics, comparisons, sensitivity and phase-check order.

```text
b0f5fee14866eb9934a654d4665becb27c2fb00f2164ae22bf5943d29eb202da
4a47ea1e8a3ee64bc40be84836115fa6c84e7357cc58e43db5acd698725b4c29
24b33d04057538139f91b66ec64052b5be5f33ef3b3c3577fcc4907bf07c9e00
7b5d2069cb16dda7b32e0263f5077d4fdf8c86a84807b3e9c5992b85a275e805
```

[Regression tests](../reproduction/nhl-2026-12-04/test_common_ml.py) cover price equivalence, mismatch rejection, cutoff checks, duplicated games, sign direction, four-test adjustment and zero variance. Both checkout commands passed with 89 and 34 tests, zero failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

[Pregame watch](2026-12-29-nhl-prospective-watch.md) remains separate. No production changes, enrollment, tier, sizing, returns or cash inference. Original v0.1 definitions, conventions, dispatch and verified pre-quote issuance remain missing. Unchanged replay and dependent discovery remain blocked.
