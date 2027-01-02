# N28-04 — Candidate-specific audit report binding checkpoint

Manual continuation December29,2026 after1AM Central, night **20261228**, following [the1AM checkpoint](../night-20261228/CHECKPOINT_0100.md). Same opening plan, no extra scheduled slot. Read live Page and no Agent Instructions were present. [Protocol](AUDIT_BINDING_PROTOCOL.md) recorded before analysis.

## Objective and baseline

Tie the six existing upstream report references to the exact normalized game/run, frozen releases, source artifacts, predictions/segments and clock/date witnesses **before** candidate selection hashing. Hypothesis: unrelated or stale passing reports can be rejected through exact report-byte and context binding.

The existing assembler checks PASS states and report-digest shape but does not load report bodies. That is an existing conditional interface, not evidence of source truth. The new function supplements it in the research workflow. It does not authenticate raw bytes, establish that a verifier actually ran, attest a clock or certify untouched status.

R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline, R3 NBA_AUTHORITATIVE_R3_20261029 challenger, V3 separate/frozen. No model scoring, refit, release/registry/runtime/capture/tier/sizing or PlanA change.

## Exact sources, population and chronology

Inspected existing source/aggregate schemas at **ab174ae7a2034c3ed93c263d5cc48aa0220bd792**: nba_all_capture_receipts.py,ALL_CAPTURE_RESULTS.json,nba_prospective_admission.py,nba_prospective_normalization.py. [Safe source references](AUDIT_BINDING_RESULTS.json) distinguish actual commit refs from file blob IDs.

The prior source audit verified93 selected December15–28 games from16 contributing runs,558 full-game contracts,48 original-file matches and112 seal entries. Its stored output is aggregate/run-level. It is **not** a six-report per-candidate body and cannot be relabeled as one. Those cohorts and raw source checks were not rerun.

All new tests use **one fictional normalized candidate**, six fictional report bodies and declared verifier-version hashes, with controlled modifications. No original forecast/game rows, target finals, account data or actual source-verifier execution was used. Synthetic clocks preserve input receipt/scoring/freezes/registration/tip ordering and prior-date history. Original historical fitting/selection execution and full pregame feature/quote availability remain unresolved.

Latest actual source inventory remains the1AM check:16 backup folders,latest Dec28T160646Z;23 NBA run-date folders ending Dec28;zero newer capture-folder candidates. The snapshot's57 verified LIVE manifests/zero target-window records remain prior evidence. No additional source refresh is claimed here.

## Contract and method

Require normalized predictions/segment metadata before binding and reject prebound/locked or outcome/account-contaminated candidates. Canonical context includes all candidate fields except audit references, avoiding a circular hash while binding identity,run,physical game,releases,fingerprints,source pins,clocks,history date,predictions,segments and normalization metadata.

Load the exact report UTF8 JSON bytes and compare their hash to the candidate reference. Require all six existing categories exactly once:

| Report category | Named assertions | Clock/date witnesses |
|---|---:|---|
|source_bytes|5|Input cutoff tied to snapshot metadata|
|seal|3|Scoring start tied to manifest|
|provider_contracts|5|Receipt time and provider event start|
|feature_parity|4|Both forecast freeze clocks|
|first_registration|4|Both first registrations and run insertion|
|history_availability|5|Prior history date|

Every report must contain the exact candidate context digest, twelve expected artifact references, its expected verifier code version, an evidence-reference digest, exact named boolean assertions and exact witness source/value/basis. Unknown,partial,missing,nonboolean or conflicting bodies fail closed. Duplicate JSON keys are rejected. First registration witnesses cannot be substituted with reused wrapper-finish time.

The twelve artifacts are the existing nine candidate digests plus explicit **seal_index,capture_quotes,receipt_metadata** used by the existing raw-source audit. Across six reports this produces **72 artifact links,26 named assertions and10 clock/date witness links**. No new signature or external time-authority requirement is introduced.

Return a deep copy carrying report-binding provenance before selection hash. The required research sequence is independently verified original source checks and normalization, report binding, private admission/selection lock, then outcomes. The assembler alone remains insufficient evidence of upstream authenticity.

