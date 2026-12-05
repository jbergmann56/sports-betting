# Saved export provenance recovery pass — 2026-12-05

## Objective and hypothesis

Continue from PR #26 head `70bc4dff40e40d293427c700c89b5681dd62a3b6`, after reading VERIFICATION_LEDGER_EVALUATOR.md and the latest PLAN_B.md. Resume the pending complete-platform-export search from [the Week13 source audit](WEEK13_SOURCE_AUDIT_20261204.md). No completed finals verification, numerical replay or evaluator integration is repeated.

Hypothesis: the complete platform export, core intake, settings export or a separately catalogued original-authorities package supplies the exact Week13 50-game quote capture, November 25 slope-build source, or the older training-feature generation lineage.

**Finding:** no exact Week13 target filename, content reference or exact quote/feature-copy hash occurs in the bounded platform scans below. The separately catalogued authority archive was successfully recovered after a transient service error; its original NCAAFB package matches the published checksum, but six key files match already examined Week11 sources byte-for-byte. The old export's unavailable-file description is historical, not a current access conclusion. Historical feature chronology and Week13 per-price/feature timestamps remain unresolved.

## Exact sources, population and inclusion

| Saved source | Persistent ID | SHA-256 |
|---|---|---|
| SAP_v06_Gambling_COMPLETE_2026-11-26.zip | libfile_7d99a41b74208191a1092614fbcf2826 | 0efe2724c645cf97e0e7ce32dfa74c6f94a90e63e7cab50f5662d16fc1951d8d |
| SAP_v06_Gambling_CORE_INTAKE_2026-11-26.zip | libfile_909bcf3f406c8191985f099581e53994 | b06d56380db98d9715eaa316de225d0dc0fd2b8c94b034a77cbc908f25010b7d |
| GAMBLING_PROJECT_SETTINGS_EXPORT_20261128.zip | libfile_0e60acba7cbc8191a3e7e764a2d9357f | 9ced52e82c115d172e2542118c77a08167e84ac3a9850249cd9f7621f55b5138 |
| GAMBLING_RECOVERED_AUTHORITIES_EXISTING_MODELS_20261117.zip | libfile_f1ef562600a48191abfe908896508d11 | 6d1ad03b2bfcca1bbc87e34d65be0ec5c2f5ec03f04893a06db52e58e6917de6 |

The [machine-readable receipt](evidence/20261205_export_recovery/export_recovery.json) records exact outer/nested hashes, search scope, index validation and comparisons. Raw multi-sport and personal source artifacts remain outside Git. No account databases are queried and no account figures are adopted.

Targets:
- NCAAFB_20261125_EVENING_BOVADA_CURRENT_QUOTES_50G.csv
- NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv
- ncaafb_week13_slope_parity_20261125.py

Use all file member names in each listed scan, not only sport-named files. Inspect text members with extensions .py/.json/.md/.txt/.csv/.yaml/.yml/.sql for the exact target strings and compare their bytes' SHA-256 to the recovered quote/feature copies. Recurse into the platform's original rolling archive and the recovered authority archive's original NCAAFB package. Other nested sport/account archives are not searched internally. Binary workbooks/databases are excluded from content-text matching. These limits prevent a bounded negative result being mislabeled an exhaustive search of every possible renamed source.

## Model family, release and timing context

