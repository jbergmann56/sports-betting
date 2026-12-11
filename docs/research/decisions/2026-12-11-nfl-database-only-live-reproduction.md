# NFL consolidation — database-only reproduction and chronology evidence

2026-12-11 CT. Independent research checkpoint 4, PR #73. Main examined at 37a0b0e2711afef62c0558334eb418408b00a370. No new release or operational change.

## Current status
PR #73 remains open; strict attribution source unchanged. Searched accessible conversation/Library and Drive for the weekly package, run archives and implementation receipts; did not locate the required current private package. Absence from search results is not evidence that files do not exist. The real-run and account reconciliation gates remain blocked.

## Database-only live run reproduction (F9 / S2 / S3)
Inspected NFL pin_daily_run in gambling/modeldata/nfl_authority.py against reproduce_nfl_run in gambling/pipeline/nfl_archive.py. Executed a set-difference check of the pin paths and the reproduction dependencies. The NFL pin routine stores six core files, plus nfelo_games.csv if present. It does not check the archive seal. The following eight artifacts are absent from that pin list:
- betsheet.csv (read directly by the reproducer)
- dual_model_bet_sheet.csv
- dual_model_bet_sheet_frozen_asof_fallback.csv
- features_slate_boundary.csv
- features_frozen_asof_fallback.csv
- model_inputs_slate_boundary.csv
- model_inputs_frozen_asof_fallback.csv
- run_archive.json

The optional nfelo_source.json also is not pinned. The two scorer outputs and four feature/model-input artifacts are recorded-output comparison targets, not simply inputs to regenerate and then declare equal. The existing prove() iterates the four fixed research boards, not LIVE runs. Therefore the prior 157/157 research-board parity and a successfully pinned live run do not by themselves establish database-only sealed live-run reproduction. A materialization of only the listed pins cannot supply the required betsheet.csv; no actual database materialization was executed here.

The NBA run-pin implementation is a reference for seal verification and live-run proof, not a license to copy its whole archive into shared modeldata. Respect the data boundary in docs/model-data/README.md: accounts, tickets and balances stay separate. Review context and sheet fields that contain cash/exposure and any embedded private account references before sharing. Use a separately hashed, manifest-declared model-only exchange view; keep the original private sealed archive intact in the authorized location. Do not claim a filtered exchange view has the same full archive seal.

Acceptance for operational owner: verify original INTACT seal; pin model-only replay dependencies, frozen release hashes, recorded model outputs, source metadata and environment; preserve original bytes and append versioned evidence to existing store; keep account context private. Materialize on an isolated copy, verify expected input and output hashes, execute live-run replay and expanded semantic checks from checkpoint 3. Verify both cutoffs, nfelo supplied/not supplied, missing/corrupt pins, idempotent re-import, original authority, and no accounts leakage. Independently compare the same model-only snapshot and output hashes across both assistants. Keep partial evidence distinct from certified live reproduction. No parallel store.

## Actual historical fixture chronology census
Parsed all 144 rows of the checked-in Nov 10 golden betsheet: 12 events, 72 rows for each of two historical releases; all quote timestamps present, all 144 score timestamps blank. Ten rows carry probability basis (7 conditional, 3 unconditional); two positive-EV rows are one historical champion conditional Spread and one challenger unconditional Moneyline. Neither has a score timestamp in this fixture. The adapter deliberately passes None to adapt_dual_sheet for the archived board. These are reproducibility evidence, not by themselves verified pre-bet timing. Do not use batch filename or quote time as a substitute for actual score completion. Preserve any separately verified original archive evidence. Require original timestamped score receipt and exact ticket linkage before strict attribution. No inference about actual wager incidence.

## Source identities (Git blob SHA-1, not local file SHA-256)
- gambling/modeldata/nfl_authority.py be7c995c3f07b80ebbc7d9510ad0dc8b80cf4841
- gambling/modeldata/nba_runs.py e274cbf743b8ee569cd9a9a74e6d5a4e008e13eb
- gambling/pipeline/nfl_archive.py 9ce0f2643649a51a6620fbf11d91e2b042373b2d
- docs/model-data/README.md d7984e681fcd1220c5887b5bc4334d54e712995b
- tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv 648ddc746b6a130722d6f7a5f3aa0b6c3cedb8aa
- gambling/models/nfl/rev2_legacy.py f2c327f34245318acb71099b6ca0658194f7dfad

No private account data, live database, operational code, model release or parameters changed. Executed fixture census and dependency set comparison only; not a new full scorer or integration test run. The next substantive gate needs implementation receipts, a hash-verified model-only live-run package and separately reconciled weekly account evidence. Do not keep repeating this audit without changed inputs.
