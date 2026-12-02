# Gambling project — Python migration

A deterministic analysis and recordkeeping package for the Gambling project:
the frozen November 11, 2026 evidence archive, reliable read-only capture of
Bovada's public odds feed, and a persistent append-only SQLite history that
grows with every capture. It is built to become a module of a larger sports
betting app (`import gambling`), with the CLI as a thin wrapper.

**Working now:** frozen-archive audit and score review, research-only parlay
review, Bovada odds capture (`fetch`), rolling SQLite history (`db`, `ingest`,
`history`), point-in-time exports, and regression tests.

**Not yet working:** fresh model scoring of new captures (new games show as
`UNSCORED`), schedule cross-checks for games the book never listed, historical
feature updates, real parlay book prices, personal transaction import, bonus
settlement, or bet sizing. Do not mistake historical saved EV for currently
offered EV. Nothing here logs in to a sportsbook or places wagers.

## Run locally

The core package needs Python 3.11+ and uses the standard library. The full
research environment needs Python 3.12 or 3.13 because its pinned NumPy 2.5.5
does not support 3.11. Model scoring, Excel exports and Parquet input use the
complete research environment in [`environments.txt`](environments.txt). Run
the commands from the checkout containing this file and `uv.lock`. Check that
`Test-Path .\uv.lock` returns `True` before using `--locked`. On Windows:

```powershell
# uv creates the environment; choose an installed Python 3.12/3.13 interpreter.
uv venv --python "C:\ProgramData\anaconda3\python.exe" .venv
uv pip install --python .venv\Scripts\python.exe -r environments.txt
uv pip check --python .venv\Scripts\python.exe
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

If your Python is installed elsewhere, replace the example interpreter path
with its actual path. Point Visual Studio at `.venv\Scripts\python.exe`. `py`
and a `python` command on `PATH` are not required for these commands. Without
uv, create a venv with your interpreter and run
`.venv\Scripts\python.exe -m pip install -r environments.txt`.

`pyproject.toml` declares the active package and optional `models`/`parquet`
dependencies; `uv.lock` records the resolved versions for Python 3.12–3.13.
For project-managed uv use, run:

```powershell
Test-Path .\uv.lock  # must return True in this checkout
uv sync --locked --all-extras --python "C:\ProgramData\anaconda3\python.exe"
```

This installs the same active features in `.venv`. The frozen scorer pins remain
in `requirements-models.txt`; the archived Streamlit v1 app has conflicting historical pins in
`legacy/v1_app/requirements.txt` and needs its own isolated environment.

```powershell
# one-time: build the rolling database from the frozen archive
python -m gambling db init

# capture odds to files, then load them into the database
python -m gambling fetch                         # all five sports
python -m gambling fetch --sports NBA,NHL
python -m gambling ingest --all                  # every capture not yet ingested
python -m gambling ingest data/captures/<run_id> # one specific run

# query the rolling history
python -m gambling history latest --sport NBA    # newest price per upcoming game/market/side
python -m gambling history find "Celtics"        # look up game keys
python -m gambling history lines NBA:BOVADA:33233970
python -m gambling history health                # how reliable Bovada fetches were, by day/sport

# model registry
python -m gambling models list                   # every release: role, authority, betting, files
python -m gambling models show NBA_R4_V27_20261030
python -m gambling models verify                 # re-hash every registered model file
python -m gambling models attribution            # how all recorded scores map to releases

python -m gambling db status                     # migrations, counts, integrity
python -m gambling db export                     # new dated archive under data/archives/

# frozen evidence (read-only)
python -m gambling audit
python -m gambling scores --date 2026-11-11      # `replay` is the original alias
python -m gambling parlays --date 2026-11-11 --limit 8
python -m gambling fetch --replay data/captures/<run_id>   # rebuild a capture offline

