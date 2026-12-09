# Morning routine

Bovada lines are supplied manually (NBA betsheet requirements, 2026-12-08, `docs/betsheets/nba-authoritative-fields.md`). No routine or schedule captures them.

`python -m gambling morning NBA` prepares the inputs:

1. `results fetch` for the last 3 days (ESPN finals; already-recorded games are skipped). If it fails, the run continues, because the daily pipeline refuses stale history itself and falls back to Basketball-Reference.
2. NBA only: rebuild the look-back cash report (`data\accounts\reports\retro-nba-<UTC time>`) from `data\accounts\accounts.sqlite`. It takes a few minutes. If it fails the run continues on the previous report. New wagers appear only after a new Bovada export is imported into the accounts database.

Without a board it stops there and says so. With the board you pasted it also scores the slate:

```
python -m gambling morning NBA --board board.md --as-of 2026-12-09T17:30:00Z
```

`--as-of` is the UTC time you read the lines. This runs steps 1–2 and then `daily NBA --date <today, Central> --board board.md --as-of ...`. If results and cash were refreshed earlier in the day, `python -m gambling daily NBA --date <today> --board board.md --as-of ...` alone is enough.

Options:
- `--date YYYY-MM-DD` scores another slate.
- `--lookback N` sets how many days of finals to check.
- `--no-record` writes the run folder only, not `gambling.sqlite`.

Outputs in `data\daily\NBA\<date>\<run time>\`:
- `master_betsheet_pos_ev.html` / `.xlsx` / `.csv`: the short positive-EV sheet with the authoritative fields; the HTML view filters by model role and qualification, sorts by any column and can show new signals only.
- `betsheet_v1.xlsx` / `.csv` / `.json`: every scored contract, including negative, zero, Pass and research rows.

## 7:00 AM preparation (Windows Task Scheduler)

`scripts\morning_nba.bat` runs the preparation (results and look-back cash, no lines, no sheet) and appends to `data\logs\morning.log`. Register it once from a Command Prompt:

```
schtasks /Create /TN "Gambling NBA morning" /TR "C:\Github\Sports-Betting\scripts\morning_nba.bat" /SC DAILY /ST 07:00 /F
```

- Check it: `schtasks /Query /TN "Gambling NBA morning"`.
- Run it now: `schtasks /Run /TN "Gambling NBA morning"`.
- Remove it: `schtasks /Delete /TN "Gambling NBA morning" /F`.

The PC must be on and signed in at 7:00. To catch up after the PC was asleep, open the task in Task Scheduler and tick "Run task as soon as possible after a scheduled start is missed" (Settings tab).

Score again whenever you paste new lines. Each run gets its own folder; Signal Status shows NEW / EXISTING / CHANGED / REMOVED against the previous run of the same slate.
