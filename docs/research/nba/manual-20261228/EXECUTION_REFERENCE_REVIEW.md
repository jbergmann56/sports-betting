# Original execution reference trace — December 29, 2026

Manual continuation at 04:45 America/Chicago, night **20261228**, after the verified scheduled 4 AM checkpoint. Not a 5 AM run. The same [nightly plan](../night-20261228/PLAN.md) applies. The [bounded reference plan](EXECUTION_REFERENCE_PLAN.md) was recorded at 6a01d43fabef59b58912fa8f1959ae6da2428124 before source inspection. Prior completed audits/cohorts were not repeated.

## Objective and decision criterion

MOD-01 / N28-02: determine whether the October 24 freeze's two unresolved hashes point to original fit/selection execution records, rather than another rebuilt scoring artifact. Hypothesis: the references could recover contemporaneous membership or timing evidence. Baseline: their original targets were unresolved in TRAINING_EVIDENCE.md. Certification requires source-bound original per-fold training/evaluation identities or digests, executed model/selection chronology, nested forecasts where required, and relevant historical feature/quote availability. Merely matching names, counts, declarations or source hashes does not satisfy that criterion.

## Attempts, scope and provenance

The requested Gambling project chats “NBA Model” and “NBA Data Clean” were not accessible: personal-context retrieval returned “Personal context is unavailable for this conversation”; the live ChatGPT interface was signed out. No chats were inspected, no login attempted, and no conclusion about their contents or existence follows.

A two-title Library lookup returned no exact named-chat exports. A bounded content fallback returned data/report files rather than chat access; those unrelated contents were not adopted as execution evidence. Exact chronology_sha256 / prior_replay_sha256 lookup located the existing freeze and its producer. Reading the producer's source identified the two exact filenames; title lookup then recovered those specific artifacts. No package/workbook inventory or outcome search ran.

Four original Library sources were privately materialized, size-checked and SHA-256 pinned. No private rows, quotations, account or wagering values were published. The producer was parsed as Python AST, never imported or executed. Library timestamps are storage metadata, not independent proof of an original fit or pregame execution.

| Artifact | Library reference | Bytes | SHA-256 |
|---|---|---:|---|
| NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json | libfile_c804541dd04481918ee64375bdff7d09 / v1 | 1,307 | 32271aaddc6378c017c56ac04de76e8fa4d6829b870c839df00f8041f9835acc |
| nba_v27_oct24_verified_board.py | libfile_9742b97ccf78819181f5e3dd2603a0e7 / v1 | 18,177 | a213256e3c8c34577dbdc8f66eaef762890c70a7b8c017e0f11f706961b5cde3 |
| NBA_V27_1_RECONCILED_CHRONOLOGY_10252.csv | libfile_a9cc5ef44bec8191bf34e7f8c565ced0 / returned storage version 0 | 1,619,042 | 0ef20ced8cf7891186020dd7066d7c5166c23d946b68f0ffc32effde7f5a945f |
| NBA_V27_1_OCT24_DUAL_MODEL_SCORING_REPLAY.csv | libfile_c9a996abd4f88191aec4851e5891f030 / v1 | 13,553 | 831d8c96f5d1dde41efe5ac99a9c67c8a4a03942cded65af6eaf0817f25eb975 |

The chronology search initially returned null version metadata; the authorized materialization returned version 0. The exact returned file ID was used and the bytes matched the manifest. No version was guessed. [Safe machine results](EXECUTION_REFERENCE_RESULTS.json) contain schemas, counts and hashes, not rows.

## Methods and new findings

The read-only [verifier](../../../../scripts/research/nba_oct24_reference_trace.py) checks four exact byte pins, two AST variable-to-basename bindings, both digest expressions and both manifest digest values. It checks all chronology keys and dates; counts every replay row without outcome/return calculations.

| Reference | Verified target and coverage | Interpretation |
|---|---|---|
| chronology_sha256 | HIST → reconciled chronology; 10,252 rows, 10,252 distinct keys, 2018-10-16–2026-10-23 | Historical result input; not an executed training-membership ledger |
| prior_replay_sha256 | REPLAY → October 24 dual scoring replay; 48 rows / 8 game labels | Two scoring methods × 24 market rows, not 48 distinct games or nested fold forecasts |

Replay methods: **24 FROZEN_V27_PARAMS_REBUILT_FEATURES** and **24 NEW_EXPANDING_FIT_2026**; **16 ML / 16 spread / 16 under** across both methods. All 48 rows declare quoted odds untimestamped. These are recorded labels; the research-fit execution was not run or certified here. Neither method is the frozen R3 versus R4 paired prospective cohort.

