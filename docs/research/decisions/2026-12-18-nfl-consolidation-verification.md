# NFL repository consolidation review • December 18, 2026

This record supersedes the pending independent checks in the December 17 decision packet. The owner authorized closing the repository workstream on merge. Claude Code retains the separate scheduled V4 certification. No deployment, wager, live import, change of model weights, scoring threshold, sizing policy or historical cash record is authorized by this review.

## Integration

Reviewed PR #79 at 97d8ec9b9cdda9f5ed642638885364d474675ef6 with main 6cb93e80b6b0eb81559e96dea09501325ca5e35b including PR #85. Preserved the release-specific legacy driver, V4 moneyline and priced-contract checks, exclusion reasons, stored authority, previous-run checks and model-only v1 comparison. The exchange fixture now observes the same pregame chronology as the archive fixture. A model-only V4 replay verifies contract IDs from the projected CSV.

## Independent Week 14 evidence

- Reconstructed views from the archived run folders and a December 15 backup on a private copy. All 12 index hashes matched. Two seals were backfilled. Verified 188/188 December 14 and 200/200 December 15 view members against the respective receipts. The original compressed archives and earlier fresh CSVs were unavailable. Their byte identity remains unverified.
- Registered 200 pins on a disposable database copy. Second pass added zero. Integrity check passed. All 12 runs reproduced from that store under both frozen feature cutoffs. The merged candidate replayed the same materialized inputs and produced byte-identical fresh output to the independent replay.
- 3,600 rows per profile, 54 core fields and 93 v1 model fields. No missing, extra, invalid or duplicate keys. The original PR #73 comparator at 3f91bc7 reports textual mismatches in all 12 runs. Independent cell checks found only numeric REV2-CAL model_signal differences on 552 rows per profile, maximum absolute difference 5.42e-14 against tolerance 1e-9. All categorical signals, decisions, prices, probabilities, EV, tiers and sizing matched. Accept C17 on typed parity. No claim of profitability follows.
- 3,336 rows had ordered pregame timestamps. The remaining 264 had already started and stayed unscored. These tests do not certify individual ticket placement. The earlier private C18 reconciliation and watch-week report remain separate evidence.
- C15 probes detected all 13 field mutations, rejected invalid probability combinations and prevented missing or post-kickoff scores from becoming verified links. The matched-cohort synthetic test passed. The export scan covered the delivered files only. The generic guard missed two synthetic free-text markers, so an additional scan was used. Private exports and account records remain outside Git.

## Local checks

Python 3.12.16, SQLite 3.55.0, NumPy 2.3.5 and pandas 2.2.3. Before the fix four weekly tests errored when SQLite combined adjacent statements with trailing comments. Preserving the line terminator for complete_statement fixes the splitter without changing recorded migration bytes.

```sh
python3 -m unittest -v tests.test_nfl_exchange tests.test_nfl_archive tests.test_nfl_authority_gate tests.test_nfl_phase5 tests.test_nfl_phase4 tests.test_nfl_phase3 tests.test_nfl_semantic tests.test_sheet_links tests.test_weekly_report tests.test_retro_nfl tests.test_migration_comments tests.test_sync_exchange
```

105 tests passed. The documentation gate also passed locally. Original frozen scoring evidence, historical P&L and the recorded model authorizations were left intact. Scheduled certification requires separate evidence from the installed runtime.