python -m unittest discover -s tests -v
```

Set `GAMBLING_DATA_DIR` to keep the data somewhere other than `./data`.

## Repository layout (2026-11-12 reorganization)

The `gambling` package now lives at the repository root (formerly `bovada_lines/`).

| Path | Purpose |
|---|---|
| `gambling/` | Application package (capture, db, history; scoring/accounts/performance being added) |
| `legacy_models/`, `legacy_ops/` | Frozen original model code and one-off scripts — read-only evidence |
| `legacy/v1_app/` | Archived Oct-2025 Streamlit app — reference only |
| `bovada_transactions/` | Account exporter script (to be ported into `gambling/accounts/`) |
| `data/` | Working data — gitignored except the frozen archive and Nov-11 evidence |

### Account data

Bovada account exports, saved account pages, P&L baselines (`data/accounts/`,
`data/baselines/`) and the exporter's logged-in browser profile are **never
committed** (see `.gitignore`). Keep the browser profile outside the repository
folder and exclude `data/accounts/` and `data/baselines/` from any snapshot ZIP
you share.

## Layout

```
gambling/
  config.py      data locations (GAMBLING_DATA_DIR override)
  odds.py        American/decimal/break-even arithmetic
  timeutil.py    UTC helpers, US-Central betting day
  bovada/        fetch: endpoint ladder, transport + classification, parser, capture files
  db/            rolling SQLite: migrations/*.sql, frozen baseline import, ingest, queries, export
  history/       read-only queries over the frozen archive
  cli.py         argument parsing and output only
legacy_models/, legacy_ops/   archived reference code — read-only, not imported
```

## Data files

| Path | What it is | Mutable? |
|---|---|---|
| `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` | Frozen original evidence (Library v28) | Never |
| `data/history.sqlite` | Disposable read-only extraction of the archive | Regenerated |
| `data/captures/<run_id>/` | Raw Bovada responses + `manifest.json`, `board.json`, `quotes.csv` | Append-only files |
| `data/gambling.sqlite` | Rolling history: frozen rows + every ingested capture | Append-only rows |
| `data/archives/GAMBLING_HISTORY_<utc>.zip` | Point-in-time exports with manifest | Never overwritten |

Raw HTTP bodies stay as files in `data/captures/`; the database stores their
path and SHA-256, and `ingest` verifies every body before loading a run.
`gambling.sqlite` can always be rebuilt from the frozen ZIP plus the capture
folders, so back up `data/captures/` alongside the exports.

## Bovada capture (`gambling/bovada/`)

**Why fetches used to fail:** Bovada's CDN caches every distinct URL separately.
Individual URL variants of a league feed were observed (2026-11-11) serving a
cached empty `{}` with HTTP 200 for days (`Age` header up to ~350,000 s) while
another variant of the same feed was fresh. The old scripts saved that `{}` as
if it were a valid board and stamped it with the file's modification time.

**What `fetch` does now:**

- Tries a ladder of equivalent URL variants per sport (`endpoints.py`) and
  classifies every response: `OK`, `EMPTY`, `STALE` (CDN `Age` > `--max-age`,
  default 900 s), `NON_JSON`, `TRUNCATED`, `MALFORMED`, `BLOCKED`, `RATE_LIMITED`,
  `HTTP_5XX`, `NETWORK_ERROR`, etc. Only network/5xx/429/truncation are retried
  (exponential backoff, `Retry-After` honoured); a cached answer moves on to the
  next variant instead.
- Unions events across fresh variants; per event, the freshest copy wins.
- Re-fetches the event page for pregame games missing any main-market side and
  accepts it only if it is fresh and strictly better.
- Emits six sides per game (ML/spread/total) with an explicit status:
  `OFFERED_PREGAME`, `SUSPENDED`, `NOT_OFFERED`, `NOT_PREGAME`, `SPECIAL_NON_GAME`.
- Quote time is `snapshot_as_of_utc` = response `Date` − CDN `Age`, recorded per
  event with the attempt it came from. Cross-sport skew is reported, not hidden.
- Exit code 2 if any sport is `FAILED`/`BLOCKED`.

## Rolling history (`gambling/db/`)

- **Migrations** (`db/migrations/NNNN_name.sql`) are applied once and recorded
  with their SHA-256 in `schema_migrations`; an edited, already-applied
  migration is refused. `0001` is the frozen archive's exact schema.
- **Baseline:** `db init` copies every frozen row in (counts verified, archive
  hash recorded in `history_imports`), once.
- **Ingest** writes one capture run per transaction: `fetch_runs`,
  `fetch_attempts`, `sport_fetch_status`, then `capture_batches`, 120-second
  `quote_cohorts`, `events` and `market_quotes` (with Bovada market/outcome/price
  IDs). Re-ingesting an unchanged run is a no-op; changed capture JSON is an error.
- **Append-only:** triggers reject `UPDATE`/`DELETE` on evidence tables. New
  quotes must use the controlled status vocabulary.
- **Views:** `latest_quotes`, `line_movement` (one row per distinct snapshot —
  two runs that received the same cached object count once), `capture_health`,
  `sport_health`, plus the original `game_scoring_coverage`.

## Model registry (migrations `0004`–`0005`)

Each prediction links to the model release that made it by `release_id`;
hashes are not needed for that join. They confirm what a release ID means:

- `model_releases` — one row per frozen release or shared component, with
  `artifact_status` (`COMPLETE`, `IN_FROZEN_ARCHIVE`, `PARTIAL`, `ARTIFACTS_MISSING`).
- `model_release_artifacts` — the files that define each release, with sha256
  (`models verify` re-checks them).
- `model_release_status` — append-only history of role (champion / challenger /
  shadow / research / retired), scoring authority and wagering authorization,
  each with its documented source. A later change is a new row, so the status
  in effect at any past quote time stays queryable.
- `model_release_aliases` — maps the 29 legacy free-text `model_version` labels
  (per market where needed) onto releases, with evidence level.
- New scores must carry `release_id`, and a trigger rejects a
  `PRODUCTION_QUALIFIED` score from any release that was not a
  wagering-authorized champion at quote time.

Views: `current_release_status`, `release_status_history`,
`model_score_attribution` (every score → release), and `model_predictions`
(one row per distinct prediction). The legacy NCAAFB scorer stored its shared
ML and totals components under both the champion and challenger
configurations; those 858 duplicate rows collapse in `model_predictions`
(champion copy kept), while `model_scores` keeps every row as recorded.

## Technical boundary

The database contains timestamped quotes and frozen model scores, **not**
authoritative Bovada account balances. `settlements` are matched game finals.
Simulated quote outcomes must not be presented as actual wager P&L.

Legacy rows keep their original conventions (some batches use team names as
`side`, `OPEN`/`MISSING` statuses, or non-Bovada `game_key` formats). They are
preserved as recorded; normalization belongs in separate versioned views.

The existing model code is not plug-and-play as a five-sport live pipeline.
Before promoting any adapter, run a verified parity test against the original
frozen scoring output and known point-in-time inputs.

Read `CLAUDE.md` for mandatory model and data safeguards and `ROADMAP.md` for
the incremental build.

## Development and documentation workflow (V1)

The source-of-truth engineering rules are in [docs/engineering-policy.md](docs/engineering-policy.md). See [docs/branch-strategy.md](docs/branch-strategy.md) for sport-specific branches and the Streamlit workstream, [docs/betsheets/shared-contract.md](docs/betsheets/shared-contract.md) for required bet-sheet columns and statuses, and [ROADMAP.md](ROADMAP.md) for actual implementation status.

The `gambling/models/<sport>/` and `gambling/betsheets/<sport>/` directories are reserved for validated adapters; the archived models under `legacy_models/` remain immutable. Creating these directories does not make archived models executable live models. Code, tests, model registry and documentation must change together.
