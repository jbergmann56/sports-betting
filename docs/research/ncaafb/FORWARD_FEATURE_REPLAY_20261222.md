# Forward feature and frozen-coefficient replay — December 22, 02:00 Central

Continues the night beginning December21 and its existing plan. Parent8679c23f8a80eb78e23d7e39f4deba9b535c5cbf. Required evaluator, latest PLAN_B, probability contract and reporting instructions read first. N21-2f was the final pending task. PR26 remains closed/unmerged historical context. No new model authority is granted.

## Objective, hypothesis and baseline

Test whether the31 active forward games reproduce from their original masked current-season panel, original venue evidence and frozen coefficients. The hypothesis is numerical consistency between source-defined features, cached inputs and stored predictions. Baseline is the exact original active forward.csv and parameters.json, rather than outcomes or a newly fitted model.

Newer scratch copies were missing after workspace maintenance. A saved research ZIP was located in Library, and the directly identified original Drive files were recovered for this audit. No user upload was required. Eight supporting originals plus the active receipt were restored and checked through their original hash chain. Raw account fields and private download links are excluded from this checkpoint.

## Sources, inclusion and chronology

The original input-run folder is1F0ufrBCJcPLXdHs3vGpbb6vxnK_kENiJ,run20261220T135033Z_24fd1e67. Its receipt hash3924ef94ae5edc0b343542230dde0f45694ee2dd83a607c327f79f701d9f417e matches the active parent pin.

| Original input | SHA256 |
|---|---|
| model_input.csv | df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681 |
| features.csv | 3a3ba4c4aab61432daaea72a0654e22962fb987577cff3c1b4b9dfd7133a4849 |
| postseason.json | 27a55bee39823c761383024e814795859160c5077211d918fb05c6d5072e246a |
| espn_bowls.json | bfb0d38111c2a91cfa67c36de8ae5552947821a811a62d90a7ccee28d59d927b |

The active forward, excluded and parameter files also match their original receipt. Exact IDs and source-definition paths are in[source_manifest.json](evidence/20261222_forward_features/source_manifest.json). Only safe aggregate results and the isolated audit utility are published.

Include all31 active forward games and all3 stored variants. Preserve4 excluded games as BLOCKED_REPEAT_POSTSEASON with no filled probabilities. The panel contains823 rows, comprising775 prior regular/championship rows and48 masked postseason targets. The feature cache contains48 target records. Only31 forward records are selected for prediction replay. Excluded and other masked targets add no scored forecasts.

Release NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 remains research-only. Variants are r1,strength,active. Feature cutoffDecember15 22:18:26UTC. Input-run observationDecember20 13:50:34.198141UTC, selection13:50:40.382699UTC andscore13:50:44.097010UTC. These are the parent input-run clocks. The separate active forecast freeze/seal remainsDecember20 17:56:59.454892/17:56:59.870634UTC. Original active quotes remainDecember20 13:45:26UTC,received13:50:38.607544UTC. Scheduled starts spanDecember21–January3 and are never used as capture timestamps.

## Method and new results

An isolated research utility reconstructs the12 cumulative team-rating systems for weeks4–15 using the original sum-zero least-squares feature definition, original prior scores, three-game minimum and2.5-point non-neutral adjustment. Every prior game must be completed and at least24hours before the feature cutoff. This recalculates original rating features. No predictive-model coefficients are estimated, optimized or changed.

Calendar slope uses weeks12–15. Active slope uses the last4 played weekly observations with weights[-.3,-.1,.1,.3]. Original ESPN participant IDs, canonical schedule participants, starts and boolean neutral-site evidence are checked. Stored feature fields and cached calendar slopes are compared at1e-8 tolerance.

The31 reconstructed feature triples feed the3 original parameter arrays through their original linear margin and logistic win equations. Original outputs remain unchanged. The separate scalar check also applies those fixed equations to the exact stored inputs.

| Check | Verified result |
|---|---:|
| Masked postseason target rows | 48/48 |
| Forward participant/start mappings | 31/31 |
| Played-week sequences | 62/62 |
| Cached calendar slopes | 31/31 |
| Replayed margin/win cells | 186 |
| Predictive coefficients fitted or changed | 0 |
| New outcome games/prospective admissions | 0/0 |

| Variant | Maximum reconstructed margin difference | Maximum reconstructed win-probability difference |
|---|---:|---:|
| R1 | 4.263256414560601e-14 | 1.5543122344752192e-15 |
| Strength | 5.46229728115577e-14 | 1.3322676295501878e-15 |
| Active | 5.417888360170764e-14 | 1.3322676295501878e-15 |

Maximum feature differences are9.592326932761353e-14(SRS),5.573319583618286e-14(calendar slope),4.574118861455645e-14(active slope). Using exact stored inputs, margin error is0 and maximum win error2.7755575615628914e-17. These are numerical parity errors, not predictive errors against outcomes.

| Last4 played weeks | Team rows |
|---|---:|
| 10/11/12/13 | 42 |
| 9/11/12/13 | 6 |
| 11/12/13/14 | 10 |
| 9/10/11/13 | 3 |
| 10/12/13/15 | 1 |
| Total | 62 |

None of the62 active team histories uses exactly12/13/14/15. The panel's week13/14/15 prior populations are69/10/1 games. This clarifies the operational difference between active-played-week and calendar-week features without estimating their predictive benefit.

## Validation, uncertainty and decision

Six focused tests pass, covering the original full replay, an independent trend/logistic oracle, corrupted source bytes, late prior games, masked-target leakage/duplicates and intentionally altered predictions. Deterministic JSON replay is byte-identical. Source modules were not imported. No model training, probability imputation, paired performance rerun or outcome verification occurred.

External layout uses forward_originals with the files listed inmanifest. Reproduce:
```sh
OPENBLAS_NUM_THREADS=1 python -m unittest test_forward_feature_replay -v
OPENBLAS_NUM_THREADS=1 python forward_feature_replay.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
Full application regression and frozen suites were not run for this isolated research utility. GitHub readbacks/check availability are reported in the run response.

Decision supported: the31 active forecasts are numerically reproducible from their recovered original panel and fixed parameters. Independent feature/forecast possession, original active training-matrix identity and predictive usefulness remain unresolved. The93 binary win scalars remain separate from eligibility. No spread/total push probability is inferred. Brier/log-loss, calibration confidence intervals, ROI and actual cash P&L are unavailable for this run. This is retrospective reconstruction with synthetic fault tests, without new held-out or prospective performance evidence.

Frozen Champion, Challenger, Shadow, tiers, eligibility, sizing and operational betsheet authority remain unchanged. Manual lines only. No modeldata import is claimed.

## Full plan and next task

N21-1 manual writer/normalizer and distinct original P7-linked P6 runtime/full-tuple recovery remain open. N21-2a–2e are complete within their documented limits. N21-2f current panel/feature/fixed-coefficient replay is complete. Later authenticated target observations remain open. N21-3 supported incremental evaluation is conditional. N21-4 synchronization and6AM once-counted reconciliation continue.

B1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation andB8 probability/eligibility remain Partial. B6 portfolio/sizing andB7 promotion remain Pending. Historical independent timing,the actual original active fit matrix andthe Texas–Wake Forest provider crosswalk remain unresolved.

NEXT N21-2g screen newly saved later target observations first. If unavailable,derive the274-row active training-feature audit matrix from the original pinned historical panels without fitting predictive coefficients. Label it a reconstruction and retain the distinction from original runtime execution. Check historical active feature construction without repeating119-game paired performance. No new user decision is needed for this read-only research.
