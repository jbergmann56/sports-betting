# NBA closing-line tracking · December 19, 2026

This independent observation job compares each recorded NBA sheet row with its last verified pre-tip Bovada observation. It never scores games or modifies the frozen sheet, role, ticket links, Kelly, authorization or cash. The original entry is a sheet quote, not evidence of a filled bet.

## Schedule and evidence

Install once in the operational checkout with `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install_nba_clv.ps1`. The Windows task **Gambling NBA closing observations** checks the local SQLite schedule every five minutes at :02, :07 and so on. It runs in a signed-in Central session on AC power. Keep the machine awake and connected. It skips overlapping starts. The 7 AM job, noon and 5 PM jobs, certification and RC1 are independent.

Only recorded public-feed NBA sheet games trigger a pull. The ten-minute window is an operational sampling choice. For a 5 PM game, expect 4:52 and 4:57 pulls and a 5:02 report. Simultaneous games share a pull. The timer uses adjacent dates at midnight. Outside the window it does no fetching. No late or historical substitution. A sleeping computer, unrecorded game, unavailable book or missed timer may leave no close. Check the last result and report timestamp before using it.

The existing fetcher saves full responses and receipts in `data/captures/nba-clv/<capture>`. The nested path keeps observations out of the default daily capture selector. Successful captures append through the standard ingest command. The reporting step reads SQLite only. For each due slate, inspect the newest sealed folder under `data/reports/nba-clv/<date>/<UTC>/`. Verify with `python -m gambling archive verify FOLDER`. A zero exit alone does not prove coverage. Inspect report.json and clv.csv. Retain every revision and the raw files.

## Interpretation

Use the original and closing event, teams, tip, full-game market, side and selection. Require official feed IDs, separate observation and receipt times, verified response files and an unambiguous original. Reject manual, stale, missing, conflicted and post-tip evidence. The last observed quote is a proxy for the close. No claim about an unobserved subsequent tick is possible.

- MATCHED requires a later observation inside the final ten minutes on the same line. The implied change in percentage points is 100 times closing raw implied probability minus entry raw implied probability. Positive means the original offered a better price. Includes vig and is neither model EV nor a return.
- LINE_MOVED reports points separately. Positive means the entry was better for that side. Use entry minus closing handicap for spreads and unders, and closing minus entry for overs. Never compare prices across lines or search backwards for a matching handicap.
- PENDING means the scheduled tip is still ahead. Missing, conflicting and unavailable states have blank CLV. A suspended final observation cannot be replaced by a prior offer. Count repeated roles and snapshots as model rows, never as independent games.

## Verification

Base 0a92fa6ec2544fb402397627641ebf66e2a58741. SQLite snapshot 064e8906065176e93ca7548583c7c7fa1c34b02a15312ce6877e2279d8cc67f4. The Dec 19 coverage check found 120 recorded rows for four games, 108 outside the window and 12 without a later pre-tip quote. The 5 PM Portland receipt was after tip. No valid close or return was inferred.

`python -B -m unittest tests.test_nba_clv tests.test_nba_intraday tests.test_nba_priorities tests.test_cli_morning` passed 34 tests. A temporary database copy replayed two timer ticks with an existing recorded capture instead of a live fetch. Both reports verified. Prospective close coverage remains to be confirmed.
