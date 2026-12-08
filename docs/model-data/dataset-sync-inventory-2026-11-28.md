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
| Cross-sport rolling history | Workspace archive `GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` is available and passes ZIP CRC plus embedded SQLite integrity checks; source SHA and coverage are recorded below. It is historical evidence, not the current operational database. |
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
3. Apply the reviewed NFL sync plan and verify parsed row hashes; obtain raw bytes for the still-blocked sport-specific packages and create reviewed plans after inspecting authority, schema and chronology. The rolling archive is available, but its exports must be matched to the current database on a verified copy before importing; do not replace existing history wholesale.
4. For accounts, use the existing `accounts profile` / `accounts import` / `accounts cleanse` pipeline on original exports and the approved baseline, as documented in the accounts workstream. Reconcile any gaps and verify actual P&L before linking the NHL output adapter. Never insert cash ledger rows into modeldata.
5. Wire post-run receipts and incremental game/forecast/master updates into each sport. Every daily run records source versions, cutoff, run identity, new/duplicate/conflicting rows, missing inputs and verified hashes. No automatic publishing/promotions. Clean-checkout and cross-assistant parity remain required.

**Executed scope:** private temporary source-store registration for NHL and the two NFL files; no PC database modification or claim that all five operational datasets are synced. The new generic staged import and full-migrator regression tests are committed for CI; they are separate from the locally executed raw-source check.

## Current database locator recheck (2026-12-07)

Read-only searches were run against the current ChatGPT workspace, ChatGPT Library, and connected Google Drive. The workspace scan looked for SQLite/DB files, modeldata files, and import receipts. Library title-only searches checked gambling.sqlite, accounts.sqlite, gambling_pnl_2026-11-10.sqlite, modeldata and database import receipt. Google Drive exact name filters checked gambling.sqlite and accounts.sqlite; direct listings covered the accessible Gambling, gambling_data, migration_files, Data, Archive, NHL, NFL and Regression ModelData folders. No accessible current modeldata or accounts database, consistent snapshot, SHA-256/backup receipt, or import receipt was found. This does not inspect the user's Windows local path or OneDrive, which are not mounted in this session.

At the first locator check, PR #22 was open on feature/core-authoritative-dataset-sync at 0a8809199fb5ae359ffdc7c60ea1844411191e9c (Actions run 41 passed). A docs-only follow-up, feebb708fd4830e1f1b54382a4cb6fc4a8421326, recorded the access check; Actions run 515 passed on that code state. PR #22 remains open and draft. Passing CI validates repository code, not access to or import into the current PC database.

## Rolling archive audit (2026-12-07)

The workspace archive `GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` is 175,614,326 bytes; SHA-256 `d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf`. All 2,111 ZIP members passed CRC validation. Its embedded `GAMBLING_ROLLING_SCORING_HISTORY.sqlite` is 140,177,408 bytes; SHA-256 `e484d0b4b9e64882e19c33b481c8dc430d33e19e20685b8e1f8136b5431d628c`. The embedded `MANIFEST.json` SHA-256 is `b6e6c58d7ae90e3663d8e0f8f4ead478e8d75f4bce040df71db10e70b371c754`. Read-only verification returned SQLite integrity `ok` and zero foreign-key violations. Actual table counts matched its manifest: 70 capture batches, 2,323 events, 13,938 market quotes, 22,863 model scores, 82 quote cohorts, 268 score settlements, 417 source-file records and zero wager links. The manifest records 150 NBA, 1,247 NCAABB, 712 NCAAFB, 154 NFL and 59 NHL physical-game rows.

For NHL, the embedded database has 60 event rows (59 flagged physical-game rows), 360 quote rows (354 `OFFERED_PREGAME`, six `SPECIAL_NON_GAME`), 558 model-score rows, and nine official-result rows. Quote observations run from 2026-11-06 21:57:04.862622Z through 2026-11-11 06:34:56.673313Z; scheduled starts run from 2026-11-07 00:07Z through 2026-11-12 03:00Z. These are inventory counts only; no pricing performance or actual cash P&L was calculated. The archive README is stale relative to the embedded manifest/database (it says 54 capture batches, 66 cohorts, 11,598 market quotes, 18,540 scores and 148 settlements); the verified database and manifest were used for the counts above.

This archive is an historical source snapshot and is not `data/gambling.sqlite`. It was not imported, used as a replacement, or treated as proof of current operational coverage. The 268 settlements are scores, not reconciled cash transactions; wager_links is empty.

