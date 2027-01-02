# N28-04 — Source-byte and core sealed-index report producers

Manual continuation December29,2026 after1AM Central, night20261228. Resume6f416ac9e1ce03d72e17db5478cc1f5323a0eb4e and RECEIPT_ORIGIN_REVIEW.md. Read live Page; no Agent Instructions. Same plan; no extra slot. Source inspection limited to existing store/source verifier code, no old game/source cohort rerun.

Objective: emit source_bytes and seal audit bodies only after a hash-pinned read-only model snapshot materializes the selected run's eight model artifacts and verifies original-copy/seal/registration records. Other three remaining categories and clock/original archive authenticity stay separate.

Contract before tests:
- Verify snapshot hash before/after immutable/query-only SQLite access; normalized,unlocked candidate context required. Query only NBA LIVE selected run metadata,model input mappings,source metadata/chunks and recorded source-run provenance. No result/account or model-scoring queries.
- Eight artifacts: manifest,two features,two forecasts,capture quotes,one exact history path,and archive index. Require candidate pins equal source mappings,one history path,unique stage mappings,metadata byte/chunk counts,contiguous zero-based chunk numbers and reconstructed SHA/length. Inspect store.py to confirm zero-based convention.
- Independently supplied original forecast copies and archive index must match reconstructed bytes exactly. Three external provider/receipt/registration-evidence byte sources must match their candidate pins; metadata extraction and raw content/clock truth are not inferred from matching hashes.
- Core index must uniquely bind the seven existing model-only paths with exact bytes/hashes; additional unrelated index entries are neither followed nor claimed verified. Manifest slate/start must match candidate; manifest run label may be distinct and is recorded rather than silently conflated with model-data run identity.
- Preserve existing first-source rules: forecasts and index first-source provenance must be selected run; foreign references only for history,features,capture quotes,with matching origin pin/provenance and origin insertion/first registration no later than selected insertion. No hash-only foreign-source acceptance. Forecast registrations must match candidate clocks and precede index registration/run insertion/tip; wrapper finish is not an independent completion witness.
- Return exactly two typed reports plus private proofs,never certification or a role change. Other audit reports remain external; no filling them with TRUE. Declared input/source origin and recorded application clocks still need original archival corroboration.
- Synthetic opaque snapshot files plus mocked read-only catalogs/chunks only; no SQLite creation/write. Test missing/duplicate/wrong maps,chunk counts/order/gaps/bytes/hash,original copies,index pins/entries,model metadata/clocks,foreign/untraceable/later origins,reuse acceptance,read-only/closure/snapshot mutation and report binding. No real cohort re-evaluation.
- Repeat new source/tests from GitHub,record numerical counts/limits,update same Page/handoff preserving latest scheduled slot,previous night,manual follow-ups and all39 tasks.

Frozen R3/R4/V3 andPlanA unchanged. Zero real source reports/admissions/target results/model metrics.
