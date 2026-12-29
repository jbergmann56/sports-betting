# Did V15 Count V6 use the earlier market weights?

December 29, 2026 from 7:52:48 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 7077bc5b50b6c4361e5a86b735a7cdd486c14900. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Fixed comparison design](2026-12-29-nhl-count-input-protocol.md) · [Pregame coverage](2026-12-29-nhl-prospective-watch.md)

**Equal game weights reproduced the frozen Count V6 coefficients. Applying the earlier V13 market weights changed them.** The 53 hybrid games had modest influence on fitted goal means. The Seattle–Vegas mixed pair alone had very little. This measures the sensitivity of the historical fit. It cannot determine which approach predicts future games better.

## Where the inputs came from

Revisited the [Gambling and archived model sources](2026-12-29-nhl-original-training-sources.md), October 8 NHL Betsheet OLD2 and the October 7 proposal thread. The archived NHL Model message 23365d6c-fff2-40df-a507-b2c7d820af86 on October 22 distinguishes evaluation by market provenance. Keep evaluation weights separate from fitting weights. The [earlier field ledger](2026-12-29-nhl-gap-editions.md) identifies the original price provenance.

The October 8 V12/V4 specification, Gambling/outputs/GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts/43_NHL_OU_DAY0_MODEL_SPEC_V4.json, identifies NHL-DAY0-MARKET-V1-2026-10-08. It describes gradient boosting on pregame inputs, snapping estimated lines to half goals, modeling fair Over probability and overround, and retaining a single observed price when available. Verified all five seasonal class totals and average weights against the 6,551 V13 rows. The rows retain the V4 authority label. The same package contains the later V5 totals specification. Historical identifiers remain unchanged.

- [All 54 inputs](../reproduction/nhl-2026-12-04/count_input_inputs.csv) match the exact line and fair Over field used by the V6 feature builder. For each of the 53 hybrid records the raw Over is blank. The Under and line match the later raw columns. The calculated Over and Under are consistent with the stored fair Over probability and overround after rounding. Intersected the implied probability range for the two-decimal Over with the ranges allowed by both six-decimal fields and the exact Under. Using rounded numbers directly misses the reported fair probability by more than half a final decimal unit on 51 of 54 records. All 54 have a nonempty intersection. This checks arithmetic, without authenticating an original quote or the estimator that generated the missing side.
- The 48 with an original archive Under carry market weight and confidence 0.80. Five Seattle games with later archive additions carry weight 0.80 and confidence 0.79. The separate Seattle at Vegas row 2021020191 is weighted 1.0 with an even-money workbook Over and a different source's −110 Under. Preserved the [separate timed −120 quote](../reproduction/nhl-2026-12-04/pre2023_gap_observed_under_2021020191.json) outside the fit.
- Used actual stored market weights for the diagnostic, including 0.45 on the Buffalo at Pittsburgh outlier 2024020057. Market confidence and market weight differ on 184 of 6,551 records. No weight or price changes made to the archive.

The exact October 8 inference code, training cutoffs and underlying boosting estimators remain unverified. A bounded search of NHL, hockey, betting and recovery files in Gambling, Downloads and project data inspected 11,734 text items and 89 ZIP containers. Searched Python, notebooks, R, JSON, Markdown and text up to 3.5 MB, including nested ZIPs below 160 MB through four levels, deduplicating archive members by CRC, size and suffix. Looked for one_side_observed_other_inferred, NHL-DAY0-MARKET-V1, day0_fair_over_p and day0_overround. No implementation found. Two entries for the [damaged V3 moneyline ZIP](2026-12-21-nhl-ml-v3-damaged-zip.md) could not be opened as standard ZIPs. Do not treat these checks as exhaustive or the filled prices as observable at the original cutoff.

## Registry identity

The V13 history package contains NHL_OU_V13_SEGMENT_REGISTRY.csv. Matched every field of its three rows to the V5 JSON and the workbook Segments sheet, with adjustment tolerance 1e-14. The rules concern offense acceleration, recent goals allowed and a totals gap. Reconciled all 16 validation row labels and observed selection and nonpush counts to the workbook. The archived 292 observed-price selections equal 245 in 2021–22 discovery plus 47 in 2022–23 selection. The retrospective seasons show only one and three observed selections. These historical counts cannot establish cash results or independent validation. No rule was executed. They cannot recover the October 7 [v0.1 puck-line and totals dispatch](2026-12-22-nhl-original-chat-rule-evidence.md).