**Important limit:** a self-consistent report can still be false. Expected code hashes, context hashes, declared clock bases and PASS assertions do not establish that the claimed verification happened. The binder explicitly returns source_authentication=NOT_PERFORMED_BY_BINDER and zero certification. Original raw evidence and actual verifier execution remain mandatory external prerequisites.

## Numerical findings and tests

[New read-only function](../../../../scripts/research/nba_audit_report_binding.py) at **d6b455680b1a6536aaa922b0a53f7658caaf2120** and [tests](../../../../scripts/research/test_nba_audit_report_binding.py) at **d54fe56b98c57c65532cde61c4b9b63542dd06e6** passed **60 synthetic groups**, followed by an exact full GitHub-source repeat.

Seven synthetic changes retained valid-looking passing references while changing candidate context: run,physical ID,away team,input cutoff,history date,normalized prediction orsegment. The standalone assembler accepted all seven under its declared interface; the new required body-binding step rejected all seven.

| Fixture comparison | Accepted | Rejected |
|---|---:|---:|
|Standalone manifest with unchanged PASS/digest references|7|0|
|Candidate/report-body binding|0|7|

This demonstrates consistency protection against stale/foreign context. It does not show seven real bad games or an actual authentication attack, and is not a model-performance result.

Additional controls cover each of the12 source-pin changes, missing/extra/reused report categories, altered body bytes, wrong protocol/kind/context/artifact/verifier/evidence references, missing/unknown/false/nonboolean assertions, witness-value/source/basis changes, absent normalization, changed normalization pins, outcome contamination, post-lock rebinding, duplicate JSON keys,input order and immutability.

| Verified quantity | Result |
|---|---:|
|New controls passed|60|
|Fictional candidates|1|
|Reports per candidate|6|
|Artifact links / assertions / witnesses|72 /26 /10|
|Actual source verifications or real admissions|0|
|Target outcomes read|0|
|Certified untouched pairs added|0|

Reproduce by importing the saved dependencies and calling test_nba_audit_report_binding.run_tests(). Saved-source output matches the pre-publication result exactly. Existing47/57/61/11/13/25 suites were not rerun; helper fixture functions were reused without executing those completed suites. [Aggregate results](AUDIT_BINDING_RESULTS.json) preserve classifications and source refs.

## Interpretation and decision

Close only the **synthetic report-linkage contract substep**. Do not close the real source-authentication, historical membership, prospective evaluation or profitability gates. No real MAE/Brier/calibration/return/ROI/Kelly/cash-P&L metrics were computed; these remain unavailable for a new cohort.

The prospective study stays Dec29–Jan25, R3 minusR4 margin MAE primary, fixed secondary calibration/error and fixed-window uncertainty methods. Preserve2,632 historical replay pairs,154 graded retrospective captures(65+89,unpooled),four pending Dec28 finals and zero certified untouched pairs separately. Earlier synthetic/test work is not accumulated into a game sample.

## Full plan status and exact next task

N28-01 scoped discovery and N28-03 eligibility controls complete. N28-02 original fit/selection execution open. N28-04 now has normalization and report binding tested as substeps; actual original-source verification exports, private admission locks and prospective model comparison remain open. N28-05 remains the6AM close. This manual checkpoint adds no scheduled slot.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress; MOD-02–05,MOD-07–08,FEAT-01 partial. MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next task: on the next eligible run inspect genuinely newer target sources at the scheduled slot. If available, execute the existing raw-source checks against the new preselected candidate and produce the required private per-candidate verification bodies from actual check results, then normalize/bind/lock before target outcomes. If still absent, test the outcome-blind report-production interface on synthetic provider/index/registration/history evidence, reusing the already verified source conditions; do not backfill the93-game aggregate as candidate reports or assert PASS without verification. Missing original training/selection and nested execution evidence remains explicit; original source-chat access has not recovered.

Keep frozenR3/R4/V3 and PlanA unchanged, no promotion. Update/read back the same Page and current hourly handoff, retaining latest1AM slot,previous completed night,all manual follow-ups and all39 tasks. Do not repeat completed60 linkage/57 normalization/61 evaluator/reference/source/cohort checks without changed inputs or a new failure.
