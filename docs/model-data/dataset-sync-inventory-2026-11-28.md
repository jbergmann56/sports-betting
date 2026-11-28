# Authoritative dataset synchronization — all sports (2026-11-28)

## Database boundary

Use the previously approved single local modeldata SQLite database (`data/gambling.sqlite`, migration 0006), not a new MySQL/Azure database. Separate `data/accounts/accounts.sqlite` holds reconciled actual wagers and transaction evidence. GitHub stores code, manifests, tests and metadata only; do not commit live databases, private sources or raw account files. A consistent private backup is required before migrating the real PC database.

## Coverage inventory (not an authority promotion)

Existing five golden fixtures were proven on a copy of the real Nov 25 database: 48 sources, 37 versions, all five replayed; see [M1 verification](M1-verification-2026-11-25.md). That is not proof the current PC database was updated. Subsequent package names below are observed Library inventory, not an assertion that every member is current or authoritative. Only exact reviewed member hashes can enter a sync plan. No version is published automatically.

| Scope | Latest observed source / gap | Database status |
|---|---|---|
| NHL | NHL_BETSHEET_AUTHORITY_V11.zip; NHL_RESEARCH_STATE_20261128.sqlite | 33 runtime inputs, 414 games, 179 paper signals verified in local test store; real operational import pending |
| NFL | NFL_SEGMENT_RESEARCH_20261128_REPRODUCIBLE.zip | 43 archive hashes verified; two research CSVs (70,718 score rows, 1,329 feature-evidence rows) registered and read back in isolated source-table store; normalized import and operational import pending |
| NBA | NBA_PORTABLE_RECOVERY.zip; NBA_AUTHORITATIVE_R3_20261029.zip; NBA_FEATURE_COMPATIBILITY_RESEARCH_20261128.zip | Golden R4 replay proven; latest package contents and feature chronology not certified; raw-byte access to portable recovery denied in this session |
| NCAABB | NCAABB_20261128_MODELDATA_TRANSFER.zip | Golden V4 and 29,008-game master verified on M1 copy; latest transfer raw-byte access denied; incremental master append wiring pending |
| NCAAFB | NCAAFB_R6_MODEL_ONLY_GITHUB_IMPORT.zip; NCAAFB_BETSHEET_AUTHORITY_V1_RECOVERY_CANDIDATE_R6.zip | Golden replay proven; latest R6 is a recovery candidate, not promoted; model-only package raw-byte access denied |
| Cross-sport rolling history | GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES_20261126.zip | Latest archive raw-byte access denied; compare its evidence against actual DB, not replace existing history wholesale |
| Accounts | Original Bovada exporter pages/run logs plus approved baseline | Existing accounts branch has profile/import/cleanse and raw-ticket ledger. Use original pages, not derived P&L DB as substitute; real coverage and account import are not verified from this session |

NFL package read-only check: SHA-256 `b105902a493fb578d29d94ecad202d9e6b886dcf58df9c7d4218ba688ef82aa7`; all 43 listed member hashes matched. Only two inspected CSVs were registered in the source-table excerpt copy; both reread byte-identically and both skipped on repeat; SQLite integrity ok, no conflicts. Other NFL study tables and nested archive are not in the current allowlist. The historical features file includes actual outcome columns: it is replay evidence, not an admissible pregame feature dataset.

## Repeatable staged import

`sync_sources.py` reads an explicit reviewed manifest and validates archive and member hashes, dimensions, sensitivity and account-field guards. The apply action writes source bytes and parsed versions atomically into existing `md_*` tables, verifies losslessness, and leaves new versions STAGED. It does not promote models, publish datasets, change account data, or infer missing dependencies. Audit reports MISSING, SOURCE_ONLY, CONFLICT or VERIFIED_<status>. A verified STAGED dataset is evidence, not current scoring authority.

Example on a local verified DB copy:

```bash
python -m gambling.modeldata.sync_sources --db /private/gambling.sqlite --plan docs/model-data/sync-plans/nfl-research-20261128.json --source-dir /private/archives
python -m gambling.modeldata.sync_sources --db /private/gambling.sqlite --plan docs/model-data/sync-plans/nfl-research-20261128.json --source-dir /private/archives --apply
python -m gambling.modeldata.sync_sources --db /private/gambling.sqlite --plan docs/model-data/sync-plans/nfl-research-20261128.json
```

Audit returns 2 for incomplete coverage, 1 for conflicts/missing requested archive, 0 for verified plan versions. Apply is explicit and all-or-nothing for the plan. Back up the existing DB before any real import; after the import verify original release/status/quote rows remain unchanged. Importing a source archive alone is not synchronization. The NFL plan is retrospective research only; do not publish it as live features.

## Next steps / operational gate

1. Run the existing five-fixture `golden` import/verify on a copy of the real current database after backup; reconcile source digests, existing versions, missing dependencies.
2. Use the existing NHL runtime/state commands to register frozen assets and the current private research checkpoint. No independent NHL permanent authority DB.
3. Apply the reviewed NFL sync plan and verify parsed row hashes; obtain raw bytes for the blocked sports and create reviewed, sport-specific plans after inspecting member authority, schemas and chronology. Do not import mixed archives wholesale.
4. For accounts, use the existing `accounts profile` / `accounts import` / `accounts cleanse` pipeline on original exports and the approved baseline, as documented in the accounts workstream. Reconcile any gaps and verify actual P&L before linking the NHL output adapter. Never insert cash ledger rows into modeldata.
5. Wire post-run receipts and incremental game/forecast/master updates into each sport. Every daily run records source versions, cutoff, run identity, new/duplicate/conflicting rows, missing inputs and verified hashes. No automatic publishing/promotions. Clean-checkout and cross-assistant parity remain required.

**Executed scope:** private temporary source-store registration for NHL and the two NFL files; no PC database modification or claim that all five operational datasets are synced. The new generic staged import and full-migrator regression tests are committed for CI; they are separate from the locally executed raw-source check.
