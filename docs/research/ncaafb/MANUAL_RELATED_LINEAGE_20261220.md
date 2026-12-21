# December20 opening: manual related-format and feature lineage

Night beginning December20,2026. Opening baseline3eab509a15120efb465b11241685f8be4d574c3d. [Tonight's plan](NIGHT_20261220.md) recorded before analysis in commit7d0021f074365fe983705b2d04dc45ef837751f1. PR26 closed/unmerged historical context; research branch remains authority.

## Priorities, hypothesis and criteria
1. N20-1 Recover original manual XLSX/HTML and writer/input receipts.
2. N20-2 Trace manual feature/matchup values to checksum-pinned inputs; preserve conditional and unsupported states.
3. N20-3 Screen newly saved originalDec20 packets/timing evidence and advance supported validation.
4. N20-4 Test/synchronize each checkpoint and reconcile6AM once.

Hypothesis:the manual primary feature snapshot may use the older source population. Baseline is the original Dec15 feature bundle versus Dec19 manual exports,not an outcome benchmark. Eligible data are original checksum-matching files and explicit source receipts,with all400 rows and35 Listed/5 If played labels retained. Exclude private wagering/account/cash/sizing/parlay fields,live odds,synthetic missing probabilities and parameter fitting. Decision criterion:exact numerical parity supports a bounded lineage inference;only independent original timing can support historical possession. Expected deliverables are source manifests,coverage/conflict tables,safe audit/results/tests and verified GitHub checkpoints.

Completed before tonight:December19 source/feature/native-quote/probability/sensitivity work and manual81-row replay,57 focused methods across9 checkpoints,zero new outcome/prospective admissions. Those analyses remain closed.

## Exact recovered sources and clocks
- Original related XLSX,NCAAFB_Betsheet_2026-12-19.xlsx,Library libfile_cfedae7f00dc8191a21b1f74bb14ef2f,104737bytes,SHA7623580184bffccee500f5450a21ccf5e6b1a4b308534c68865e8bf89f5bafbb;Library modifiedDec19 20:19:23.711912UTC.
- Original related HTML,same stem,Library libfile_21fbd4be703c81919e5d32d1af834d5b,483575bytes,SHAee69fa4b214943c9f3890660f54861ddaf4908fb212404e76958c5de04e3a51a;modifiedDec19 20:19:19.886624UTC.
- Previously recovered manual JSON libfile_1fbb15f804488191ba6334ef7f384eb0,SHAeee274f0eb307e9170758996b6e820f5e7e52a3deb1febfb531cd1f305fd4873. Its companion CSV parity was completed previously.
- Original Dec15 features,Drive1EIpkmybbhbQb55-dH3Uacli39A67lSrx in [v4 folder](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii),SHAad36c3bb248a68737550b2a353af2669ef07d3019ba6136215690edfa704416d.
- Predefined normalization test uses original Dec19 model_input.csv SHA df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681 and receipt SHA4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2,from [original run20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa). Exact R13 archive SHA01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247;feature code SHA855ca8bb81c1d119b26d59bfda02564b6d2226ecbd09db22ace5abe4955a5ab4 and UTC helper SHA0d3a4efaa53d204713e588830dec704aeccbd327d9c6234c5f22bf8a3d330565.

Manual observation/score/exact cutoff receipts remain unverified. Public Run notes repeat Manual Bovada prices,unverified observation time and same pre-bowl cutoff;previous board Dec15 4:18PMCT is a reference,not a new manual capture clock. XLSX contains no docProps/core.xml;absence of metadata is not a timing receipt. Related formats are later representations,not independent evidence of pregame possession. Original native cutoffDec15 22:18:26UTC and source observedDec19 13:00:03.825338UTC are retained only within their original lineage;they are not copied to the manual packet.

Bounded Drive name search for NCAAFB/ncaafb plus writer/receipt/2026-12-19 and Library title searches NCAAFB writer/NCAAFB receipt returned0 matches. Exact query scope is in [source manifest](evidence/20261220_related_lineage/source_manifest.json). This does not prove all writer/receipt sources unavailable.

## Method, identity and new results
Extract HTML's embedded JSON database and XLSX All Scored values. Compare only whitelisted non-private fields to original manual JSON,using stable(game,market,side,model_version) keys for XLSX and source order/identity for HTML. Exclude account/wager/cash/sizing/parlay fields and sheets; inspect public Run provenance notes only. Whole original files are hash-pinned.

For feature lineage,strip only rank annotations and normalize whitespace. All40 manual labels join uniquely to40 of48 original Dec15 matchup labels,with no guessed team aliases. Archived reference IDs from that file are retained as derived join provenance,not independently authenticated provider IDs. Verify repeated feature values agree across the10 model/side rows for each label.

|Check|New verified result|
|---|---:|
|HTML rows / safe cells compared|400 /7600|
|XLSX All Scored rows / safe cells compared|400 /9200|
|Manual labels joined to original Dec15|40/40|
|Listed /If played labels preserved|35 /5|
|Raw slope maximum difference|4.340972026284362e-14|
|PFPA maximum difference|0|
|Z disagreements above1e-10|40/40|
|Maximum absolute Z difference|0.0004871288083176939|
|Missing probability rows preserved|319|

All related-format safe fields match. Numerical raw slope/PFPA lineage supports the older input endpoint on these40 labels. It does not authenticate execution identity,time or completeness of original training data.

The manual ratios slope_diff/Z are identical across all40 rows,implying one common scale2.2823689481335143. Original Dec15 ratios imply2.28339405356292. No scalar was fitted or substituted;these are algebraic diagnostics of stored values.

|Reference quantity|Scale / count|
|---|---:|
|Original431-row feature sample SD|2.2833940535629194|
|Manual implied scale|2.2823689481335143|
|Predefined383 prior+40 displayed target candidate|423rows|
|That candidate's sample SD|2.304236247238529|
|Candidate absolute error versus manual scale|0.021867299105014837|
|Candidate matches at1e-10|No|

The tempting displayed-target-subset explanation is rejected. No alternative normalization population/recipe is certified. Original431-row reconstruction here supplies the newly needed denominator diagnostic;the completed feature/probability studies are not counted again as new validation work.

## Model identity and decision implications
The related exports preserve the original R13 release archive identity and five original model labels. The prior verified Shadow formula uses raw slope_diff,so this newly identified Z discrepancy does not by itself invalidate that prior numerical replay. Z is part of legacy feature/eligibility lineage and remains unresolved;no gates or original tiers are recalculated or changed.

This is retrospective artifact consistency and numerical source lineage,plus a predefined counterfactual denominator check. It adds no independent held-out/out-of-sample outcome evaluation,prospective admission or actual cash evidence. Calibration,Brier/log loss,accuracy,ROI and cash P&L metrics are unavailable. No model fit,promotion,original probabilities,eligibility,sizing,betsheet or modeldata import state changed.

## Tests, reproduction and limitations
Six focused methods pass:original related-format/feature lineage;rank/whitespace normalization with team distinction;ambiguous-label rejection;numeric mismatch rejection;both related-file corruption;predefined423-row candidate rejected rather than certified. Both result JSONs compare byte-identically on replay. No full application regression-suite claim. Initial metadata inspection encountered absent XLSX core properties;it was handled as explicit absence,not a source failure.

Use related/Sports-Betting/ XLSX/HTML,later/Sports-Betting/ original manual JSON,originals/dec15_features.csv/model_input.csv/run_receipt.json and exact archive under inputs/Sports-Betting/. Put prior research helper modules manual_export_audit.py,probability_replay.py,feature_probability_sensitivity.py,four_game_attribution.py plus new audit files on PYTHONPATH:
```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest test_manual_related_lineage -v
python3 manual_related_lineage.py --related related/Sports-Betting --manual later/Sports-Betting --old-features originals/dec15_features.csv --output fresh_lineage.json
OPENBLAS_NUM_THREADS=1 python3 normalization_candidate.py --archive inputs/Sports-Betting/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip --model-input originals/model_input.csv --receipt originals/run_receipt.json --lineage fresh_lineage.json --output fresh_candidate.json
```
Exclusive-create outputs;originals external/unchanged. GitHub readback and available workflow/status checks are inspected after publication.

## Current full plan and next action
|Plan|Status|
|---|---|
|N20-1a recover XLSX/HTML and compare versions|Complete this run|
|N20-1b original writer/input/timing receipts|Not located within bounded searches;open|
|N20-2a exact-label/raw slope/PFPA lineage|Complete this run|
|N20-2b Z denominator/reference population|Open;one predefined candidate rejected|
|N20-3 newDec20 packet/timing screen|Pending|
|N20-4 checkpoint tests/sync|Current;6AM reconciliation pending|
|B1–B5/B8|Partial|
|B6/B7|Pending|

Exact next task:recover the original manual feature writer or saved reference-vector population from project artifacts,then test its documented normalization recipe against stored scale2.2823689481335143. Do not tune a scalar to match,claim423 explains it,overwrite original Z or copy earlier timing. If the writer remains absent,advance N20-3's new original-packet screen and keep denominator/receipt limitations explicit. No new user authority is required for that bounded research.

Independent historical feature/training chronology,older canonical provider-ID authority,Challenger2 identity,R47 native ledger and broader supported common-population validation remain separate blockers.
