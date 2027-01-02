# N28-04 — Receipt projection origin checkpoint

Manual continuation December29,2026 after1AM Central, night **20261228**. Resume [provider report producer](PROVIDER_REPORT_REVIEW.md) at9fdae4cc314259bfb58eebe9366a8b13da705eb2. Same opening plan and latest1AM scheduled slot; this adds no scheduled run credit. Live Page read; no Agent Instructions. [Protocol](RECEIPT_ORIGIN_PROTOCOL.md) recorded before implementation.

## Objective, hypothesis and scope

Replace a caller-supplied receipt-row projection with exact read-only extraction from the expected model snapshot before provider-report generation. Hypothesis: the projection's database origin can be established within a pinned byte snapshot and protected against missing,ambiguous or changing sources,without reading games,forecasts,prices,results or account records.

R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 baseline,R3 NBA_AUTHORITATIVE_R3_20261029 challenger,V3 separate/frozen. No model scoring/refit,live fetch,OddsAPI,capture,registry,runtime,tier,sizing or PlanA change.

This is the bounded receipt-origin part of the planned source-byte/sealed-index work. It does not complete the source-byte/seal audit categories or establish original archival existence,independent clock authenticity,model training/selection or untouched status.

## Sources, population and inclusion

- Existing private **db_backup_20261228T160646Z** model snapshot,505,602,048 bytes,SHA256 `cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056`.
- Existing fetch_attempts schema inspected read-only. Only the ten constant provider receipt fields are projected:attempt_id,run_id,received_utc,requested_utc,snapshot_as_of_utc,http_status,body_file,body_sha256,body_bytes,url.
- [New extractor/wrapper](../../../../scripts/research/nba_pinned_receipt_projection.py) at **710e251f2d29d3762674d0d3644b1eadb2335d20**; [tests](../../../../scripts/research/test_nba_pinned_receipt_projection.py) at **c30707025f367c233fd1e9dd25d7f349e8c64f6b**.
- Reuse the saved provider producer's contract and fixture helpers. Existing81/60/57/61/11/13/25 suites and the93-game audit were not rerun.

The synthetic tests use one opaque temporary byte file and mocked connections. No SQLite fixture,file schema or database write is created. The separate actual interoperability check selects **one NBA receipt ID**, ordered by received time within the already pinned Dec28 snapshot,solely as a metadata extraction fixture. No game-date population is analyzed; no actual quote/body/forecast/result records are re-audited. Only aggregate counts and snapshot identity are published; the ten raw metadata values and ID remain private.

The prospective population remains Dec29–Jan25. Zero target candidates or game results were selected in this component check. This is not a new source-inventory refresh. Latest coverage remains the1AM check,with Dec28 snapshot57 LIVE manifests and zero target-window records carried forward.

## Method and exact query boundary

Stream-verify the whole snapshot hash **before** connecting. Open through SQLite URI `mode=ro&immutable=1`,then set session query_only. Query:

`SELECT [the ten fixed receipt columns] FROM fetch_attempts WHERE attempt_id=? AND sport=?`

Parameters are the exact requested attempt ID and NBA. No ID is interpolated into SQL. Require exactly one row and ten values; preserve values including NULLs and failed HTTP status,so later eligibility checks can reject them rather than fabricate missing evidence. Always close the connection. Rehash after reading and reject any snapshot change before returning a projection.

The existing provider-content function could compare a supplied projection but could not establish where it came from. The new produce_from_snapshot wrapper first validates the outcome-blind candidate,performs this direct extraction,then invokes the existing provider-content comparisons. Its private proof records the exact snapshot hash,table,sport,attempt,columns,read-only mode and before/after match. The report's verification-evidence digest is updated to bind that richer proof.

Real provider report production must use this pinned-source wrapper rather than accept a manually asserted projection. The pure content function remains available for controlled fixtures. No new capture runner,CLI,pipeline,database writer or operational entry point was introduced.

## Results and validation

| Validation | Verified result |
|---|---:|
|New synthetic query-contract groups|21|
|Metadata columns projected|10|
|SQLite fixtures created/written|0|
|Actual pinned-snapshot metadata rows tested|1|
|Real provider reports/admissions/model evaluations|0|
|Game/forecast rows or target game results read|0|

The21 groups cover missing/wrong fingerprints,invalid exact IDs,missing/duplicate/short/wrong-identity rows,NBA-only scope,parameterization,missing file,read errors and connection closure,source mutation detection,preserved error/NULL values,outcome-contaminated candidates blocked before connecting,and provider/proof integration. The exact GitHub-source repeat reproduced the complete synthetic result.

The actual SQLite check streamed the expected hash,selected one receipt ID,then queried the ten fields through the new extractor. Snapshot before/after identity matched and projected field names/order matched the fixed contract. File size remained505,602,048 bytes. Runtime was **Python3.12.16 / SQLite3.55.0**. No provider content or prior game cohort was evaluated and no real report was emitted. [Safe results](RECEIPT_ORIGIN_RESULTS.json) distinguish the21 simulated contract controls from this one actual engine interoperability check.

## Decision, uncertainty and remaining evidence

Close only the **receipt-projection origin within a specified pinned snapshot** substep. It now comes from an executed read-only query rather than a supplied dictionary. This does not prove the original snapshot's archival provenance,that recorded clocks reflect independent wall time,or that other source/model conditions passed. Those remain separate gates.

No new prospective MAE/RMSE,Brier,log loss,calibration,return,ROI,Kelly or actual cash-P&L metric exists. All are unavailable for a new cohort. The metadata check is not an additional validation game or source-audit cohort. Preserve2,632 historical replay pairs,154 graded retrospective captures(65+89 unpooled),four pending Dec28 finals and zero certified untouched pairs.

## Full status and exact next task

N28-01 scoped discovery andN28-03 eligibility controls complete. N28-02 original fitting/selection execution open. N28-04 receipt extraction component verified; full source-byte/seal,first registration/reused-input,feature/history proof production and real admission/evaluation remain open. N28-05 remains the6AM close. This manual entry is separate from the verified1AM checkpoint.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial. MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next priority: at next scheduled slot check genuinely newer target-source metadata. With candidates,authenticate original/index/source bytes and registration/reuse provenance,extract receipts via the pinned snapshot,produce normalized/bound reports and lock private admissions before game results. If no candidates,advance source-byte/sealed-index producer tests using the existing read-only audit schema and synthetic evidence,then registration/reuse tracing. Do not substitute self-consistent metadata for archival/clock proof or relabel prior aggregate reports as per-candidate bodies.

Keep current reporting contract and overnight task active;update/read back same Page with1AM,previous completed night,all dated manual notes andall39 tasks. No frozenR3/R4/V3/PlanA or promotion/operational change. Do not rerun completed21 extraction/81 provider/60 binding/57 normalizer/61 evaluator and other reviewed cohorts without changed inputs/new failure.