No model is run or fit in this pass. Preserve Champion `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028`, provisional Challenger-1 mapping `FROZEN-CONTINUOUS-v1-20261023`, and Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`. No distinct Challenger2 release is recovered.

The relevant Week13 board still has no exact quote capture timestamp or native capture manifest. The feature table still has no execution timestamp/input-cutoff manifest. Historical 762 training/142 holdout rows still lack point-in-time feature/quote timestamps. The previous saved pregame artifact checkpoint remains evidence of saved outputs, not per-price/feature certification.

The complete export's own manifest says built_utc=2026-11-26T14:12:34.241019+00:00 and explicitly limits coverage to artifacts available in that source runtime. It does not claim full project completeness. Its nested rolling ZIP is 62,037,180 bytes, SHA-256 recorded in the receipt, distinct from the later 175,614,326-byte recovered rolling copy used in earlier audits. Neither the November26 filename nor the newer packaging time makes enclosed files current November25 captures.

## Method and comparison baseline

Read-only ZIP member/name scans, text-reference scans, exact file hashes and source-index checks. Baseline is the exact recovered Week13 dependency copies and previously verified Week11 source bytes, not a new model or probability estimate.

The full export's catalog/PYTHON_SOURCE_INDEX.csv has 36 NCAAFB-indexed Python rows, representing 13 unique module hashes across 11 basename labels. Every indexed NCAAFB source file matches its catalog hash. Repeated archived copies of build11.py/ratings_tail.py/replay.py are not separate feature-generation discoveries.

The export's catalog/MISSING_ASSETS.json points to the original-authorities archive, describing an old raw-access failure. Current saved-file search found that exact archive. An initial retrieval encountered HTTP503; a later retry succeeded. Do not treat either the old catalog label or the temporary service error as proof of permanent unavailability.

## Quantitative results

| Scanned container | File members | Text members scanned | Exact Week13 target hits |
|---|---:|---:|---:|
| Complete platform ZIP | 539 | 505 | 0 |
| Its nested original rolling ZIP | 1,247 | 1,239 | 0 |
| Core intake ZIP | 22 | 21 | 0 |
| Settings export ZIP | 66 | 66 | 0 |
| Recovered-authorities original NCAAFB ZIP | 44 | Text/source members inspected for target strings | 0 |

The first four rows also have zero exact quote/feature-copy SHA-256 matches among scanned text members. Containers overlap; counts must not be summed as independent unique artifacts.

| Additional source check | Result |
|---|---:|
| NCAAFB Python index rows / distinct hashes | 36 / 13 |
| Indexed source hashes matching | 36/36 |
| Recovered original NCAAFB ZIP checksum | Matches catalog |
| Original package size / members | 1,606,444 bytes / 44 |
| Key files compared to prior source-repro bundle | 6/6 byte-identical |
| Staging rows across older training/holdout years | 4,382 |
| New independently timestamped historical feature rows | 0 |
| New games admitted to prospective validation | 0 |

Recovered NCAAFB ZIP SHA-256: d69c731fe77421e122f95f854298c64cbe2417d3bd0e9fd25b017136ca958fdb. Compared members: build11.py, ratings_tail.py, score_both.py, inputs/evidence/replay.py, results/schedule_through_week10.csv and results/features_weeks8_11.csv. Original archive verified, no original entry point executed.

## Historical staging lineage

The complete export includes the same NCAAFB_DB_CLEAN(3).csv hash already used for the 904-row lineage check. Its 6,079-row reconstruction staging file adds source-label columns, but does not resolve point-in-time generation.

| Staging season | Rows |
|---|---:|
| 2018 | 236 |
| 2020 | 202 |
| 2021 | 802 |
| 2022 | 1,525 |
| 2024 | 1,617 |
| Total older training/holdout-year staging rows | 4,382 |

These are staging records, including repeated/conflicting records, not the 904 retained independent training/holdout rows. No previous exclusions are changed.

All 4,382 older-year rows label Record/Game/Market Source as Existing authoritative master, SRS Source as Existing authoritative master / repaired where applicable, Reconstructed as No and Reconstruction Scope blank. These generic labels provide no per-game observation timestamp or actual SRS/slope-generation code identity. A source label does not authenticate pregame availability.

## Uncertainty, calibration and limitations

This is descriptive provenance research. No predictive accuracy, Brier score, log loss, calibration parameter, ROI, P&L, sizing or promotion result is added. The existing Week12 interval still includes zero improvement. Sample size for newly validated forecasts is zero.

Exact-name/text/hash negatives do not prove that arbitrarily renamed raw captures or an unreviewed saved source contain no useful evidence. The recovered original Week11 package supports previously established 2026 feature lineage, not the older training generator or Week13 quote timestamp. A packaging manifest and byte equality establish artifact identity, not historical feature availability.

The HTTP503 was transient and resolved. No current source-access failure remains for the four named bundles. This does not certify completeness of every connected source or original sport conversation.

## Decision impact and next unblocked task

The bounded platform/export recovery subtask is complete and should not be repeated without new source versions. Historical chronology and Week13 timing remain explicit blockers to verified multiweek performance claims. B2/B5/B8 stay Partial; B6/B7 stay Pending. No probability or eligibility authority changes.

Next unblocked B8 work: implement a research-only adapter for the already recovered fixed Week12 cohort under PROBABILITY_OUTPUT_CONTRACT.md. Emit supported Shadow estimates on both sides with separate original eligibility, model identity, exact saved quote time, declared vs verified feature cutoff, research/approval state and unsupported reasons. Preserve nulls where exact feature timing is unknown; do not convert a declared date into an invented UTC observation. Preserve selective Champion/Challenger coverage without manufacturing opposite-side probabilities or extrapolating their gates.

The adapter can advance coverage/accountability while prospective validation remains blocked. It must not modify a frozen scorer, probability, tier, eligibility, sizing, operational betsheet or authority record. Continue source recovery only on new identified leads; hold broader validation until its inputs permit it.

## Verification and reproduction

Open the named ZIPs using Python zipfile; inspect the exact members listed in the receipt. Match target basenames, search target UTF-8 strings in the enumerated text formats, and compare hashlib.sha256(member_bytes).hexdigest() against target/current-copy or catalog hashes. Compare the six original NCAAFB members to the earlier saved GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip under NCAAFB/nov08_week11_rollforward/.

Two complete platform-inventory runs produced byte-identical receipts before the successful follow-up archive retrieval was appended. Coverage assertions passed for outer counts, nested count, all36 source hashes and 4,382 older-year staging rows. Follow-up checks validate the original nested ZIP checksum/member count and all six prior-source equality comparisons. Documentation and aggregate evidence only are committed; no executable repository code changes.

No finals verification repeated, no modeldata import or receipt claimed, no actual cash P&L inferred, and no wager placed.
