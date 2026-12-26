# Model-input store (`md_*` tables in `data/gambling.sqlite`)

**Status (2026-12-03):** migration `0006_model_data`, import pipeline and reproduction proof are implemented
in `gambling/modeldata/`. The user's real `data/gambling.sqlite` had migrations 0006–0009 already applied
when checked on December 3; migration 0010 and the NBA history master were then validated on a copy and
applied to that live file after an external verified backup. Four published NBA history versions reproduce
10,546 rows through December 2. The five golden fixtures had already replayed identically on a copy.
MySQL/Azure was dropped by user decision; there is one SQLite file and one migrator.

## 1. Purpose and scope

One versioned store that ChatGPT research and Claude development both read, so a model evaluation and
a model implementation use byte-identical inputs.

| In scope | Out of scope (separate accounts database) |
|---|---|
| Historical games and results, odds snapshots, team ratings, pregame feature snapshots, frozen replay inputs, predictions, evaluation results, run pins | Sportsbook wagers, tickets, account transactions, balances, bonuses, deposits/withdrawals, any personal account data |

Separation is enforced in two ways. First, no wager or account tables exist in `md_*`. Second, the
importer's column guard rejects account and wager exports outright: any column matching `wallet`,
`balance`, `ticket`, `wager_id`, `bovada_reference`, `transaction_id`, `deposit`, `withdraw`, `payout`
or `bonus`. The only existing bridge between scores and wagers is `wager_links` (migration 0002);
nothing here reads or writes it.

## 2. How it fits the existing data model

The store is a migration of the rolling history database, not a second database. It reuses what
already exists rather than duplicating it.

| Existing object (0001–0005) | How `md_*` uses it |
|---|---|
| `schema_migrations` + `gambling/db/migrate.py` | 0006 is applied, hash-checked and recorded by the same migrator. There is no separate `schema_versions`. |
| `model_releases`, `model_release_status`, `release_status_history` | `md_run_releases.release_id` and `md_evaluation_results.release_id` are foreign keys to `model_releases`. There is no second registry. `register_run` refuses an unregistered release; releases are added only by a reviewed registry migration. Authority is still read from `model_release_status`. |
| `model_release_aliases` | Frozen `model_scores` rows carry legacy `model_version` labels; their release is resolved through the aliases (see the `OnFrozenHistory` test). |
| `capture_batches`, `quote_cohorts` | `md_model_runs.batch_id` and `quote_cohort_id` are foreign keys, so a run says which board it scored. |
| `model_scores` | `md_run_score_links(run_id, score_id)` records which existing score rows a run reproduces. |
| `events.game_key`, `market_quotes`, `official_game_results` | `md_dataset_rows.game_key` holds the same key when an import names `--game-key-column`. The view `md_rows_by_game` joins inputs to quotes, scores and results. |
| `source_files` (capture files per batch) | Unchanged and unrelated. Model-input evidence lives in `md_source_files`, and the `md_` prefix prevents the name clash. |
| Sport vocabulary (`NBA`, `NHL`, `NCAAFB`, `NCAABB`, `NFL`) | Enforced by `CHECK` on `md_datasets.sport` and `md_model_runs.sport`. |

0006 only creates objects. It alters no existing table, view or trigger.

## 3. Design principles

1. **Original bytes are evidence.** Every file is stored whole (1 MiB chunks), keyed by SHA-256, and can be re-materialized byte-for-byte. Parsed rows are a convenience view, never a replacement.
2. **Append-only.** Triggers reject `UPDATE` and `DELETE` on every `md_*` table. Lifecycle changes (STAGED → PUBLISHED → SUPERSEDED/RETRACTED) are appended events.
3. **Versions, not edits.** A dataset changes only by adding a version, and a label can never point at different bytes.
4. **Time-safe by construction.** Each version records `available_from_utc`, the time its content was knowable. Rows can carry a per-row time column. Retrieval takes a cutoff.
5. **Runs pin their inputs.** A run records exactly which bytes sat at which path. Re-materializing the run reproduces the original working directory.
6. **Atomic writes.** Each source registration and each version import is one transaction (`BEGIN IMMEDIATE`), so a failed import leaves nothing behind.

