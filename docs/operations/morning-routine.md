# Morning routine

`python -m gambling morning NBA` does the three daily steps in order:

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline itself refuses history more than 7 days before the slate.
2. `fetch --sports NBA` (Bovada capture). If it fails, the run stops, so no sheet is ever built from an old board.
3. `daily NBA --date <today, Central>`.

Options:
- `--date YYYY-MM-DD` scores another slate.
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
