# NBA closing-line tracking · December 19, 2026

This independent observation job compares each recorded NBA sheet row with its last verified pre-tip Bovada observation. It never scores games or modifies the frozen sheet, role, ticket links, Kelly, authorization or cash. The original entry is a sheet quote, not evidence of a filled bet.

## Schedule and evidence

Install once in the operational checkout with `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install_nba_clv.ps1`. The Windows task **Gambling NBA closing observations** checks the local SQLite schedule every five minutes at :02, :07 and so on. It runs in a signed-in Central session on AC or battery and starts when available after a missed trigger. Keep the machine awake and connected. It skips overlapping starts. The 7 AM job, noon and 5 PM jobs, certification and RC1 are independent.

Only recorded public-feed NBA sheet games trigger a pull. The ten-minute window is an operational sampling choice. For a 5 PM game, expect 4:52 and 4:57 pulls, a supplemental pull near 4:58:45 and a 5:02 report. Simultaneous games share a pull. The timer uses adjacent dates at midnight. Outside the window it does no fetching. No late or historical substitution. A sleeping computer, unrecorded game, unavailable book or missed timer may leave no close. Check the last result and report timestamp before using it.

The existing fetcher saves full responses and receipts in `data/captures/nba-clv/<capture>`. The nested path keeps observations out of the default daily capture selector. Successful captures append through the standard ingest command. The reporting step reads SQLite only. For each due slate, inspect the newest sealed folder under `data/reports/nba-clv/<date>/<UTC>/`. Verify with `python -m gambling archive verify FOLDER`. A zero exit alone does not prove coverage. Inspect report.json and clv.csv. Retain every revision and the raw files.

## Interpretation

Use the original and closing event, teams, tip, full-game market, side and selection. Require official feed IDs, separate observation and receipt times, verified response files and an unambiguous original. Reject manual, stale, missing, conflicted and post-tip evidence. The last observed quote is a proxy for the close. No claim about an unobserved subsequent tick is possible.

- MATCHED requires a later observation inside the final ten minutes on the same line. The implied change in percentage points is 100 times closing raw implied probability minus entry raw implied probability. Positive means the original offered a better price. Includes vig and is neither model EV nor a return.
- LINE_MOVED reports points separately. Positive means the entry was better for that side. Use entry minus closing handicap for spreads and unders, and closing minus entry for overs. Never compare prices across lines or search backwards for a matching handicap.
- PENDING means the scheduled tip is still ahead. Missing, conflicting and unavailable states have blank CLV. A suspended final observation cannot be replaced by a prior offer. Count repeated roles and snapshots as model rows, never as independent games.

## Feed status audit

Each report now seals `feed_audit.json` alongside the CSV and records its SHA-256 in `report.json`. Look up the event ID for endpoint URLs, response hashes, selected attempt flags, CDN ages, snapshot and receipt times, raw live flags and event modification times. Timestamps are UTC. The audit checks raw responses against ingested hashes, event identity, teams and tip. Both snapshot and receipt must fall within the last ten minutes and strictly before tip. Absent, stale and late responses do not vote.

The CSV preserves `status` and adds `feed_status` and `modification_order_disagrees`. Opposing live flags in a pull trigger `FEED_STATUS_CONFLICT`. Across pulls, a live observation followed by a pregame observation at the same or a later snapshot time also triggers it. The normal pregame-to-live transition across pulls is allowed. The clock flag indicates that sorting opposing states by event modification reverses snapshot order. Missing modification times remain null. Neither clock authorizes a replacement quote.

See `conflict_event_ids` and `feed_status_by_event` in the report. The separate `sensitivity` counts include only matched or moved rows with `NO_CONFLICT` and at least two distinct eligible variants. They exclude conflicts, unverified responses, single-source coverage, missing evidence and unchecked events. Event counts are distinct games with at least one included row.

### December 20 replay

Base `c2caa14e34475a2506e0d99fc2151b3237700147`. SQLite inspection SHA-256 `ae6dffbe2dda92c8669c78a42a569155b00069b6e2bdff5a607b97aed65ef387`. The original final CSV SHA-256 was `bd4b4f39d9856d894d8f328926ae58174e37c2fdbddb868ad768356eb65c0f1b`.

