# Does the historical training calendar change V3 moneyline forecasts?

December 28, 11:59 p.m. to December 29, 12:06 a.m. Central, 2026. Research comparison v1 on PR #80 at fcc2125cccb2a837e2d6f5f51b08d255abf2bb15. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Retain the recorded weeks for replay.** Changing how training games enter the model moved some individual forecasts substantially. None of the four changes demonstrated a reliable improvement over the historical market or its own original fit. There is no basis here for a release change.

## Sources, chronology and comparisons

Followed the [Gambling project source history](2026-12-29-nhl-original-training-sources.md) from Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. Used the October 7 NHL-ML-AUTH-2026-10-07 edition and its paired V3 moneylines. MarketAnchor normalizes the two implied probabilities by their sum. These are historical research prices from the selected sources. Their availability at an actionable Bovada cutoff and forecast issuance are unverified. No substituted price or historical wager accounting.

The [prior audit](2026-12-29-nhl-v3-history-inputs.md) traced a week formula to a Net $ cell and identified disconnected 2020–21 scheduling groups. The [protocol](2026-12-29-nhl-v3-training-protocol.md) was fixed at 06:00 UTC before the variant fits. SHA-256 with LF endings 981e91e59f9a5dc62779cd8ba00942facf7c9dce9338ada5ac1b945c13b4be8e. This is exploratory because the original validation season was already examined.

- Start with 1,200 games in 2019–20. For each subsequent season, refit the structural model only on earlier seasons and use those forward predictions for overlay training. The final original fits used 4,953 structural games and 3,749 paired games through 2022–23, preserving the V3 seed, discovery and selection seasons.
- Evaluate one home-win outcome per game from October 10, 2023 through June 24, 2024. Retain 1,398 of 1,400 games. Chicago at Buffalo and New Jersey at Buffalo lacked eligible pairs. Reproduced all four original paths and MarketAnchor to within 1e−8. Kept validation inputs, rolling history and prices fixed. Excluded 2024–25 and the prospective holdout from training and scoring.
- S1 removed Winnipeg at Toronto on April 15, 2021 from both fits. S2 used elapsed weeks in 2020–21, changing 339 strength inputs. S3 did so throughout training, changing 370. S4 removed 225 early 2021–22 games between teams in different prior schedule groups. S4 also reduces the training sample, so it cannot isolate the schedule effect.

## Historical validation

Mean natural log loss, lower is better. MarketAnchor scored **0.656759** on the same games.

| Training version | BaseStructural | OffsetLinear | GradientResidual | MarketStructuralGBM |
|---|---:|---:|---:|---:|
| Original | 0.666632 | 0.657041 | 0.663661 | 0.661282 |
| S1 remove flagged row | 0.666651 | 0.657055 | 0.662183 | 0.661339 |
| S2 elapsed 2020–21 | 0.666390 | 0.656678 | 0.660987 | 0.659731 |
| S3 elapsed throughout | 0.666438 | 0.656725 | 0.660496 | 0.660231 |
| S4 remove cross-group games | 0.666580 | 0.656996 | 0.662073 | 0.661711 |

The smallest loss came from S2 OffsetLinear. Its paired change versus market was −0.000081 (pointwise 95% interval −0.003491 to +0.003329) and versus its original fit −0.000363 (−0.001013 to +0.000287). Both adjusted p values were 1.00. S2 had a Brier score of 0.232466 versus 0.232532 for market and 0.232613 for original OffsetLinear. Home teams won 53.65%. Mean forecasts fell short by 0.73, 0.37 and 0.96 percentage points respectively. S2 moved closer to observed frequency than original OffsetLinear, while the market had the smallest mean bias.

Game-weighted paired losses used 38 ISO week clusters, a finite-cluster correction and two-sided t tests with 37 degrees of freedom. Holm adjustment covered four original versus market comparisons and 16 variants each compared with original and market. The smallest adjusted p was 0.1592. Repeating with 19 two-week blocks gave a minimum of 0.0985. This larger family answers a different question from the [original seven comparisons](2026-12-29-nhl-v3-ml-validation.md). S1 GradientResidual improved by 0.001478 against its original fit (nominal p 0.0355, adjusted p 1.00) and still trailed market.

## How unusual was the flagged row?

Across S3 GradientResidual forecasts the mean absolute change was 2.17 percentage points, the maximum 10.20 and 68 crossed 50%. Even S1 moved one forecast by 5.98 points. To gauge ordinary sensitivity, a separate **post hoc** check removed each of the nine April 15 games in turn. It measured movement only, without grading outcomes or selecting a fit. The flagged removal reproduced the S1 forecast hash.

| Model | Mean absolute change after removing flagged game, points | Median for eight other removals, points |
|---|---:|---:|
| BaseStructural | 0.0229 | 0.0141 |
| OffsetLinear | 0.0337 | 0.0193 |
| GradientResidual | 0.9168 | 0.9007 |
| MarketStructuralGBM | 0.7327 | 0.7456 |

GradientResidual averaged 0.72 to 0.97 points across the eight controls. The flagged game caused 34 threshold crossings versus 27 to 43 for controls. All four mean movements were within their control ranges. These controls show that the boosted models can move this much when a single training row changes. They cannot establish whether the original formula leaked information. Keep it flagged.

## Verification and decision

Use the [private archive definitions](2026-12-29-nhl-v3-ml-validation.md#reproduction-and-next-step) and [reproduction script](../reproduction/nhl-2026-12-04/v3_training_sensitivity.py) from the reproduction directory. V3 master SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8 and schedule 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8. The script also checks the pinned manifest and walk-forward table. Run in Python with assertions enabled.

```python
from pathlib import Path
from v3_training_sensitivity import ledgers, digest
root = Path.home() / "Documents/ChatGPT/Gambling/outputs"
vdir = root / "NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3"
later = root / "NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
package = Path.home() / "Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
for name, data in ledgers(vdir, later, package):
    assert data == Path(name).read_text(encoding="utf-8")
    print(name, digest(data.encode()))
```

Repeated execution matched all four LF-normalized ledgers.

| Evidence | SHA-256 |
|---|---|
| [Training counts and forecast hashes](../reproduction/nhl-2026-12-04/v3_training_sensitivity_provenance.csv) | 4767f2a3915e3f8847f0bdcb6066a16d3e1540d6d7680f2f5412dd44c3b9e7ef |
| [All metrics](../reproduction/nhl-2026-12-04/v3_training_sensitivity_metrics.csv) | 8dc11c9a9ebbaad331ffd5bfba79caf92c095259a4b050869cc795d212390ae7 |
| [Paired comparisons](../reproduction/nhl-2026-12-04/v3_training_sensitivity_comparisons.csv) | 7c616d9620737b0c7b4ac7b628a748b3ef84358abaf7d310388f96982209468e |
| [Same-date controls](../reproduction/nhl-2026-12-04/v3_training_sensitivity_controls.csv) | 6034c2c7d111b84e75f01dff301cfbd3dd2d4b7ddb36f8c1499a15b6daaea598 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 44 tests including [new tests](../reproduction/nhl-2026-12-04/test_v3_training_sensitivity.py). `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. No test failures in the final runs.

Continue the [prospective check](2026-12-29-nhl-prospective-watch.md). Next compare historical OffsetLinear and MarketAnchor calibration by predeclared season phase, keeping the later test outcomes sealed. The missing original v0.1 definitions, dispatch order and forecast receipts still block replay and dependent discovery. No research tiers, authority change, Kelly sizing, cash P&L or operational changes.
