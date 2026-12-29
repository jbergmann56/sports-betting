# Did the early-to-late moneyline pattern recur in 2024-25?

December 29, 2026, 1:17-1:21 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at b675e42282b3ff4ec7025d4d29ff8753d56cb3ac, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**No. Zero of four comparisons reproduced the pattern.** On all 1,312 matched regular-season games, V3 OffsetLinear recorded lower average log loss than both Day-0 versions in both phases. V3 SegmentChampion recorded higher loss than both in both phases. All eight intervals included zero. Do not switch models at week 8 or promote a challenger on this evidence.

## Sources, chronology and exclusions

Followed the [replication protocol](2026-12-29-nhl-ml-replication-protocol.md), fixed after the [separate 2023-24 study](2026-12-29-nhl-common-ml-results.md). That season's results remain separate. Revisited the [Gambling cleanup and modeling chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The V3 manifest designates 2024-25 as the frozen final test. Original evaluations exist and Day-0 performance is already known. This is historical replication on previously examined data.

- Verified October 7 V3 moneyline authority, master, manifest, population, walk-forward ledger, candidate selection and observations. Replayed [both October Day-0 research windows](2026-12-29-nhl-day0-training-window-results.md), including 44 shorter and 66 expanded fits. The 2025 predictions train through the season ending 2024. Excluded the later Day-0 fit trained on 2025. No refitting, opposite-side normalization or model switching.
- Matched all 1,312 regular games from 1,398 games in the master. Excluded 86 playoffs and zero regular games. Verified physical ID, ordered teams, dates, season, week, feature dates, official result, both prices, no-vig anchor, source, page hash, observation, snapshot and selected bookmaker. Six SportsbookReview selections accounted for all games, DraftKings 474, BetMGM 284, FanDuel 249, Caesars 149, bet365 88 and BetRivers Colorado 68. Sixteen opening fallbacks remained in the primary sample. These are historical reference prices. Availability at an actionable Bovada cutoff is unverified.
- One unmodified home forecast per game. There were 738 home wins (56.25%) across 178 dates. The first seven analysis weeks contained 314 games on 47 dates in eight calendar weeks, below the protocol's 12-week reliability flag. Later regular weeks contained 998 games on 131 dates in 21 calendar weeks. The calendar week beginning November 18, 2024 included both phases, leaving 28 distinct weeks.

## Market-relative performance

Lower Brier and natural log loss are better. Bias equals mean forecast minus observed home win frequency in percentage points. Calibration intercept and slope ideally equal zero and one.

| Forecast | Log loss | Brier | Bias | Intercept | Slope |
|---|---:|---:|---:|---:|---:|
| V3 OffsetLinear | .657167 | .232683 | -2.60 | .126 | .896 |
| No-vig market | .658697 | .233306 | -2.64 | .109 | 1.024 |
| Day-0 expanded | .658751 | .233377 | -2.77 | .131 | .902 |
| Day-0 shorter | .658903 | .233446 | -3.08 | .138 | .947 |
| V3 SegmentChampion | .659935 | .233909 | -3.02 | .145 | .866 |

[Calibration and scores by phase](../reproduction/nhl-2026-12-04/ml_replication_metrics.csv). OffsetLinear improved average log loss over the market by .001530, including .001840 early and .001432 later. This is a descriptive market comparison. The predeclared tests compare V3 with Day-0. All five paths underpredicted home wins over the full season. V3 SegmentChampion here denotes the archived October path. Its identity with a particular operational Week 8 delivery remains unverified.

## Paired tests

Take V3 minus Day-0 log loss. A positive early mean and negative later mean would reproduce the earlier ordering. Change equals later minus early. Negative change alone is insufficient. Pointwise 95% intervals use Student t with 27 degrees of freedom.

| V3 versus Day-0 | Early | Later | Change (95% interval) | Season (95% interval) |
|---|---:|---:|---:|---:|
| OffsetLinear vs shorter | -.000978 | -.001975 | -.000997 (-.008392, +.006398) | -.001736 (-.004854, +.001382) |
| OffsetLinear vs expanded | -.000514 | -.001921 | -.001408 (-.008025, +.005210) | -.001584 (-.004879, +.001711) |
| SegmentChampion vs shorter | +.000335 | +.001251 | +.000916 (-.003503, +.005334) | +.001032 (-.001321, +.003384) |
| SegmentChampion vs expanded | +.000799 | +.001304 | +.000505 (-.003029, +.004039) | +.001183 (-.001158, +.003525) |