Replayed 21 report timestamps in isolated folders with original source runs and read-only SQLite. All 5,640 row instances retained every original field. Of 80 league responses by game, 43 were eligible and 37 stale. Sacramento, Utah and Detroit lacked verified closes. Oklahoma City at Atlanta had a qualifying close but conflicting states and reversed timestamp order. Excluding disputed games reduced 7/10 games to 6/10, 128 matches to 104 and 88 moves to 76. All 84 unavailable rows remained unavailable. This is one slate. Live verification remains pending.

`python -B -m unittest tests.test_nba_clv tests.test_nba_intraday tests.test_nba_priorities tests.test_cli_morning` passed 38 tests. No changes to scores, EV, authorization, cash or scheduling.

## Verification

Base 0a92fa6ec2544fb402397627641ebf66e2a58741. SQLite snapshot 064e8906065176e93ca7548583c7c7fa1c34b02a15312ce6877e2279d8cc67f4. The Dec 19 coverage check found 120 recorded rows for four games, 108 outside the window and 12 without a later pre-tip quote. The 5 PM Portland receipt was after tip. No valid close or return was inferred.

`python -B -m unittest tests.test_nba_clv tests.test_nba_intraday tests.test_nba_priorities tests.test_cli_morning` passed 34 tests. A temporary database copy replayed two timer ticks with an existing recorded capture instead of a live fetch. Both reports verified. Prospective close coverage remains to be confirmed.


## Recovery after a missed tip

Run from the operational checkout so relative capture receipts resolve. The timer reads the latest intact slate report for yesterday, today and tomorrow Central. If a public tip has elapsed since the last verified check, the next available tick creates a new sealed report using saved evidence. A later tick skips the completed tips. Only a separate upcoming tip can trigger a fetch. Sleep can still prevent an observation. The task does not wake the computer every five minutes.

On December 21 the PC went on battery and entered standby at 9:08 PM CT. The AC-only timer missed the Denver–Clippers window. The old five-minute finalization condition then expired. The last observed quote preceded the scheduled 9:30 PM tip by 35 minutes 58 seconds. All 48 affected model rows were outside the ten-minute window. The new sealed revision preserved the earlier 9:02 PM report and left their closing fields blank.

Verified with `python -B -m unittest tests.test_nba_clv tests.test_nba_intraday tests.test_nba_priorities tests.test_cli_morning tests.test_nba_cash_windows` (44 passed). A temporary replay from the 9:02 PM report reproduced the recovered CSV and feed audit byte for byte. A second tick wrote nothing and neither tick fetched prices.

## Prospective final sample

For a tick 120–190 seconds before a recorded public tip, finish the ordinary capture and seal its report first. Wait up to 115 seconds within the existing four-minute task, aiming at 75 seconds before the earliest eligible tip. Skip on a slow first run or if the remaining time on wake is outside 45–76 seconds. Share one extra league pull across simultaneous games. Preserve its own receipt and report phase `FINAL_75S`. Neither price nor status determines sampling. No change to the last-observation rule, closing window or treatment of unavailable prices.

Compare distinct public games covered and conflict-free in `game_coverage`. Review missing event IDs and pending games separately. The December 21 baseline was six covered and six conflict-free out of ten. A later valid observation may help or a suspension may reduce coverage. Measure the effect on future slates.

Verification on the local release base `1ae44df` used `python -B -m unittest tests.test_nba_clv tests.test_nba_intraday tests.test_nba_cash_windows tests.test_nba_master_view tests.test_nba_policy_fields tests.test_nba_priorities tests.test_nba_n3_n5 tests.test_nba_run tests.test_cli_morning tests.test_ncaabb_history tests.test_ncaabb_cash_reference tests.test_sheet_links tests.test_weekly_report`. All 151 tests passed. Simulated normal ticks, concurrent games, late starts and sleep across tip. Saved-receipt replays yielded 7/10 games covered on December 20 and 6/10 on December 21. Each had 6/10 with no feed conflict. The December 21 CSV and feed audit reproduced byte for byte. Live improvement remains unmeasured.
