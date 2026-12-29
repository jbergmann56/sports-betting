# Repository architecture — V1 target

## NFL weekly reporting candidate · December 18, 2026

The NFL adapter supplies the sport-specific tie assumption to shared binary pricing. The shared sheet preserves the release flags and action while withholding production qualification for a conditional NFL moneyline. Other sports retain their existing qualification paths. The v4 weekly run uses a checked prior-game snapshot, stores the interactive view before sealing, and records the view hash and applicable account link run. The archive reader selects the original driver and probability basis for versions 1–3. No schema change is required.

The [NFL weekly specification](sports/nfl.md) describes the quote-time gate and projections. The interactive renderer reads the same model rows as the CSV and workbook, the preceding intact sheet, and verified ticket links in a read-only account transaction. It neither creates links nor writes to the accounts ledger. The [verification tools](research/implementations/2026-12-18-nfl-phase5.md) consume archived inputs and the existing registry. Scheduled evidence remains separate from retrospective replay.

NHL completed-output publication uses `gambling/betsheets/nhl/publication.py`: Windows no-replace rename, POSIX hard link, always from staging on the destination filesystem. Existing outputs are never overwritten. This applies to workbook, display JSON and staged NHL state snapshots, with no schema, scoring or account-data changes.

## Source-of-truth hierarchy

1. Immutable original snapshots: `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, archived model artifacts and fixtures.
2. Append-only operational history: `data/gambling.sqlite` plus raw `data/captures/` files (both local/gitignored, backed up separately).
3. Authoritative release registry: `gambling/db/migrations/0004_model_registry.sql` and `0005_seed_model_registry.sql`, plus future append-only migrations.
4. Validated, runnable model adapters under `gambling/models/<sport>/`, only after output parity and authorization checks.
5. Derived research bet sheets and UI views under `gambling/betsheets/<sport>/` and `apps/streamlit/`. Neither is a substitute for the provenance and wagering ledger.

## Package boundaries

```text
gambling/
  core/                  cross-sport contracts and shared utilities
  bovada/                raw book capture and price normalization (existing)
  db/                    append-only schema, ingestion and exports (existing)
  models/{nfl,ncaafb,nba,nhl,ncaabb}/   new model adapters; initially placeholders
  betsheets/{nfl,ncaafb,nba,nhl,ncaabb}/  sport-specific output specifications
  scoring/               shared tiers/EV/Kelly authorization, under development
  accounts/              user wager and settlement ingestion, under development
  performance/           realized P&L and model reports, under development
  parlays/               research and price-checking module, not production
  bonuses/               rollover reporting, not production
