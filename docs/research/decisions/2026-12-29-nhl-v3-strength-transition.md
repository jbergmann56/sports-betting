# Does using current strength earlier improve V3 moneyline predictions?

December 29, 2026, 12:16–12:22 a.m. Central. PR #80 base 58a5c7e4f2a0600f4c4ef547d1e52903e99b2c65. Main a49a4a255f3df1a775e8b55cc466081980d8decd. Research v1.

**Keep the archived Week 8 rule.** Neither change reliably improved early forecasts. The small full-season gain for the market-adjusted model arose almost entirely from refitting on different training inputs. Both modified structural models trailed the historical market across the full season.

## Design and sources

The [Gambling project source map](2026-12-29-nhl-original-training-sources.md) covers Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. Rechecked the conversation excerpts on moneyline authority, separate market validation and prior strength. This run uses the October 7 NHL-ML-AUTH-2026-10-07 edition. The [protocol](2026-12-29-nhl-v3-strength-protocol.md) was fixed before variant fits, SHA-256 f3370401ad836c96cb236e4e7764159516e8a1cb0e9ece8c2559ea7289fb280c. The [previous phase analysis](2026-12-29-nhl-v3-phase-calibration.md) already examined these outcomes. This is retrospective.

- **HIST** reproduces the original BaseStructural and OffsetLinear paths and MarketAnchor within 1e−8. It uses prior regular-season strength through analysis week 7. **R5** uses the existing current rating from opening day. Each team's rating already carries five units of prior weight in the least-squares fit. **R49** increases the current rating's share linearly from zero to one over 49 days, then keeps it at one. Only strength and derived forecasts changed. Form, slope, week labels, prices and cohort stayed fixed.
- The [feature audit](2026-12-29-nhl-v3-history-inputs.md) reproduced date-batched pregame inputs. Historical missing priors keep the archived zero goal-difference convention. The initial 1,200 games of 2019–20 supply the warmup. For each season we fit structural predictions on earlier seasons alone. Final fits used 4,953 structural games and 3,749 eligible moneyline pairs through 2022–23. The original schedule-group and source-week limitations still apply.
- Compare one home win per physical game, October 10, 2023 through June 24, 2024. Of 1,400 games, Chicago and New Jersey at Buffalo lacked eligible price pairs. The 1,398 verified V3 observations include 326 in the original early phase. Both variants changed the strength gap on 313 games. MarketAnchor uses the two archived implied prices normalized by their sum. [Book selection and timestamps](2026-12-29-nhl-ml-pl-editions-replay.md) limit these to historical comparisons. No replacement prices or Bovada assignment. No 2024–25 or native holdout outcomes entered training or scoring.

## Validation

Natural log loss, lower is better. Movement is the mean absolute change from the corresponding original early forecast in percentage points.

| Path | Full season | Early | Full Brier | Full bias, points | Early movement |
|---|---:|---:|---:|---:|---:|
| MarketAnchor | .656759 | .672287 | .232532 | −.369 | — |
| HIST BaseStructural | .666632 | .677140 | .236890 | −.636 | — |
| R5 BaseStructural | .667872 | .682398 | .237598 | −.530 | 8.309 |
| R49 BaseStructural | .666742 | .678916 | .237048 | −.572 | 5.458 |
| HIST OffsetLinear | .657041 | .674333 | .232613 | −.962 | — |
| R5 OffsetLinear | .656376 | .674297 | .232332 | −.825 | .668 |
| R49 OffsetLinear | .656522 | .674355 | .232393 | −.867 | .586 |

Observed home win frequency was 53.65% overall and 52.76% early. Bias is mean forecast minus observed. Both revised OffsetLinear fits moved toward the full-season home win frequency but retained more bias than the market. Neither beat the market in the early period.

Use game-weighted paired differences, clustered by 38 Monday–Sunday weeks overall and eight early. The sandwich variance includes G/(G−1) with t reference on G−1 degrees of freedom. Apply Holm across 16 two-sided tests, each variant against both its own original and the market in each window. Pointwise 95% intervals follow.

| Full-season change | Versus own original | Versus market | Holm p vs market |
|---|---:|---:|---:|
| R5 structural | +.001240 | +.011113 [+.005638, +.016588] | .0033 |
| R49 structural | +.000110 | +.009983 [+.004484, +.015482] | .0111 |
| R5 linear | −.000665 | −.000383 [−.003715, +.002949] | 1 |
| R49 linear | −.000519 | −.000237 [−.003645, +.003170] | 1 |

Only the two adverse full-season structural comparisons survived adjustment. Repeating with two-week blocks gave the same decisions (19 overall, four early). Early differences are particularly uncertain. R5 linear minus its original was −.000036 [−.002663, +.002591] early and −.000665 [−.001547, +.000217] overall.

## Where did the apparent linear gains come from?

