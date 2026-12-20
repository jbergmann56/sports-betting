# NBA V3 Kelly forward research · approved December 19, 2026 CT

The owner approved collection of **30 distinct new signal dates** starting December 20 CT. This supersedes the proposed checkpoint in the [pilot](2026-12-19-nba-kelly.md). Approval covers observation and analysis only. NBA_R4_V27_20261030 remains champion, NBA_V3_FULL_MARKET_20261122 remains shadow, R3 stays separate. Keep all frozen Kelly fields and the uncalibrated quarter display unchanged. No joint sizing, actual ticket decisions, wagers or automatic promotion.

## Collection

Keep this active research worktree. Codex checks daily at 08:20, 12:20 and 17:20 America/Chicago after the three existing refreshes. The PC and Codex must be available. This does not trigger the operational jobs. In C:/Github/.worktrees/Sports-Betting/nba-kelly-validation use

~~~powershell
& 'C:/Github/Sports-Betting/.venv/Scripts/python.exe' -B -c "from scripts.research.nba.kelly_forward import analyze; print(analyze())"
~~~

Observations, development lock and per-check audit files live in Documents/ChatGPT/Gambling/docs/research/NBA_V3_KELLY_20261220 under the user profile. Each file is created exclusively with a SHA-256 of its canonical JSON record. Do not edit these files. Read the recorded ledger with ledger(OUT). Input hashes identify the pinned sheets and receipts. No new fetches. No private observations in Git.

1. Count by Central slate date, regardless of previous-sheet change label. Retain all eligible signals for that date but count it only once. Use the first recorded same-day public snapshot per physical matchup before tip, ordered by run start. Do not select a later price based on signal strength. Never backfill past games. Log skipped, absent, repeated, late and ineligible rows or games in each audit. A missed check can only recover a game before tip.
2. Require frozen release hashes, run input pins, prior-day history, all six pregame sides, verified Bovada receipts and timestamps within 900 seconds at scoring. Check the recorded public quote against the pinned price, line, side, tip and event. Exclude unresolved Clippers identity, manual pastes and incomplete boards. A date qualifies if at least one R4-parent broad V3 research EV is positive without a native positive EV on that side. Never count the same game-market twice. Keep zero-signal observations to prevent cherry-picking on later runs.
3. Freeze eligible observations before tip. Keep collecting new games on the 30th date only. After that, stop adding dates, check final coverage and flag any ambiguous, postponed or persistently missing result for review. Never infer a missing final or silently replace a date.

## Locked analysis choices

Use the first 15 distinct signal dates for development and the next 15 for validation. Once the 15th date ends and all corresponding official finals are available, write development.json exactly once. No validation results may inform this choice. Recheck the lock on each subsequent run. No interim validation performance checks. Count missing data and report date coverage.

Evaluate only the pilot fractions 0, 1/8, 1/4, 1/2 and 1 applied once to pinned V3 Full Kelly. Grade using the recorded lines and ESPN finals. Use log(1 + fraction × Full Kelly × unit payoff) per signal, push zero. Lock the maximum development mean log score, ties going to the smaller fraction. This is a research comparison, never a staking instruction.

On COMPLETE use outcomes(db, ledger(OUT), days[15:]) and pilot.log_score to compare the locked choice against zero and the quarter display. Keep all signals on a date together. Resample 15 dates with replacement 50,000 times with seed 20261220, recomputing the paired mean over all signals per draw. Report two Bonferroni-adjusted 97.5% two-sided percentile intervals, date deletion sensitivity, counts, hashes and exclusions. Do not use the small-pilot exhaustive interval routine for 15 dates. Identical choices tie. Unless both lower bounds exceed zero, report insufficient evidence for replacement. Even a favorable result still requires independent dependence, exposure, drawdown and authorization review. Preserve the original report, write a new dated private analysis, and retire only the Kelly check.

## Evidence

Base c52ded7b794f3cc088ba3b10bd679fc835b7472e, integration 66ff4607a61788a7356c53393765a2bc78160ad7. Pilot results SHA-256 06adb7fd6463f5a0998cc7ce4095958878607713f90d907f2d71a06aa6865917. Forward analysis LF SHA-256 3d96bd24563e4eb5745e61cc51ae03dd452ee61a1e69625a8057ada5d096df27. SQLite inspection SHA-256 064e8906065176e93ca7548583c7c7fa1c34b02a15312ce6877e2279d8cc67f4 unchanged.

Read-only rehearsals of Dec 16, 18 and 19 found one, zero and zero qualifying signals respectively. Four repeat games on Dec 19 were skipped. Rehearsals wrote no prospective observations. The initial Dec 20 05:31:49 UTC check was ARMED at 0/30. Prospective results remain unavailable. The command python -B -m unittest scripts.research.nba.test_kelly_forward scripts.research.nba.test_kelly_validation passed all ten tests.