apps/streamlit/          future frontend; archived v1 lives in legacy/v1_app/
tests/                   historic evidence and contract regression tests
docs/                    authoritative development specifications
legacy_models/, legacy_ops/, legacy/v1_app/   immutable reference material
```

These directories define **ownership**, not claims of completed functionality. As checked in before this reorganization, public quote capture, frozen historical review, rolling SQLite ingestion, model registration and offline tests exist. Fresh 5-sport scoring, complete actual wager accounting, and the new Streamlit frontend are not certified.

## Validation for model promotion

Register release and artifact hashes → fix feature cutoff/snapshot → compare P(win/push/loss), side/line, EV, Full/Adjusted Kelly and tiers to archived frozen outputs → audit every missing-input row → document promotion → enable daily scoring. Never overwrite a historical observation. `main` is the integration branch, not a mechanism for automatically declaring a release production-authorized.

## Non-Git data

`.local_archive/` is for verified local-only copies of nonessential material; files in that directory are ignored and **do not travel with a Git clone**. Personal exports and accounts require separately encrypted/offline backup. See `docs/cleanup-inventory.md`.

## Implemented shared scoring and bet-sheet layers (2026-11-25)

- `gambling/pipeline/` — daily pipelines (`nba.py`, `nhl.py`, `nfl.py`, shared `common.py`): capture → unchanged frozen scorer → complete bet sheet, with a hashed run manifest in a new run folder. Status `UNVALIDATED_GENERALIZED_WRAPPER` until dual-run and validation. `record.py` appends each run to `pipeline_runs` / `pipeline_sheet_rows` (migration 0009).
- `gambling/accounts/cash_windows.py` — 4W and YTD settlement windows for the sheets' cash columns; 2026 YTD starts at the tracked start (September 19, or September 20 where opening-day evidence is absent), later years on January 1 (`docs/betsheets/tracked-cash.md`).
- `gambling/accounts/sheet_links.py` (linker /8: the latest pre-bet run is credited for every release in it; /7 adds NHL; /8 adds the separate `user_paste_prebet` table) — links each ticket of the latest passed import to the sealed bet-sheet row it was bet from (`docs/betsheets/attribution-spec.md`; accounts migration `0005_ticket_sheet_links`, append-only link runs). Reads the scoring database and run folders read-only; feeds the sheets' Actual Cash P&L.
- `gambling/accounts/paste_links.py` — linker /8 `user_paste_prebet` links: NHL runs pinned in the modeldata store and NCAAFB pasted-board folders, linked only when the strict result has no credit; written to `ticket_paste_links` (accounts migration `0007`), never primary and never sheet cash.
- `gambling/betsheets/nhl/board.py` — shared NHL projection (display roles, agreement, movement, 4W/YTD cash), eight-column inline board and sealed `board/<revision>/receipt.json` with `load_verified`.
- `gambling/accounts/nhl_rows.py` — sealed NHL V11 morning-run rows (`link_receipt.json`) in the linker's shape; V11 abbreviations mapped to Bovada names. `gambling/accounts/nhl_cash.py` — NHL master-sheet actual cash (YTD cohort) and per-contract Bet Status from the latest current link run (read-only).
- `gambling/ops/__init__.py` — `operational(path)`: real Drive destinations are used by default only for the operational data folder on the scheduler machine; `run_identity(path)`: one run name for a publication (NCAAFB `<run>/daily_betsheet` → `<run>`).
- `gambling/ops/verify_publication.py` — read-only check of each sport's published `_current` files: pointer, hashes against the sealed run and Drive, workbook equals CSV on cash columns, sheet versus cash receipt. `gambling/ops/health.py` — all-sport health summary written to `data/daily/_status/` and, on Windows, to `operational_status` on Drive.
- `gambling/accounts/freshness.py` — read-only cash-history freshness and reconciliation (database vs newest valid backup and weekly export, integer cents by ticket); statuses feed `signal_links` and every sheet run writes a receipt under `data/reports/cash_receipts/` (docs/betsheets/tracked-cash.md).
- `gambling/accounts/weekly_report.py` — weekly P&L package for ChatGPT (segment P&L for the Monday–Sunday CT report week and to date, links, unattributed, look-back, manifest reconciled to the import's raw tickets); written to Google Drive, never the repository.
- `gambling/accounts/nonsports.py` — DQ-14 raw non-sports ledger; treatment per raw category learned from the baseline and verified to the cent (migration `0004_raw_non_sports`). Zero-P&L label disagreements in the baseline are logged, not gate failures.
- `gambling/accounts/ledger.py` — DQ-13 raw ticket ledger (one row per bet reference from raw sportsbook transactions), cross-checked to the cent against the P&L baseline (migration `0003_raw_tickets`).
- `gambling/accounts/cleanse.py` — DQ-01…DQ-12 cleanse inside the accounts database: rule log, hard gates to the cent, canonical tables written only on PASS (migration `0002_cleanse`).
- `gambling/accounts/importer.py` — raw import into the separate accounts database (own migrations in `gambling/accounts/migrations/`): verbatim files/pages, every transaction version and sighting, coverage windows, verbatim P&L baseline. Refuses `gambling.sqlite`.
- `gambling/accounts/exports.py` — read-only pre-import profile of the Bovada exporter output (`*_pages.jsonl` as source; coverage, gaps, duplicates, balance chain, baseline reconciliation). Account data goes to a separate database, never `gambling.sqlite`.
- `gambling/reconcile/` — read-only replay of recorded `model_scores` batches through the frozen adapters with inputs rebuilt from the database (NHL, NBA); named history variants document explained differences.
- `gambling/results/espn.py` — ESPN scoreboard collector (migration 0007): raw captures, per-event observations, first final recorded in `official_game_results` and never overwritten (later differences go to `espn_result_conflicts`); identical re-fetches recorded as retrievals only (0008); NBA history feed for the R4 scorer. The network fetch runs on the user machine.
- `gambling/results/basketball_reference.py` — independent NBA monthly-schedule results adapter. It retains each raw monthly HTML capture in the new scoring run with URL, retrieval time, byte count and SHA-256; checks the base history's last-day scores/matchups before deriving new finals; labels rows with BRef box-score IDs and source hashes; and never writes BRef identifiers into ESPN-keyed SQLite tables or mutates base/modeldata history. Manual runtime use is selected explicitly with `--basketball-reference`; ESPN remains the default `--results-db` path. This is a distinct source lineage, not an ESPN database replacement.
- `gambling/bovada/run.py` / `endpoints.py` — live board fetch for every sport. All-stale fallback (2026-12-17): when every regular board variant is `STALE`, one more request uses a run-specific `eventsLimit` (`cache_key_variant`, 1000 + start minute mod 9000) that the CDN edge has not cached. The key is stored as `config.cache_key` in the capture manifest so replay asks for the same URL; the 900 s freshness rule is unchanged and older captures replay as before. Setting (2026-12-22, all sports): `GAMBLING_STALE_FALLBACK=auto` (default) or `off` (`gambling.config.stale_fallback_enabled`; `fetch --no-stale-fallback`), recorded as `config.stale_fallback`.
- `gambling/pipeline/capture_status.py` — failure notice beside each sport's sheets: `morning` writes `data/daily/<SPORT>/capture_status.{html,json}` (FAILED/OK, feed detail, last good sheet, rerun command) and appends failures to `capture_incidents.jsonl`; sealed run folders are never edited.
- `gambling/core/bovada.py` — parser for archived Bovada coupon responses (main full-game Spread/Moneyline/Total, outcome price IDs as `quote_id`, `NOT_PREGAME` when captured at or after the start); shared by NCAAFB and NCAABB.
- `gambling/core/quotes.py` — `QuoteSide` (selection-oriented lines), long-capture reader, `complete_board` (explicit `NOT_OFFERED` sides).
- `gambling/models/base.py` — adapter contract v2 (`SCORED`, `CONDITIONAL_SCORED`, `EVALUATED`, `NOT_EVALUATED_BY_MODEL`, `UNSCORED`, `BLOCKED`); v1 positional construction unchanged.
- `gambling/scoring/pricing.py` — push-aware EV / Full Kelly with basis and null reasons; Adjusted Kelly pass-through only.
- `gambling/scoring/sheet.py` — assembly (quote side × release), labelled complements, registry authority at quote time, chronological sort, new-vs-previous.
- `gambling/betsheets/export.py` — all-rows CSV and Excel workbook.
- `gambling/scoring/sheet.assemble(..., market_releases=)` — optional per-market release list, for sports whose champion/challenger differ by market (NHL). Without it every release is paired with every quote (unchanged behaviour).
- `gambling/scoring/sheet.Authority.from_connection(con)` — registry authority from an open connection (sport sheet builders, tests on a temporary migrated database).

Dependency direction: adapters → `ScoreRow`; `scoring` reads `ScoreRow` + `QuoteSide` + registry; `betsheets` reads assembled rows. No layer below `scoring` assigns tier, EV or authorization. See `docs/betsheets/shared-contract.md` for column semantics.


## External forecast evidence boundary (2026-12-03)

Validated PuckCast captures are persisted as external evidence in append-only `external_forecast_captures` and `external_forecast_rows` tables through a numbered migration. These rows are a provider baseline/provenance ledger, not model releases or production scores. The importer verifies raw and normalized hashes, supports idempotent replay, and cannot write `model_scores`, model-release status, wager records, or the actual-account database.


## Completed-result evidence boundary (2026-12-03)

Official NHL completed-score captures are normalized and stored as append-only evidence with raw-response hashes, capture timestamps, and per-game scores. This evidence is separate from frozen model scores and staged historical-state publication; importing a result cannot rewrite prior observations or promote a model.
## Model-input database (2026-11-25)

`gambling/modeldata/` — versioned, append-only store for model inputs, in the same SQLite file as the rolling history (`data/gambling.sqlite`, migration `0006_model_data`, `md_*` tables): immutable source files by SHA-256, dataset versions with lossless rows and status events, time-safe retrieval, run input pins, column guard that rejects account/wager exports. It builds on the existing model: runs reference `model_releases`, link to `capture_batches`, `quote_cohorts` and `model_scores`, and rows carry `game_key`. Existing tables are not altered. Sportsbook account data stays out (separate accounts database). See `docs/model-data/README.md`.

### NHL V11 private runtime source resolution (draft)

The NHL saved-board adapter can reconstruct a minimal frozen runtime using the existing md_source_files store after one verified private archive import. See [NHL V11 authority](model-data/nhl-v11-authority.md). Working chronology and accounts require explicit compatible V11 state until reviewed shared-schema adapters are completed. No new authority registry or SQLite migration is introduced.

The NHL research state can also be represented by explicit parent-linked immutable checkpoints in md_source_files. Derived V11-compatible state is disposable; no extra model registry or runtime state authority is introduced. Account DB remains separate. This compatibility checkpoint is not a substitute for the eventual normalized cross-sport results and forecast contracts.

### All-sport source synchronization (draft)

The existing modeldata database is the sole research-data store. Explicit source plans add verified staged dataset versions and report coverage; no alternate MySQL database, model promotion or implicit account import. See [sync inventory and gates](model-data/dataset-sync-inventory-2026-11-28.md).

Growing-master appends now default `available_from_utc` to the import time when the caller does not supply an observed availability time. An `as_of_utc` materialization requires both creation and availability by the cutoff. This changes retrieval logic only; source bytes, earlier versions and migrations remain unchanged.

## NBA consolidated runtime and cash reporting (2026-11-29)

The consolidated NBA daily and portable runtime paths share the pin-verified R4/R3 launcher and frozen V3 probability framework. The portable runtime accepts user-supplied quotes, verifies its manifest, and exports the full-market workbook; the NBA application is manual-only: the user pastes sportsbook lines into ChatGPT, which normalizes and passes them to the offline runtime. Automated Bovada retrieval, polling, credentials and sportsbook network calls are explicitly excluded from this NBA application. Historical capture CSV replay remains supported for regression and existing evidence; the shared repository's other sport and archival capture tools are not removed. Its distribution excludes private account databases. The optional daily report reads the latest passed accounts run and separate scoring database read-only, requiring documented pre-bet links and an unambiguous release/market/tier before reporting settled segment cash amounts. Market aggregates are separate overlapping evidence, not additive to attributed segment totals. Historical and paper cash amounts remain unavailable absent documented stakes; historical ROI and sample counts remain evidence. Dunks & Threes EV is nullable until contemporaneous calibrated probabilities are supplied. ESPN raw observations remain unchanged; derived history append resolves the documented Clippers alias where the base has one identity and reports split identities. Cross-platform regression compares continuous generated values within 1e-9 while preserving exact frozen artifact and fixture checksums. Reporting and synthetic attribution regression tests have passed; reconciliation against the actual ledger remains outstanding. No model promotion is implied.

Operational manual NBA scoring uses the existing ESPN result captures, observations and official finals tables. It compares them with the supplied model history and emits a new run-local history file. Offline snapshot replay does not write results.

## Synchronization controls (`gambling/sync`, 2026-12-07)

Read-only handoff controls between research and the application, built on the existing registry, migrations, modeldata and pipeline-run tables (no new store): `sync preflight` records the work base (Git, migrations, release roles, data snapshot); `sync receipt` validates and stores append-only implementation receipts in `docs/research/implementations/receipts/`; `sync reconcile` compares receipts, registry and Git. Workflow states never change `model_release_status`. See `docs/migration/OPERATIONAL_TRANSFER_ACK_2026-12-07.md` §5.

### Database snapshots (2026-12-09)

`gambling/db/backup.py` (`python -m gambling db backup --dest DIR --keep N`) takes consistent snapshots of `gambling.sqlite` and `accounts/accounts.sqlite`. It uses the SQLite backup API, then `PRAGMA integrity_check`, then xz, and writes a SHA-256 manifest. It prunes only its own `db_backup_<stamp>` folders. The 7 AM task writes them to Google Drive. The repository and the live databases stay on the local disk: SQLite files and `.git` must not run from a synced folder.

### One NBA sheet per run (2026-12-09)

`gambling/pipeline/nba_dunks.py` parses a Dunks & Threes games-page capture (saved page or best-effort fetch) into D&T moneyline EV and per-row reasons on the full-market rows; comparison only, never authorizing.

`gambling/pipeline/nba_run.py` wraps the per-date pipeline: one run folder per run time, per-date records under `slates/`, one combined `betsheet_v1` / `master_betsheet_pos_ev`, sealed with `run_archive`. `nba_v1.write_sheet_outputs` writes the sheet files for any set of v1 rows.

## NFL recovery checkpoint modules (2026-12-08)

`gambling/betsheets/nfl/` gains the manual Bovada paste runner, nfelo guard and provisional import, board comparison, scoring archive and wager attribution modules, plus `gambling/betsheets/extended_export.py` and release-source scripts under `scripts/`. These are NFL-specific operational adapters over the existing quote, scoring and registry contracts; they add no tables and no shared-package behavior beyond two small edits in `gambling/cli.py` and `gambling/bovada/run.py`. Tests that need the private frozen export skip unless `NFL_FROZEN_EXPORT` is set.

## Operational bet-sheet runtime: NBA reference and NFL (2026-12-09)

NFL run archive (2026-12-10): `gambling/pipeline/nfl_archive.py` adds the NFL model files, reproduction and backfill to the shared seal in `run_archive.py`. The row comparison (`run_archive.compare_rows`) and `common.runtime_environment` are now shared by NBA and NFL. No tables changed.

NCAAFB reproduction (2026-12-25): `gambling/pipeline/ncaafb_archive.py` re-runs the R13 worker on a stored NCAAFB run (`run_receipt.json` hashes, feature cutoff, observation time) and compares with `run_archive.compare_rows`. `python -m gambling reproduce` routes NCAAFB runs there. No tables changed.

Shared operational pieces added over `main` for the single-owner bet-sheet workstream (see `docs/betsheets/shared-contract.md` and the bet-sheet standard adopted 2026-12-09):

- `gambling/betsheets/contract.py` defines the `betsheet_run_v1` row contract: one row per quoted side and model release, the shared 54-column core plus additive columns, with sport-specific diagnostics in a prefixed extension. `gambling/betsheets/v1_common.py` holds the sport-neutral writers (strict pre-bet cash P&L from the accounts database, retrospective cash, open exposure, chronology, CSV/XLSX); callers pass their own column lists.
- `gambling/pipeline/common.py` and `gambling/pipeline/run_archive.py` share capture selection, slate filtering and run folders. `run_archive` seals each run folder (inputs, features, outputs, hashes) as an append-only record; sealed runs are never rewritten.
- `gambling/pipeline/nba*.py` and `gambling/betsheets/nba/` are the NBA reference implementation (runtime, board, dual-run comparison, full-market export). `gambling/pipeline/nfl*.py`, `gambling/models/nfl/` and `gambling/betsheets/nfl/` are the NFL adapters over the same contract, plus the optional nfelo comparison baseline (never required; absent baselines read `NOT_SUPPLIED`).
- `gambling/performance/retro_nba.py` and `retro_nfl.py` are read-only retrospective reports. `gambling/accounts/exports.py` profiles Bovada account exports read-only before any import; the account database remains separate from `gambling.sqlite`.
- Migrations 0013 and 0014 record the NFL Rev2 calibration slate cutoffs (append-only; no earlier row is changed). `gambling/cli.py` gains the `nfl` and `nba` daily-run subcommands and options only.

Limits: the NFL path is a validated wrapper over the frozen Rev2 scorer for registered releases, not a generalized live pipeline; the NFL model-data import (F9) is described in `docs/model-data/README.md` ("NFL Authority V1 import and run pins"). No model promotion, quote substitution or wager placement is implied.

## NHL V11 release and run pins (2026-12-11)

`gambling/modeldata/nhl_runs.py` pins archived NHL V11 run folders in the model-data store as `RESEARCH` runs against the CHALLENGER release registered by migration 0015 (no scoring or wagering authority). It reuses `Store.register_run`, `pin_input` and `materialize_run`; it adds no table and no role. Account files are excluded by name before anything is read into the store.

Recovered NHL runs (2026-12-11): `nhl_runs.pin_recovered` adds a bundle importer to the same module (no new table, no role change); a score ledger is pinned as a model-only CSV projection with the source hash and dropped column names in its manifest.

NHL overnight rehearsal (2026-12-13): `gambling/modeldata/nhl_overnight.py` composes existing pieces (SQLite backup-API copy, `nhl_runs`, `gate.run_gate`, `sync.reconcile`) on a copy; no new table, no write to the live file.

NHL results candidate (2026-12-13): `gambling/modeldata/nhl_results.py` uses `Store.register_source`, `ensure_dataset` and `import_version`; no new table, no role change; versions stay STAGED.

### Tracked cash periods

The all-sport policy starts September 19, 2026 Central. The NBA delivery and NCAABB accounting adapters share `gambling.accounts.cash_windows.tracked_start`. Keep prior ledger rows immutable. Their period metadata retains the old interpretation. New results use the effective period start and require continuous coverage, including a full January start in later years.
Registry migration 0016 (2026-12-15): one appended `model_release_status` row confirms the NCAABB V4 champion role as `USER_CONFIRMED`; the earlier `INFERRED` row is unchanged and `release_status_history` still resolves earlier quote times to it.

## NFL consolidation: attribution, semantic reproduction and model-only exchange (2026-12-14/15)

- `gambling/accounts/sheet_links.py` (linker /3): original pre-bet links need an INTACT run folder whose `betsheet_v1.csv` is sealed, and explicit quote, score and kickoff times with quote ≤ score < kickoff and score ≤ placement (no run-start fallback). Unconditional and decisive-outcome probabilities are separate fields (accounts migration 0006); malformed probabilities (range, simplex, basis, conditional disagreement) give no expectation.
- `gambling/accounts/weekly_report.py` (/3): expected vs realized P&L only on the expectation-covered tickets; uncovered and decisive cohorts apart.
- `gambling/performance/retro_nfl.py`: canonical release ids and aggregation levels; `common_tickets` emits the shared consumer schema read by `gambling.betsheets.v1_common._retro`.
- `gambling/pipeline/nfl_semantic.py` + `nfl_archive.py`: typed 53-field core comparison (numeric fields within 1e-9 and never NaN/inf; `model_signal` numeric only for REV2-CAL releases, exact for the W8 challenger; case-insensitive only on boolean authority fields; blank keys fail), `new_vs_previous` against the previous run's record, 93-field v1 model-only rebuild through the pipeline's own v1 writer, full CSV/JSON/XLSX/positive-EV cell conservation, and `certification`.
- `gambling/modeldata/nfl_exchange.py`: the model-only view of a sealed run (allowlisted files, 93-field v1 projection, manifest without accounts or paths, previous run by id only, recorded features required, fail-closed guard over headers, keys and bodies); daily NFL pins use it; `prove_model_only_run` reproduces core, v1 and `new_vs_previous` from the store alone.
- `gambling/sync/exchange.py` `push`: the snapshot is built and redacted in a private local folder (account-bearing model-data pins removed, run manifests stripped of the accounts block and paths, local paths reduced to names), VACUUMed, scanned whole (every text column, JSON values, NFL pins) and only then copied to the outbox, manifest last; `verify_outbox` repeats the whole-database scan. Since 2026-12-15 (personal app) scan findings are reported as warnings, not failures. The source database is never changed (owner decision 2026-12-14, option a).
- `gambling/sync/replay_evidence.py` (`python -m gambling sync replay <snapshot> --run <id> --out <dir>`, 2026-12-21): copies an outbox snapshot's database into a private work folder (the snapshot is never written), re-hashes the run's pins, materializes the run, replays it with the unchanged scorer (golden runner, or the NBA/NFL live provers) and writes `REPLAY_EVIDENCE.json` with raw and normalized output hashes for the cross-assistant comparison. It never declares parity itself. See `docs/model-data/exchange.md`.
- Outbox account redaction covers every sport (2026-12-21): `exchange.inventory_account_pins` checks all non-golden LIVE/RESEARCH pins. NFL uses `nfl_exchange.inventory_store`; other sports use `pin_account_findings`, which withholds run-context files by name, workbooks and pages, filled account columns and keys, and private paths. `push` refuses to publish if account data remains.

### Migration statement boundaries and NFL replay (2026-12-18)

The migration reader restores the line terminator for SQLite's completeness check so that trailing SQL comments end before the next statement. Execution still uses the original statement and the migration files and checksums are unchanged. Tests cover consecutive commented statements, an embedded trigger and missing terminators.

The NFL archive replay dispatches by stored pipeline version. Versions 1–3 preserve the original scoring basis and blank contract ID. Version 4 requires the priced contract identifier in both the full and model-only record. Replays use the archived release context and compare the preceding sheet separately.

## NBA attribution · linker /5

The accounts linker checks the original Bovada response against fetch_attempts and quote_observations, then requires placement before both recorded starts or the event-specific reviewed official bound. The existing append-only schema stores detailed evidence in reason. No migration. See the [P0 verification](reconciliation/2026-12-21-nba-p0-verification.md).

## NCAABB current-season features (in progress, 2026-12-23)

`gambling/features/ncaabb_current_srs.py` computes point-in-time current-season SRS, OSRS and defensive-allowance ratings from the public SportsDataverse schedule feed. `gambling/features/ncaabb_feature_row.py` builds V4-scorer input rows from a parsed Bovada paste and those ratings. `gambling/models/ncaabb/v4_live.py` and `gambling/pipeline/ncaabb.py` call them from `python -m gambling daily NCAABB` ([live pipeline](sports/ncaabb.md#live-daily-pipeline--python--m-gambling-daily-ncaabb-2026-12-23)); no scheduler task runs it yet. The known gaps are listed in [NCAABB](sports/ncaabb.md#current-season-ratings-and-v4-feature-rows-in-progress-2026-12-23).

## NCAABB running history

An optional private ncaabb.json beside the accounts database enables the original-score ledger. The configuration names accounts, model and store (a dedicated ncaabb_history.sqlite) as absolute paths. Its evidence mapping binds review, archive_a, archive_b and the reviewed scoring ZIP filenames to path and sha256. Keep all these inputs and outputs outside version control. The review hash freezes the initial verified set. New receipts come from exact champion account links, recorded baseline scores or explicit original_prebet references. Both release aliases must resolve to the registered V4 release.

The shared link command and post-cleanse path refresh this ledger. After a passing cleanse a history failure is reported separately because the account commit has finished. Correct the evidence and rerun accounts link. A new fingerprint appends a history run in one transaction. Replays verify the persisted rows. Sealed sheet rows and historical score evidence remain separate. PRE_ARCHIVE is valid for a historical score that predates sealed sheets. Query latest_ncaabb_attribution in the private store for historical decisions. Never use that view after a failed refresh without validating its DQ run and fingerprint against current evidence.

The account linker takes a SQLite write lock only after evaluating the evidence. It rechecks the passed import and the latest revision under that lock and commits the run header and all ticket rows atomically. A failed insert leaves the prior version visible.

### NBA private cash attribution

The account reader verifies the current reconciliation, link run and settled ticket evidence before handing deduplicated cohorts to `gambling.accounts.cash_windows`. NBA delivery writers attach the same four-week and calendar-year windows and coverage reasons to local reports. The eight-column view reads the V1 ledger. The scoring recorder strips the private `nba_cash_` extension and the exchange guard rejects window counts and amounts. No schema or model release changes are required. See [verification and rollback](reconciliation/2026-12-21-nba-cash-windows.md).

## Ticket linker inputs (2026-12-22)

`gambling.accounts.sheet_links` reads recorded runs from the scoring database and, for NCAAFB, sealed run folders through `gambling.accounts.ncaafb_rows`. The NCAAFB daily sheet reads linked cash through `gambling.betsheets.ncaafb.cash_view`. The accounts database stays private and read-only on that path.

NCAAFB workbook (2026-12-22): `morning_phases.publish_daily` passes `cash_view.report_tables(...)` into the export reports, and
`ncaafb_workbook` writes cash columns as numbers. Read-only access to `accounts.sqlite`.

`morning_phases.publish_daily` also adds `model_comparison.report_tables(rows)` to the workbook reports (2026-12-22).

SRS roles (2026-12-22): internal SRS is the moneyline gate input; published SRS is a comparison check only.

`morning_phases.publish_daily` adds `master_sheet.report_tables(rows, changes, accounts_db)` as the first workbook report (2026-12-22).

`scripts/morning_ncaafb.ps1` runs results fetch, `ncaafb-refresh` and `ingest --all` in that order (2026-12-24).

`cmd_ncaafb_refresh` seals the run folder through `pipeline/run_archive` (2026-12-24).

NCAAFB refresh records `refresh_error.txt` in the run folder when primary publication fails (2026-12-25).

NCAAFB master_betsheet_pos_ev lists signals positive in the previous run and not positive now as Signal Status REMOVED, values from the change record, other columns dashed (2026-12-26).
