# P7 dependency and native-source audit — midnight December21,2026

Same night beginning December20. N20-3b continuation from30c1f9f7a4ed954985b30396fbd70ad67561c3d5,branch research/ncaafb-plan-b-20261129. PR26 remains closed/unmerged,historical context only. [Night plan](NIGHT_20261220.md) unchanged. Analysis completed00:07 Central. Required evaluator,latest plan,probability contract and all-model reporting instructions read first.

## Objective,hypothesis and comparison

Hypothesis:the P7 commitment's named P6 model,receipt,parent input bundle and native prices can be recovered as exact original bytes. Baseline:previous checkpoint verified204 contracts/34 IDs and408 stored-vector sums but not model/native dependencies. This run audits dependency identity and original quote lineage,not calibration or outcome performance. No previous paired analysis,final verification,ledger integration or probability replay was repeated.

Method:recover saved original Drive files;verify lock-to-receipt-to-model/parent/quotes hashes;check6 response bodies against metadata hashes/lengths;recalculate Date-minus-Age snapshot times;join each P7 contract on native attempt,event,market,outcome and price ID. Compare lines,prices,starts and recorded clocks. Preserve original sources and explicit unsupported states. No live-line retrieval,model execution/refit,probability filling,cash inference or account payload reads.

## Sources,population and inclusion

Recovered23 original files:4 P6 model/receipt versions,15 native capture files,and4 parent files. All file IDs and SHA256 values appear in [source_manifest.json](evidence/20261221_p7_dependency/source_manifest.json). Original raw payloads stay outside Git.

| Original source | Population / role |
|---|---|
|phase6_20261219_verified folder1bJqjJk5GO9O_v7_3XKuGIA_j43xLtY0g|Exact lock-matching receipt and model|
|phase6_20261219 folder1AdcBAMSt4mJal6Gtzu37dANi4e-bRfNm|Earlier receipt/model for identity comparison only|
|capture20261220T034307Z_5c3efd folder1OmjnCbMbSl9vfzpfie1n3Fcj5HhuAyXM|6 raw bodies,6 metadata files,manifest,board,216-row quotes export|
|parent20261220T034301Z_f480a9cb folder1WOeRCHOWwbfagmnHBY_I7K4HtPkTCboL|run receipt,48 feature rows,823 input rows,sources|
|Previously pinned P7 lock andforward|All204 contracts/34 IDs;recorded startsDec21,2026–Jan3,2027|

All204 committed contracts are included regardless of stored model/eligibility sign.12 other extracted quote rows are outside the commitment comparison,retained in the original export.5442 native price keys count occurrences across6 response attempts,not independent forecasts or games. Selected parent receipt is used only for safe dependency fields;cash assertions inside it are neither adopted nor analyzed.

Drive exact-name searches locate capture/parent folders; ncaafb_p7 and ncaafb_p6 keyword searches return0. Library combined exact-title ncaafb_p7.py and fulltext capture-ID search returns15 fuzzy/unrelated files,no exact code match. These searches do not establish universal absence. No additional manual normalization search was repeated.

## New findings versus prior checkpoint

| Check | Prior checkpoint | New verified result |
|---|---|---|
|P7 referenced P6 receipt/model bytes|Not recovered|Both match lock exactly|
|Parent receipt|Named only|SHAfd46d8063df7f9e805683a952fd54e39d84b74966811f18138ee1a744bab7491 matches P6|
|Parent features/input/sources|Not linked to this run|3 payload hashes match receipt;48/823 rows|
|Native responses|Not audited|6/6 body hashes and lengths match;6 Date/Age clocks reconcile|
|Committed native quotes|Recorded metadata only|204/204 match native IDs,lines,prices,starts and source clocks|
|Model support population|Not inspected|2851 unique stored year/week/event keys|
|New outcome games/prospective admissions|0/0|0/0|

Lock-matching model SHA916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. Receipt SHA03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257. Both old and verified model files have identical bytes,but earlier receipt SHA4c013c8395d7674669dc2cf37ee65a623437854a76d613e490877a03978bbea3 does not match the P7 lock.

Three input code hashes differ between these receipts:ncaafb_p6.py,ncaafb_p6_check.py,ncaafb_p6_report.py. Three output hashes differ:comparison.csv,positive_research.csv,research.csv. This shows a release label and identical model bytes are insufficient to identify the execution. No performance comparison is inferred from those differences.

