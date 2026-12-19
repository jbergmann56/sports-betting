# NFL consolidation — independent attribution and certification review

Date: 2026-12-11 CT. Status: research decision record, READY_FOR_IMPLEMENTATION for the operational owner; NOT a cutover or model change.

## Existing plan and executed-state reconciliation

Reviewed the December 7 integration plan, ROADMAP, operational transfer acknowledgement, NFL sport spec, attribution spec, bet-sheet standard, and main-branch source below. C1 is already merged (#46); NFL runtime and data import (#64), run sealing/reproduction (#67), CLI consolidation (#68) are merged. S2/S3 (#62/#63) are implemented; the cross-assistant output-hash acceptance is still open. F9 reports four archived boards, 157/157 exact from store pins, and a live Week 14 run pinned. #67 reports two real Week 14 runs reproduced and subsequently INTACT; these are reported prior evidence, not tests rerun here. Do not repeat completed migration steps.

ASOF implementation is no longer unresolved in the runtime: gambling/pipeline/nfl.py selects NFL_REV2_CAL_SLATE_20261208 (champion) and NFL_W8_FULL_SLOPE_SLATE_20261208 (challenger), with the original NFL_REV2_CAL_20261024 and NFL_W8_FULL_SLOPE_20261026 retained as stale-cutoff shadow comparisons. Some older docs still describe the former roles; reconcile the wording against migration 0014 and the registry, not by promoting or altering a release. Preserve original-at-quote roles on historical records.

## Concrete source-level gate failure

Approved attribution spec §3 rule 7: only INTACT sealed run folders are admissible. In gambling/accounts/sheet_links.py, load_sheet_rows sets FOLDER_MISSING if the folder is absent and otherwise reads archive.verify status. It falls back to database row JSON if betsheet_v1.csv is absent. classify (line 234 in inspected blob) selects verified chronology with `r["_seal"] != "MODIFIED"`. run_archive.verify returns INTACT, MODIFIED or UNSEALED.

Executed Boolean truth-table check on the actual predicate versus the required predicate (verified chronology held constant):

| Seal status | Existing predicate admits | Spec permits |
|---|---|---|
| INTACT | yes | yes |
| MODIFIED | no | no |
| UNSEALED | yes | no |
| FOLDER_MISSING | yes | no |

Two of four states disagree. This is a source-level logic counterexample, not a real-ticket incidence estimate or a test-suite run. An unsealed or absent folder can therefore contribute a candidate with original_prebet attribution if the other predicates hold. This affects shared NFL/NBA attribution and must be addressed before certifying per-contract cash attribution. Existing reconciled account totals remain authoritative; the issue is attribution evidence, not cash settlement arithmetic.

## Requested operational implementation / parity gates

Claude Code owns implementation. Make the admissibility check fail closed to INTACT; preserve reason codes that distinguish missing/unsealed/modified evidence (compatible with approved SEAL_BROKEN class), and do not discard tickets. Select latest admissible matching run; do not replace it with a later invalid run. A database fallback cannot establish seal evidence by itself. Explicitly verify the scored artifact used is covered by its seal; if relying on a DB representation, require demonstrated parity to the sealed scored row. Retain legacy PRE_ARCHIVE and separately verified original archive attribution paths; don't manufacture original-prebet links from retro scoring or a backfilled seal.

Acceptance fixture matrix: matching pre-placement INTACT -> link; MODIFIED, UNSEALED, FOLDER_MISSING -> no strict link; earlier INTACT plus later invalid -> earlier eligible run; valid exact vs price-different -> retain approved D2 classification; line/side/period mismatch or after-placement -> no link; multi-release -> separate release views but one primary cash count; repeated identical import -> no added duplicate links. Distinguish unknown coverage from NOT_BET. Check actual and retrospective P&L in separate columns; use same release/market/segment and strictly prior settled cutoff. Preserve original sealed run bytes and prior link runs; append a new link run only through the existing process. Test the new report reconciliation to ticket IDs and cents and audit affected prior link classes privately.

NFL adoption remains open in gambling/pipeline/nfl_v1.py: bet_status returns UNKNOWN and the standard requires per-contract status, strict cash attribution and look-back columns with coverage. Implement after the seal gate fix; follow the existing NBA reference and approved D1-D5, not a new betting model. Confirm retrospective_shadow for former champion is correct; derived_complement may remain unused and is not a signal or attribution source. Do not substitute conditional win probability for unconditional push-aware expected cash P&L.

Certification remains open: one week of clean scheduled NFL runs, each INTACT and REPRODUCED, with verified quote/feature cutoff and pinned data; C5 also calls for three complete independently timestamped slates with no unexplained material differences and incomplete-board/push regression. Treat repeated Week 14 executions as reproducibility evidence, not three independent slates. On the next weekly account import, run the approved §7 real-data acceptance (ten hand checks, complete reason counts, one primary link per ticket, balanced cents, idempotence); keep private inputs outside Git. Cutover requires owner decision. Cross-assistant parity requires actual shared snapshot and golden output hashes, not GitHub code inspection.

## Source evidence

Immutable Git blob SHA-1 pins returned by GitHub (not SHA-256 of local files; private data bytes were not available):
- gambling/pipeline/nfl.py: cbcafd1cf365238638cf7b84960f432cbb69c650
- gambling/pipeline/nfl_archive.py: 9ce0f2643649a51a6620fbf11d91e2b042373b2d
- gambling/pipeline/nfl_v1.py: ccd4052246c731b75a9206a967e8344b96c6ff92
- gambling/accounts/sheet_links.py: 4221dd472cf1c4d220ead0f690b017b0ca457567
- gambling/pipeline/run_archive.py: 3382cc8f8bbdd53e772d517e956f9196b246aab2
- gambling/performance/retro_nfl.py: cddacccef4548b78c454a8801bf5251d0ace9892
- docs/betsheets/attribution-spec.md: 785c73b1fac901721a39f245e9a5bc5b4cf4c4da
- docs/betsheets/betsheet-standard.md: 05e382fec5f0ba16644eebd0d9e2744bdb1fb4a3
- docs/sports/nfl.md: 1fc7812dff7eb17e24a65a1eb062b95f66c06e83
- docs/model-authority.md: 20c0a9f4c7fe04e424eb1c65f13f3a6ddedf8873

No account data, database, application code, scorer, parameters, sizing, release role, wager authorization or original archived output changed. No new live run or CI/test suite execution claimed. This review is limited to GitHub source and existing implementation evidence. The operational owner should attach implementation receipt and actual fixture SHA-256 after execution.
