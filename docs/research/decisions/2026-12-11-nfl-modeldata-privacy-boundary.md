# NFL consolidation — shared modeldata privacy boundary

2026-12-11 CT, checkpoint 7, PR #73. New evidence since checkpoint 6: NHL PR #74 merged a fail-closed account-file guard and dry-run after detecting mixed model/account files locally. NFL's linker and live pin implementation remain unchanged. This record extends the previously documented model-only exchange requirement; it is not operational implementation.

## Verified source path

1. gambling/pipeline/nfl.py loads actual account context when an accounts DB is supplied; manifest["accounts"] receives the run ID, coverage and exposure, and the same context is passed to write_v1.
2. gambling/pipeline/nfl_v1.py build_v1 calls _cash, _retro and _exposure and writes the full NFL_V1_COLUMNS CSV. The common writer can populate actual cash P&L, stake, count, P&L per bet, coverage and open exposure. No actual account values were inspected.
3. gambling/modeldata/nfl_authority.py pin_daily_run includes both betsheet_v1.csv and manifest.json in its fixed file list. It registers their unmodified bytes as MODEL_INTERNAL without an account-content check.
4. gambling/modeldata/store.py register_source stores those exact bytes in md_source_file_chunks. The sensitivity label does not sanitize the content. The daily CLI invokes the pin routine after recording the run.
5. docs/model-data/README.md requires separate accounts storage. Therefore an NFL run with populated account context has a concrete source-level route for private account data to enter the shared modeldata store. This is a conditional finding, not evidence that any particular stored run contains private values.

## Executed schema and guard comparison

Extracted the field list from the actual NFL contract. Fifteen fields are excluded by the prior research model-only projection: cash_* (10), open_exposure_* (3), adjusted_kelly_exposure_status and nfl_bet_status. This is a minimum exclusion list, not proof every remaining free-text field is safe. The projection comparator is a parity validator, not a privacy scanner.

Reproduced the filename/header predicates from the merged NHL guard on three synthetic schema-only cases:
- betsheet_v1.csv with account-related contract headers: rejected (pnl).
- manifest.json: accepted by the name/header predicate even if account context were present; JSON bodies are explicitly not scanned by that guard.
- model-only betsheet.csv with the four synthetic model headers quote_id, model_release_id, p_win, ev: accepted.

These are three source-derived predicate checks, not a Python integration test. Do not transplant the NHL guard unmodified: mixed NFL CSVs and JSON manifests need a model-only schema and content-aware review, not simply a filename filter.

## Operational acceptance / priority

Claude owns the fix. Treat safe shared export as a dependency of full live-run pinning and cross-assistant certification. Before transferring new NFL run packages, inspect them on the authorized machine; preserve the original complete sealed archive privately. Export only allowlisted model artifacts/fields and a model-only manifest with typed, reviewed metadata; remove account blocks, private paths, ticket context, exposure and retrospective cash. Review any raw board, logs, prior-sheet context and free text. Do not silently overwrite original files or assert a redacted view has the original seal.

On a verified local database copy, privately inventory existing NFL pins, source chunks and references for mixed files, including the already documented first live run. Determine presence and scope without exposing values. If affected, restrict sharing of the affected objects/backups pending an owner-approved remediation. Do not delete historical bytes, rewrite hashes or transfer questionable files from this research session. A new model-only exchange must have its own hashes, manifest and lineage. Validate raw CSV/JSON, unknown columns and nested metadata, missing/corrupt evidence, duplicate import, both cutoffs, original role/authorization and complete model-output parity. Use the independent comparator from checkpoint 5 to demonstrate the permitted model fields are unchanged. Reconcile private P&L separately.

## Source identities (Git blob SHA-1)
- gambling/modeldata/nhl_runs.py 04fd8dc23ba1cec342719def6b0f2d774257acee
- gambling/modeldata/nfl_authority.py be7c995c3f07b80ebbc7d9510ad0dc8b80cf4841
- gambling/modeldata/store.py 810320c471644b0e3b8e70d692abd6360450342f
- gambling/pipeline/nfl.py cbcafd1cf365238638cf7b84960f432cbb69c650
- gambling/pipeline/nfl_v1.py ccd4052246c731b75a9206a967e8344b96c6ff92
- gambling/betsheets/v1_common.py 9b3b37b204c6cbae08fc48458f8fa9d676319a94
- gambling/betsheets/contract.py 0c1da7de56672a0f6324326d0a45680d1b6add45
- gambling/cli.py 4cd4e0165074a83caa7afd7d7370ee2839021e63

No private account values, account database, production code, model parameters or release state changed or exported. No live-store contamination check or full test suite was executed. The current blocker remains operational implementation and private verification. Research remains complete for the available NFL evidence; new cross-sport guard evidence motivated this limited checkpoint.
