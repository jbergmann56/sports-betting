# Morning routine

`python -m gambling morning NBA` does the daily steps in order:

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline refuses stale history itself and falls back to Basketball-Reference.
2. NBA only: rebuild the look-back cash report (`data\accounts\reports\retro-nba-<UTC time>`) from `data\accounts\accounts.sqlite`. It takes a few minutes, so it runs before the capture. If it fails the run continues on the previous report. New wagers appear only after a new Bovada export is imported into the accounts database.
3. `fetch --sports NBA` (Bovada capture). If it fails, the run stops, so no sheet is ever built from an old board.
4. `daily NBA --date <today, Central>`.

Options:
- `--date YYYY-MM-DD` scores another slate.
- `--lookback N` sets how many days of finals to check.
- `NBA NHL` runs both sports.
- `--no-record` writes the run folder only, not `gambling.sqlite`.

The sheet is in `data\daily\NBA\<date>\<run time>\betsheet_v1.xlsx`.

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

The short positive-EV sheet is `master_betsheet_pos_ev.xlsx` (and `.csv`) in the same folder (`docs/betsheets/shared-contract.md`).
