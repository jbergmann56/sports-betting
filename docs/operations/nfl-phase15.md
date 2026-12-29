# NFL Phase 15 operations and rollover

The daily verifier is a private companion to the [Phase 10 monitor](nfl-phase10.md).
Its window is December 19, 2026 through January 11, 2027 Central, the first full
scheduled day through the existing registration boundary. Run after the final slot.
Use a fresh private output directory outside Git and live data every time.
Keep the printed SHA-256 receipts separately from the copies.

    python -m scripts.nfl_operations audit DATA YYYY-MM-DD NEW_DAY_DIRECTORY
    python -m scripts.nfl_operations closeout INDEX_JSON THROUGH_DATE NEW_SEASON_DIRECTORY
    python -m scripts.nfl_operations recover REPORT_JSON REPORT_SHA256 RUN_ID CENTRAL_DATE NEW_RECOVERY_DIRECTORY

An audit checks the current four release roles and 28 registered artifact identities
against the December baseline. The Phase 10 verifier checks the historical authority,
deployed commit, semantic replay, source responses, freshness, ledger and view per run.
Weeks 15–18 each require 16 games and 32 distinct teams in the archived schedule.
Pregame games require all six main sides. The next Central date uses the same
regular-season selection as production. Check flexible kickoff times against the
latest schedule before relying on the next run. January 10 is the last game date
in the December 20 snapshot. Escalate a January 11 hold to the scheduler owner.

Exit 1 or a missing receipt requires investigation. Report the affected Central
slot, launch, game or side and release to the owner in the work thread. Check
Task Scheduler history, feed receipts and data availability. Preserve the failed
attempt. If still pregame, the owner can arrange a fresh independent capture
under the existing production rules. A late or manual launch never repairs Phase 5.
When local output is lost, recover a pinned copy into a new directory, verify the
seal and open board/betsheet_interactive.html. If verification fails, quarantine
the copy and use a separately verified backup. Never backdate or write to live data.

The private UTF-8 index maps each ISO Central date to a two-element array containing
the absolute daily report path and its previously recorded digest. Closeout copies
the pinned reports, boards and full capture directories and lists every missing or
invalid day. A partial package remains interim. Retain final receipts and copies
on owner-controlled immutable storage. Local exclusive creation and hash checks
detect changes but provide no filesystem write protection.

At season end, reconcile incidents and review the full package. Postseason and
next season stay on hold. Before each annual restart, obtain explicit season and
schedule authorization, compare registry and binary identities with the approved
release, run golden replay and archived regression checks, repeat the seven-day
Phase 5 gate and obtain Phase 10 acceptance with the recertification interval.
Record new dates, hashes, signoff and rollback evidence before activation.
Model selection and training belong to model work.

## December 20 rehearsal

Base df8611aec39a0bca9007c8416ee1354340a2a520, deployed v4
f9bbae63f316dcbd18da350eb43ac4fdc8c466e9. The commands above verified three
December 19 launches and three December 20 launches. The 11:00 slot was missing
and 11:43:15 was off schedule. Closeout retained the incident and recovery of
20261221T001606Z from the two-day copy passed the run seal. Private receipts
for December 19, December 20 and interim closeout respectively follow.

    ec57dfbf0decb7ca0f5384c6bfed4a8e0cad07ca98dd9a220fa3d342c8935270
    f6686413b3556121a69389350bb1449f3a344a8bf6a40db10558abcc3524ff57
    6cf2bfcf508e8027b716e4eb3c063bc8693d8259a98d264ddfa7c15d036d6b26

The command python -m unittest discover -s tests -p test_nfl_phase15.py passed nine tests.

## Review follow-up

The registry resolves equal effective times by descending status ID. Every dated
launch header must parse as a scheduled timestamp. An invalid or manual header
opens an incident even when every expected slot is present. Two regression tests
reproduced these failures at 26105ee. After correction, python -m unittest discover
-s tests -p test_nfl_phase15.py passed all eleven tests. No historical score,
EV, tier, authorization or actual P&L was changed.

## Daily audits and v5 runs (2026-12-28)

`python -m scripts.nfl_operations daily DATA ROOT` audits every finished day from December 19 through yesterday (Central) that has no report yet. Each day goes into `ROOT/<day>` and is recorded in `ROOT/index.json`, the closeout index. A day already indexed is never audited again. A folder with no index entry is left for review, not replaced. The command does nothing below 2 GB free, because each day copies about 20 MB of boards and captures. After each scheduled run, `morning_nfl.bat` runs it with `ROOT = %USERPROFILE%\Sports-Betting-Archives\nfl-phase15`, which is outside `data\`. The season closeout then reads `ROOT/index.json`.

Runtime rule (decision 2026-12-26, #192): Phase 10 and Phase 15 accept a run from the original v4 runtime (`f9bbae6`) or from any clean, reviewed commit on main. Daily reports carry `runtime = DEPLOYED_OR_REVIEWED_MAIN_PER_RUN`, and each board keeps its own commit. Closeout accepts both v4 and per-run reports.
