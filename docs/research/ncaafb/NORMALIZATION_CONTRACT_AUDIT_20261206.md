# Frozen spread normalization contract audit — 2026-12-06

## Objective and hypothesis
Continue PR #26 at `25c6a2c2a5fe556c2a376775294bd51252558bc7` after reading VERIFICATION_LEDGER_EVALUATOR.md, latest PLAN_B.md and the probability output contract. The next source task is the declared Champion/Continuous Z-normalization contract behind the observed Nov24/Nov25 divisor difference. Do not repeat feature generation, probability replay, finals verification or model fitting.

Hypothesis: retained release/builder/scorer artifacts may specify a fixed numeric divisor or a rolling reference rule sufficient to explain the two feature paths. **Finding:** the retained README explicitly describes an expanding Week8+ denominator; four builder/replay contexts use cumulative within-season sample SD (ddof1), including the target week's supplied feature rows. Three scorer contexts consume precomputed Z. No fixed scalar policy is recovered. Exact Week13 reference membership and independent as-of authority remain unresolved; neither divisor is selected or promoted.

## Exact source versions and reviewed population
The current authoritative branch provides these files at the head above:
| Git source | Blob SHA / role |
|---|---|
|[legacy_models/ncaafb/authority.json](../../../legacy_models/ncaafb/authority.json) |f64f7b1a71eeeb5f17ce9236b56ad7385996a164; calibration/input-construction declaration |
|[legacy_models/ncaafb/build_features.py](../../../legacy_models/ncaafb/build_features.py) |3b0b715c28c8b5cd0160e4805a20d96cd71c86a0; Week8–10 feature construction |
|[legacy_models/ncaafb/score_both.py](../../../legacy_models/ncaafb/score_both.py) |03962cb2944505bc5043122d050a9e7909c1529e; Week10 saved scoring context |
|[legacy_models/ncaafb/README.md](../../../legacy_models/ncaafb/README.md) |07d6aa73cc6d4bf89226dcd702260bd25e9bb2d0; expanding-denominator description |

Saved original project artifacts supply additional context beyond Git:
| Archive | SHA-256 |
|---|---|
|GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip |d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf |
|GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip |6d1ad03b2bfcca1bbc87e34d65be0ec5c2f5ec03f04893a06db52e58e6917de6 |
|GAMBLING_DAILY_FEATURE_AUDIT_V6_20261117.zip |9964339ac83eb3d285faae393b017a640c5d53c86c6adb8799ae3757fb2b08b1 |

From the rolling prefix NCAAFB_20261117_134423Z_WEEK12_RESEARCH/, review only the nonfinancial model/normalization portions of scorer/inputs/authority.json, UNCHANGED_RELEASE_REGISTRY.json, scorer/ratings_tail.py, scorer/inputs/evidence/replay.py, scorer/score_both.py and BUILD_RESEARCH_FEATURES.py.

The recovered-authorities archive contains original_archives/NCAAFB_week11_complete_dual_score.zip under its root directory. Nested ZIP SHA: d69c731fe77421e122f95f854298c64cbe2417d3bd0e9fd25b017136ca958fdb. Review its matching authority/builder/replay and Week11 score_both context, not account/wager files. V6 daily_features/other_sports.py has SHA15767c1b1c3ef7300496a338d29281af3fe39c1ae4b0514bf4a11d0817a1e0bb.

[Machine-readable evidence](evidence/20261206_normalization_contract/review.json) records exact member hashes, line numbers and narrow relevant snippets. This is a targeted source-contract audit, not a re-execution of prior recovery/parity checks. No source code runs. Existing source IDs/recovery receipts remain in [the implementation audit](FEATURE_IMPLEMENTATION_AUDIT_20261204.md) and [saved-export recovery](EXPORT_PROVENANCE_RECOVERY_20261205.md).

The previously mapped auxiliary path legacy_models/ncaafb/tools/score_all.py returns404 at this head; directory inspection shows README, authority, build_features and score_both. That precise path absence does not establish global source unavailability. Conclusions use available Git sources and saved original packages.

## Model family, release and cutoff boundary
Champion remains NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028. Continuous remains FROZEN-CONTINUOUS-v1-20261023 with the existing provisional Challenger1 alias. Champion's authority describes existing input construction unchanged and future updates to pregame rating/slope inputs without automatic calibration refit. The retained README also says the original continuous posterior is unchanged.

The saved operational registry snapshot separately identifies NCAAFB_WEEK11_CHAMPION and limits its own frozen input dates to November12–14. This is not new Week13 operational authority and does not supersede separate current operational work. Calibration identity, archived date coverage and a research feature extension are different decisions.

Shadow's NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119 release and raw-slope mathematics are untouched; Challenger2 remains unidentified. Probability coverage stays separate from betting eligibility.

This audit recovers an algorithmic normalization rule, not an independently timestamped input-membership receipt. Exact Week13 quote capture, feature cutoff, model-score execution and reference-population as-of remain unknown. Historical training generation/timing remains unresolved.

## Method and source declarations
Read the source as text, isolate normalization and input-consumption expressions, and compare rule shape and authority scope. Do not import/exec source modules, run matrix solves, derive probabilities, evaluate gates or select a replacement scaler.