A post hoc diagnostic held the original training inputs fixed while replacing validation strength. It then attributed the remaining difference to refitting, including downstream structural predictions. This ordering matters. It measures no independent replication.

| OffsetLinear | Early input change alone | Additional early refit effect | Later 1,072 games, refit only |
|---|---:|---:|---:|
| R5 | +.000440 | −.000476 | −.000856 |
| R49 | +.000348 | −.000326 | −.000684 |

With original training fixed, changing early strength slightly worsened both early losses. Later predictions agreed with HIST to 1e−12 until refitting. The 1,072 later games contributed −.000656 of R5's −.000665 annual change, about 99%. For R49, the small early worsening partly offset the later improvement. The evidence does not justify changing the early switch.

## Separate historical quote timing check

The [original quote screen](2026-12-29-nhl-league-srs-clock.md) has 42 prior-strength boards across ten dates. Tested whether both alternatives could use the full preceding league schedule by each capture. Only schedule metadata, end times and identifiers entered this check. Original timing counts and authorizations are unchanged.

- Checked 42 distinct official NHL reports for games scheduled within 24 hours before capture or later on preceding league dates. Required the entire reported end minute to have elapsed. Earlier starts were assumed complete after 24 hours. End time is a necessary screen and cannot prove data delivery.
- **27 of 42** cleared both team and league clocks, 25 from complete dates and two from partial dates. Seven failed the team screen too. Eight additional boards passed the team screen while missing league results. This stricter check applies to the two new alternatives only.
- A separate exploratory check traced connections through opponents without using scores. On seven of those eight additional boards the pending games were in disconnected schedule groups. They could not affect the rating difference, since league centering cancels. Retain the stricter screen pending review.
- For Tampa Bay at Florida on October 21, 2022, capture occurred at 01:05:30 UTC. Twelve games required by the current rating had yet to finish, including [Anaheim at Boston](https://www.nhl.com/scores/htmlreports/20222023/GS020059.HTM), which ended at 01:56 UTC. All 12 were connected to the matchup. The largest absolute R5 coefficient was .011877 goals per goal of prior game margin. This sensitivity uses schedule geometry alone. The rating would need to be reconstructed strictly as of capture before any analysis using those inputs.

## Reproduction

Run with assertions enabled from the [reproduction directory](../reproduction/nhl-2026-12-04/v3_strength_transition.py). V3 master SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8, walk-forward 6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015, schedule 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8. The timing input, archive, selected functions and manifest are pinned in the analysis and its imports. The private report directory contains the full bodies and individual retrieval receipts. Preserve them for exact reproduction.

```python
from pathlib import Path
from hashlib import sha256
from v3_strength_transition import ledgers
root = Path.home() / "Documents/ChatGPT/Gambling/outputs"
folder = root / "NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3"
direct = root / "NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
package = Path.home() / "Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
for name, data in ledgers(folder, direct, package, root / "NHL_EARLY_SRS_CLOCK_20261229T0617Z"):
    assert Path(name).read_text(encoding="utf8") == data
    print(name, sha256(data.encode()).hexdigest())
```

| Repeated file | SHA-256 with LF endings |
|---|---|
| [Strength inputs](../reproduction/nhl-2026-12-04/v3_strength_provenance.csv) | 85c171f692613b26fa7259c7be5a586369f0ff5e756c768c2396639f5142f2d8 |
| [Metrics](../reproduction/nhl-2026-12-04/v3_strength_metrics.csv) | 21389945f7fac0fd771be29cab41eec6257d2d683a08125e6446683e8d86a278 |
| [All comparisons](../reproduction/nhl-2026-12-04/v3_strength_comparisons.csv) | 99029f97d79db03467282991a4980f35fbbed2a41df2784b658893dc4f79a193 |
| [Clock checks](../reproduction/nhl-2026-12-04/v3_strength_timing.csv) | 08a5c9312ad89d0b690b9508377cd9f8b862e58da7f4831d1f6b638361730466 |
| [NHL receipts](../reproduction/nhl-2026-12-04/v3_strength_reports.csv) | ca87997b7ee71a5e192916ee1379aeb70b369d51821096326113d19831645547 |
| [Input and refit contributions](../reproduction/nhl-2026-12-04/v3_strength_decomposition.csv) | 16285f7c68b8e34fd46b5d854ad085bbd25d22de4eb1e9349efa0566887939e3 |

All six outputs matched on rerun. At repository root `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 56 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. [Regression tests](../reproduction/nhl-2026-12-04/test_v3_strength_transition.py). No failed research tests.

Next check whether alternate already archived Bovada snapshots clear timing for excluded games while preserving each original cutoff, book ID and side contract. Keep these separate from the frozen selection. Continue the [native watch](2026-12-29-nhl-prospective-watch.md). Missing original v0.1 definitions, dispatch order and issuance evidence still block replay and discovery. No betting return, tier, Kelly, authorization or production change.
