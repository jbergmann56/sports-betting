# Morning routine

`python -m gambling morning NBA` runs the whole morning (user decision 2026-12-09):

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline refuses stale history itself and falls back to Basketball-Reference.
2. NBA only: rebuild the look-back cash report (`data\accounts\reports\retro-nba-<UTC time>`) from `data\accounts\accounts.sqlite`. It takes a few minutes. If it fails the run continues on the previous report. New wagers appear only after a new Bovada export is imported into the accounts database.
   Then the sealed-slate sweep records any sealed NBA slate the database lacks, and when the latest link run is stale (made by an older linker, or before the latest passed import), or slates the import covers were recorded after it (by this run or an earlier one), `accounts link` runs (append-only, latest passed import). Without a link run, or with `--no-record`, nothing is linked. A failure is reported and the sheet still runs; its cash columns then say why.
3. `fetch --sports NBA`: capture today's Bovada lines. If the capture fails the run stops, so no sheet is ever built from an old board. Then `ingest --all` loads every capture not yet in the database into the line-history tables (`quote_observations`, `line_movement`). An ingest error is reported but does not stop the sheet.
4. `daily NBA`: score every market of every game in the capture from today onward (Central) and write **one sheet for the run** (user decision 2026-12-09). Lines are often posted only for tomorrow's games; they are on the same sheet with their game date. With `--date YYYY-MM-DD`, only that date is scored. If the capture has no games from today on, the run ends without a sheet and says so.

To score lines you pasted instead of capturing them:

```
python -m gambling morning NBA --board board.md --as-of 2026-12-09T17:30:00Z
```

`--as-of` is the UTC time you read the lines.

Options:
- `--date YYYY-MM-DD` scores only that slate.
- `--lookback N` sets how many days of finals to check.
- `NBA NHL` runs both sports.
- `--no-record` writes the run folder only, not `gambling.sqlite`.