Chronology flags declare 1,321 holdout rows and 8,931 non-holdout rows; market eligibility is true on 3,229 and false on 7,023. Those flags do not identify actual original executed fit sets. No intersection/reconstructed-training rerun was performed and the chronology's 10,252 rows are not a training size.

The freeze records generated_utc **2026-10-24T14:48:41.015169+00:00**, date October 24 and cutoff October 23; original_frozen_game_level_feature_parity=false and user_supplied_quotes_no_timestamps=true. Recorded generation time is not independent proof of original fit/selection timing. Eight slate games /24 market rows refer to the freeze's output, separately from the 48-row dual replay.

A bounded frozen CONFIG key inspection found authority effective date, source SHA, three market-selection rule fields and five fold-metric rows. Market-selection rules are not model-selection execution records. This inspection is not a global proof that original records do not exist.

## Validation and reproducibility

The source verifier is pinned on GitHub at e5644c3cbd5c6401353c8c0663ebc742e40743eb. Four byte-mutation negative controls and one missing-source control rejected as expected: **5/5**. The verifier was retrieved from GitHub and repeated against the same four private raw sources; the complete safe JSON result matched exactly. No archived code, fit, replay scoring, model metric or earlier completed suite/cohort ran.

Reproduction with private source basenames in a directory:

    python scripts/research/nba_oct24_reference_trace.py PRIVATE_REFERENCE_DIRECTORY

Only reference identity/schema checks are claimed; these controls are not independent model validation. The original October 29 forensic recovery report already states original fit script/prediction ledger missing. That is prior evidence, not newly established absence everywhere.

## Research decision and current status

Both explicit freeze references are now resolved. **Original executed training membership, selection clocks, nested fold forecasts and historical feature/quote availability remain unverified.** The certification gate stays open; MOD-01 remains in progress. The new trace supports classifying these files as result-input/rebuilt-scoring references, not certifying untouched games.

| Evidence population | Prior verified | This iteration | Current |
|---|---:|---:|---:|
| Historical R3/R4 pairs | 2,632 | 0 | 2,632 |
| Graded retrospective capture games | 154 (65 +89, unpooled) | 0 | 154 |
| Pending Dec 28 finals | 4 | 0 queried/graded | 4 |
| Certified untouched pairs | 0 | 0 | 0 |

No new accuracy/calibration/return/cash metric, confidence interval or profitability conclusion. No comparison change versus R4 can be estimated from this reference-only iteration. The October 24 replay is not added to any existing cohort. Frozen R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 baseline, R3 NBA_AUTHORITATIVE_R3_20261029 challenger and NBA_V3_FULL_MARKET_20261122 remain separate and unchanged.

Formal tracker unchanged: **0 complete /1 in progress /7 partial /31 pending** (39 total). MOD-01 in progress; MOD-02–05 and MOD-07–08 partial; MOD-06/MOD-09 pending; FEAT-01 partial; FEAT-02–11, EXT-01–10 and SIZE-01–09 pending. N28-01 discovery and N28-03 synthetic eligibility complete; N28-02 original execution and actual N28-04 prospective eligibility open; N28-05 due 6 AM. Mixed-history composition is already verified synthetically, not repeated here.

Last source metadata remains the actual scheduled 4 AM refresh: 16 backups/latest Dec28T160646Z; 23 NBA date folders/latest Dec28; zero newer date-named captures. Prior 57 LIVE/zero target-window records are carried, not rescanned. 2 AM remains unverified; current work is manual and creates no slot credit.

## Exact next task

At the next scheduled slot refresh scoped backup/run/capture metadata. Genuine Dec29–Jan25 candidates require original/source/index/receipt/registration/full-history/features, normalization, binding and private admission lock before querying admitted unique finals. No target finals were read here.

With unchanged metadata, follow one concrete original fit/selection execution reference from an accessible original record or connected chat export; do not repeat these two resolved hashes or package/workbook inventories. If such a reference is unavailable, record the access/evidence limit and advance an independently eligible research gate. Preserve actual training/selection, historical timing and prospective eligibility as separate open gates. Maintain the same Page, all 39 tasks, dated manual notes and prior-night summary; reconcile at 6 AM without retroactive slot passes. No refit, promotion, registry/runtime/capture/tier/sizing, V3 or Plan A change.