Stored support first-three tuple fields form2851 unique year/week/event keys,with weeks8–16:

| Stored year | Rows |
|---|---:|
|2015|401|
|2016|399|
|2017|409|
|2018|408|
|2019|433|
|2021|401|
|2022|400|
|Total|2851|

These are observed archived support rows,not newly admitted training/validation games. No2020 rows occur. Code/schema construction,feature cutoffs for those historical rows and P7 calibration training bundles remain unverified. Do not confuse this P6 support population with the separately declared P7 calibration populations415/858/1306 for2024/25/26.

## Releases and chronology

P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1;P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Both production NO. No release promoted. Stored P6 settings:bandwidth[5,5],scales[1,1.5,2],min_games30;not executed or retuned.

| Recorded time (UTC) | Value |
|---|---|
|Feature cutoff|Dec15 22:18:26|
|Parent source observed|Dec20 03:43:03.486436|
|Forward quote snapshot|Dec20 03:41:49|
|Forward receipt|Dec20 03:43:08.110644|
|P6 finished|Dec20 04:25:56.845874|
|P7 candidate score|Dec20 04:48:28.347240|
|P7 seal|Dec20 04:48:29.002828|

For all204 contracts,native metadata matches stored forward quote/receipt times;receipt<=P6 finish<=P7 candidate<=seal<recorded start. The six capture variants span snapshot03:37:19–03:41:49;do not assign the selected snapshot to other attempts. Saved raw responses independently corroborate price bytes relative to the forward CSV,but they do not independently attest historical possession. Starts are bounds,not observations. Source capture follows retained Dec15 cutoff;retrospective feature status persists.

## Validation,limitations and decision

Six focused test methods pass:original bindings,EVEN/+100 lexical equivalence,wrong earlier-receipt rejection,5 dependency corruption subcases,inconsistent Date/Age rejection,and separation of release/model/execution identity. Deterministic replay is byte-identical.

Initial audit stopped on native American-price token EVEN;explicit EVEN=+100 representation support was added and tested. Original prices were not rewritten. No model probability or eligibility mathematics changed.

Reproduce from evidence directory with external folders dependencies andnew_sources/phase7:
```sh
python3 -m unittest test_dependency_audit -v
python3 dependency_audit.py --output replay_fresh.json
cmp result.json replay_fresh.json
```

No full application-suite claim. GitHub readback/workflow/status results are reported in the user-facing checkpoint. Audit utility imports only standard library;no source scorer execution or network path.

Calibration,Brier,log loss,accuracy,return and associated confidence intervals are unavailable for this audit:0 outcome games scored. Deterministic integrity tests are distinct from retrospective performance,held-out/prospective validation and actual cash evidence. No modeldata import. Manual lines only remain operational policy;native archives are historical provenance evidence.

Decision:clear exact P6 model/receipt/native-price dependency blockers for this packet only. Keep research unreviewed:missing P6/P7 code bytes,training-construction evidence and independent temporal attestation prevent model-math or prospective validation claims. Texas–Wake Forest differing provider IDs remain unmerged.

## Plan status and next task

N20-1a original related formats andN20-2a raw-feature lineage complete at opening;N20-1b/N20-2b original writer/normalization receipt remains unresolved. N20-3a original archive screen complete. N20-3b1 P6 model/receipt,parent selected files and native price binding complete this run. N20-3b overall Partial:code/training construction still open. N20-4 checkpoints ongoing;6AM close not due.

BroadB1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation,B8 comprehensive probabilities Partial;B6 portfolio/sizing,B7 promotion Pending. Frozen Champion/Challenger/Shadow,tier,eligibility,sizing and betsheet authority unchanged. No user input required for the next eligible recovery.

NEXT N20-3b2:recover exact checksum-named P6/P7 code and P7 training dependencies from original saved source archives and repository/connected-source evidence;inspect training construction before any new model replay. Preserve differing execution receipts. If source code remains unrecovered,advance independent saved Dec20 daily native capture20261220T130010Z_3a589b audit. Do not repeat completed paired analyses or substitute a new fitted implementation. Same December20 night plan continues.