Outputs: one folder per run, `data\daily\NBA\runs\<run date>\<run time>\`. The per-date records (inputs, features, forecasts, context, per-date sheet) are in `slates\<game date>\` inside it. Runs before 2026-12-09 are in `data\daily\NBA\<game date>\<run time>\`.
- `master_betsheet_pos_ev.html` / `.xlsx` / `.csv`: the short positive-EV sheet with the authoritative fields. A research (broad V3) signal appears once per contract as V3 research, with the frozen releases' own tiers listed. Adjusted Kelly is the release's recorded value where one exists, otherwise an uncalibrated 1/4 x Full Kelly shadow; `Adjusted Kelly Basis` says which. The HTML view filters by model role and qualification, sorts by any column and can show new signals only.
- `betsheet_v1.xlsx` / `.csv` / `.json`: every scored contract, including negative, zero, Pass and research rows.

## 7:00 AM (Windows Task Scheduler)

`scripts\morning_nba.bat` runs the routine above with the repo's `.venv` Python and appends to `data\logs\morning.log`.

`scripts\morning_nba.bat` uses the repo's `.venv`. Create or repair it with `uv sync --frozen --extra models` (exact versions from `uv.lock`, including `tzdata`, which Windows needs for Central time). Without it the routine fails at import.

Register the task once, in PowerShell. Run it as yourself, not as Administrator, so it runs under your account:

```
$a = New-ScheduledTaskAction -Execute "C:\Github\Sports-Betting\scripts\morning_nba.bat" -Argument "daily"
$t = New-ScheduledTaskTrigger -Daily -At 7:00AM
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "Gambling NBA morning" -Action $a -Trigger $t -Settings $s -Force
```

- **`-StartWhenAvailable`** runs a missed 7:00 start as soon as the PC is on again.
- **`-WakeToRun`** wakes a sleeping PC. It needs "Allow wake timers" enabled in the power plan. It cannot wake a PC that is shut down.

Commands:
- Check it: `Get-ScheduledTaskInfo "Gambling NBA morning"` (LastRunTime, NextRunTime, LastTaskResult).
- Run a manual test with `scripts\morning_nba.bat` (no argument). This writes a manual marker. Reserve the scheduled task for the trigger.

Lines move and some games post late, so run `python -m gambling morning NBA` again before tip-off. Each run gets its own folder, and Signal Status shows NEW / EXISTING / CHANGED / REMOVED against the previous run of the same slate.

## When a capture fails (all sports, setting 2026-12-22)

The capture already tries four board URLs. When all four are stale, it automatically makes one more request with a run-specific `eventsLimit` (PR #84); turn this off with `GAMBLING_STALE_FALLBACK=off`. If that request is stale too, no sheet is written, and the run writes:

- `data\daily\<SPORT>\capture_status.html`: a red banner with the feed detail, the last good sheet and the rerun command. A green page replaces it after the next good capture.
- `data\daily\<SPORT>\capture_incidents.jsonl`: one line per failure, never rewritten.

Rerun by hand with `scripts\morning_<sport>.bat`, or ask Claude in the project chat to run it on the PC. A manual run doesn't count as a scheduled run for certification.

## What is recorded when a game is run more than once

| What | Where |
|---|---|
| Every capture (raw responses, `quotes.csv`, manifest) | `data\captures\<capture id>\`, kept |
| Every capture's lines as line history | `quote_observations` / `line_movement` in `gambling.sqlite` (`ingest`) |
| Every scoring run, with that run's line, price, probability, EV and status per row | `pipeline_runs` + `pipeline_sheet_rows` (keyed `NBA:<slate>:<run id>`) and `data\daily\NBA\<slate>\<run id>\` |
| Change between runs | `new_vs_previous` per row and `nba_signal_status` per signal |
| Model inputs at scoring time | `inputs\` in each run folder: the exact game history and scorer quotes (hashed in `manifest.json`) and a copy of the capture; `features_r4.csv` / `features_r3.csv`: each game's 28 model inputs (the frozen core's `makefeature` at the slate date) and structural predictions, checked against the scorer (`model_inputs` in the manifest) |
| Code and environment | `code_commit`, `code_uncommitted_changes`, and `environment` (Python, numpy, scipy, pandas) in `manifest.json` |

## Reproducing a run

```
python -m gambling reproduce data\daily\NBA\2026-12-10\<run id>
```

It re-runs the frozen R4 and R3 scorers on the run's stored inputs, checking their hashes first, and compares forecasts and model inputs with what the run recorded.
- **`IDENTICAL`:** every value matches.
- **`WITHIN_1E-9`:** values differ only in the last digits, which comes from a different numpy/scipy build.
- **`DIFFERENT`:** a real difference.

The scorer's own run timestamp is ignored. The command writes nothing.

## Run archive (2026-12-09)

Each NBA run folder is a self-contained, sealed record of everything the sheet used. Run folders stay out of Git (`data/daily/` is ignored), so the account data in them stays private.

| Part | Files |
|---|---|
| Model inputs | `inputs\` (history, scorer quotes, capture copy or pasted board), `features_r4.csv`, `features_r3.csv` |
| Accounts behind Actual Cash P&L, Bet Status and exposure | `inputs\context\accounts.json` (accounts import, coverage, exposure, attributable cash) and `accounts_tickets.csv` (the NBA tickets) |
| Look-back (research) cash | `inputs\context\lookback.json`, `lookback_tickets.csv` |
| Model roles and authority at quote time | `inputs\context\registry_roles.json` |
| What Signal Status compared against | `inputs\context\previous_positive_ev.csv`, `previous_run.json` |
| Outputs | `betsheet_v1.*`, `master_betsheet_pos_ev.*`, `forecasts*.csv`, `manifest.json` |
| Seal | `run_archive.json`: every file's size and SHA-256, written last |

Commands:
- `python -m gambling archive verify <run folder>` checks a run against its seal and reports `INTACT` or `MODIFIED` (with the files).
- `python -m gambling archive backfill` seals the NBA runs made before the archive existed. It adds the features and whatever context is still on disk, and records what could not be recovered in `backfill.json`. It never overwrites a file the run wrote.
- `reproduce` also reports the seal status.

The morning task copies `data\daily` and `data\captures` to Google Drive (`G:\My Drive\Analytics\Gambling\run_archive`). It only adds and updates files, never deletes them, and it is skipped if G: is not available. That gives the archive an off-PC copy.

## Database snapshots (2026-12-09)

The repository and the live data stay on the local disk. Nothing runs from a synced folder, because Google Drive can upload a half-written SQLite file or create conflict copies. Drive receives one-way copies:
- **Run folders and captures:** mirrored as above.
- **Databases:** after the morning routine, `python -m gambling db backup --dest "G:\My Drive\Analytics\Gambling\db_backups" --keep 14` snapshots `gambling.sqlite` and `accounts\accounts.sqlite`:
  1. It takes a consistent copy with SQLite's backup API, safe while a database is open.
  2. It requires `PRAGMA integrity_check` = ok.
  3. It writes `<name>.sqlite.xz` plus `BACKUP_MANIFEST.json` (SHA-256 of the snapshot and of the .xz, plus restore steps) into `db_backup_<UTC stamp>\`.

Only the newest 14 of its own snapshot folders are kept. Nothing else in the folder is touched.

**Restore:**
1. Decompress the `.xz`.
2. Check its SHA-256 against `snapshot_sha256`.
3. Copy it over `data\<name>.sqlite` while nothing is running.

Code is on GitHub and data is on Drive, so the PC can be rebuilt from the two.

## Weekly (Tuesday, by hand): account P&L

After you export from Bovada:

```
python -m gambling accounts import --export-dir <export folder> --baseline <gambling_pnl_*.sqlite>
python -m gambling accounts cleanse
python -m gambling accounts link
python -m gambling accounts weekly-report
```

`link` credits each ticket to the latest sealed run that scored it before placement; the next morning's sheet shows the result in Actual Cash P&L and Bet Status. `weekly-report` writes the package for ChatGPT to `G:\My Drive\Analytics\Gambling\pnl_weekly\<export date>\`; check that `MANIFEST.json` shows `"balanced": true`.

## NFL (`morning NFL`)

`python -m gambling morning NFL` does the same three steps with a week instead of a date:

1. `nfl-schedule` refreshes the nflverse `games.csv` (schedule and results). If it fails, the run continues; `daily NFL` refuses a week whose prior week is not fully final in the file.
2. `fetch --sports NFL` (Bovada capture). If it fails, the run stops, so no sheet is built from an old board.
3. `daily NFL --week auto --fetch-nfelo`. nfelo is comparison only (user decision 2026-12-10: download it on every morning run); if it cannot be downloaded or read, the run continues and its columns read `NOT_SUPPLIED`. `auto` is the earliest regular-season week with a game today or later (Central): Tuesday after Monday night rolls to the next week; Monday morning is still the old week, and games already started at quote time are UNSCORED with the reason.

NFL lines move through the week, so one run a day is not enough. Run it Tuesday to Saturday morning, Sunday morning, and before each Thursday, Sunday and Monday window. Each run has its own folder under `data\daily\NFL\<season>-W<week>\<run time>\` and is compared with the previous run of the same week: `new_vs_previous` in `betsheet.csv`, and `nfl_signal_status` (NEW / EXISTING / CHANGED / REMOVED / NOT_A_SIGNAL / NO_PREVIOUS_SHEET) in `betsheet_v1.csv`.

The short sheet is `master_betsheet_pos_ev.html` (filters, new-only toggle, sorting, signal count, unique contracts, mean EV), `.xlsx` and `.csv` beside `betsheet_v1.*`. It is a filter over the `betsheet_v1` rows (positive EV plus signals removed since the previous run), never a separate computation. Unavailable values show a dash.

### NFL schedule (Windows Task Scheduler)

`scripts\morning_nfl.bat` is the NFL counterpart of `morning_nba.bat` (same `.venv`). Its log is `data\logs\morning_nfl.log`. Register the task once, in PowerShell, as yourself:

```
powershell -ExecutionPolicy Bypass -File scripts\register_nfl_task.ps1
```

| When (Central) | For |
|---|---|
| Daily 7:30 AM, regular season only (through 2027-01-10) | the week's board (owner setting 2026-12-22; the earlier game-window and one-off runs are removed) |

A scheduled run waits for a running NBA task (morning or intraday), so they do not write the database together. The triggers end on Jan 11, 2027, after Week 18. Week 18 kickoff times were still placeholders on 2026-12-10; check them against the schedule when they are set.

### NFL run archive

Each NFL run folder is sealed like an NBA one. `archive verify` and `reproduce` take an NFL run folder, for example `data\daily\NFL\2026-W14\<run id>`. `reproduce` re-runs the frozen scorer for both feature cutoffs on the stored inputs. It compares the scorer sheets, the features, and the probability, EV, Full Kelly and tier on every bet-sheet row. It writes nothing to the run.

`python -m gambling archive backfill --sport NFL` seals runs made before this existed. A run that does not reproduce is not sealed.

## NHL overnight rehearsal (2026-12-13)

`scripts\register_nhl_overnight_task.ps1` registers **Gambling NHL overnight rehearsal** (default: once, 2:00 AM next night; `-Daily` to repeat). It runs `scripts\nhl_overnight.bat`, which waits while the NBA or NFL task is running, then `python -m gambling.modeldata.nhl_overnight`. That copies `data\gambling.sqlite` with the SQLite backup API and works only on the copy: finds archived NHL V11 run folders under `%USERPROFILE%\Documents\ChatGPT\Gambling\outputs` (folders with `native\daily_receipt.json`), dry-runs and pins each with the account guard, verifies them, runs the NHL data gate and `sync reconcile`, and writes `data\logs\nhl_overnight\<utc>\report.md` with the exact commands to apply the same pins to the live file. **It never writes the live database.** The live apply is a separate, approved morning step (backup first).

### A listed date with no prices (fixed 2026-12-15)
Bovada can list a later game before posting its lines (all six main-market sides `NOT_OFFERED`). The NBA frozen scorer needs at least one fully priced game, and such a date used to stop the whole `morning NBA` run (12/14 and 12/15, "Quotes must have twelve fields per game"), so that run's sheet was not recorded. Now a date without a fully priced game is listed under `dates_not_scored` with `NO_PRICED_GAME` and the other dates are scored, sealed and recorded as usual.

## NBA verification dashboard — December 18, 2026

After recording the morning exit, the batch runs
`python -m gambling.pipeline.nba_certification --backup "G:\My Drive\Analytics\Gambling\run_archive"`.
For historical checks add `--through YYYY-MM-DD`. Use `--data PATH` to select another data root.
Open `data/reports/nba-certification/latest.html`. Each check also writes a dated report.
The optional mirror is read only and used only for absent folders. A local seal failure stays visible.

The seven-day window uses Central dates in morning.log, including late starts. Direct daily CLI runs
cannot fill gaps. Run the registration above when upgrading. The one daily trigger passes
`daily` to the batch. Its first launch at or after 07:00 CT counts, including delayed wake.
Earlier and extra launches are audit only. Direct batch tests without that argument are manual.
Task Scheduler Run and Start-ScheduledTask reuse the daily argument and cannot distinguish a manual
start from a delayed trigger in an unfilled slot. Use the no-argument batch for testing.
Legacy unmarked runs count unless identified by an exact start and capture ID in the append-only
`data/logs/nba-manual-attempts.jsonl` (one JSON object per line with start, capture, reason).
Never edit morning.log. A missing daily run or any failed counted attempt breaks the streak. Check exit,
NBA capture receipt and quote hashes, combined ledger hash and row counts, intact archives and
both native releases' feature and forecast replays. Disclose future NO_PRICED_GAME dates without
failing an otherwise clean run. A research-only day without both native replays cannot certify.
These checks address operational reliability. They do not establish complete game coverage or model validity.
A short streak does not change the morning exit code. Dashboard generation errors are logged in
data/logs/nba-certification.log. Review seven clean days manually before signing off.

### Seven-day review, 2026-12-16 to 2026-12-22 (Claude Code, 2026-12-22)

The dashboard (`20261222T070750710037.html`) shows **7/7 consecutive clean days**. Each counted day was rechecked independently:

| Day (CT) | Run | Start | Rows | Seal (run + slate files) | Capture copy = receipt quotes | Replay, PC | Replay, cloud (Linux, Python 3.13.18) | Code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12/16 | `20261216T130314Z` | 7:00 | 156 | 56 files, 0 mismatches | yes | REPRODUCED | R4/R3 forecasts and features IDENTICAL | `895bb76` (in `main`) |
| 12/17 | `20261217T182236Z` | **12:17** | 36 | 56, 0 | yes | REPRODUCED | forecasts WITHIN_1E-9, features IDENTICAL | `895bb76` |
| 12/18 | `20261218T130307Z` | 7:00 | 144 | 56, 0 | yes | REPRODUCED | WITHIN_1E-9 / IDENTICAL | `895bb76` |
| 12/19 | `20261219T130321Z` | 7:00 | 48 | 61, 0 | yes | REPRODUCED | WITHIN_1E-9 / IDENTICAL | `9bd4d55` (not on GitHub) |
| 12/20 | `20261220T130321Z` | 7:00 | 120 | 61, 0 | yes | REPRODUCED | WITHIN_1E-9 / IDENTICAL | `7f89492` (not on GitHub) |
| 12/21 | `20261221T130322Z` | 7:00 | 120 | 61, 0 | yes | REPRODUCED | WITHIN_1E-9 / IDENTICAL | `032b717` (not on GitHub) |
| 12/22 | `20261222T130317Z` | 7:00 | 36 | 59, 0 | yes | REPRODUCED | IDENTICAL / IDENTICAL | `af996cc` (not on GitHub) |

How each check was run:
- Seals: every file listed in each run and slate `run_archive.json` was re-hashed on the PC, 410 files in total.
- Capture: the slate's `inputs/capture_quotes.csv` equals the original `data/captures/<capture>/quotes.csv`, and every capture folder holds its raw Bovada bodies and metadata receipts.
- Cloud replay: `python -m gambling reproduce <slate>` at `main` `09797ba` on the staged slate inputs. Input hashes matched on all seven days.
- 12/21 intraday: noon (`20261221T180002Z`, commit `befb5c1`) and 5 PM (`20261221T230002Z`, commit `0a14762`, 120 rows, 5 original-model positive-EV, 27 pins) both report OK.

Exceptions (disclosed, none breaks the dashboard rule):
1. **12/17 late start, 12:17 PM CT.** The PC was asleep at 7:00. It counts under the Central-date rule.
2. **12/16 and 12/17 were first reported as "backup run".** On the 12/22 dashboard they show `local`, with seals intact.
3. **NO_PRICED_GAME on 2026-12-18** in the 12/16 and 12/17 runs. No game on that date had all six main-market sides pregame, so it was correctly not scored; 12/18 had its own clean run.
4. **Manual 12/18 20:32 BLOCKED launch.** Audit only (deployment test, zero pregame games). It does not count.
5. **Code changed five times inside the window, and four of the counted mornings plus both 12/21 intraday runs ran commits that are not on GitHub** (branch `local/nba-deploy-20261218`). Model outputs are not affected: the cloud replays at `main` reproduce every day's frozen R4/R3 forecasts and features. But the deployed sheet code for 12/19 onward cannot be reviewed or rebuilt from the repository until that branch is pushed (ROADMAP D1).

**Result:** the operating gate (seven clean scheduled mornings, archive intact, both releases reproduced) is met. Owner sign-off is Berg's. No scheduler, model, tier or authorization change was made by this review.

## NBA intraday refresh (2026-12-18)

From 12/29 the intraday run also records sealed slates and relinks when the link run is stale (`cli._refresh_links`, the morning step), before it scores. The Tuesday Bovada import lands after the 7:00 run, so the 4:30 PM sheet then shows cash through the new export instead of `RELINK_REQUIRED`. Never fatal; the result is in the run report as `links_rc`.

Register from the operational checkout with `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\install_nba_intraday.ps1`.
The separate **Gambling NBA intraday** task runs daily at 4:30 PM Central time during the regular season (noon and 5 PM until 2026-12-22) in the
signed-in Windows session. It requests wake, skips missed slots and ignores overlapping
launches of itself. The 7 AM job, certification log and independent research schedules stay separate.

Run `python -m gambling.pipeline.nba_intraday` for a fresh manual pull. Every run writes
its own Bovada raw capture and a sealed `data/reports/nba-intraday/<UTC>/report.json`.
The scheduled log is `data/logs/nba-intraday.log`. Inspect the report status before relying on
a sheet. NO_PREGAME and NO_PRICES are explicit empty outcomes. Failed capture, identity
or freshness checks never select an older feed. An ingest can succeed even if later stages
fail. Check the report for the capture and sheet IDs before retrying.

The standard daily run, ledger, pinning and account joins use that capture. The baseline
is the previous sealed local public-feed slate. Pasted boards are skipped. Changes are in
`changes.csv` alongside the report. Preserve the original signed odds, lines, quote IDs,
quote times, EV and basis for both observations. No prior price, suspended, stale and off-board
states are separate. A changed line is a different contract. Its displayed EV difference
describes the two offers, not closing-line value. The morning archive copy includes prior
daily runs and captures; keep the local comparison reports separately.

At the intraday cutoff, a cached pregame label can survive the scheduled tip.
Exclude every side of an event if any row is live or its start is at or before the cutoff.
The original capture is ingested unchanged. If exclusions occur, compare the report's
`quotes_sha256` with the raw capture and `pregame_sha256` with the sealed sibling
`pregame.csv`. Check `cutoff_utc`, `excluded_events` and `excluded_rows` before
interpreting off-board changes. With no upcoming events, expect NO_PREGAME.
Stale or future observations and missing quote IDs on offered upcoming sides still block.

On December 19, capture `20261219T230002Z_6fa864` included Portland at Charlotte
with a 23:00 UTC tip and a 22:57:11 UTC quote. The refresh finished at 23:00:04 UTC.
An isolated replay at that cutoff using the noon baseline excluded the six started sides.
All 18 remaining observations matched the source, with 36 ledger rows, 25 pins and
intact sheet and comparison seals. The replay used a database copy and did not replace
the failed run.

## Shared runtime worktree (December 22, 2026)

The NBA morning, intraday and closing-observation tasks and the NHL overnight rehearsal used to run from the main checkout, whose code could fall behind `main` and which other sessions also edit. They now run from one locked worktree, `C:\Github\.worktrees\Sports-Betting\runtime-main-<date>`, at a reviewed `main` commit. Since 2026-12-24 NFL and the NHL morning task run from the same worktree; the NFL task keeps its `set GAMBLING_DATA_DIR=...` action and only its working folder moves. The runtime worktree omits the tracked `data\` folder and links `data` and `.venv` to the main checkout, so the database, logs, captures and environment are unchanged.

Deploy: `powershell -ExecutionPolicy Bypass -File scripts\deploy_runtime_main.ps1 -Commit <sha>`. It stops before changing anything if a task is missing a file in that commit, the commit lacks a migration, or a worktree already exists. Task definitions are saved to `data\backups\runtime-<stamp>\`. Rollback: `-Rollback <that folder>`. Upgrade later by deploying a new commit under a new `-Name`. A task that has no working folder and whose program runs from a scheduled worktree (NBA morning after the 12/24 deploy) is moved from that worktree; before 12/25 such a task made a redeploy stop at the checks. The NCAAFB morning task keeps its own immutable runtime and does not open `gambling.sqlite` for writing.

## Bet-sheet schedule and `_current` copies (December 22, 2026)

Owner setting (see `docs/engineering-policy.md`, Authoritative project settings): scheduled bet sheets run **only during each sport's regular season**, on the timetable in `scripts\betsheet_schedule.json`, and every new sheet is also copied to the sport's base folder under fixed `_current` names for Tableau.

| Sport | Task | Runs (Central) | 2026-27 regular season |
|---|---|---|---|
| NBA | Gambling NBA morning / Gambling NBA intraday | 7:00 AM / 4:30 PM | Oct 20 to Apr 11 |
| NHL | (none yet) | 7:00 AM and 4:30 PM | Sep 29 to Apr 10 |
| NCAABB | (none yet) | 7:00 AM and 4:30 PM | Nov 1 to Mar 14 (through conference tournaments) |
| NFL | Gambling NFL | 7:30 AM | Sep 9 to Jan 10 |
| NCAAFB | Gambling NCAAFB morning | 7:30 AM | Aug 29 to Jan 25 (regular season ended Dec 12 Army-Navy; bowls and CFP through the Jan 25 title game) |

`Gambling NBA closing observations` (closing lines near tip-off) is not a bet sheet and is unchanged. `scripts\set_betsheet_schedule.ps1` applies the file: triggers stop at 11:59 PM on the last regular-season day, and a task whose season is over is disabled (kept, not deleted). For a new season, update the dates in the file and run it again. NCAAFB is the exception: its window runs through the CFP final so bowl-season sheets keep running. Other postseason sheets are made by hand or on request in the chat.

Files for Tableau (overwritten by each new sheet; the timestamped run folder is unchanged):

| Sport | Folder | Files |
|---|---|---|
| NBA, NFL (and NHL, NCAABB when automated) | `data\daily\<SPORT>\` | `<SPORT>_betsheet_pos_ev_current.csv` / `.xlsx`, `<SPORT>_betsheet_all_current.csv` / `.xlsx` |
| NCAAFB | `data\daily\NCAAFB\` | `NCAAFB_betsheet_current.xlsx`, `NCAAFB_betsheet_pos_ev_current.csv`, `NCAAFB_betsheet_all_current.csv` |
| all | same folder | `<SPORT>_current.json`: source run folder, time, SHA-256 and status per file |

Point Tableau at the CSVs for the most stable schema. If a `_current` file is open (for example in Excel) when a run finishes, Windows will not let it be replaced: that file keeps the previous sheet and `<SPORT>_current.json` shows `LOCKED`; the next run updates it. Tableau extracts normally read the file without locking it.

Apply on the PC, once (PowerShell, as yourself): `powershell -ExecutionPolicy Bypass -File scripts\apply_betsheet_update.ps1 -Commit <reviewed main sha>` (for 2026-12-22 a copy with the commit filled in is in `data\ops\20261223\`, outside Git). It deploys the reviewed `main` commit to the runtime worktrees (`deploy_runtime_main.ps1`, which also moves NFL), installs the NCAAFB runtime from that commit (`install_ncaafb_refresh.ps1`), then sets the triggers (`set_betsheet_schedule.ps1`). Each step saves the task definitions first and stops before changing anything if a check fails. Rollback: the `-Rollback <folder>` command each step prints.

## NCAAFB scheduled run (2026-12-24)

`scripts/morning_ncaafb.ps1` now follows the standard order: `results fetch --sport NCAAFB` for the last three days (a failure is logged and the run continues), then `ncaafb-refresh --include-phases` (captures the Bovada board; a failed capture writes `blocked.json` and no sheet), then `ingest --all` only after a successful run (a failure is logged, not fatal). Archive seal and `reproduce` for NCAAFB are not yet built; NCAAFB runs have no `run_archive.json`.

NCAAFB run seal (2026-12-24): after the daily betsheet is published, `ncaafb-refresh` writes `run_archive.json` (path, size, SHA-256 of every file) in the run folder. `python -m gambling archive verify <run folder>` reports INTACT, MODIFIED or UNSEALED. Older runs stay UNSEALED; no backfill was made. `reproduce` for NCAAFB was added 2026-12-25: `python -m gambling reproduce <run folder>` re-runs the R13 worker on the run's stored inputs and compares within 1e-9 (see `docs/sports/ncaafb.md`).

NCAAFB scheduled-run diagnostics (2026-12-25): the 12/24 and 12/25 scheduled runs stopped after the combined betsheet was published (23 files instead of 37: no `analysis_report.md`, no `run_archive.json`) and their logs hold no refresh output. The cause was not visible. `ncaafb-refresh` now writes `refresh_error.txt` in the run folder when the primary publication fails, and `morning_ncaafb.ps1` redirects through `cmd.exe` and logs the exit code.

## NBA ESPN BPI capture (2026-12-26)

`morning NBA` now runs one more step, `espn_bpi`, right before `fetch`. It captures ESPN's public BPI Matchup Predictor for today and tomorrow (Central) into `data/captures/espn_bpi/<utc>/`, and the 4:30 intraday refresh does the same before its board. The log shows `[morning] NBA ESPN BPI: N/M games with a forecast -> <folder>`. A failure prints one line and the morning continues. The daily sheet then fills `ESPN BPI EV` for moneylines from that capture. Comparison only; see `docs/sports/nba.md`.

## Disk-capacity preflight (2026-12-28)

From 12/22 the scheduler PC's C: drive filled up: 1.3 GB free on the morning of 12/28, 300 MB by evening. Damage seen:
- NBA frozen-replay certification checks failed with `[WinError 112] There is not enough space on the disk`.
- The 12/28 NFL run wrote its sheet but not its input pin (`database or disk is full`).
- Robocopy to `G:\My Drive` failed with ERROR 112.

`gambling/ops/disk.py` now checks free space on the data folder's drive before scheduled writes:

| Free space | What happens |
|---|---|
| Below 0.5 GB (`GAMBLING_DISK_BLOCK_GB`) | Refuses to start. Prints one `[disk] BLOCKED` line and exits **3** before writing anything, so nothing is left half-written. The run counts as failed, not as a clean certification day. |
| Below 20 GB (`GAMBLING_DISK_WARN_GB`, the operating headroom target) | Prints a `[disk] LOW` warning and continues. |

Where the check runs:
- **Scheduled commands:** at process start, for `morning`, `daily`, `fetch`, `ingest`, `results`, `ncaafb-refresh`, `nhl morning` and `db backup`. The nested calls `morning` makes are not re-checked. The 4:30 PM NBA refresh (`python -m gambling.pipeline.nba_intraday`) is checked too.
- **Batch files:** `morning_nba.bat` and `morning_nfl.bat` run `python -m gambling.ops.disk data "<step>"` before the Drive archive copies and the database backup, and skip those steps when it exits 3. Each check is appended to `data/logs/disk-preflight.jsonl`.
- **Deploys:** `deploy_runtime_main.ps1` refuses below 2 GB free and warns below 20 GB.

Finding the space: `scripts\disk_report.ps1` is read-only. It lists free space, known suspects (Google Drive's `DriveFS` cache, Temp folders, app data, `.worktrees`, `data`) and the largest folders and files. It saves the report under `data\reports\disk\` and deletes nothing.

## Operational health and Drive copies (2026-12-28)

- **Health summary.** After every sheet run, `gambling.ops.health` rewrites `data/daily/_status/health.json` and `health.md` from the cash receipts, current-copy pointers and capture status. Every sport is listed, with MLB as `UNSUPPORTED`. When the Drive folder exists, it also writes `G:\My Drive\Analytics\Gambling\operational_status\` (`health.json`, `health.md`, `cash_receipts/<SPORT>_latest.json`). These summaries hold no ticket references or local paths, and an absent record is never shown as success. To run it by hand: `python -m gambling.ops.health --data data`.
- **Drive current copies.** Each publish now also writes the `_current` files and pointer to `G:\...\run_archive\daily\<SPORT>\`, hash-checked (`drive_mirror` in `<SPORT>_current.json`). Before, the only Drive copy was the 7:00 AM NBA robocopy. It ran before the 7:30 NFL and NCAAFB sheets and was skipped on a full disk, so on 12/28 Drive still showed the NCAAFB sheet of 12/26 and the NFL sheet of 12/27 while the local copies were current. `WRITTEN_LOCAL_DRIVE_FOLDER` means only that the local Drive folder holds the files; upload to the cloud is not observable here.
- **NCAAFB runtime.** The NCAAFB task runs its own immutable copy (`.local_archive\ncaafb-scheduled\<commit>`), so it receives a fix only when `scripts\install_ncaafb_refresh.ps1 -Repository C:\Github\Sports-Betting` is run from the new runtime worktree.
- **Publication check.** After every `_current` publish (shared CLI path and the NHL morning/refresh), `gambling.ops.verify_publication` opens the published files themselves and checks:
  - the pointer, and the hashes of the current copies against the pointer and the sealed run;
  - that each CSV and workbook is readable;
  - that the all-rows workbook equals its CSV, cell by cell on every cash column, and that cash columns are present;
  - that the newest cash receipt names the same run, and that the import and link run printed on the sheet match it;
  - the Drive copy hashes.

  A locked workbook keeps its previous version and is reported with its age, never as new. Results go to `data/daily/_status/publication_<SPORT>.json` and into the health summary on Drive. To run it by hand: `python -m gambling.ops.verify_publication --data data --write`. Read-only check of the PC files on 12/28:
  - NBA (12/28 4:30 PM) and NFL (12/28): the workbook matches the CSV on 23 cash columns.
  - NCAABB (12/23 copy): FAIL, no cash columns. Fixed by #206 once deployed.
  - NHL: no published sheet since the break.

**Publication check corrections (2026-12-29, Codex review of `a49a4a2`).** Overall `PASS` now requires every applicable check to pass:

- Every replaced copy has its original in the run folder, with the same hash, listed in the sealed `run_archive.json` when the run is sealed. A missing, modified or unlisted original fails; an unreachable run is `UNVERIFIABLE`, so the overall result is `PARTIAL`, not `PASS`.
- Rows that carry cash values print one populated import ID and link run, and both equal the receipt. Blank, mixed or conflicting IDs fail. Rows whose cash is unavailable may be blank.
- No copy is `LOCKED`. A retained copy fails, with the publication it still belongs to and its age; `current_copy` now records `retained_from_run`, `retained_published_utc` and `retained_mtime_utc`.
- The Drive mirror reported success for every file and for the pointer, the mounted Drive copies hash-equal the local ones, and the Drive pointer names the same run. A Drive pointer that cannot be written is recorded as `POINTER_NOT_WRITTEN` in both pointers.

The health summary reports `OK` only with a passed check of the current publication, made after it was published. NCAAFB publications are identified by their run folder (`<run>/daily_betsheet` → `<run>`) in pointers, receipts, checks and health; older receipts that stored `daily_betsheet` are read through their `run_id`. The NCAAFB combined workbook (`betsheet_current.xlsx`) is compared with `betsheet_all_current.csv`.

Cloud upload is not observable from the PC, so `cloud_sync` stays `NOT_VERIFIED`. On 2026-12-29 the Drive connector showed Google Drive for desktop had uploaded nothing published after 2026-12-28 16:10Z, while the mounted folder held the new files. Upload status has to be checked in the Drive for desktop app.

NCAAFB scheduled script (2026-12-30): `scripts/morning_ncaafb.ps1` runs every native Python step through `cmd.exe`. On 12/29, Windows PowerShell 5.1 (with `ErrorActionPreference=Stop` and a `*>>` redirect) turned the disk check's LOW warning on stderr into a terminating error, so the run ended after its "results fetch" line, with no sheet and no receipt. It fails the same way whenever free disk is below 20 GB until this is deployed and the NCAAFB copy is reinstalled. Guard: `tests/test_scheduled_scripts.py`.