For change, center within each phase and divide by its game count. Negate the early contributions and add all contributions in the same Monday-start calendar week before squaring. Scale the sum of squared weekly contributions by 28/27. Use the corresponding game-weighted clustered estimator for the season mean. Raw two-sided p-values ranged from .263 to .784. All eight Holm-adjusted values were 1.000. [Phase counts and differences](../reproduction/nhl-2026-12-04/ml_replication_phases.csv) and [all eight tests](../reproduction/nhl-2026-12-04/ml_replication_tests.csv).

## Sensitivity to game selection

- Removing all 16 opening fallbacks left zero of four comparisons with the earlier pattern. All four full-season differences kept their signs under every single-week exclusion.
- Omitting one calendar week at a time restored the pattern on three of 28 omissions for each OffsetLinear comparison and none for SegmentChampion.
- Omitting the 474 DraftKings selections restored the pattern for all four pairs among the remaining 838 games (200 early, 638 later). Excluding FanDuel restored it for both OffsetLinear pairs. With DraftKings removed, the full-season OffsetLinear advantage over expanded Day-0 was less than .000001. The choice of games changes with each exclusion. No causal bookmaker conclusion or source exclusion follows.

[All 140 sensitivity calculations](../reproduction/nhl-2026-12-04/ml_replication_sensitivity.csv). Next [audit bookmaker selection and phase composition](2026-12-29-nhl-ml-source-mix-protocol.md) while retaining all games.

## Verification

[Replay and statistical checks](../reproduction/nhl-2026-12-04/ml_replication.py) pin protocol dda287a4cf945b2c8f8f4975f9559114a6b8dc9f079f901c12f8664df2ec413b and direct reconstruction ZIP 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. The [V3 ledger and release](../reproduction/nhl-2026-12-04/v3_ml_cell_replay.py) and [Day-0 archive](../reproduction/nhl-2026-12-04/day0_training_window.py) retain separate source pins. Run in docs/research/reproduction/nhl-2026-12-04 with the original private sources.

```python
from pathlib import Path
from ml_replication import cohort, render
root = Path.home() / 'Documents/ChatGPT/Gambling/outputs'
folder = root / 'NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3'
rows = cohort(Path('C:/Github/Sports-Betting/data/gambling.sqlite'), Path.home()/'Downloads',
              root/'NHL_RESEARCH_20261205_RECOVERED', folder)
for name, body in render(rows).items():
    assert body == Path(name).read_text(encoding='utf8')
```

All four reports reproduced. Independent least-squares fits to observed-class log ratios with an intercept and, for change, a late-phase indicator, reproduced the eight intervals and p-values within 1e-9 using ISO-week sandwich covariance. Numerical roots of the logistic score equations matched all 15 calibration fits within 1e-7. A secondary verification command initially joined two lines incorrectly. After separating the statements all checks passed. LF SHA-256 in metrics, tests, phases and sensitivity order.

```text
cb840554eabcadc17fa303d63261a4c5c5126d7f043b5e82434867f075d35b27
8fca9e02f09a44d91e3f25779929b42700fd15b1eb9a24b614f4778cb0cda4e9
75bb66ed2020457d11f4e995c3747b5f64f4adee917e79b56f7f60c4e842f6b1
422381860f76bc369783a6393a7d0a28c902fc440b0962107ce728d761fcbf11
```

[Regression tests](../reproduction/nhl-2026-12-04/test_ml_replication.py) cover cutoffs, phase boundary, shared-week covariance, sign requirements, duplicate games and zero variance. The two checkout commands passed 93 and 34 tests, zero failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

[Native watch](2026-12-29-nhl-prospective-watch.md) outcomes remain sealed. Missing original v0.1 definitions, conventions, dispatch and pre-quote forecast issuance still block unchanged replay and dependent discovery. No promotion, probability, tier, cash, staking or daily application changes.
