# N28-04 — Source-byte and core sealed-index producers

Manual continuation December29,2026 after1AM Central, night **20261228**. Resume [receipt origin](RECEIPT_ORIGIN_REVIEW.md) atffd3800c8d45f253d4d82444537e200dd78c46b1. Same nightly plan; latest verified scheduled slot1AM. Read live Page,no Agent Instructions. [Protocol](SOURCE_SEAL_PROTOCOL.md) recorded before implementation. This is separate manual work,not another slot.

## Objective, hypothesis and baseline

Generate source_bytes and seal audit bodies only after executing source reconstruction,index,copy and provenance checks. Hypothesis: inconsistent model source chunks,altered original copies,broken core index entries and untraceable reused inputs will prevent report generation.

R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline,R3 NBA_AUTHORITATIVE_R3_20261029 challenger,V3 NBA_V3_FULL_MARKET_20261122 separate/frozen. No scoring,refit,capture,registry,runtime,tier,sizing,promotion or PlanA change. Previously one provider category was produced from checked content; these two bring the number of synthetically tested producer categories to **3 of6**,not six completed real audits.

## Sources, population and chronology

Read existing store.py and source verifier code only. Store code at **6f416ac9e1ce03d72e17db5478cc1f5323a0eb4e**,gambling/modeldata/store.py,confirms zero-based chunk numbering via enumeration. It was not changed.

All new tests use **one fictional December29 candidate**,an opaque temporary snapshot file,mocked read-only catalogs and synthetic model artifacts. No SQLite database fixture is created or written. Eight artifacts use sixteen test chunks; the original-copy fixtures are two forecasts and the index. Four other report bodies in the binder integration remain explicitly fictional.

No real source corpus,old93-game audit,predictions,quote prices,accounts or game results were read/rechecked. The earlier one-row real SQLite receipt interoperability check remains earlier evidence,not repeated. Actual source coverage is still the1AM inventory:16 backups,latest Dec28T160646Z;23 NBA date folders ending Dec28;zero newer capture folders. Prior57 LIVE manifests/zero target-window records are carried forward. No later inventory claim.

## Method and exact artifact boundary

Verify the candidate snapshot fingerprint before and after immutable,query-only SQLite access. Select only its exact NBA LIVE model-run metadata,stage mappings,source metadata,chunks and recorded origin mappings. No database writes,result/account queries or arbitrary path access.

Reconstruct and compare candidate hashes for:
1. manifest.json;
2–3. features_r3.csv,features_r4.csv;
4–5. forecasts_r3.csv,forecasts.csv;
6. inputs/capture_quotes.csv;
7. the unique inputs/nba_history_through_… path;
8. run_archive.json.

Require unique mappings,one history path,source metadata byte/chunk counts,contiguous zero-based chunk numbers,byte-like chunk data,and reconstructed length/SHA equality. Three additional supplied byte sources(provider,receipt metadata,registration evidence) must match their pins. Their semantic checks and independent origins remain separate categories.

Both supplied original forecast copies and original index copy must equal reconstructed bytes exactly. The index must uniquely bind the **seven core model-only entries**,each with the exact hash and byte length. Additional unrelated index entries are neither followed nor claimed verified. Manifest slate and scoring-start must match candidate context; its run label is retained separately from model-data run identity.

Forecasts/index must have selected-run first-source provenance. Foreign references are permitted only for history,features or captured quotes and require a matching origin input pin/provenance plus first registration and origin insertion no later than selected insertion. A matching hash alone does not override a foreign untraceable source. Forecast registrations match candidate values and precede index registration/run insertion/tip. Wrapper finish is explicitly excluded as an independent completion witness.

Only after all conditions pass emit two typed report bodies/private proofs with exact candidate context and source/witness links. The proofs retain recorded registration/provenance fields for later registration auditing. They do not certify independent wall time or original statistical fitting.

## Numerical results and tests

[Producer](../../../../scripts/research/nba_source_seal_reports.py) at **9f83b55e1243c757189d906dbe54bb2ad721f109**, [tests](../../../../scripts/research/test_nba_source_seal_reports.py) at **3d519a54ff5b92b0220c98389caf915450e771d2** passed **53 groups**,followed by exact GitHub-source repeat.

| Synthetic result | Verified |
|---|---:|
|Fictional base games|1|
|New report categories|2|
|Model artifacts reconstructed|8|
|Chunks checked|16|
|Core index entries verified|7|
|Supplied original-copy matches|3|
|Additional external byte pins|3|
|Actual source reports/admissions/evaluations|0|
|Target game results read|0|

The base fixture has zero reused inputs. A separate controlled variant reuses one feature file through an earlier matching origin and passes; missing/later origins or registration fail. Foreign forecasts/index/manifest references fail even if bytes match. The manifest run label deliberately differs from the model-data run ID and is not conflated.

Controls cover altered fingerprints,run clocks,mappings,metadata,chunk order/count/type/hash/length,original copies,external pins,first-source origins,reuse chronology,forecast/index registration,core entries and manifest fields,read errors/closure,source mutation,outcome contamination,input order/immutability and typed report binding. A50-group development pass was extended by three manifest/connection controls before publication; **53** is the final verified suite.

Integration binds the two generated bodies alongside four fictional report fixtures. This validates interfaces only. Existing completed suites and reviewed real cohorts were not rerun; fixture constructors were reused without executing their suites. [Safe results](SOURCE_SEAL_RESULTS.json) preserve counts and zero-real-data classification.

## Decision, uncertainty and missing evidence

Close only the **synthetic source-byte/core-seal producer substep**. Real original file existence/provenance,source-clock authenticity and actual target execution remain unverified. Hash-matched supplied copies do not alone establish that independent originals existed before tip. Recorded metadata traces are not independent clock attestation.

No new real MAE/RMSE,Brier,log loss,calibration,returns,ROI,Kelly or cash P&L. Those metrics are unavailable for a new cohort. Preserve2,632 historical pairs,154 graded retrospective captures(65+89 unpooled),four pending Dec28 finals and zero certified untouched pairs separately.

Typed producer coverage now supports provider_contracts,source_bytes andseal on synthetic evidence. first_registration,history_availability andfeature_parity still need their own checked report-production paths. Original fitting/selection execution and nested fold forecasts remain open.

## Full status and next task

N28-01 discovery andN28-03 eligibility controls complete. N28-02 original fit/selection open. N28-04 three producer categories tested,but real authentication/admission/prospective comparison remain open. N28-05 remains6AM. Latest scheduled slot1AM is unchanged; this manual work is counted separately.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next priority: at next scheduled slot inspect newer target-source metadata. With candidates,execute checked original/source/index/receipt/registration/history/feature verification,derive normalized context,bind reports,lock private selection,then query admitted unique results. If absent,advance the first_registration producer using recorded origin and timing evidence,then history/feature parity report production;never emit PASS merely from declared flags or repurpose the old93-game aggregate.

Do not repeat completed53 source/seal,21 receipt,81 provider,60 binder,57 normalizer,61 evaluator or reference/trace/calendar suites/cohorts without changed inputs/new failure. Keep frozenR3/R4/V3 andPlanA,no promotion. Update/read back same Page/current handoff preserving both headings,previous night,manual notes andall39 tasks.
