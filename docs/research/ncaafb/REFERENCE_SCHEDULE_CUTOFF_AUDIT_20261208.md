# Champion reference schedule and cutoff audit — 2026-12-08

## Objective and hypothesis
Continue PR #26 from 4ab44cae8d1cd9db1af47ee13b03b8342c7baedf, after the completed original41 feature/reference crosswalk. Test whether the1158 primary-season reference rows trace to retained seasonal schedules with the same week/date mapping, and whether the declared latest prior-week input set contains the target game or games scheduled to start at or after it. This is a source/population/cutoff-structure audit, not a rating refit, probability comparison or historical availability certification.

## Original sources and provenance
- NCAAFB_CALIBRATION_CLOSURE_20261023.zip, saved source ID libfile_e967d562c3208191a8f7bb8850a73d54, SHA25687ba4bed5ed5aa90e11d073fe12d01972914f743d2dd07a1ce8d5ecd80433ea2.
- Original audit/all_final_features.csv, SHA256a5b0af6a75b1bd45acd03bd6c4c0ba92e138dc45ecd9105bb9a179991514e34c. The prior checkpoint verified this against the retained original receipt; its1857-row whole frame remains unchanged.
- Original audit/schedule2024.csv.gz SHA2562b9f86d67f592b9ec0e3941391afb82394666fbc6463863b58d001de3e044d53 and audit/schedule2025.csv.gz SHA2562f1e178b15aa1469398d88e58a66a4702a7190d939735a324f188b7559a3a749. Both match closure SOURCE_HASHES.json.
- Recovered saved Gambling/cfb_schedules_2023.txt, ID libfile_39f4d488a90c81918205c292658c0f66, SHA2567ffc245da1242fc44c021dae724029074aece78544ba498937cc7703417f0dff. Saved-file creation and modification metadata both show2026-09-11T17:36:35.470502Z.
- Original audit/replay.py and audit/all_seasons.py are read as text only. The former references the external project_sources/06-cfb_schedules_2023.txt path; the recovered filename lacks that staging prefix. Exact fields/population match, but no original closure hash receipt covers that external filename. Do not claim byte authentication of the originally referenced2023 file.
- [Machine evidence](evidence/20261208_reference_schedule_cutoffs/review.json) preserves source hashes, population counts, date ranges, prior-input set hashes by season/week, and explicit limits.

The2023 dependency was recovered from saved files rather than declared absent after a Git search. Raw sources are kept outside public Git; published evidence contains no wagering/account records or financial values.

## Model/release and cutoff contract
Champion remains NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028; this work traces its inherited historical Continuous-reference population only. Shadow's distinct historical cohort, the four2026 Week8 calibration additions and the Week12/13 forecasts are not recomputed.

The reviewed source filters regular-season FBS-versus-FBS games. Retained late features start at week8 and exclude December based on America/Chicago dates. Four rating checkpoints for target week w are w-4,w-3,w-2,w-1; the latest permitted rating input set uses completed games with source week<=w-1. Earlier checkpoints use subsets of that latest set. Here the audit inventories this latest set and screens its scheduled start ordering; it does not execute the least-squares rating solver or regenerate slopes.

Stored source week numbers remain unchanged. The test establishes equality of schedule and feature week/date fields, not a separately validated universal calendar renumbering rule.

Quote timing is unchanged: the prior checkpoint verified provider58 closing-price lineage but no observation timestamp. This task supplies no new bookmaker capture, feature-observation or score-execution clock.

## Method and inclusion/exclusion
Read schedule bytes, decompress2024/25 inputs and validate original compressed-file receipts. Filter each schedule to regular FBS/FBS, then Week8+ and non-December local dates. Require exact ID-set equality to its retained feature rows. Match game ID, source week, start_date, home/away names, neutral flag, scores, completed state and derived Chicago date. No name-only or nearest-date fallback is allowed.

For every retained target, inventory same-season source games marked completed and having an earlier source week. Check target exclusion and ensure each included game's scheduled start precedes the target's start. Record the latest prior start, minimum lead and unique prior-input ID-set hashes by season/week. This screening is an upper input-set check, not evidence that an original scoring job actually ran.

## Quantitative findings
|Season|Raw schedule rows|Regular FBS/FBS|Retained reference rows|Reference dates, Chicago|Field/date conflicts|
|---|---:|---:|---:|---|---:|
|2023|3734|750|363|2023-10-17–2023-11-25|0|
|2024|3801|753|395|2024-10-15–2024-11-30|0|
|2025|3831|762|400|2025-10-14–2025-11-29|0|
|Total|11366|2265|1158|Three separate seasons|0|

|Season|Input–target pairs screened|Target/same-or-later-start inclusions|Minimum lead from latest prior start|
|---|---:|---:|---:|
|2023|191326|0|67.0167 hours|
|2024|203796|0|67.0167 hours|
|2025|209276|0|66 hours|
|Total|604398|0|66 hours overall|

All1158 retained IDs match; no extra or missing reference game and no orientation/week/local-date/venue/score/completed-state conflict is found. The604398 pairs reuse many games and are not604398 independent statistical observations. Whole-season reference populations are not additional independent validation forecasts.

The screen finds no target or later-start result in the declared latest prior-week input set. A prior game's earlier kickoff, even by66hours, does not prove its final-result publication, original ingestion or rating build preceded a forecast. The completed flags and final scores are retrospective source states.

## Uncertainty and decision impact
This source audit strengthens structural chronology and recovers a source-matching2023 dependency. It does not certify historically available features. The2023 saved-file date is in2026, after its2023 games, and is not a2023 capture receipt; source-field agreement also cannot establish that the originally executed job used identical bytes. The2024/25 archive hashes establish retained bytes, not historical retrieval times.

Missing independent evidence remains: original rating/feature execution receipts and their as-of upstream result observations, native quote capture, and original selection/training chronology. Scheduled start_date and completed flags must not be promoted into those fields. Zero independent historical observation cutoffs and zero new prospective games are certified.

No Brier/log loss, probability calibration, confidence interval, ROI, drawdown or actual cash P&L is newly estimated. No claim of predictive superiority or fully leakage-free historical training follows. B1–B5/B8 remain Partial; B6/B7 Pending. All frozen releases, tiers, eligibility, sizing and operational betsheet authority remain unchanged; no wagers or modeldata import.

## Verification and next task
Read-only assertions passed for original2024/25 schedule receipts, unique filtered IDs, exact1158 reference ID-set equality, all compared fields/local dates and all604398 input–target start-order checks. The earlier original41/source normalization experiment was not rerun. This commit changes documentation and aggregate evidence only; no application/research executable or unit-test change. Inspect repository checks after synchronization; do not report prior test counts as new results.

Next bounded source task: inspect original calibration/validation support packages for timestamped retrieval, rating-checkpoint, feature-build or execution receipts tied to these same1158 reference IDs and their upstream observations. Preserve precise missing receipt fields; do not substitute later file-save metadata, recompute rating fits or silently expand reference membership. If only retrospective artifacts are recoverable, keep independent chronology blocked and move to an independent supported Plan B diagnostic.