## Fixed input sensitivity

First reproduced [NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22](2026-12-29-nhl-v15-count-training.md) in nine iterations. Maximum error was 2.19 × 10⁻¹³ for the 48 preprocessing values and 4.45 × 10⁻¹⁶ for the twelve coefficients and intercept. Retained the regularized Poisson objective with penalty 10 and an unpenalized intercept. Four research variants use prefix NHL-COUNT-INPUT-20261229-V1. WEIGHT changes only the objective and normalizes by the sum of weights, 3,675.35. The other variants remove the indicated games and estimate preprocessing again. All maximum gradient components were below 3 × 10⁻⁸.

[Changes in fitted total goals](../reproduction/nhl-2026-12-04/count_input_sensitivity.csv) are variant minus original on the 5,599 historical inputs. Common means use the 5,545 rows retained by every fit.

| Change | Fit games | Signed mean | Mean absolute | Max absolute | Common mean absolute |
|---|---:|---:|---:|---:|---:|
| WEIGHT · apply market weights | 5,599 | +.021177 | .024937 | .106174 | .024893 |
| HYBRID · omit 53 | 5,546 | −.002594 | .004699 | .033241 | .004680 |
| MIXED · omit Seattle at Vegas | 5,598 | +.000019 | .000024 | .000105 | .000024 |
| BOTH · omit all 54 | 5,545 | −.002575 | .004696 | .033253 | .004678 |

[Fit parameters](../reproduction/nhl-2026-12-04/count_input_parameters.csv) preserve scaling and coefficients by version. All season ends 2022–25 enter the original fit, including 1,398 historical test games. No performance inference, cluster interval, multiplicity test or model selection applies. A small fitted shift cannot validate historical prices. No new probability authority, sizing, cash results or betsheet change. Keep v0.1 replay and dependent discovery blocked on dated full definitions, dispatch, boundary and missing-feature handling and verified quote and forecast timing. The prospective holdout stays sealed.

Next check the V13 selection counts against available row-level evidence and the October 8 delivery, without reconstructing any missing rules. Determine whether the 292 historical selections can be identified by game, market, side and observed source before any comparison.

## Reproduction

From the [research directory](../reproduction/nhl-2026-12-04/count_input.py) use the private files from the [original Count replay](2026-12-29-nhl-v15-count-training.md) and settings export.

```powershell
python count_input.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_count_input -q
```

Initial check stopped because a season with zero members in one class omitted that key when counted. Comparing both as counters verified explicit zeros. Two successful runs matched all three tables. [Five focused tests](../reproduction/nhl-2026-12-04/test_count_input.py) passed. The final run additionally checked the registry workbook. Ancillary chat lookup retried with supported pagination and a display-only query stripped the UTF-8 marker. No source changes.

| Evidence | SHA-256 |
|---|---|
| Protocol, LF | 7ff20858143d2f288c1511867e01ba5d29e203da29508e2c35635fbdd48bdf82 |
| V4 settings | 37a806edaaebcf2056cb7f742e56e2e53d084f5f1dd31bd0ec4a5694b03db436 |
| V13 registry | c549605d8c6f3c3bfccd103ae72572eeeef8c87c7da42472f00381845ca24b24 |
| V13 workbook | 2981810ce91423ebd0b5787a7a6e2437cbdce40c8fff287712f0d61f2105b932 |
| Input ledger, LF | 4821cc11c9ab2fd7af0321c069844cd82cded49b3d0b60756fd24e3669c456a6 |
| Fit parameters, LF | 256eb4a340bf489367d36768ed1345b3480f7abe034cc3d0a6164212468b779b |
| Sensitivity, LF | 3f0d71b23c39f1a3a06584cbf89084f32c84f5ae154eebd8820947c2ab36c8eb |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 369 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:03 a.m. Central.