| Source context | Exact rule/behavior | What it establishes |
|---|---|---|
|Git build_features.py, lines8,38,46 |FBS-v-FBS regular-season input; feature rows Weeks8–10; each week's slope divided by SD of feature rows through that week, ddof1 |2026 rolling feature-frame rule, not a constant scalar |
|Original Week11 ratings_tail.py, lines8,16 |Feature rows Weeks8–11; same per-week cumulative SD |Same rule in retained original roll-forward |
|Historical replay.py, lines27–33 |Separate2023/2025 season loop; cumulative per-week SD within each season's feature frame |Reconstructed historical-season rule, not authentication of older training generation |
|V6 compute_cfb_features, lines58,74,90–93 |Feature rows Weeks8..through_week; sigma from late.week<=wk; divide current-week slopes by sigma |Recovered parameterized2026 implementation; no quote/EV filter on denominator |
|Week10/11/12 score_both.py, lines8,24,27 |Load stored feature Z; apply original source logic using it |Scorers consume precomputed Z rather than rebuilding a fixed divisor |

The algorithmic form is:
```python
sigma = feature_rows[feature_rows.week <= target_week].SlopeDiff.std(ddof=1)
Z_for_target_week = SlopeDiff_for_target_week / sigma
```
The feature frame starts at Week8. In the historical replay it is constructed separately by season. In the2026 builder, the caller supplies that season's schedule. Target-week feature rows participate even though their games are not complete; underlying ratings/slopes use prior-week information in the retained implementation. Current-week feature inclusion is not itself proof of future-outcome leakage. Independent availability of every input still requires separate evidence.

No quote availability, EV, selected side, tier or eligibility filter appears in the denominator expression. A priced roster and an archived schedule can therefore yield different scalers if their membership differs; the shared algebra does not make the populations interchangeable.

The original scorer reads Z from its feature CSV. The Continuous source uses the stored absolute Z in its frozen posterior expression; Champion uses its existing source grouping logic. This audit records those dependencies without recomputing a single gate, probability, EV or allocation.

The calibration authority has no explicit normalization/sigma/scale/std key and does not name a fixed denominator. Its Scope and FutureScoring declarations preserve feature construction and calibration boundaries; they do not specify a versioned Week13 schedule-membership manifest. The README's expanding-denominator statement and source expressions supply the algorithmic rule, while exact data membership/cutoff remains an input-provenance question.

## Comparison with the observed Week13 paths
Reuse, without recalculation, the [65-game feature-lineage audit](WEEK13_FEATURE_LINEAGE_20261206.md):
| Observed path | Reference population | Divisor | Contract assessment |
|---|---|---:|---|
|Nov24 recovery writer |307 retained historical+69 full-roster slopes |approximately2.416120205 from rounded exports |Roster-augmented population; source writer explicitly uses full69 |
|Nov25 stored features |307 retained historical+65 archived-ID slopes |2.4260393184964273 |Numerically consistent with the unaugmented retained schedule population |
|Recovered general rule |Within-season Week8..target-week feature rows |Rolling sample SD |Does not independently certify either Week13 membership/as-of |

The four added roster matchups and missing archived IDs were documented previously. The Nov25 path matches the recovered rule's shape for the retained65-ID schedule; the Nov24 path expands the supplied population to69. This does **not** certify that65 is complete, that69 was authorized, or that a production source should be repaired. Neither a constant2.416 nor a constant2.426 is the recovered general policy.

The earlier approximately0.409% Z-magnitude difference and raw slope agreement within2.90e-14 are descriptive source results, not new results calculated here. No model coefficient, source feature, old projection or operational output changes.

## Quantitative scope and uncertainty
| Audit measure | Result |
|---|---:|
|Builder/replay contexts with cumulative sample-SD rule |4 |
|Scorer contexts consuming stored Z |3 |
|Fixed numeric divisor policies recovered |0 |
|New approved reference populations |0 |
|New independently timed prospective games |0 |
|Source scripts executed / probability or gate recalculations |0 /0 |

These are source-coverage counts, not independent model observations. This run estimates no Brier/log loss, calibration slope/intercept, uncertainty interval, ROI, drawdown or actual cash P&L. Existing Week12 outcome evidence and uncertainty remain unchanged. No comparative predictive superiority or promotion conclusion is supported.

The2023/2025 reconstruction code is not the original generator for Shadow's762 training rows from2018–2022 or142 holdout rows from2024. Champion's authority describes a different45-contract calibration population (2023–25 frozen41 plus4 Week8 2026 contracts). Do not conflate those cohorts or claim that one recovered normalization expression authenticates every training feature.

## Decision impact, blockers and next task
The fixed-versus-rolling source question is resolved for the reviewed implementation lineage: rolling, within-season, Week8-through-target, ddof1. Exact Week13 membership completeness, original writer execution, native quote capture and historical feature timing remain unresolved. B2/B5/B8 stay Partial; B6 sizing and B7 promotion stay Pending.

Next safe training-provenance task: inspect existing calibration receipts first, then recover or inventory the exact original45-contract Champion calibration ledger and reference-feature/cutoff metadata from retained/connected artifacts. Preserve the distinction between its2023–25+Week8 population and Shadow's2018–2024 raw-slope cohort. Do not repeat completed probability replay, refit calibration, derive historical cash P&L or promote a replacement scaler. If the exact ledger is absent, record the precise searched sources and missing receipt rather than substituting a reconstructed population.

All frozen model identities, tiers, eligibility, sizing and operational betsheet authority remain unchanged. No wager, modeldata import/receipt or actual-account result is inferred.

## Verification and synchronization
Documentation/evidence only; no scorer or research-code change and no new model execution. Selected nonfinancial authority fields match current Git and the saved source authority. Source expressions and immutable member hashes support all four rule contexts/three scorer contexts; evidence excludes authority sizing/account fields and historical wager records. Original saved source archives remain unchanged. Published evidence is compared to the reviewed supplement, and GitHub documentation/regression/frozen-history checks are inspected after synchronization.
