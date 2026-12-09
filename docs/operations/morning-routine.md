# Morning routine

`python -m gambling morning NBA` does the three daily steps in order:

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline itself refuses history more than 7 days before the slate.
2. `fetch --sports NBA` (Bovada capture). If it fails, the run stops, so no sheet is ever built from an old board.
3. `daily NBA --date <today, Central>`.

Options:
- `--date YYYY-MM-DD` scores another slate.
`python -m gambling morning NBA` runs the whole morning (user decision 2026-12-09):

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline refuses stale history itself and falls back to Basketball-Reference.
2. NBA only: rebuild the look-back cash report (`data\accounts\reports\retro-nba-<UTC time>`) from `data\accounts\accounts.sqlite`. It takes a few minutes. If it fails the run continues on the previous report. New wagers appear only after a new Bovada export is imported into the accounts database.
3. `fetch --sports NBA`: capture today's Bovada lines. If the capture fails the run stops, so no sheet is ever built from an old board. Then `ingest --all` loads every capture not yet in the database into the line-history tables (`quote_observations`, `line_movement`). An ingest error is reported but does not stop the sheet.
4. `daily NBA`: score every market and write a bet sheet for each slate date in the capture from today onward (Central). Lines are often posted only for tomorrow's games; then tomorrow's sheet is written. With `--date YYYY-MM-DD`, only that date is scored. If the capture has no games from today on, the run ends without a sheet and says so.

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

The sheet is in `data\daily\NBA\<date>\<run time>\betsheet.xlsx` (with `betsheet.csv`, `fullmarket.csv` and `manifest.json`).

`scripts\morning_nba.bat` uses the repo's `.venv`. Create or repair it with `uv sync --frozen --extra models` (exact versions from `uv.lock`, including `tzdata`, which Windows needs for Central time). Without it the routine fails at import.

## Daily at 7:00 AM (Windows Task Scheduler)

`scripts\morning_nba.bat` runs the routine with the repo's `.venv` Python and appends to `data\logs\morning.log`. Register it once from a Command Prompt:

```
schtasks /Create /TN "Gambling NBA morning" /TR "C:\Github\Sports-Betting\scripts\morning_nba.bat" /SC DAILY /ST 07:00 /F
```

- Check it: `schtasks /Query /TN "Gambling NBA morning"`.
- Run it now: `schtasks /Run /TN "Gambling NBA morning"`.
- Remove it: `schtasks /Delete /TN "Gambling NBA morning" /F`.

The PC must be on and signed in at 7:00. To catch up after the PC was asleep, open the task in Task Scheduler and tick "Run task as soon as possible after a scheduled start is missed" (Settings tab).

At 7 AM some NBA lines are not posted yet (injury-dependent games). Run `python -m gambling morning NBA` again before tip-off. Each run gets its own folder, and rows show `NEW` / `PRICE_CHANGED` / `LINE_CHANGED` versus the previous run.

## NFL (`morning NFL`)

`python -m gambling morning NFL` does the same three steps with a week instead of a date:

1. `nfl-schedule` refreshes the nflverse `games.csv` (schedule and results). If it fails, the run continues; `daily NFL` refuses a week whose prior week is not fully final in the file.
2. `fetch --sports NFL` (Bovada capture). If it fails, the run stops, so no sheet is built from an old board.
3. `daily NFL --week auto`. `auto` is the earliest regular-season week with a game today or later (Central): Tuesday after Monday night rolls to the next week; Monday morning is still the old week, and games already started at quote time are UNSCORED with the reason.

NFL lines move through the week, so one run a day is not enough. Run it Tuesday to Saturday morning, Sunday morning, and before each Thursday, Sunday and Monday window. Each run has its own folder under `data\daily\NFL\<season>-W<week>\<run time>\` and is compared with the previous run of the same week: `new_vs_previous` in `betsheet.csv`, and `nfl_signal_status` (NEW / EXISTING / CHANGED / REMOVED / NOT_A_SIGNAL / NO_PREVIOUS_SHEET) in `betsheet_v1.csv`.

The short sheet is `master_betsheet_pos_ev.html` (filters, new-only toggle, sorting, signal count, unique contracts, mean EV), `.xlsx` and `.csv` beside `betsheet_v1.*`. It is a filter over the `betsheet_v1` rows (positive EV plus signals removed since the previous run), never a separate computation. Unavailable values show a dash.

`scripts\morning_nfl.bat` is the NFL counterpart of `morning_nba.bat` (same `.venv`, same log).
Outputs in `data\daily\NBA\<date>\<run time>\`:
- `master_betsheet_pos_ev.html` / `.xlsx` / `.csv`: the short positive-EV sheet with the authoritative fields. The HTML view filters by model role and qualification, sorts by any column and can show new signals only.
- `betsheet_v1.xlsx` / `.csv` / `.json`: every scored contract, including negative, zero, Pass and research rows.

## 7:00 AM (Windows Task Scheduler)

`scripts\morning_nba.bat` runs the routine above with the repo's `.venv` Python and appends to `data\logs\morning.log`.

Register the task once, in PowerShell. Run it as yourself, not as Administrator, so it runs under your account:

```
$a = New-ScheduledTaskAction -Execute "C:\Github\Sports-Betting\scripts\morning_nba.bat"
$t = New-ScheduledTaskTrigger -Daily -At 7:00AM
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName "Gambling NBA morning" -Action $a -Trigger $t -Settings $s -Force
```

- **`-StartWhenAvailable`** runs a missed 7:00 start as soon as the PC is on again.
- **`-WakeToRun`** wakes a sleeping PC. It needs "Allow wake timers" enabled in the power plan. It cannot wake a PC that is shut down.

Commands:
- Check it: `Get-ScheduledTaskInfo "Gambling NBA morning"` (LastRunTime, NextRunTime, LastTaskResult).
- Run it now: `Start-ScheduledTask "Gambling NBA morning"`.

Lines move and some games post late, so run `python -m gambling morning NBA` again before tip-off. Each run gets its own folder, and Signal Status shows NEW / EXISTING / CHANGED / REMOVED against the previous run of the same slate.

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