## 4. Schema (`gambling/db/migrations/0006_model_data.sql`)

| Table | Purpose | Key columns |
|---|---|---|
| `md_source_files` | Immutable file evidence | `sha256` PK, `bytes`, `original_name`, `media_type`, `sensitivity`, `provenance`, `parent_sha256`/`parent_member_path`, `chunk_count` |
| `md_source_file_chunks` | File bytes | (`sha256`, `chunk_no`), `data` BLOB |
| `md_datasets` | Logical dataset | `dataset_id`, `domain` (games/results/odds/ratings/features/predictions/evaluations/reference/replay_input), `sport` |
| `md_dataset_versions` | Immutable version | `version_id`, `version_label` (unique per dataset), `source_sha256`, `parser`, `available_from_utc`, `time_column`, `game_key_column`, `row_count`, `content_sha256`, `parent_version_id` |
| `md_dataset_version_events` | Status history | `status`, `reason`, `actor`, `event_utc` |
| `md_dataset_columns` | Column catalog | `ordinal`, `name`, `source_dtype`, `flagged` (USER_OBSERVATION_FLAG / REVIEWED_MODEL_FIELD) |
| `md_dataset_rows` | Lossless rows | (`version_id`, `row_no`), `row_time_utc`, `game_key`, `row_sha256`, `row_json` (JSON array of source text values) |
| `md_model_runs` | Reproducible run | `run_id`, `run_kind` (GOLDEN_FIXTURE/REPLAY/LIVE/RESEARCH), `sport`, `batch_id`→`capture_batches`, `quote_cohort_id`→`quote_cohorts`, `input_cutoff_utc`, `environment_json`, `scorer_json` |
| `md_run_releases` | Releases a run executed | (`run_id`, `release_id`→`model_releases`) |
| `md_run_inputs` | Pinned bytes per staged path | (`run_id`, `stage_path`), `role` (INPUT/EXPECTED_OUTPUT/ARCHIVE/MANIFEST), `source_sha256`, `version_id` |
| `md_run_results` | Each execution | `executed_utc`, `input_source`, `status`, `report_json` |
| `md_run_score_links` | Scores a run reproduces | (`run_id`, `score_id`→`model_scores`), `basis` |
| `md_evaluation_results` | Research metrics by reference | `release_id`→`model_releases`, `metric`, `population`, `value_num`, `n_obs`, CI, `research_ref` |

Views: `md_dataset_version_status` (latest status per version) and `md_rows_by_game` (rows with a `game_key`).

## 5. Provenance and sensitivity

Every source carries free-text `provenance` (URL, capture ID, or package name + SHA-256 + member path)
and one of three classifications:

- `PUBLIC_MARKET`: bookmaker quotes, public schedules and results.
- `MODEL_INTERNAL`: model inputs, controls, outputs, archives.
- `CONTAINS_USER_OBSERVATION_FLAGS`: research data that marks which games the user observed (for example, the NCAABB master's `actual_bet_status`; stakes are zero). Required whenever unreviewed flag-like columns are present.

Model-generated columns whose names resemble staking fields (NCAABB V4 `stake_eligible`,
`health_stake_multiplier`, `cash_bet_status`) are accepted only with a written per-column
justification, and are recorded as `REVIEWED_MODEL_FIELD`.

## 6. Retrieval

```python
from gambling.modeldata import open_store
s = open_store("data/gambling.sqlite")
vid = s.version_as_of("bovada/quotes/all", "2026-11-12T14:00:00Z")   # latest PUBLISHED version knowable then
rows = s.rows(vid, as_of_utc="2026-11-12T13:45:00Z")                 # rows whose time column <= cutoff
s.materialize_run("NBA_R4_20261112", Path("work"))                    # exact original input files
```

```sql
-- model inputs for one game alongside its quotes and official result
SELECT r.dataset_id, r.row_json, q.market, q.side, q.odds_american, o.final_home_score, o.final_away_score
FROM md_rows_by_game r
JOIN latest_quotes q ON q.game_key = r.game_key
LEFT JOIN settlements o ON o.game_key = r.game_key
WHERE r.game_key = ?;
```

`version_as_of` ignores STAGED and RETRACTED versions. `rows(..., as_of_utc)` excludes untimed rows unless
`include_untimed=True` is passed. A historical model retrieves its exact original inputs through its run
pins, not by re-querying "latest" data.

## 6a. Growing masters (NCAABB master)

Some datasets grow with every run instead of being replaced. The NCAABB master
(`NCAABB_DB_CLEAN_REBUILT_2021_2025.csv`, 29,008 games × 134 columns, SHA-256 `9d2e77c0…`) is stored in
the database as dataset `ncaabb/master`:

- **Base:** one `FULL` version holding the original file byte-for-byte, keyed by `game_id`, with time column `start_time_utc`. The NCAABB golden fixture pins this same version, so the rows are stored once.
- **Each run:** `append_records(dataset, records, run_id=...)` or `python -m gambling.modeldata append FILE --dataset ncaabb/master --run-id RUN` writes one `APPEND` version. It is chained to the previous head by `parent_version_id` and records which run produced it in `produced_by_run`. Only new or changed records are stored. A record identical to one already in the chain is skipped, and a rerun with nothing new writes nothing. Passing a full re-export is fine: only its delta is stored, and the re-export's SHA-256 goes into the provenance.
- **Corrections:** a record with an existing `game_id` (for example, a final score filled in) supersedes the earlier one in the master view. The earlier record is kept (`master_rows(..., latest_by_key=False)`).
- **Reading:** `master_rows("ncaabb/master")`, `master_rows(..., as_of_utc=T)` (the master as it stood at T), or `python -m gambling.modeldata master ncaabb/master OUT.csv`.
- **Availability:** an append without `--available-from` gets its import time, so `version_as_of` can select it. Set `--available-from` only to a verified time at which the source was actually available. An as-of master includes a version only after both its creation and availability times. A later result must never appear in an earlier pregame replay.
- **Rules:** the columns must match the base exactly; a schema change needs a new `FULL` version. A `RETRACTED` append drops out of the chain, and the next append attaches to the last good version. Appends to a published master are published. Appends inherit the base's sensitivity (`CONTAINS_USER_OBSERVATION_FLAGS`).

Verified on the real file: the rebuilt master matches the original on all 29,008 × 134 values, and re-appending the full file stores 0 records (2.6 s).

**From a scoring run:** `gambling.models.ncaabb.v4_legacy.append_run_to_master(store, inputs, run_id)` turns the run's pregame scoring inputs into master rows and appends them.
- **Key:** the ESPN `game_id`, the same key the master uses.
- **Columns:** the 58 columns the inputs share with the master are copied verbatim. The 76 master-only columns (results, unit nets, source audit) are left empty, because the archive has no builder that derives them. `record_origin` and `notes` say so.
- **Reruns:** the records hold no run ID, so a rerun of the same inputs appends nothing. The run is recorded as the version's `produced_by_run` and must be registered first.
- **Verified on the real master:** 29,008 + 13 records after the Nov 1 run, and 0 added on rerun.
- **Not yet automatic:** there is no daily NCAABB pipeline yet. The call becomes its final step.

## 7. Import pipeline

`python -m gambling.modeldata [--db PATH]`. The database is `--db`, else `$GAMBLING_DB`, else `data/gambling.sqlite`.

| Command | Effect |
|---|---|
| `migrate` | Apply pending migrations through `gambling/db/migrate.py` |
| `import FILE --dataset --domain --label --sensitivity --provenance [--sport] [--time-column] [--game-key-column] [--available-from] [--review-column N=why] [--publish]` | Preserve the bytes; parse (CSV, CSV.gz, Parquet via `pyarrow`, JSON array, or blob); guard columns; create the version; verify it is lossless |
| `publish` / `retract VERSION --reason` | Append a status event |
| `status DATASET` | List versions and their current status |
| `materialize-source SHA DEST`, `materialize-run RUN DEST` | Re-create the exact files |
| `verify [VERSION ...]` | Re-parse the preserved bytes and compare every row hash |
| `import ... --key-column game_id` | Mark a FULL version as the base of a growing master |
| `append FILE --dataset ID [--run-id] [--provenance]` | Append new or changed records as an APPEND version |
| `master DATASET DEST.csv [--as-of T]` | Write the cumulative master |
| `snapshot DEST.sqlite` | Consistent online-backup copy plus `DEST.sqlite.sha256`, for sharing with ChatGPT or offline backup. Never overwrites. |
| `golden [--external DIR]` | Import the five golden fixtures (plus the frozen ZIP and the NCAABB externals) and replay them from the database |

Staged research files (for example, the 2023 NCAAFB candidates in
`docs/handoff/LOCAL_INPUT_INVENTORY_2026-11-24.md`) are imported as `STAGED`. They are not published
without ID, deduplication and provenance review.

## 8. Reproduction proof (2026-11-25)

The database was a copy of `gambling.sqlite` rebuilt from the frozen archive: 28 batches, 6,936 quotes,
10,173 scores, 42.5 MB, SHA-256 `2b8e3365…`. Command:
`python -m gambling.modeldata --db COPY golden --external <reproducibility package>`.

| Fixture | Inputs from repo | Inputs materialized from `md_*` |
|---|---|---|
| NFL_20261110_072712CST | PASSED | PASSED |
| NHL_DAY0_20261112 | PASSED | PASSED |
| NCAAFB_20261102 | PASSED | PASSED |
| NBA_R4_20261112 | PASSED | PASSED |
| NCAABB_V4_20261101 | PASSED | PASSED |

The import produced 48 sources and 37 versions. The runs reference 13 registered releases through
`md_run_releases`. All 19 pre-existing tables hash identically before and after the migration and import.

## 9. Applying to the real database (M1)

1. Make a verified offline backup of `data/gambling.sqlite` with `snapshot` or a file copy plus SHA-256, stored outside the repository.
2. Copy the file, run `python -m gambling.modeldata --db COPY migrate`, and confirm the counts (32 batches, 10,158 quotes, 10,173 scores) and the hashes of the existing tables are unchanged.
3. Only then migrate the live file. `python -m gambling db` applies 0006 automatically the next time the database is opened, so step 1 must come first.

The December 3 NBA application followed this order. The pre-import live file had 10,173 model scores,
10,158 market quotes and no `md_datasets`; migrations 0006–0009 were present. An SQLite online backup was
verified outside the repository (SHA-256 `55892b770e0037f56ef738b00658e76e6bfbbb24e710b350e35a98b1cb862222`).
On a copy, migration 0010 and the four NBA history versions passed lossless verification; the materialized
10,546-row master matched the independently derived history SHA-256
`7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`. The same import then
passed on the live file, with original `model_scores`, `market_quotes`, `capture_batches`, `quote_cohorts`
and `wager_links` row hashes unchanged. Full capture and score provenance is in
`docs/model-data/NBA-live-integration-2026-12-03.md`.

## 10. Backup and recovery

- `python -m gambling.modeldata snapshot <outside-repo>/gambling_YYYYMMDD.sqlite` uses SQLite's online backup, so the copy is consistent while the database is open. The `.sha256` file is written next to it.
- Keep weekly and monthly snapshots off the machine. Never commit a snapshot: `*.sqlite` is gitignored.
- Restore test: open a snapshot copy, run `verify` and `golden`; both must pass.
- Source evidence is content-addressed, so any file can be re-registered from its original copy, and the re-registration must reproduce the same SHA-256.

## 11. Known limitations

- Rows store values as text in source order: lossless, but not typed. Typed projections (odds, features) are a later migration.
- **Size:** each source is stored once as chunks and once as parsed rows. Importing the NCAABB externals (the 51.6 MB master plus the 29.6 MB schedule) grows the file by about 260 MB; the proof copy went from 42 MB to 304 MB. The user decided the master stays in the live database. Appends add only their delta.
- The NCAABB master carries user-observation flags (`CONTAINS_USER_OBSERVATION_FLAGS`). A snapshot that includes it must not be shared publicly.
- Owner decision D4 (2026-12-22): exchange snapshots **include** `CONTAINS_USER_OBSERVATION_FLAGS` sources (bet-status flags with zero stakes). They are private to the Drive exchange. Account tables, cash fields and private paths are still withheld.
- `md_dataset_rows.game_key` is not a foreign key, because `events` is keyed by `(batch_id, sport, event_id)` and a game appears in many batches. Joins go through `md_rows_by_game`.

## NFL R2 candidate import (draft, 2026-11-28)

The checksum-pinned recovery ZIP is in the shared private migration folder. The
new `gambling.modeldata.nfl_recovery` module uses the existing Store and
migration 0006; it never creates a second database, applies a migration to a
live database, publishes a dataset, changes release authority, or writes account data.

On a verified, locally stored, already migrated copy of the history database:

```sh
python -m gambling.modeldata.nfl_recovery --db COPY.sqlite --archive NFL_BETSHEET_RECOVERY_CANDIDATE_R2_20261128.zip --report nfl_import.json
python -m gambling.modeldata --db COPY.sqlite materialize-run NFL_RECOVERY_R2_20261128_W12 WORK_W12
python -m gambling.modeldata --db COPY.sqlite materialize-run NFL_RECOVERY_R2_20261128_W11 WORK_W11
```

The import verifies the pinned archive hash and all 23 manifest members,
registers the original archive and all members as content-addressed evidence,
stages the history and two normalized quote CSVs, and pins two separate RESEARCH
runs against the existing release IDs. The entire import is transactional;
duplicates are reconciled, conflicts roll back. The report records sources,
versions, runs, pins and checksum status. No historical cutoff or book quote
timestamp is inferred from the import time. R2 is not a live scoring authority.

Run the existing R2 README commands in each materialized directory (Week 11 uses
its own quotes and no research push proxy). Compare the respective summary to
the pinned expected summary. Do not insert proxy scores into model_scores.
No account ledger or cash P&L is included. The candidate's archived runner
remains outside Git as pinned evidence; a future integration PR must implement
the shared scoring interface without changing model authority.

Tests: `python -m unittest discover -s tests -p test_nfl_recovery_modeldata.py -v`.
The tests are staged; execution on a GitHub checkout and real candidate
import/materialized replay are still required. See the NFL checkpoint PR #19.

### Executed R2 database-backed reproduction (2026-11-28)

Verified 32 source files at pinned Git commit 15ebc6bba78524ef786064a166c70f3c01d2310b using Git blob SHA-1. All four NFLRecoveryTests passed against the actual Store and migrations 0001–0006. On a freshly migrated disposable SQLite database (not the user's live history database), actual R2 imported 26 sources, 3 STAGED versions (7,239 history rows and 66/72 quote rows), 2 RESEARCH runs and 47 pins. Repeat import created zero objects and skipped 26 sources. Integrity check OK, zero foreign-key errors. Materialized all 47 pins and verified their hashes. Executed both R2 README commands from database-only materialized files: Week 11 144/144 and Week 12 132/132 model rows, both expected summaries exact; all scoring fields match previous replay. Week 11 quote_source metadata differs on 144 rows due to relocation; Week 12 every field identical. Both Excel ZIP integrity checks passed. Recorded PASSED_RESEARCH_REPLAY for both in md_run_results, no rows added to model_scores, no authority changes. Remaining: existing populated history DB copy, repository-wide test/CI, shared live adapter and current input provenance. No production certification.

### Populated archived-history validation (2026-11-28)

Retrieved shared GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip. Canonical SQLite SHA-256 9a1989e736f310a697c21affd339e5bdd384b0da3d03cf09596a4115144f2e9d matched manifest. Imported all ten BASELINE_TABLES through existing baseline loader into a migrated disposable database; every original column/row matched by content hash. R2 staging and duplicate import left all 19 non-md application tables (39,379 rows, including 21,528 model scores) unchanged by full-row SHA-256 fingerprints. 26 new sources, 3 versions, 2 runs, 47 pins; repeat import zero new objects. All 47 materialized files verified; both slates regenerated 276/276 exactly matching ledger rows and expected summaries, Excel integrity passed. SQLite integrity OK, no foreign-key violations or authority changes. Shared test_modeldata.py: 23 passed, 1 skipped (pyarrow unavailable), 1 initialization error (bundled golden archive absent at checkout path). Not repository-wide CI. Important scope: the retrieved historical archive has 19 additional research tables outside BASELINE_TABLES, including NFL external forecasts and champion coverage; they remain in original archive, not migrated by the existing baseline loader. This is a populated archived baseline test, not a copy of the user's current local rolling database. Do not treat omitted research tables as transferred or certify live scoring.

## All-sport authoritative dataset synchronization (2026-11-28)

User requested that authoritative datasets be synchronized to the corresponding project databases. Existing documented architecture is SQLite (MySQL/Azure previously dropped); no MySQL deployment identified in the repository. Retain one local operational `data/gambling.sqlite` with md_* and separate accounts SQLite; do not open a second authority store. Cloud storage holds verified snapshots, never the open working database. For every sport (NFL, NBA, NHL, NCAAFB, NCAABB), inventory source/archive/hash, logical dataset, release, availability time, lifecycle and target DB; ingest only reviewed sources, reconcile new/duplicate/conflict/missing objects and checksums, preserve old rows, and back up after successful commit. Account data never enters modeldata or Git. No import promotes a release. Unknown sources remain unresolved and staging never implies publication.

### Executed omitted-table reconciliation

`python -m gambling.modeldata.archived_research --db COPY.sqlite --source GAMBLING_ROLLING_SCORING_HISTORY.sqlite --report reconcile.json`

Tested with the SHA-256-pinned archive (9a1989e736f310a697c21affd339e5bdd384b0da3d03cf09596a4115144f2e9d) and a copy of the populated validation database. All 19 previously omitted research tables staged as 19 immutable JSON dataset versions under archive/research/*; 35,638 typed rows verified against source, including nfelo, NBA and NCAABB comparison snapshots, NCAAFB diagnostics and cross-sport baselines. The NCAAFB diagnostic's profit fields are explicitly one-unit paper policy returns in the archived analysis source, not cash. Original archive remains the source; staged table exports preserve values, not the original table's SQL schema or row order. Re-import added zero versions. All 19 existing non-md tables (39,379 records) preserved; integrity OK, zero FK errors. No release changed. This is a scoped archive import, not synchronization of all external sport masters or the user's actual PC database. Remaining: inventory all current sport masters and accounts separately; compare and import on verified local working database copy; apply only after backup and review, then update private backup and reconcile after each ingestion. No MySQL write was attempted because no configured destination was verified.

### NFL capture bridge verification

The third archived timestamped November 17 board produced 132 shared scoring rows for 66 quotes, with zero production authorization. Six bridge safety/contract tests passed from hash-verified repository code after adding the cutoff-before-start gate, including missing sides, duplicate IDs, unsupported week, mirrored lines, unknown teams, conditional ties and authorization isolation. The third-board execution preceded the final cutoff gate; the new gate passed unit tests. R2 remains archived research only: feature freshness and retrospective cutoff safety have not been certified, and the bridge is not a live scoring adapter. Continue with a current authoritative chronology and per-run as-of feature certification.

## Cross-sport synchronization (2026-11-28 draft)

See [authoritative dataset synchronization inventory](dataset-sync-inventory-2026-11-28.md). Explicit reviewed manifests support a read-only audit and atomic STAGED import of CSV sources via `python -m gambling.modeldata.sync_sources`. Actual accounts retain the separate importer; missing archives remain explicit blockers. This is not a completed operational database sync.

## M1 live database status (2026-12-07)

A fresh read-only search did not find SQLite database bytes in this workspace, Library, Shared with me, or the accessible Google Drive locations. The December 6 import receipt identifies the PC database path, its pre- and post-import SHA-256 values and a verified pre-import backup, but those files remain on the user's Windows machine and were not readable from this workspace. A separate historical rolling archive was available in the workspace and passed ZIP CRC plus embedded SQLite integrity/readback checks; its hash, contents, and date coverage are documented in [the inventory](dataset-sync-inventory-2026-11-28.md). It was not imported or treated as the current working database. The frozen history archive and disposable test databases are not substitutes for the current database.

PR #22's manifest-based staged importer and tests are in the repository branch; its passing CI validates code only. The December 6 NCAABB receipt identifies the working PC database and a verified pre-import backup. The migration freeze record documents prior PC application of 0006 and 0007. Current migration verification, Plan F source readback and restore verification require access to the SQLite files. Account records remain separate and were not imported. See the dated locator audit in dataset-sync-inventory-2026-11-28.md.

## Data gate (2026-12-08)

`python -m gambling.modeldata gate --sport NBA [--dataset ID ...] [--out DIR]` checks one sport's store without writing it. It copies the database with the SQLite online backup API (opened read-only), runs every check on the copy, and confirms the original's SHA-256 is unchanged afterwards. It imports, publishes and authorizes nothing.

| Check | Passes when |
| --- | --- |
| `lossless` | every version re-parses from its preserved source to the stored rows, columns and content hash |
| `point_in_time` | nothing is visible before the first version; `version_as_of` returns the version available at each cutoff; `master_rows(as_of=...)` matches an independent merge of the versions created and available by then; no append is available before its parent |
| `idempotent_reimport` | re-importing each version and re-appending the master as a full re-export add no versions, rows or sources (on the copy; runs last) |
| `source_integrity` | every source behind the datasets and run pins re-reads byte-for-byte |
| `run_pins` | every run for the sport, or pinning its versions, materializes from the database; `NOT_STARTED` when there are none |
| `authority_unchanged` | `model_releases`, `model_release_status` and `model_release_files` are identical before and after |

Overall status: `PASS`, `PASS_WITHOUT_RUN_PINS` (all checks pass but no run pins exist yet), `NOT_STARTED` (no datasets for the sport) or `FAIL`. Exit code 0 for the first two. With `--out`, `gate_<sport>_<utc>.json` and `.md` are written and never overwritten.

First run, on the 2026-12-07 backup of `data/gambling.sqlite` (`ccf8948a…`), restored from the Google Drive copy: `nba-dec01-retrospective-history` 7 versions, 10,553 rows, 10,553 master records; lossless, point-in-time, idempotent re-import, source integrity (7 sources) and authority all PASS; run pins NOT_STARTED; status `PASS_WITHOUT_RUN_PINS`; database hash unchanged.

## Package exchange (2026-12-09)

`python -m gambling sync status|pull|push|verify` moves packages between ChatGPT, Claude and the PC importer through `G:\My Drive\Analytics\Gambling\exchange` (inbox, receipts, outbox). Imports go through `sync_sources` as STAGED versions with receipts; the outbox holds a verified snapshot plus catalog and never account data. See [exchange.md](exchange.md).

## NFL Authority V1 import and run pins (F9, 2026-12-09)

`python -m gambling.modeldata.nfl_authority` adds NFL evidence to the existing store. It needs a migrated database and creates no tables. Run it on a copy first, and back up the live database before applying it.

```
python -m gambling.modeldata.nfl_authority --db data/gambling.sqlite   --archive <NFL_BETSHEET_AUTHORITY_V1.zip>   --expected tests/fixtures/chatgpt_nfl_authority_v1/expected.json   --report <report.json> --prove   --nflverse-games data/nfl/nflverse_games.csv   --nfelo-games data/nfl/nfelo/<utc>/nfelo_games.csv
```

| Dataset | Version label | Content |
| --- | --- | --- |
| `nfl/authority_v1/history`, `nfl/authority_v1/quotes/{w11,w12,n17,n18}` | `AUTHORITY_V1` | ChatGPT package (archive SHA-256 `6431b1f6...`), staged research evidence |
| `nfl/nflverse/games` | `SNAPSHOT_<sha8>` | nflverse schedule and results |
| `nfl/nfelo/games` | `SNAPSHOT_<sha8>` | nfelo ratings file, comparison baseline only |

Each distinct nflverse or nfelo file is its own version; an unchanged file adds nothing. `--prove` replays the four pinned boards from the store alone. `daily NFL` calls `pin_daily_run` after recording, which stores the board, schedule snapshot, sheet and manifest as a LIVE run.

Applied to the live database in two steps, each after a verified backup:

| Step (UTC) | Added | Replay |
| --- | --- | --- |
| 2026-12-09 20:57 | 85 sources (1 duplicate skipped), 5 versions, 4 RESEARCH runs, 16 pins | 157/157 exact |
| 2026-12-10 04:22 | 2 sources, 2 versions: `SNAPSHOT_386b0b15` (nflverse, 7,548 rows), `SNAPSHOT_a429f990` (nfelo, 4,838 rows) | 157/157 exact |

No conflicts in either step. After the second, the integrity check was `ok` and `sync reconcile` listed no issues. On a copy, a second identical run added nothing.

Limits:

- The nfelo file was downloaded again on 2026-12-10 at commit `a61a8dd97c9c815af6bb0d9c5c9a674b9499d870`. Its SHA-256 matches the one in the Week 14 run manifest (`20261209T202423Z`). The URL, commit and retrieval time are in `nfelo_source.json` beside the file, not in the store.
- Reference files are registered only when the importer is run with these flags; a daily run does not register them.
- Runs made before 2026-12-10 do not pin the nfelo file; their manifest records its hash. Later runs store and pin it when it was used.
- The Week 14 run `20261209T202423Z` was never recorded or pinned. The first pinned LIVE run is `20261210T142515Z` (Week 14, 6 pins).

## NBA run pins (2026-12-10)

`python -m gambling.modeldata.nba_runs --db <copy> pin <run folder | data/daily/NBA>` and `prove [run_id ...]`; see `docs/sports/nba.md` (Data gate: run pins). Counterpart of the NFL F9 daily-run pin.

## NHL V11 run pins (2026-12-11)

`python -m gambling.modeldata.nhl_runs --db <copy> pin <run folder> --date YYYY-MM-DD` and `verify [run_id ...]`; see `docs/sports/nhl.md` (V11 challenger release and archived run pins). Runs are `RESEARCH` runs against `NHL_V11_BETSHEET_AUTHORITY_20261128` (migration 0015); account files are excluded by name, CSV header and SQLite table check; use `pin --dry-run` first.

`pin-recovered <bundle> [--dry-run]` imports a ChatGPT NHL recovery bundle (2026-12-11): sums verified first, model-only score ledgers, account files and workbooks never stored. See `docs/sports/nhl.md` (Recovered Dec 6-10 runs).

`python -m gambling.modeldata.nhl_overnight` (2026-12-13): copy-only NHL rehearsal (pins, verify, gate, reconcile) with a report of morning apply commands. See `docs/operations/morning-routine.md`.

`python -m gambling.modeldata.nhl_results --db <copy> register results.csv` (2026-12-13): registers a ChatGPT results file as the STAGED candidate dataset `NHL/GAME_RESULTS_CHATGPT_CANDIDATE`; rows failing deterministic checks go to a quarantine source and are not imported; nothing is published. See `docs/sports/nhl.md` (Results candidate dataset).

## NFL model-only exchange view (C23, 2026-12-14)
A sealed NFL run mixes model output and account context, so it is never pinned raw. `gambling.modeldata.nfl_exchange.build_view` exports allowlisted files only: board, capture, schedule snapshot, nfelo file and provenance (local path removed), archived registry decision, the core `betsheet.csv`, the frozen scorer sheets, features and model inputs, `betsheet_v1_model_only.csv` (the 93 non-account NFL v1 fields) and `manifest_model_only.json` (no accounts block or paths; lineage to the original archive SHA-256; it is not the original seal). A fail-closed guard refuses any account-like column, JSON key or private path. `pin_model_only_run` pins it; `prove_model_only_run` reproduces it from the store alone; `inventory_store` lists pins that carry account fields (counts, never values); `sync push` removes such pins from the outbox copy only (owner decision 2026-12-14: the live store keeps them unchanged), VACUUMs the copy, records them under `redacted_account_pins`, and `verify_outbox` fails any snapshot that still holds one.
