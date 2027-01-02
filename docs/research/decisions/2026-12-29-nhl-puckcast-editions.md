# PuckCast game-day revisions and missing score displays

December 29, 2026, 2:19–2:24 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 62f367a610094e4aaa90398d8b2ac8e550ff7f58. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Native pregame watch](2026-12-29-nhl-prospective-watch.md).

**Correction to the [preceding comparison](2026-12-29-nhl-momentum-editions.md).** The 11 December 29 PuckCast records saved at 03:23:51 UTC came from a dated page explicitly marked preliminary. The other 30 records were game-day forecasts. The original average gap of 3.69 percentage points describes that mixture. Using the newly captured game-day edition for December 29 gives 3.82 points across the 41 games. Both comparisons have 38 matching favorites. The first version stays frozen as specified at enrollment.

## December 29 before play

The [second edition](../reproduction/nhl-2026-12-04/puckcast_dec29_gameday_ml.csv) was received at 08:20:18.312127 UTC, before the first scheduled start at 00:00 UTC December 30. All eleven home probabilities changed. Ten rose. Mean signed change +3.78 percentage points, mean absolute change 4.11. Chicago moved most, from 38.68% to 48.09% against Vegas. No favorite changed. Against the first [MomentumNHL capture](../reproduction/nhl-2026-12-04/momentum_dec29_pregame.csv), the average absolute difference increased from 4.42 to 4.88 points. The only favorite disagreement remains Dallas at Ottawa.

Preserve the [original dated ledger](../reproduction/nhl-2026-12-04/puckcast_dec29_pregame_ml.csv) for primary grading. Report paired game-day minus preliminary Brier and natural log losses separately, using one home outcome per game against the same final convention, MomentumNHL and 50%. Do not count the two editions as 22 games. For secondary point forecasts, compare the embedded game-day expectedTotal on all 11 against the two MomentumNHL card values summed, and the earlier 58/9 benchmark. Use absolute error and forecast minus final bias by game, keeping the eight visible score pairs as a separate sensitivity check. Do not infer outcome performance or price availability from agreement.

## What the sources establish

Reconciled all 52 probability pairs across six pages against the 41 official IDs, starts, ordered teams and visible favorite percentages. Each schedule and page arrived before its corresponding starts. No game was dropped. The [source manifest](../reproduction/nhl-2026-12-04/puckcast_edition_sources.csv) preserves the publishers' own update labels, page modification times where available, independent receipt times and SHA-256 digests. All pages display v2.0.0 in their footer. None of the forecast objects supplies an authenticated binary identity.

[PuckCast's methodology](https://puckcast.ai/how-it-works) identifies v2.0 en95+trend as a logistic model with regularization C=0.02. The publisher describes winner probabilities as independent of lines and describes market weighting separately for its edge product. This is a publisher claim, without model files or per-game input lineage. Private capture NHL_PUCKCAST_METHOD_20261229T082133Z, received 08:21:33.790762 UTC, SHA-256 ae5917811c611d654a3f010d33bf93c0f43c1fc1d6d1cde0b5c9fe3b79d17197.

- All 41 game-day records include separate market and goalie information alongside the forecasts. The 11 preliminary records lack both. Presence on the page does not establish their use in the win model or explain a revision. No prices enter this audit.
- The displayed favorite and percentage match the primary win fields to the last displayed precision. The alternative lens field differs by 3.07 points on average in absolute terms for the 41 game-day games and changes two favorites. Do not substitute it for the published forecast or assign it a market interpretation without documentation.

## Missing score displays

Every game-day record has an embedded team goal pair and an expected total. Only 34 cards show projected scores. Compare the higher projected scoring team with the team above 50% in the win forecast. The seven omitted pairs all point against the moneyline favorite. Only two of 34 visible pairs do. This is a selection concern. The pages do not establish why the score pairs were omitted.

| December | Games | Score shown | Score omitted | Opposite directions among all games |
|---|---:|---:|---:|---:|
| 19 | 9 | 8 | 1 | 1 |
| 20 | 9 | 8 | 1 | 1 |
| 21 | 5 | 5 | 0 | 0 |
| 28 | 7 | 5 | 2 | 2 |
| 29 | 11 | 8 | 3 | 5 |
| Total | 41 | 34 | 7 | 9 |

For example, [December 19](2026-12-19-nhl-external-goal-projections.md) St. Louis at Washington had no printed projection. Its embedded rates were 3.14 away and 3.09 home while the home probability was 61.37%. Leave the prior display-only sample unchanged. Keep the publisher's expected total distinct from the rounded sum of the two rates, which differs by 0.01 in nine cases.

Using the [same independent Poisson benchmark](2026-12-20-nhl-publisher-goals-ml-consistency.md) with evenly split ties, compare the implied home probability from the embedded two-decimal goals to the four-decimal home probability. Shift the two rates by 0.005 in opposite directions to bound rounding and allow 0.00005 in win probability. Zero of 41 are compatible within these tolerances. Mean absolute gap 8.38 points overall, 7.40 on visible pairs and 13.12 on omitted pairs. This tests the simple mapping only. Keep the probability and point forecast targets separate.

These comparisons are exploratory. The five dates are the natural blocks and each physical game counts once per comparison. No outcome access, fitted calibration, p-values, multiple-testing claims, certification or new authority. A single revised date gives no between-date uncertainty estimate. The [original Gambling training records](2026-12-29-nhl-original-training-sources.md) were revisited. The original v0.1 registry and forecast timing gaps remain open. No historical fills.

## Verification

Run the [read-only audit](../reproduction/nhl-2026-12-04/puckcast_editions.py) in docs/research/reproduction/nhl-2026-12-04 with the private inputs. The [comparison table](../reproduction/nhl-2026-12-04/puckcast_edition_audit.csv) labels editions and leaves unavailable fields empty. Filter on GAME_DAY for all five dates. Use absolute home probability differences times 100, averaging by physical game. For the December 29 revision use shift_pp in the game-day rows.

```python
from pathlib import Path
from puckcast_editions import audit
for name, body in audit(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 in order for the December 29 game-day ledger, comparisons and sources.

```text
e8e0e50c8e5c5e184b9bee40c7eb58a3e283255a7ca744fe4e8a82ee902b172c
48b5b6a638e2e6b7f2cf7ed11a24036c04fd44e66b2f8df53e05eb7f5904503d
36525c13968cf35e60d413ae0978ccce54b9a18547e6dc658cef8b4f763a47c8
```

All three reports reproduced. The [six new tests](../reproduction/nhl-2026-12-04/test_puckcast_editions.py) cover cutoff equality, identity, distinct fields and editions, missing data, the numeric benchmark and revisions. From the repository root, 149 reproduction tests and 34 scoped NHL research tests passed. No failures. Scope, watch ledger, links and staged whitespace checks passed.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next check the archived October 29 posterior experiment against the original Kelly specifications. Keep monitoring for the native totals pairs.