**Plan F activity in this session:** BLOCKED pending access to the working database. No live migration or source import was performed in this Plan F session. The rolling history SQLite file and temporary test stores are separate evidence sources and do not establish the current working database state.

## December 6 database receipt follow-up

The NCAABB Plan C import receipt identifies the live Windows path `C:\Github\Sports-Betting\data\gambling.sqlite` and verified pre-import backup `C:\Github\Sports-Betting\data\backups\NCAABB_PlanC_preimport_20261206.sqlite`. It reports the December 6 import as applied, SQLite integrity `ok`, zero foreign-key violations and 1,880 distinct NCAABB final-result IDs through December 5. Its fingerprints are pre-import database SHA-256 `f124f87a60b44b7c14aee1aa5dfcf75fc4487afbf7fcfdcfb8d98b0d095d6a38`, backup SHA-256 `133b79471c966af3cdc005204fccab3c25f9acb2131f89c1f39046dd8048b9c8`, and post-import database SHA-256 `ea4a9392ff5b45ec9859bf9674c2f9a18ad9c29373f5bfda3ed4857b98cd3243`. The pre-import database was 57,020,416 bytes. The November 25 M1 report also records a user-uploaded copy of the working database. The [migration freeze record](https://github.com/jbergmann56/sports-betting/blob/feature/nba-r3-consolidated/tests/test_migration_freeze.py) documents that 0006 and 0007 were applied to the PC database on November 25. The 0006 migration file in this branch matches the recorded migration commit.

The expanded read-only search checked all of `/workspace/scratch`, Library title searches and the first 200 size-sorted Library files, Shared with me, all 122 files in the Drive migration folder, Google Drive searches for the exact database and backup names and hashes, and Gmail searches for SQLite filenames and hashes. The current workspace has no `.sqlite`, `.sqlite3` or `.db` file. Library searches found the receipt but no database or backup at the recorded pre-import size of 57,020,416 bytes. Drive hash and filename searches returned no match, and no matching Gmail attachment was found. The newly recovered NCAABB replay bundle and settings export contain no SQLite database. The OneDrive connector is not available in the current tool list. Searches of previous source bundles also found no file matching the receipt hashes. The receipt gives the exact Windows paths and fingerprints, but this session cannot read those PC files or verify the current migration ledger.

**Next required input:** access to the current post-import file at `C:\Github\Sports-Betting\data\gambling.sqlite`, expected SHA-256 `ea4a9392ff5b45ec9859bf9674c2f9a18ad9c29373f5bfda3ed4857b98cd3243`. Once materialized, verify SQLite integrity, foreign keys and `schema_migrations` read-only before selecting pending migrations and staged source imports. The December 6 pre-import backup has known SHA-256 `133b79471c966af3cdc005204fccab3c25f9acb2131f89c1f39046dd8048b9c8` and will reproduce the pre-import state.

## Additional locator sweep (2026-12-07)

A recursive read-only scan of the mounted user, workspace, home, temporary, and library locations (excluding operating-system package and cache trees) found no `.sqlite`, `.sqlite3`, or `.db` candidate. The Windows `C:\Github` path is not mounted here, and no OneDrive volume or connector is available. Known historical sizes (46,010,368; 57,020,416; and 307,929,088 bytes) did not identify a file in the accessible work directories.

A broader connected-Drive search for `sqlite` returned 89 results, mostly unrelated documentation and Python SQLite packages. The 12 direct `sqlite` / `sqlite3` folder candidates inspected contained Python `.py` / `.pyi` modules and no game-model database. Broader terms `database backup`, `gambling modeldata`, and `NCAABB PlanC`, together with the earlier exact filename and checksum searches, did not locate the project database or its backup. Plugin discovery surfaced SharePoint but no OneDrive connector.

The latest receipt still identifies the file needed to resume: `C:\Github\Sports-Betting\data\gambling.sqlite`, expected post-import SHA-256 `ea4a9392ff5b45ec9859bf9674c2f9a18ad9c29373f5bfda3ed4857b98cd3243`. The known pre-import backup is `C:\Github\Sports-Betting\data\backups\NCAABB_PlanC_preimport_20261206.sqlite` (SHA-256 `133b79471c966af3cdc005204fccab3c25f9acb2131f89c1f39046dd8048b9c8`). Neither file was accessible, so no live database inspection, migration, or source import was performed. At the start of this additional locator sweep, PR #22 was open and draft at `d3d56eda678d381266d42b6932df617c4aad3670`, with Actions run #524 passed; the documentation follow-up for this sweep was committed afterward. The remaining access gate is a current copy from the recorded PC path, or a mounted, checksum-verifiable backup.