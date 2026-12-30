# Migration roadmap — reproducibility before automation

## Production · first unattended runs on `a49a4a2` · December 29, 2026 (verified 23:10 CT)

All scheduled tasks ran `runtime-main-20261228d`, which contains PR #206. The Tuesday import landed: accounts run 9, link run 10, weekly export `2026-12-29`, backup `db_backup_20261229T130703Z`. Every receipt today reads `CURRENT` / `MATCHED`, with 0 missing tickets and a 0¢ difference.

- [x] **NFL** 7:30 (`20261229T133107Z`): exit 0, sealed (61 files intact). The pointer names the run. Publication check PASS on every layer, including mounted Drive.
- [x] **NBA** 7:00 (`20261229T130617Z`) and 16:30 (`20261229T223010Z`): exit 0, sealed and intact; the morning relink happened (link run 10). The deployed check said FAIL "receipt is for run 2026-12-29". **Code fix (PR #210):** an NBA board writes its slate one folder below the run, and `run_identity` now resolves it. With the corrected check the 16:30 run passes every layer except Drive, which cannot be reached from the Linux shell; its workbook matches its CSV on 23 cash columns × 108 rows, with IDs 9/10 equal to the receipt.
- [x] **NHL** 7:00 (`20261229T131321Z`): `scripts.nhl_certify_run` PASS. This is the first sealed, priced scheduled board, so 1 of the 3 certification runs. It finished `COMPLETE_DELIVERY_RETRYABLE` because the V11 paper archive step hit `FileNotFoundError`.
- [ ] **NHL** 16:30 (`20261229T223134Z`): FAILED, unsealed. V11 scored the slate, but `run_paste` read its cp1252 output (an em dash, byte 0x97) as UTF-8. **Code fix (PR #210):** `gambling/betsheets/nhl/v11_text.py` reads frozen V11 CSVs as UTF-8, then cp1252, strictly; the frozen runtime is unchanged.
- [ ] **NHL:** the receipt `run_folder` named `scored`; `run_identity` now resolves `<run>/capture/scored`. The positive-EV workbook is now compared with its CSV. The NHL sheets printed no import or link-run columns. **Code fix (PR #210):** the master sheet adds "Cash import" and "Cash link run".
- [ ] **NCAABB** 7:00 and 16:30 (`20261229T131459Z`, `20261229T223304Z`): its first scheduled runs; exit 0, sealed. The default history config was used (`cash: VERIFIED`, config `DEFAULT`). The published sheet still had **no cash columns**. **Code fix (PR #210):** the shared writer (`export._private_columns`) appended extra cash columns only for NBA, so the NCAABB fields were computed but never written.
- [ ] **NCAAFB** 7:30: the log stops at "results fetch 2026-12-26 through 2026-12-28" (13:30:02Z). **Root cause:** the disk check wrote its LOW warning on stderr, and `morning_ncaafb.ps1` (ErrorActionPreference Stop, `*>>` redirect) turned it into a terminating error. **Code fix (PR #210):** `cmd.exe` does the redirect for every native step; guard test `tests/test_scheduled_scripts.py`. It repeats daily while disk is below 20 GB until deployed and the NCAAFB copy is reinstalled.
- [ ] **NHL** 7:00 `COMPLETE_DELIVERY_RETRYABLE`. **Root cause:** a relative `data` folder was passed to V11 steps that run inside the staged engine, so the paper archive hit `FileNotFoundError` and the settle steps likely saw no state. **Code fix (PR #210):** `morning.data_root` resolves it.
- [ ] **Drive:** all 10 checked mounted copies hash-equal the local ones, `operational_status` included. The cloud still holds 12/27–12/28 versions: Google Drive for desktop has uploaded nothing since 12/28 16:10Z (owner).
- [ ] **Disk:** 4.3 GB free at 23:10 CT, down from 8.6 GB at 01:15 CT. The project wrote only about 0.2 GB on 12/29 (`daily` and `captures`), so about 4 GB/day is non-project (owner: `scripts\disk_report.ps1`).

## Accounts · verification corrections after Codex review of `a49a4a2` · December 29, 2026

- [x] Codex conditional acceptance: the reconciliation and calendar pass. Four P0 and three P1 publication-verification defects were found, and each is now covered by a regression test that fails on `a49a4a2` and passes here (72 targeted tests: 26 failed or errored before, 0 after).
  - **P0-1:** missing, modified or unlisted originals fail; an unreachable run is `UNVERIFIABLE`.
  - **P0-2:** blank, mixed, conflicting or stale import and link IDs fail.
  - **P0-3:** locked local or Drive copies, and an unwritten Drive pointer, fail.
  - **P0-4:** a failed freshness assessment withholds cash as `SOURCE_UNAVAILABLE`.
  - **P1-1:** health is `OK` only with a passed check of the current publication.
  - **P1-2:** NCAAFB run identity is normalized and its combined workbook is compared.
  - **P1-3:** tests never touch operational Drive folders.
- [x] State on 12/29, from the task inventory: every task, NCAAFB included, runs `a49a4a2` (runtime-main-20261228d). NCAABB has not run yet; its first trigger is 7:00 AM 12/29. The 12/28 23:08 CT NFL publication passed every check (accounts run 8, link run 9).
- [ ] Owner: Google Drive for desktop uploaded nothing published after 12/28 16:10Z. Free disk is 8.6 GB. Check the app's upload queue.
- [ ] Deploy this correction, then the next scheduled publication of each sport.

## Accounts · all-sport cash-history freshness and reconciliation · December 28, 2026

- [x] `gambling/accounts/freshness.py` reads three sources, read-only: the accounts database, the newest valid backup (checked by hash and by its contents) and the newest valid weekly export (checksums verified; incomplete folders skipped). It reconciles tickets in integer cents and assigns a freshness status. `signal_links` and NCAABB `add_cash` withhold cash on `STALE_DATABASE` or `RECONCILIATION_MISMATCH`, and scoring is unaffected. NBA, NFL, NCAABB daily, the NHL morning/refresh and NCAAFB morning runs write receipts to `data/reports/cash_receipts/`, outside the sealed folders. Tests: `tests/test_accounts_freshness.py` (31).
- [x] Real-data check (read-only snapshot, 12/28). The database, the 12/28 16:06Z backup and the 12/22 export agree on accounts run 8, with coverage to 2026-12-22 16:11Z. Every ticket matches (1,809 settled plus 1 open), with a 0¢ difference. Status `CURRENT`. Figures stay in the private receipts.
- [x] **Reporting calendar.** The established accounting convention, complete Monday–Sunday CT weeks, is canonical for every view (`weekly_report.report_week`, `freshness.CANONICAL_BASIS`). The owner's NHL benchmark window (11/24–12/21) reproduces exactly on the labelled Tuesday–Monday comparison basis. Definition: `docs/betsheets/tracked-cash.md`.
- [x] **Import numbering, clarified.** `import_runs.import_id` 5 and accounts run 8 are the same 12/22 import. Accounts run 8 is the data-quality `run_id`, the ID reported by `link_runs`, the weekly export and the sheets. Earlier text naming "import 5" refers to it.
- [x] Publication check (`gambling/ops/verify_publication.py`). After each publish it compares the published workbook and CSV cell by cell and checks the hashes against the pointer, the sealed run and Drive, and the sheet's import and link run against the receipt. On the PC files of 12/28: NBA and NFL workbooks match their CSVs; NCAABB has no cash columns (12/23 copy, fixed by #206); NHL has no publication since the break.
- [ ] Deploy, then confirm receipts from the next unattended NBA, NFL, NHL, NCAAFB and NCAABB runs. Expected from 12/30: an eight-day coverage warning until Tuesday's export is imported.

## NHL · partial-slate 4:30 PM refresh (owner decision 2026-12-28) · December 28, 2026

- [x] The intake now scores the games still pregame when the official schedule is a partial update. Started games are excluded and recorded, Grand Salami is blocked on a partial slate, `NO_ELIGIBLE_PREGAME_GAMES` is a clean exit, and certification reports `slate_mode`. On the real 12/27 4:30 PM board, which failed live, 5/7 games are accepted and 2 excluded. See `docs/sports/nhl.md`.
- [ ] Deploy; then the first partial-slate scheduled run on a day with afternoon games.
- [x] MomentumNHL: automated pregame capture of the server-rendered games page (raw bytes and receipt kept; never blocks scoring; saved-page fallback). PuckCast website not scraped: its terms forbid scraping without written permission; PuckAPI key or permission needed. Tests: `tests/test_nhl_momentum_fetch.py`.

## NCAABB · scheduled task (owner decision 2026-12-28) · December 28, 2026

- [x] `scripts/morning_ncaabb.bat` (waits for the other database writers; capture, then ingest, then `daily NCAABB`), `scripts/register_ncaabb_task.ps1` (7:00 AM and 4:30 PM Central through 2027-03-14, from `betsheet_schedule.json`). `deploy_runtime_main.ps1` now moves `Gambling NCAABB` too. Tests: `tests/test_betsheet_schedule.py`.
- [ ] Berg registers the task from the deployed runtime; then the first populated-board scheduled run, followed by parity and certification.

## Operations · disk-capacity preflight · December 28, 2026

- [x] `gambling/ops/disk.py`: scheduled write commands refuse to start below 0.5 GB free (exit 3, no partial writes) and warn below 20 GB. It covers the CLI entry point, the NBA intraday refresh, the Drive copies and database backup in the batch files, and the deploy script (refuses below 2 GB). `scripts/disk_report.ps1` is a read-only usage report. Tests: `tests/test_ops_disk.py` (7). Details: `docs/operations/morning-routine.md`.
- [ ] Owner: free space on C: (300 MB on 12/28 18:30 CT, target 20 GB), then deploy.

## Consolidated migration status · 2026-12-28 evening (Claude Code)

This is the single current status. It replaces the morning 2026-12-28 table; the dated sections are the detailed log. Columns:
- **Implemented:** code and tests exist.
- **Merged:** on `main`.
- **Deployed:** the PC scheduler runs it.
- **Certified:** passed its stated operating gate.
- **Blocked:** waiting on evidence, the calendar, the machine or an owner decision.

Recording this changed no model authorization, champion/challenger role or historical record. `main` was at `7865d0c` (#202) before this entry.

**Scheduler PC**, read from `git worktree list`, the deploy backups (`data/backups/runtime-<stamp>/task-*.xml`) and run logs:
- **Runtimes.** Berg deployed `b08f6ca` (`runtime-main-20261227`, 18:40 CT), then `f4f0d0e` (18:51) and `17a7995` (`runtime-main-20261228b`, 18:52). The NBA, NFL and NHL tasks run `17a7995`. NCAAFB runs its `.local_archive\ncaafb-scheduled\4ef94f5…` copy. `7865d0c` (#202, NHL partial slate and MomentumNHL) is not deployed yet. Earlier runtimes and the task XML backups are kept for rollback (`deploy_runtime_main.ps1 -Rollback <backup>`).
- **Task inventory.** A read-only check (`data\tools\task_inventory.ps1`) shows each task's program, folder, runtime SHA, triggers and last result. Its first output is pending, so whether `Gambling NCAABB` is registered is not verified yet.
- **Disk.** Free space was 1.3 GB at 7 AM and 300 MB at 6:30 PM. Berg cleared some, reaching 5.7 GB at 7:00 PM, but it fell to 4.5 GB by 7:40 PM. Something outside the project folder is still writing about 2 GB an hour. The target is 20 GB. The read-only report (`scripts\disk_report.ps1`) has not been run yet.
- **Database.** `gambling.sqlite` quick_check is `ok` (12/28).

| Sport | Implemented | Merged | Deployed | Certified | Latest successful sealed run | Blocked / next |
| --- | --- | --- | --- | --- | --- | --- |
| **NBA** | Shared delivery (#190); Forecast Card and ESPN BPI comparisons (#187, #194); intraday BPI (#198) | Yes | Yes, `17a7995` (from 12/28 18:52). The 4:30 PM BPI fix is live from 12/29 | Seven-day gate 12/16–12/22 and D2 sign-off 12/25 stand. The current window restarts after successful replays: every check 12/22–12/28 was BLOCKED by the disk, and none counts | 7:00 AM 12/28 `20261228T130346Z`: exit 0, archive INTACT, 48 rows. Codex counts BPI populated rows of 0, 44 and 16 on 12/26–12/28 | Disk; seven clean days from 12/29; the early NBA model-only exchange package (Codex §6), after disk |
| **NFL** | nfl/5; shared engine (#185); seven-day proof across redeploys (#192); disk preflight on the Drive copy (#200) | Yes | Yes, `17a7995` | Phase 10 seven-day proof restarts after the 12/28 incident | 7:30 AM 12/27 `20261227T133107Z`: exit 0, 240 rows. The 12/28 run `20261228T135334Z` (24 rows) exited 1: its pin failed on a full disk and its Drive copy failed | 12/28 recovery: the model-only record `NFL_LIVE_MO_20261228T135334Z_2026-W16` (17 inputs) was registered at 15:40:06 UTC by a later interactive process on runtime `4ef94f5`. No scheduled log shows it. The Drive copy of that run is still to be re-run. Phase 15 runs to 1/11; playoffs stay UNSCORED without an approved release |
| **NHL** | Intake fixes (#195, #197); one delivery for every view (#196); partial-slate refresh and MomentumNHL automated capture (#202) | Yes | #195–#197 yes, from 12/28 18:40. #202 not yet | V11 CHALLENGER $0. Dec 22 parity 198/198 (#196). Three qualifying sealed priced runs are still needed | **None since the break.** All six scheduled game-day attempts 12/26–12/28 failed (Codex agrees) | Deploy `7865d0c`; the first sealed priced scheduled board is expected 12/29 7:00 AM. Then three runs, the Dec 22 reproduction and a model-only package to Codex. PuckCast: the site's terms forbid scraping, so it needs PuckAPI or written permission. Evidence gap: the Dec 21 Week 8 workflow ZIP `bc1ed9606c27…` and the chat JSONs `90c858de…` and `047e9bdc…` |
| **NCAABB** | V4 shared runner and views (#186, #191); `daily NCAABB` (#170); scheduled task runner and installer (#201) | Yes | Code yes (`17a7995`). Task registration is pending Berg; it has not been seen in the scheduler yet | Golden `NCAABB_V4_20261101` passes with recovered inputs | 12/25 manual run (no scheduled run yet) | Register the task (approved 7:00 AM and 4:30 PM through 3/14); first populated-board scheduled run; cash columns (decision 2); V5/T-Rank receipts from Codex |
| **NCAAFB** | Postseason champion override (#184, migration 0017); one ledger (#188); REMOVED signals (#193) | Yes | Yes, `4ef94f5` copy | Codex verified the 12/26–12/28 archives (63 files each) | 7:30 AM 12/28 `20261228T133004Z_7271d82f`, sealed | Held game ASU @ Washington (ESPN 401874411): same ID and teams in every capture, but ESPN changed the start from 01:30Z (scheduled, 12/20–12/22) to 01:40Z once final (12/23). The frozen predictions came from runs no later than 12/22 13:00 UTC, before both times. Grading is Codex's call. Postseason runs through 1/25 |
| **Exchange (S3)** | `sync` tools; all-sport redaction | Yes (#117) | Snapshot `20261222T050251632671Z` | Accepted 12/22 | — | Early NBA model-only snapshot (Codex §6) after the disk is fixed |
| **Accounts** | Import, cleanse, linker, weekly report, cash windows | Yes | Manual Tuesday step | Import run 5, through 12/22 15:13 UTC | — | Tuesday 12/29 export |

**Owner decisions recorded 2026-12-28** (project doc `claude/2026-12-25-berg-decisions.md`, items 7–10):
- NHL partial-slate refresh: approved, built (#202).
- NCAABB task at 7:00 AM and 4:30 PM: approved, built (#201).
- MomentumNHL automated capture: approved, built (#202).
- PuckCast: "scrape info from website". Not built, because the site's terms forbid it.

**Owner steps:**
1. Find what is filling C:.
2. Deploy `7865d0c` or later.
3. Register NCAABB from the new runtime.
4. Run the task inventory.
5. Tuesday export.

Standing decision:
- **D4 (privacy): decided 2026-12-22, include.** Berg: "include bet status notes." Exchange snapshots keep sources registered `CONTAINS_USER_OBSERVATION_FLAGS` (bet-status flags, zero stakes, no cash), so NHL research runs that pin them stay replayable from a snapshot. The same applies when the NCAABB master is registered. Account data, cash fields and private paths stay withheld. Snapshots stay private (Drive exchange only).

## NHL · shared-capture intake accepts Bovada pregame status 'U' · December 26, 2026

- [x] The 12/26 7:00 AM `nhl morning` (first game day after the break, 11 games) failed with "no fresh eligible captured games": the intake required event status `'O'`, but real pregame events are `'U'` (all sports, 12/20–12/26). It now accepts `'U'` or `'O'` and still refuses any other status. Regression test on the real 12/26 board: 11 of 11 accepted. See `docs/sports/nhl.md`.
- [ ] Deploy before the 4:30 PM NHL run; that run is the first full NHL game-day sheet (scoring after intake not yet exercised on live data).

## NBA · Shared Claude and Codex delivery · December 26, 2026

- [x] Shared launcher, deployed-engine lookup, price audit and Forecast Card comparison with separate D&T evidence. See [verification](docs/betsheets/nba-shared.md).
- [ ] Verify deployment receipt and cross-client acceptance against one sealed scheduled run.

## NBA · ESPN BPI chronology reference · December 26, 2026

- [x] The first live BPI run (12/26 7:00 AM) produced no BPI EV: all 28 moneylines were `UNAVAILABLE_CHRONOLOGY`. The rule compared the BPI pull (13:04:17.9–18.7) with Bovada's CDN snapshot time (13:04:17), not with our board request (13:04:21.3). `apply_capture` now uses the capture manifest's `started_utc` when there is one, records it as `chronology_reference`, and names the request and snapshot times in each status. Pasted boards keep the quote as-of rule. Tests: `test_board_request_time_is_the_reference_when_known`, `test_board_started_reads_the_capture_manifest`, and an end-to-end run with a capture manifest.
- [ ] The next scheduled NBA run after a deploy should show BPI EV on the moneylines.

## NBA · ESPN BPI free pregame comparison · December 26, 2026

- [x] `gambling/pipeline/nba_espn_bpi.py`: captures ESPN's public BPI Matchup Predictor (scoreboard plus each event's summary) before the Bovada board, from `morning NBA` and the intraday refresh. Every response's bytes, URL, status, hash and own retrieval time are recorded. `daily NBA` uses the newest prior capture to fill `ESPN BPI EV` / `ESPN BPI Status` (v1 `nba_espn_bpi_*`) for moneylines, with pregame, before-quote, 2-hour-age and identity checks. Comparison only: no probability, tier, authorization or Kelly change. The files are sealed in the run's `inputs/espn_bpi/`.
- [x] Fixtures trimmed from the real 12/26 responses (8 games). `tests/test_nba_espn_bpi.py`: capture, parse, refusals, tamper, missing/swapped predictor, chronology, staleness, post-tip, name matching, no-field-change, the morning order, and two end-to-end `run_nba_daily` runs (synthetic 40% value, labelled) through v1, manifest and seal.
- [ ] Reaches the PC with the next deploy. The first real capture then comes from the 7:00 AM `morning NBA` run.
- [ ] ChatGPT evaluates BPI against R4 and the market once enough sealed captures exist. The D&T one-month trial decision stays with Berg.

## NCAAFB · postseason champion by user override · December 25, 2026

- [x] Berg (2026-12-25 23:19 CT): the postseason W8 model becomes the 2026 postseason moneyline champion and the regular-season models become challengers, effective 2026-12-26 05:19 UTC. Recorded against the 2026-12-20 evaluation, which kept it in research (decision `docs/research/decisions/2026-12-25-ncaafb-postseason-champion-override.md`).
- [x] Registry migration `0017_ncaafb_postseason_champion_override.sql`: registers the release with its four sealed files pinned (hashes checked against the PC copy) and appends CHAMPION and CHALLENGER rows. The 2026-10-28 rows are kept.
- [x] Sheet: Model Role, Qualification and Adjusted Kelly Basis follow the override for rows scored after it (master sheet and daily board). No tiers; Adjusted Kelly unavailable; sealed fields unchanged. `tests/test_ncaafb_postseason_override.py`: 16 tests.
- [ ] Reaches the PC with the next deploy. Migration 0017 applies on the first database open after it.

## NCAAFB · run reproduction · December 25, 2026

- [x] `python -m gambling reproduce <NCAAFB run folder>` (`gambling/pipeline/ncaafb_archive.py`): checks the run's seal and every input/output hash in `run_receipt.json`, the R13 archive and worker identity, re-runs the frozen R13 worker on the stored inputs with the run's own feature cutoff and observation time, and compares features, frozen rows and `all.csv` model values within 1e-9. Writes nothing to the run. `bowls.run_frozen` gains an optional `freeze` argument; its default is unchanged.
- [x] Evidence on copies of two PC runs made on Windows, reproduced in the cloud (Python 3.13.18, pandas 3.1.1, numpy 2.5.5): `20261223T130003Z_ea7ae6cb` (300 rows) and `20261224T133003Z_7b39a7cf` (260 rows) both REPRODUCED. Inputs HASHES_MATCH; model archive `01d61849…` and worker IDENTICAL; features, frozen rows and sheet values WITHIN_1E-9; feature receipt IDENTICAL. Both runs predate the seal (#167), so the archive reads UNSEALED.
- [x] `tests/test_ncaafb_reproduce.py` (11 tests, stub worker): pass, last-digit tolerance, changed probability, changed input (stops before rescoring), other model archive, changed worker text, modified seal, results-only run, nothing written, CLI routing.
- [ ] Reaches the PC with the next deploy. Research only: no score, tier, release, authorization or sizing change.

## Runtime worktree retirement · December 28, 2026

- [x] `scripts/retire_runtime_worktrees.ps1`: lists and, with `-Apply` and a typed `yes`, retires `runtime-*` worktrees that no scheduled task uses. It keeps the newest unused one as the rollback target and skips any with local changes. Junctions are removed first. Policy: `docs/engineering-policy.md#temporary-worktrees`. On 12/28 the PC had 5 locked runtimes while the disk was full; the tasks use `runtime-main-20261228c`.
- PowerShell parser: 0 errors; the local-file filter was exercised in pwsh 7.4. Task Scheduler and git removal are exercised only by the real run.

## NFL · Phase 15 daily audits for v5 and the season closeout · December 28, 2026

- [x] Phase 10/15 tools accepted only the v4 runtime SHA (`f9bbae6`), so every v5 day would fail and the 1/11 closeout would reject its reports. They now accept the v4 SHA or any clean, reviewed commit on main (same rule as #192). Reports record `DEPLOYED_OR_REVIEWED_MAIN_PER_RUN`.
- [x] `python -m scripts.nfl_operations daily DATA ROOT` backfills and keeps the per-day audits and the closeout index. `morning_nfl.bat` runs it into `%USERPROFILE%\Sports-Betting-Archives\nfl-phase15`. Skipped below 2 GB free.
- [x] Tests: `tests/test_nfl_phase15.py` (+3): closeout accepts v4 and per-run reports and rejects others; runtime rule; daily backfill indexes once, never re-audits, leaves stray folders, skips on low disk.
- [ ] Reaches the PC with the next redeploy; first backfill covers 12/19 to yesterday.

## NFL · disk-full run on 12/28 and re-pin command · December 28, 2026

- [x] On 12/28 the PC's C: drive had about 299 MB free. The 7:30 NFL run (`20261228T135334Z`, started 7:53, 24 rows) wrote, sealed and recorded its sheet, but its model-only pin failed with `database or disk is full`, so it exited 1. The pin runs in one transaction, so nothing partial was written.
- [x] `python -m gambling.modeldata nfl-pin <run_dir>` redoes a missed NFL pin from the sealed folder. It is idempotent and refuses conflicting bytes (existing `pin_model_only_run`). Test in `tests/test_nfl_exchange.py`.
- [ ] Berg frees space on C:. Then re-pin `data\daily\NFL\2026-W16\20261228T135334Z` and re-run the daily checks.

## NFL · seven-day proof across redeploys · December 26, 2026

- [x] 12/26 7:30 run `20261226T133107Z` (Saturday board, 288 rows, 3 positive EV): `verify_nfl_run --latest` passed (17 model-only pins, REPRODUCED) on the fixed check code.
- [x] Decision: `verify_nfl_schedule --commit MAIN` accepts a different clean, reviewed commit for each run, because the shared runtime is redeployed by several sessions (four runtime worktrees on 12/26). Each run is still verified and reproduced from its own inputs, and the report lists the commits. `morning_nfl.bat` uses MAIN; an explicit SHA keeps the old rule. Documented in `docs/operations/nfl-phase10.md`.
- [x] The static name guard knows module dunders (`__file__`).

## NFL · weekly model-health notes (descriptive) · December 26, 2026

- [x] `scripts/research/nfl_weekly_health.py`: distinct positive-EV contracts per release, role, market and tier across the scheduled NFL runs, plus the latest link run's primary NFL tickets by attribution class and sheet-linked cash per release. Read-only and descriptive: no grading, outcome comparison or recommendation (model evaluation stays with ChatGPT). Output goes to `data/reports/nfl-health/` (not in Git). Tests: `tests/test_nfl_weekly_health.py` (4).
- [x] Preview on the PC (12/24–12/25 v5 runs, link run 8): 3 positive-EV contracts; 5 primary NFL tickets linked to sheet signals (net −$1.45). Saved at `data/reports/nfl-health/2026-12-25-preview.md`.
- [ ] Run it in the 12/29 weekly package after the Tuesday import.

## NFL · daily check NameError · December 25, 2026

- [x] After the 12/25 redeploy, `verify_nfl_run --latest` got past the pins and stopped with `NameError: pins` at the very end. #172 had renamed the variable, and its unit tests patch `verify_saved`, so they did not cover that line. Fixed: the result now records `pin` (name) and `pins` (count).
- [x] `tests/test_nfl_script_names.py`: a static guard that fails if the NFL check scripts read an undefined name. It fails on the old code.
- [ ] Redeploy so the PC's daily check runs the fix. The sheets are unaffected; the 12/25 run was clean.

## NFL · first v5 run and daily-check fix · December 24, 2026

- [x] First scheduled v5 run, `20261224T133106Z`: pipeline nfl/5, 384 rows, 3 positive EV, sealed and recorded, exit 0. The Tableau `_current` files were published with 4W/YTD cash, coverage and the opening price. The Drive copy ran.
- [x] The daily check failed with "model release pins". Since C23, runs pin the model-only view as `NFL_LIVE_MO_<run>_<week>`, but `verify_nfl_run`/`verify_nfl_schedule` looked only for `NFL_LIVE_<run>_<week>`. Both names are accepted now. A model-only pin must equal the view rebuilt from the sealed folder: on the PC, 17 of 17 pins matched today's run. The fix reaches the PC with the next deploy, and until then the logged checks can be re-run by hand with this code.
- [x] The short sheet shows Opening Odds as American odds (`+270`, `-110`) instead of `270.0`.

## NFL · ChatGPT artifact reconciliation · December 24, 2026

- [x] `docs/handoff/NFL_ARTIFACT_RECONCILIATION_2026-12-24.md`: each field and rule from ChatGPT's Nov 18 workbook audit, mapped to main (on main, overlay, not shown, not adopted, unverified). The two workbooks are not reachable from Claude Code. The Bovada source hash matches the Nov 18 raw capture from the 11/28 recovery; the nfelo source is in neither the repo nor the live DB. No parity is claimed.
- [x] `tests/test_nfl_reconciliation_rules.py`: odds conversion, nfelo EV math and N/A cases, move from open (4 tests).
- [x] Postseason: the frozen NFL release scores `game_type == "REG"` only (`gambling/models/nfl/live.py`), and the timetable ends the task 1/10. Scoring playoffs would need a new ChatGPT-approved release, not a schedule change.
- [ ] ChatGPT: export the workbooks with hashes, the open-based CLV formula and the nfelo source `9772aa51…`.

## Runtime deploy fix: one worktree for NBA, NFL and NHL · December 24, 2026

- [x] The 12/23 run of `apply_betsheet_update.ps1` stopped silently after saving task definitions, before any task changed (tasks kept running from the main checkout and the NFL v4 worktree; the NBA 4:30 PM run succeeded). Cause: under Windows PowerShell 5.1 with redirected output, `git worktree add` progress text on stderr became a terminating error. Native programs now run through `Invoke-Native` in `deploy_runtime_main.ps1` and `apply_betsheet_update.ps1`. The launcher redirects with `cmd`, not `Tee-Object`.
- [x] NFL moves to the same runtime worktree instead of a second one. `deploy_nfl_runtime.ps1`/`register_nfl_task.ps1` would have re-registered the NFL task without its `GAMBLING_DATA_DIR` setting. Only the working folder of the existing action moves. `Gambling NHL morning` is moved too when registered. Data-folder paths in task arguments are never rewritten.
- [x] `set_betsheet_schedule.ps1` waits up to 5 minutes for a running task instead of stopping at once.
- [x] Default worktree name `runtime-main-20261224`. The stale registration `runtime-main-20261223` (no folder) from the stopped run is left for the worktree cleanup.
- Verification: PowerShell 7.4 parser, 0 errors in all three scripts. The helpers were exercised in PowerShell 7.4: `git worktree add` stderr is captured without stopping, failures throw, and the path rewrite keeps `...\data` paths. Windows PowerShell 5.1 itself was not available here.

## NCAABB · live daily pipeline · December 23, 2026

- [x] `python -m gambling daily NCAABB --date <d>`: capture → current-season ratings → unchanged frozen V4 scorer → shared sheet ([details](docs/sports/ncaabb.md#live-daily-pipeline--python--m-gambling-daily-ncaabb-2026-12-23)).
- [x] Pregame check against the latest quote time, not the run start (pipeline /2). The Dec 23 sheet built after tip-off had blocked all 30 rows. Its re-score is 5/5 games, 2 qualified (not wager-authorized), no registry. The original sheet is kept.
- [x] A tip recovered from the schedule gets the pregame check. An unpriced market scores with no EV. Live-capture rows no longer say "Manual Bovada paste". `gambling.betsheets.ncaabb` no longer needs pandas to import.
- [ ] Score a real Bovada capture end to end. The 12/23 20:43 CT fetch returned `NO_EVENTS`.
- [ ] Cash/accounts columns (D), the 24-column tab (C), a scheduler task (E), `srs_slope_28d`, and the prior-anchor rebuild.
- Verification: `tests/test_ncaabb_live_pipeline.py` 13/13, plus the NCAABB suites (see the PR). No score, tier, release, authorization or sizing change.

## NCAABB • shared publication and V4 execution • December 26, 2026

- [x] Candidate built on PR 177 at 6e34884. [Both assistants](docs/sports/ncaabb.md#shared-daily-and-manual-betsheet--december-26-2026) use one daily command, one V4 runner, pinned input profiles and the same ledger, master workbook and eight-column display. Capture retains its exact feature frame with no second schedule read. Preserve the live wrapper classification and the manual research boundary.
- [x] Wire ncaabb_history for exact original 4W and tracked YTD. Fix rejection of the verified September start. Preserve optional reviewed comparisons separately. Require row qualification, champion role and recorded permission together. A different registry is a different replay context.
- [x] Audit and November 11 replay passed. Python 3.13 unittest discovery with pattern test*ncaabb*.py ran 429 tests with two external fixture skips. Operational discovery passed 29 tests. Offline private replays matched the December 18 and 21 ledgers (360 and 492 rows) and all 30 December 23 capture rows under the original registry context. Browser, workbook and CSV comparisons passed. Archive verify reported INTACT for ten files. No historical score, EV, tier, release permission, original link or actual net change.
- [ ] Review and integrate the stacked candidate. Recheck a populated board on the installed revision. Keep original Week 8 certification, capture-specific V5 and T-Rank evidence, direct ticket status and release approval open. No scheduler change.


## NCAABB · CLI entry point, live proof, master sheet first cut · December 24, 2026

- [x] `python -m gambling daily NCAABB` wired into the shared CLI (`--current-schedule`, `--prior-schedule`, `--python` flags; season labels and schedule URLs default from the slate date).
- [x] B2 live-capture proof, confirmed live by Berg: `fetch --sports NCAABB` reached Bovada for real on 12/23 23:43 CT and correctly returned `NO_EVENTS` (no NCAABB games left pregame that night); `daily NCAABB` correctly refused to score an empty capture (`BLOCKED: no capture with NCAABB quotes`). A populated-board proof is still open, due back on the next real slate (12/28–12/29 per the live sportsdataverse schedule).
- [x] `master_betsheet_pos_ev` first cut (item C, scoped down): `gambling/betsheets/ncaabb/master_sheet.py` reshapes the existing shared-contract betsheet rows into the standard's 24-column layout (`claude/betsheet-standard.md`), filtered to positive EV. External baseline EV (T-Rank, col 11) and cash/accounts (cols 12–15, 20, 22–24, item D) are a dash with the reason in `master_betsheet_notes.json` — never fabricated, never $0. Signal Status is read from each row's own `new_vs_previous` field. NCAABB additions (SRS/OSRS/Def Allowance, D1 vs D1, Season Week, Rating As-Of Date, Tip Time Source) are joined from the per-game feature inputs, newly persisted to `inputs/features.csv` by the pipeline (`gambling.models.ncaabb.v4_live.feature_inputs_for_capture`, additive — `score_live_capture`'s own signature/tests are untouched) purely so this join has something to read; a join failure degrades to a dash sheet rather than blocking the run. NOT done: run-folder/archive sealing, `archive verify`/`reproduce` CLI, interactive filterable HTML — left for the full certification migration.
- [ ] Cash/accounts columns (D) deliberately not started: real financial-reconciliation code (`gambling/accounts/ncaabb_history.py`, `gambling/betsheets/ncaabb/cash_reference.py`) with strict hash/evidence requirements and no shared cross-sport implementation to reuse (NFL's own wiring is bespoke, four modules). Needs Berg's call on approach before any code is written.
- [ ] A scheduler task (E), `srs_slope_28d`, and the prior-anchor rebuild: unchanged from the prior entry.
- Verification: `tests/test_ncaabb_master_sheet.py` (new, 14 tests) plus the full NCAABB suite, 56 passed / 2 skipped. No score, tier, release, authorization or sizing change; `master_betsheet_pos_ev.csv/.xlsx` and `master_betsheet_notes.json` are new outputs alongside the existing `betsheet.csv/.xlsx`.

## NCAABB · run folders sealed (run_archive.json) · December 25, 2026

- [x] `run_ncaabb_daily` now calls the shared `gambling.pipeline.run_archive.seal(run_dir, started)` as the last
  step of every run -- the same module NBA, NFL and (as of 12/24) NCAAFB use, unmodified. Writes
  `run_archive.json` (path, size, SHA-256 of every file in the run folder) after `manifest.json`'s final write,
  so later tampering or silent edits are detectable with `run_archive.verify(run_dir)`. The returned
  `archive_sha256` is informational only (not re-written into `manifest.json`, so the seal's own file list stays
  accurate).
- [x] No sport-specific code: NCAABB uses `run_archive.seal`/`run_archive.verify` directly, no new
  `ncaabb_archive.py` module needed (NCAABB has no accounts/retro context yet (item D), so
  `write_context`/`backfill_run` -- the NBA/NFL-specific parts of the module -- don't apply).
- [ ] Still not done for NCAABB: `reproduce`/`archive verify` CLI subcommands (NBA/NFL/NCAAFB already have these
  wired into `gambling/cli.py`'s `archive` command group) and the interactive filterable HTML. Both are
  mechanical, no financial judgment involved -- reasonable next overnight steps.
- Verification: `tests/test_ncaabb_master_sheet.py` (now 16 tests, 2 new: archive_sha256 present and matches
  the on-disk `run_archive.json`, `run_archive.verify()` returns `INTACT`), full NCAABB suite still green. No
  score, tier, release, authorization or sizing change; `run_archive.json` is a new output alongside
  `betsheet.csv/.xlsx` and `master_betsheet_pos_ev.csv/.xlsx`.
- [x] Confirmed `python -m gambling archive verify <run_dir>` already works against a sealed NCAABB run folder
  with no code changes (`cmd_archive`/`run_archive.verify` are sport-agnostic, not NBA/NFL-specific as the old
  help text implied). Updated the `archive`/`archive verify` CLI help text to say so, and added a test that
  shells out to the real CLI subcommand against an NCAABB-sealed run and checks it reports `INTACT`
  (`tests/test_ncaabb_master_sheet.py`, now 17 tests).
- [ ] Still not built for NCAABB: the `reproduce` CLI subcommand (re-score a stored run from its own inputs and
  diff against what it recorded). Unlike `archive verify`, this one is genuinely sport-specific in both NBA's
  and NFL's implementations (`reproduce_nba_run`/`reproduce_nfl_run`), and NCAABB's run folders don't yet
  locally archive the schedule CSVs the scorer reads (only referenced by path/URL, no stored hash) — building
  `reproduce_ncaabb_run` without first deciding whether/how to archive those inputs would either silently widen
  scope or produce a reproduce command that can't actually verify anything. Left as an open design question
  for Berg rather than guessed at overnight.

## NFL · Tableau sheet columns, Drive copy and daily checks · December 23, 2026

- [x] The nfl/5 cash windows and opening price are on `master_betsheet_pos_ev`, so they reach the Tableau `_current` copy.
- [x] `morning_nfl.bat` copies NFL run folders to Drive after each run, and runs the read-only latest-run verification and the seven-day schedule proof (`data\logs\nfl-checks.log`, `nfl-phase10-latest.json`).
- [x] The schedule proof reads `scripts/betsheet_schedule.json` from 12/23 (7:30 AM only, through 1/10). Before this, it would have counted the removed game-day triggers as missed runs.
- [ ] Deploy on the PC with `apply_betsheet_update.ps1 -Commit <merged sha>`, then the first scheduled v5 run and checks on 12/23.
- No score, tier, release, authorization or sizing change.

## D1 · NBA scheduler branch reconciled into `main` · December 22, 2026

- [x] Merged `local/nba-deploy-20261218` (`af996cc`, 14 squashed deploy commits) into `main`. Branch-only work now on `main`: NBA CLV game coverage and the prospective 75-second final sample, R3 shadow-total and live-flag records, and the December 20–21 NBA status lines. Main keeps linker /6, NCAAFB file rows and the #146 tracked-YTD port (identical to the branch code). No score, tier, release, authorization or sizing change.
- [x] Uncommitted and untracked files in the PC's main checkout (NCAABB SRS features, NHL/NCAABB/NCAAFB inline docs, the Bovada exporter edit and others from separate sessions) were backed up to `data\backups` and left in place, not committed here.
- [x] Added `scripts/deploy_runtime_main.ps1`: one locked worktree at a reviewed `main` commit (without `data\`, linked to the main checkout's data and `.venv`) for the NBA morning, intraday, closing-observation and NHL overnight tasks, then NFL from the same commit. It checks everything before changing anything, saves every task definition and restores them if any step fails. All jobs that open `gambling.sqlite` then know migration 0016 together.
- [ ] Run the deploy on the PC, then verify the first NBA and NFL scheduled runs on December 23.
- Verification: full suite 1,849 tests, 2 failures before the fix: one expected-status update now matching #146, and the known environment-only golden NBA hash (fails on `main` in this container; CI is authoritative). PowerShell 7.4 parser: 0 errors.

## Phase 4 · NCAABB daily scoring candidate · December 21, 2026

- [x] Build one season 2027 research command with pinned releases, chronological inputs, separate modes, cash revision and delivery verification. See [daily workflow](gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md).
- [x] Compare December 16–18 and 20–21 frozen ledgers and test a held-out neutral matchup. December 16 matched all 516 rows with prepared inputs. A one-hour tip disagreement prevented a full modern export. December 17 matched 168 rows from prepared inputs. The new command reproduced 258, 273 and 324 scored rows on December 18, 20 and 21.
- [ ] B15 / C7 remain open for December 1 standalone V1 equivalence. November 26 compatibility replay reproduced 13 archived files with archived clocks, pandas 2.3.3 and LF serialization. The current exporter uses refund-on-push EV for integer V5 lines. It changed 18 historical EV values with no positive-signal flips.
- [ ] B14 / C4 require original season week labels, eligible game population, time-stamped results and linked pre-tip features. Confirm the missing prior and resolve the December 16 tip conflict before releasing affected rows. Review, integration and installed-version checks remain open.

## Phase 3 · NCAABB retrospective history · December 21, 2026

- [x] Check schema-6 account continuity, baseline settlements and the November 16 rounding discrepancy against raw transactions. Replaying the same new synthetic settlement twice produced one additional decision with no duplicated cash. The December 17 difference is a ledger revision.
- [x] Keep verified attribution independent from model agreement. A private review covered 379 previously unmatched pregame singles. Positive ticket-side EV under frozen V4, V5 or both is a retrospective diagnostic. Changing model agreement across archived snapshots, missing eligible reference inputs and timing exceptions stay unresolved.
- [x] Exercise [the optional comparison export](gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) against December 18 and the separate December 21 blocked and inferred-week runs. Original signals, release permissions, tiers, scores, EV, actual cash and account links remain unchanged. The new research controls show exact segments and a distinct comparison across season stages.
- [ ] Installation awaits review of this change and its Phase 1 base. Week 8 authority, missing source evidence and original ticket links remain separate. A changed account fingerprint requires a new review.

## NCAABB Phase 1 · December 21, 2026

- [x] Implement and locally exercise receipt validation, as-of scores, neutral-site orientation, one export revision, account coverage and a blocked board. See the [daily workflow](gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md). December 17 model values held across two ledger revisions. December 18 replay preserved 360 contracts. December 21 matched 41 games, 222 offered sides, 58 moneyline comparisons and 492 model rows. The isolated inferred-week fixture retained 25 positives. Live scoring stayed blocked.
- [x] Local checks with `python -m unittest discover -s tests -p "test_ncaabb*.py" -v` passed 103 and skipped two external fixtures. `node tests/inline_boards.cjs` passed. Private workbook and browser checks covered the positive and all-blocked views. The unavailable original handoff test bundle was replaced by independent checks.
- [ ] Review, integration and deployment remain separate. Keep Week 8 certification, original quote identity and timing, missing priors and remaining ticket attribution open. No model, historical EV, tier, authorization or realized P&L change.

## All-sports in-chat default · December 19, 2026

- [x] Adopt the final [eight-column NHL chat design](docs/betsheets/all-sports-inline.md) across sports. Preserve Central order, release identity, evidence and full exports.
- [x] PR #101 isolates private filters by board. On head 7dc6d0a, `node tests/inline_boards.cjs` reproduced the second table showing two rows instead of one. After the fix it passed, including delayed saves, restore, reset and expansion. `python -B -m unittest tests.test_nfl_inline_layout tests.test_nfl_phase4` passed all 8 tests. Display only. No model release or data snapshot used, and no historical scores, EV, tiers, authorization or real P&L changed.
- [x] Browser checks on the NFL v4 projection passed eight headers, positive and all-row counts, role filtering, prior EV expansion, rolling cash and EV sorting, and reset. No scoring, account, deployment or certification change.

## NFL Phase 1 — Week 15 input integrity, December 18, 2026

- [x] Verify the sealed Dec 16 board against the original 96 typed sides. Corroborate all 16 starts, including SF at LAC, against two independently captured boards and the schedule.
- [x] Separate receipt time from manual read time. Keep missing quote times unscored, preserve each observed side time, reject time conflicts and distinguish kickoff issues from games already started.
- [x] Record the [Week 15 timing correction and verification](docs/research/implementations/2026-12-18-nfl-week15-timing.md). The paste has no verified quote receipt. The separate Dec 17 evening capture keeps its own prices.
- [x] Phase 2 verified scorer replay and isolated the moneyline, cutoff and contract identity defects. The independent validation is in commit `8d0c2ef`.

## NFL Phase 3 — reporting corrections, December 18, 2026

- [x] Prepare the [version 4 reporting candidate](docs/research/implementations/2026-12-18-nfl-phase3-reporting.md) with conditional moneyline reporting, actual snapshot cutoffs, priced contract IDs and filtered counts.
- [x] Check historical replay and new weekly output separately. Preserve the Phase 1 timing exclusions.
- [x] V4 review, integration and deployment recorded under Phase 5. NFL-B05 remains open under Phase 6 for authenticated tie evidence. Calibrated Adjusted Kelly and broader cash coverage carry forward to Phases 7 and 8.

## NFL Phase 4 — betsheet functionality, December 18, 2026

- [x] Add [interactive NFL review](docs/research/implementations/2026-12-18-nfl-phase4.md) with positive/all rows, role, model, tier, market, status and movement filters.
- [x] Validate nfelo comparisons, prior-run movement, linked ticket status and settled segment cash on saved inputs.
## NFL Phase 5 — testing and certification, December 18, 2026

- [x] Rebuild the complete Week 15 feed, independently audit the manual prices and verify all 96 sides across four releases. See [test evidence](docs/research/implementations/2026-12-18-nfl-phase5.md).
- [x] Run regression and frozen replays. Document weekly defaults, checks and remaining limits.
- [x] Reject archive substitutions by checking each logged run time and sealed identity.
- [x] Address review findings on future quotes, registry checks, revision identity and later reconciled ticket views.
- [x] Verify authorized integer spreads and totals independently of the conditional moneyline gate.
- [ ] Complete seven clean scheduled days on the reviewed version. The Dec 12–18 window failed. Keep certification, owner approval and deployment separate.

## NFL Phases 6–10 — approved December 18, 2026

This is the authoritative NFL continuation plan. [Plan B](docs/research/nfl/PLAN_B.md) supplies the research protocols. Phase 6 runs alongside the independent Phase 5 certification of [PR #85](https://github.com/jbergmann56/sports-betting/pull/85) at `f9bbae63f316dcbd18da350eb43ac4fdc8c466e9`. Deployment and the earlier consolidation decision do not satisfy the seven-day requirement. No phase changes recorded authorizations or historical scores. Approval covers the roadmap and execution of Phase 6. Phase 7 research was subsequently requested on December 18. Phase 8 research followed on December 18. Phase 9 evaluation followed on December 19. Phase 10 monitoring began December 19.

### NFL Phase 6 — Probability calibration and model refinement

The [market eligibility audit](docs/research/nfl/2026-12-19-phase6.md#full-game-rules-and-market-eligibility) verified 67 full-game selections against raw responses. Published tie and push treatment is documented. Historical terms and rare-event probability validation remain open.

**In progress.** The [December 21 outcome review](docs/research/nfl/2026-12-21-phase6-outcomes.md) provisionally graded all 22 originals and 15 separate joint games. The [December 25 inventory](docs/research/nfl/2026-12-25-phase6-inventory.md) found zero same-contract pairs across 1,133 repeated game-market observations in 33 public runs. Removing one duplicate capture leaves 1,094 observations and still no pair. Retain both roles. Original training membership, point-in-time input evidence and independent refund validation remain open. See the [paired export request](docs/research/decisions/2026-12-18-nfl-phase6-paired-export.md).

The [December 26 timing audit](docs/research/nfl/2026-12-25-phase6-inventory.md#december-26-feature-timing-audit) found an earlier sealed copy of the team features for 30 of 34 public runs, predating each run’s earliest quote. Legacy v3 stored a constant Week 9 label. The feature values reconcile, but source availability and original training cutoffs remain unverified.

- [ ] Validate prospective out-of-sample performance of the frozen champion and challenger on matched pregame contracts. Keep the original October protocol distinct from December slate releases.
- [x] Assess available calibration by market and segment. Compare prior-only calibration with unchanged predictions, two-sided market prices and nfelo on eligible observations. Recheck on prospective data before changing calibration.
- [ ] Resolve regular-season moneyline ties and validate integer spread and total push probabilities separately. Preserve conditional results and unknowns where evidence is missing.
- [x] Evaluate coherent joint scores and outcomes, investigate inactive and underperforming segments and record uncertainty, holdout coverage and a retain or refine decision. The experimental score mixture covers all three historical misses. Both research variants are frozen for 15 Week 15 games. Pregame event identities are pinned and the [offline grader](docs/research/nfl/2026-12-18-phase6.md#week-15-result-verification) graded the frozen trial. One tie accounts for nearly all of the observed improvement. Neither variant is authorized.

Exit requires a reproducible report, verified prospective evidence and defensible decisions for each market. No improvement is an acceptable result. Missing evidence stays open.

### NFL Phase 7 — Adjusted Kelly and bankroll methodology

**Research decision recorded.** [Phase 7 evidence and reproducibility](docs/research/nfl/2026-12-18-phase7.md). Withhold joint sizing. Independent validation remains open.

- [x] Reproduce the original exposure and duplicate identity defects and verify the separate keyed correction on physical scenarios.
- [x] Verify single application of predictive uncertainty in controlled scenarios and test prior-season uncertainty sensitivity.
- [ ] Validate predictive uncertainty independently on new forecasts and authenticate actual scenario-aligned open exposure.
- [x] Assess correlation and synthetic open exposure. Backtest growth, drawdowns and loss risk against single-contract baselines. Joint Kelly is unsupported on current evidence.
- [ ] Replace the quarter-Kelly display comparison only after independent validation and separate approval.

### NFL Phase 8 — Actual profitability and attribution

**Completed for the reconciled December 15 export.** [Scope, exclusions and reproduction](docs/research/nfl/2026-12-18-phase8.md). Recheck future packages as they become available.

- [x] Reconcile the standing Bovada package and replay every NFL ticket against sealed runs. Report unmatched coverage. No additional original links qualified.
- [x] Add rolling look-backs by release, market, tier and segment with sample sizes, wins, ROI and P&L per bet. Compare expected and realized performance on matched records only.

### NFL Phase 9 — Champion and challenger evaluation

**In progress.** [December 19 release and segment decision](docs/research/decisions/2026-12-19-nfl-phase9.md). Keep all four roles unchanged. No matched December champion/challenger forecast in the 18-run audit.

- [x] PR #100 pinned 20 bookmaker responses and their metadata separately and verified priced offers against raw feeds. Original report reproduced byte for byte. No retrospective admission.
- [x] Freeze original first forecasts and all six pair comparisons. Evaluate available results separately from independent validation.
- [ ] Compare REV2-CAL, W8 Full Slope and shadows prospectively. Validate promotion, restriction and retirement proposals on an independent holdout. Weeks 16–18 are reserved for the next observation window.
- [x] Submit formal release and segment recommendations for a separate authorization decision. No new permissions requested.

### NFL Phase 10 — Operational maturity

December 19 review tightened scheduled evidence checks for complete input pins, full semantic
replay, scheduled event coverage and earliest kickoff. All three scheduled runs passed again.

**In progress, December 19.** The [monitoring and recovery record](docs/operations/nfl-phase10.md)
documents the read-only checks, all three scheduled replays, isolated v3 fallback and v4 restoration,
and the application-owner acceptance checklist. Seven-day certification and operational sign-off remain open.

- [ ] Integrate approved changes through the application owner. Automate calibration, performance, drift and data-quality monitoring.
- [ ] Test rollback, set recertification intervals and complete operational acceptance with documented release and data identities.

## NFL betsheet Phases 11–15

Approved December 19, 2026. Apply the [permanent all-sport work split](docs/engineering-policy.md#betsheet-and-modeling-sessions). Phases 5–10 continue independently. Phases 5, 8 and 10 cover operations and accounting. The research in 6, 7 and 9 remains with modeling. Their betsheet deliverables are approved calibration integration, faithful Kelly display and release parity respectively. Pending research never expands production permissions. See the [separate NFL modeling backlog](docs/handoff/NFL_MODELING_BACKLOG.md).

### NFL Phase 11 — Betsheet completeness and usability

- [x] [Reconcile the NFL full and compact views](docs/handoff/NFL_BETSHEET_PARITY_2026-12-26.md) on Week 15 and Week 16 archives. Use one compact renderer and shared ticket and cash logic.
- [ ] After review and deployment, verify the first scheduled companion against its pinned run and the on-demand command. Keep the existing evidence gates unchanged.

- [x] Verify the common eight-column NHL-style chat view, persistent board-specific filters and sorting, Central chronology, positive EV default and all rows.
- [x] Distinguish release roles and permissions, Full and Adjusted Kelly, original segment sample and P&L per bet in details, prior values, missing data and blocked reasons.
- [x] Verify desktop and mobile interaction and parity with the full HTML, CSV, JSON and Excel records.

[December 19 Phase 11 verification](docs/betsheets/nfl-inline-layout.md#phase-11-verification) covers the private v4 projection. Review and integration remain separate.

### NFL Phase 12 — Odds history and line movement

- [x] Track observed opening, prior, current and closing prices with timestamps, line and total changes, prior/current EV and differences. Distinguish newly positive and lost edges.
- [x] Expand chronological price history, identify stale or missing quotes and report closing-line value on comparable contracts. Predictive analysis stays with modeling.

[Phase 12 verified December 19](docs/betsheets/nfl-inline-layout.md#phase-12-price-history). The private projection keeps historical prices, original EV and optional retrospective comparisons separate. Both replayed boards have no qualifying close yet. A synthetic test verifies comparable closing arithmetic. Review and merge are separate from deployment.

PR #108 recheck covered receipt drift and revised kickoff chronology. All 82 focused checks passed. Both private replays remained byte-identical.

### NFL Phase 13 — Profitability and performance dashboard

- [x] Extend Phase 8 with settled wins, losses, pushes, net P&L, P&L per bet, ROI and matched expected versus realized results.
- [x] Show 7, 30, 60, 90, 180 and 365 days, season and lifetime by release, market, tier and segment. Report counts, insufficient coverage, unmatched tickets and original attribution.

[December 19 Phase 13 dashboard verification](docs/betsheets/nfl-performance.md) reconciled eight private settlement views against the December 15 package. The 90-, 180-, 365-day, season and lifetime figures cover only the available portion. Model attribution and comparable expected returns remain limited. Reporting is complete for this package. Future exports require the same reconciliation. No scoring, certification, authorization or schedule changes.

PR #110 review follow-up on December 20. Broad research signals and against-model links use their own sealed research status and never inherit production permission. The new regression failed before the fix. The same two test commands passed 71 and 47 checks after the correction. All eight private reporting windows reproduced unchanged.

### NFL Phase 14 — Wager tracking and exposure reporting

- [x] Identify linked placements, pending, settled, unmatched and duplicate records. Reconcile voids, refunds and corrections. Compare accepted, current and closing prices.
- [x] Report authenticated open exposure by game, market and model, overlaps and opposing positions. Preserve approved Kelly method versions. Read-only accounting with no stake management.

[December 20 verification](docs/betsheets/nfl-positions.md) covers the private ledger, wallet replay and exposure snapshots. December 22: Phase 8/13/14 accept link runs carrying the NCAABB history fingerprint (`current_linker`); restated on the 12/22 export. Inline board: `nfl_inline --retrospective` restates cash and bet status on a newer link run; first-run-of-week replay, Windows capture paths and unscored rows fixed ([notes](docs/betsheets/nfl-inline-layout.md)). Bet Status on the inline board from primary ticket links (NBA rule; chat board only). **nfl/5 (12/22):** the scheduled sheet now carries Bet Status per contract, 4W/YTD cash (`cash_windows`), nfelo EV and opening price; inline development stopped ([details](docs/sports/nfl.md#nfl5-scheduled-sheet-data-points-2026-12-22)). Deploy pending. The current board is beyond account coverage. Current exposure stays unknown pending a reconciled export. Same-line closing calculations, opposing sides and reversals required synthetic tests. No changes to models, permissions, stakes or ongoing schedules.

### NFL Phase 15 — Operational automation and season rollover

- [x] Rehearse [daily operations and isolated recovery](docs/operations/nfl-phase15.md). Check releases and replay parity, week selection, game and market gaps, missed launches, dated retrieval and season packaging. Six boards verified across December 19–20. The late Sunday launch remains an incident. Regression checks cover same-time retirements and malformed extra launches.
- [ ] Verify live weekly transitions and incident notifications through January 11, reconcile gaps and retain the final package on immutable storage.
- [ ] Require owner acceptance, regression parity and annual recertification before any new-season launch. Postseason requires separate approval. Model selection and training remain separate.

# Current Plan B status — 2026-12-01

The NHL Plan B implementation is operational for frozen V11 scoring from manual pasted sportsbook lines. Full archived replay, partial-slate conservation/recovery, delivery publication, official NHL schedule capture, staged historical-results refresh, and PuckCast provenance validation are implemented and covered by passing CI. The daily historical-refresh wrapper is `gambling.betsheets.nhl.run_with_history`; it stages a read-only historical update before invoking the unchanged scorer and records hashes in `workflow_inputs.json`.

Open gates are certification gates: live PuckCast capture is certified with runtime `PUCKAPI_KEY`; completed-results coverage and full daily-run acceptance require additional live official evidence; cross-assistant parity and final PR review remain pending. Modeldata migration, calibration, model promotion, sportsbook automation in ChatGPT, and authorization changes remain out of scope.


## Plan B Windows reproduction — 2026-12-01 (local, unmerged)

Publication blocker resolved locally: shared NHL `publish_new` uses Windows no-replace rename, retaining POSIX hard-link publication. Excel, display JSON and staged result DB publication now pass. Added actual-filesystem existing-target and eight-writer concurrency regression tests. NHL suite: 71 tests passed in 2.508 seconds. Earlier failed run below is retained as diagnostic history. Official API certification remains blocked: direct urllib DNS failure and independent retrieval tool could not access the endpoint. Full-suite/audit/replay checks recorded separately in local logs; no live certification or merge claimed.

- Reconstructed PR #23 head 07a6cc679efbd5a42e4caab17743972f11b6f48c from the cached Git archive and 22 hash-verified GitHub files.
- Located Python 3.12.7 at C:/ProgramData/anaconda3/python.exe. Git synchronization is deferred; local work is permitted.
- Corrected results-updater test connection lifetime: SQLite transaction contexts do not close connections. Tests now explicitly close connections after commit/rollback, allowing Windows cleanup.
- Ran `python -m unittest discover -s tests -p 'test_nhl*.py' -v` with TEMP/TMP in the workspace: 69 tests, 65 passed, one failure and three errors. Remaining publication paths encounter Windows hard-link permission denial. No acceptance gate is waived, and this is not full delivery certification.
- Production scorers, parameters, model authorization, accounts and historical evidence unchanged. Full-suite verification and Git synchronization remain pending.

## Phase 0 — complete in this export

- Carry forward the November 11 authoritative rolling-history snapshot.
- Import the original five-sport model source packages as *legacy reference*
  code, without promoting or silently refitting any model.
- Audit 28 capture batches, 1,156 events, 6,936 quotes, 10,173 scores, and 148
  matched settled games; reproduce November 11 production-score classification.
- Preserve the 88 hypothetical same-cohort parlays as research-only observations.
- Provide a CLI and automated audit regression tests.

## Phase 1 — stable price ingestion (core done 2026-11-11)

Done: date-independent Bovada client (`gambling/bovada/`), URL-variant ladder
for the CDN stale-cache failure, response classification, retries/backoff,
per-market parsing with explicit states, event-page recovery, append-only raw
captures with checksums, `Date − Age` snapshot times, `fetch --replay`, golden
tests against archived NFL/NBA payloads and fault-injection tests.

Added 2026-12-17: all-stale fallback. On 12/16 and 12/17 every NFL ladder URL
was stale (CDN `Age` 3,542 s, then 99,016 s with newest event `lastModified`
2026-12-16 14:52 UTC), so no NFL sheet was produced. When every regular variant
is `STALE`, the fetcher now makes one more request whose `eventsLimit` is a
run-specific value (1000 + start-minute mod 9000), a URL the edge has not
cached. The value is stored as `config.cache_key` in `manifest.json` so replay
asks for the same URL; older captures replay unchanged. The 900 s freshness
rule is unchanged: if this request is also stale the sport still `FAILED`.
Tests: `test_all_stale_variants_get_one_cache_key_request` and three others in
`tests/test_bovada.py`; full suite 1,353 OK (69 skipped). Not yet confirmed
against Bovada (the development machine cannot reach it): confirm with the
next live `fetch --sports NFL`.

Setting added 2026-12-22 (owner): the fallback is automatic by default for every
sport (`GAMBLING_STALE_FALLBACK=auto|off`, `fetch --no-stale-fallback`), recorded
in the manifest. A failed capture writes `data/daily/<SPORT>/capture_status.html`
and `.json` beside the sheets and appends `capture_incidents.jsonl`; manual rerun
from the chat or `scripts\morning_<sport>.bat`. Tests: `tests/test_capture_status.py`,
`CaptureStatusHook` in `tests/test_cli_morning.py`, two more in `tests/test_bovada.py`.

Also done: package cleanup into importable modules (`config`, `odds`,
`timeutil`, `history`, `db`, thin `cli`), and the persistent rolling SQLite
history — hashed numbered migrations, one-time verified import of the frozen
archive, `ingest` of capture JSON (raw bodies stay as files, verified by
sha256), append-only triggers, line-movement / latest-price / fetch-health
views, and point-in-time exports.

Remaining:
- Cross-check each board against an independent schedule (ESPN) so games the
  book never listed are labelled `NOT_LISTED_BY_BOOK` rather than invisible.
- Optional re-sweep to tighten cross-sport skew under the 120 s cohort rule.
- A versioned normalization view mapping legacy `side`/`game_key`/status
  conventions onto the current vocabulary (legacy rows stay as recorded).
- `legacy_ops/fetch_nov11_*.py` are kept as archived evidence; do not use them.

## Phase 2 — one model adapter at a time

Model registry done (2026-11-11): 18 releases registered with artifact hashes,
role/authority history and mappings for all 29 legacy labels; every archived
score is attributed. Releases marked `PARTIAL` / `ARTIFACTS_MISSING` keep their
archived predictions but cannot make new ones until rebuilt as a *new* release
that reproduces the archived outputs (NCAAFB V2 is likely rebuildable from
`authority.json`). NBA R3 and the NHL challengers are candidates for retirement.

For each NHL, NBA, NCAABB, NFL, and NCAAFB champion/challenger release:

1. Register the release and its artifact hashes; record feature cutoffs and train/validation boundaries.
2. Refactor the existing source into a uniform `score(game, odds, state)` contract.
3. Compare exact known-game Model P, tier, EV, and Full/Adjusted Kelly against
   golden outputs for several archived cohorts.
4. Fail closed on missing features; preserve Pass ledger and blocker reasons.
5. Only then enable daily scoring for that sport; no automatic refits/promotions.

## Phase 3 — results and accounts

- Daily ESPN finals imported separately from raw Bovada bets.
  - [x] 2026-11-25: ESPN scoreboard collector for all five sports (`gambling/results/espn.py`, migration `0007_espn_results`, `python -m gambling results fetch|conflicts|nba-history`). Raw responses are kept with URL, request date, retrieval time and SHA-256; every event is observed; finals are recorded once in `official_game_results` and never overwritten (differences go to `espn_result_conflicts`). NBA history feed writes base + ESPN finals to a new file and blocks on team names the base never used. 0007 verified on a copy of the real database (31 existing tables unchanged).
  - [x] Reconciliation: the user database's 15 NBA finals (Nov 8–9) agree with the manually transcribed R4 history; the one key mismatch is the Clippers name (below).
  - [x] First live fetch on the user PC (2026-11-25, NBA 2026-11-24): 3 events, 3 finals recorded, 0 conflicts. This applied 0006 + 0007 to the live `data/gambling.sqlite` (backup `data/archives/gambling.sqlite.pre-0006-0007.20261125.bak`). Migrations 0001–0007 are now frozen (`tests/test_migration_freeze.py`).
  - [x] 0008 `espn_result_retrievals`: a re-fetch that returns identical bytes records only the retrieval, not another full capture.
  - [ ] Daily scheduled fetch (all sports, previous day) on the user PC (user runs it manually for now).
- [x] 2026-11-25: reconciliation of recorded history (`gambling/reconcile/`, `python -m gambling reconcile`, `docs/reconciliation/2026-11-25-recorded-history.md`): NHL 552/552 Day-0 rows exact; NBA 138/138 FIVE_SPORT rows exact with two documented history explanations, 60/60 R4_R3 decisions exact. Findings for ChatGPT: Nov 8 Pelicans @ Clippers renamed in the frozen NBA history after the Nov 9–11 runs; Nov 7 preview on pre-Nov 6 history.
- [ ] NFL / NCAAFB / NCAABB reconciliation: needs the capture→board converter (NFL) and the recorded runs' daily feature inputs (NCAAFB/NCAABB).
  - [ ] Data-quality finding for ChatGPT review: the frozen NBA history uses both "Los Angeles Clippers" (through 2026-11-08) and "LA Clippers" (2026-10-28 onward, 6 rows), so V27 features split the team. Not changed (frozen evidence).
- Immutable odds snapshots; append game result events; calculate hypothetical
  market outcomes but never equate them to money won or lost.
- [x] 2026-11-25: pre-import profile of the Bovada exports (`python -m gambling accounts profile`, `docs/accounts/README.md`): coverage from complete runs only, NOT_COVERED gaps (never zero), counts, duplicates and changed versions, balance chain, P&L baseline reconciliation. Read-only.
- [x] Profile run on the user PC (2026-11-26): 2,233 transactions, Sep 20 – Nov 24 covered without gaps; one shared balance chain holds; 574/683 baseline wagers matched, none missing in covered time; Sep 2–20 NOT_COVERED (31-day API limit). Zero-page failed runs reported as failed attempts (701984a).
- [x] Cross-platform test fixes: NHL adapter tests and regression sheet compare with the golden 1e-9 tolerance (Day-0 math differs in the last digit between Linux and Windows C libraries); Excel test closes its workbook; CI runs on every PR, including stacked ones.
- [x] Raw import into the separate `data/accounts/accounts.sqlite` (`python -m gambling accounts import`): files, pages, every transaction version and sighting, coverage windows, verbatim P&L baseline; gated, atomic, idempotent, append-only. Verified on synthetic exports and the real baseline (16 tables identical).
- [x] DQ-01…DQ-12 cleanse (`python -m gambling accounts cleanse`, accounts migration `0002_cleanse`): rule log in `dq_issues`, canonical rows only when all hard gates pass, append-only, deterministic. Gates pass to the cent on the real baseline.
  - [ ] Data-quality finding for review: 166 "New"-cohort evidence links imply placements exactly +6 h after the baseline UTC time; the real raw import decides whether the baseline times are Chicago local time labelled UTC.
- [x] Run import + cleanse on the user PC against the real exports (2026-11-26: DQ run 1 PASSED, 15/15 gates, 199 links).
  - [x] +6 h finding resolved: "New"-cohort baseline placement and settlement times are Chicago local time labelled UTC (raw transactions); DQ-05 corrects placement and settlement times from raw.
- [x] DQ-13 raw ticket ledger (`gambling/accounts/ledger.py`, accounts migration `0003_raw_tickets`): one row per bet reference from raw PL/ST/US/VD transactions; gates require raw = baseline P&L and stake to the cent (184/184 on the real data); `tickets_after_baseline` view.
- [x] Re-run `accounts cleanse` on the user PC (applied 0003; run 2 PASSED, 18/18 gates, 924 raw tickets).
- [x] DQ-14 raw non-sports ledger (`gambling/accounts/nonsports.py`, accounts migration `0004_raw_non_sports`): treatment per raw category learned from baseline rows with raw ids; gates require no conflicts and every matched row reproduced to the cent; analogy/unclassified flagged, never zero.
- [ ] User sign-off on the learned non-sports rules (PC run evidence) before post-baseline totals become account P&L; decide BN-FT non-zero rows (bonus forfeits).
- [x] PC run 3 (2026-11-27) FAILED the two DQ-14 gates: 5 categories with zero-P&L label changes in the baseline (46 rows). Fixed: label-only disagreements on zero-P&L rows are logged, not gate failures; money disagreements still fail.
- [ ] Re-run `accounts cleanse` on the user PC (run 4).
- Import user-account wagers using unique transaction IDs, wager legs and
  settlements; reconcile cashback, casino/poker, and manual adjustments.
- Produce original tier as of recommendation and tier under current model
  separately, including unmatched and unverifiable recommendations.

## Phase 4 — independent parlay research and bonus ledger

Exact sportsbook multi-leg quote required. Same-day, distinct-game legs only.
Measure realized out-of-sample log growth and both bonus objectives after real
qualification and account rules have been verified. The model stays research
only until proper promotion criteria are satisfied.

## Phase 5 — optional interface

Only after the core CLI is reliable, add a lightweight local dashboard. A
Streamlit interface is a practical option; a server or cloud deployment is not
necessary for the initial workflow.

## Completion conditions

The migration replaces ChatGPT operational scoring when one reproducible
command performs: capture today's odds, score all available games with the
frozen champion and challenger, flag new vs previous bets, log passes and
missing inputs, attach yesterday's finals, update historical ledgers, calculate
research parlays, and export the chronological bet sheet—without manual data
repairs and without a chat history dependency.

## Phase R1 — repository/workstream reorganization (2026-11-24, in progress)

- [x] Preserve pre-reorganization migration plan in `docs/history/migration-roadmap-2026-11.md`.
- [x] Publish canonical engineering policy, package boundaries, branch strategy, model-authority and shared bet-sheet contract.
- [x] Publish separate NFL, NCAAFB, NBA, NHL, NCAABB and Streamlit specifications.
- [x] Scaffold sport model and bet-sheet packages and CI documentation gates.
- [x] Run offline tests and frozen-history audit in GitHub Actions (run 45529455524): documentation gate, unit tests, and frozen-history audit passed. Five-sport *live-model parity* remains a separate, outstanding certification.
- [ ] Merge validated `reorg/v1` to `main` only after checks.
- [x] 2026-11-26: Odds API key quarantined (`docs/security/odds-api-key-quarantine.md`): literal removed from the tracked legacy script, which now refuses to run; CI secret scan (`tests/test_no_secrets.py`). User to regenerate the key; Git history not rewritten.
- [x] Create six workstream branches provisionally at reorg/v1 head; synchronize them with validated main after integration.
- [ ] Verify separate offline/local backup before untracking any cleanup candidate.
- [ ] Inventory and integrate post-November-11 model and bet-sheet changes from their actual source.

This phase is structure and documentation only: no model promotion, recalibration, odds/pricing logic change, or wager settlement rewrite is authorized. The archived November 11 board is not necessarily the newest bet sheet.

## Research-to-development handoff — documentation package

- [x] Prepare a Claude Code-readable repository, model, bet-sheet, wagering/parlay/bonus and provenance brief in `docs/handoff/`.
- [x] Link Claude and agent entry instructions to the handoff, with a reusable research change-request template and implementation-report workflow.
- [ ] Complete five-sport latest-code/authoritative-release inventory, including out-of-repository files and uncommitted changes.
- [ ] Implement first independently approved research decision with paired frozen replay, documented release ID and golden tests.
- [ ] Build a continuously validated, all-rows chronological bet-sheet export per sport, then separate Streamlit UI integration.

Historical provenance, immutable original score/authorization and unknown account data limits remain in force. Handoff docs are **not** certification that these features already work.

## Five-sport transfer audit (2026-11-24)

- [x] Inspect all 18 seeded release artifact/authority statuses and code-dependency paths; document evidence and gaps in `docs/handoff/MODEL_TRANSFER_AUDIT_2026-11-24.md`.
- [x] Inspect six user-supplied NCAAFB file schemas/counts/hashes; **metadata only**, no raw data transfer to Git and no authority promotion; see `docs/handoff/LOCAL_INPUT_INVENTORY_2026-11-24.md`.
- [x] Publish Claude model-transfer runbook and startup instructions.
- [ ] Retrieve/verify missing (NHL controls: recovered — rebuilt exactly, SHA-256 `4b6119a0…`, in the NHL golden fixture), NCAABB V5 parameter freeze, NCAAFB Weeks8-10 posterior/inputs, NBA R3 challenger, and frozen NFL ZIP scorer members.
- [ ] Execute per-release historical parity and model checksum checks in Claude's development checkout; this ChatGPT audit inspected sources but did not execute five sport runners.
- [ ] Implement the certified shared scoring interface and first live adapter **without changing frozen model outputs**.
- [ ] Reconcile current-season chronology, exact quotes, original tiers, score statuses and all-rows bet-sheet exports.

## NBA Plan B (November 29, 2026)

- Recorded the [39-task research plan](docs/research/nba/PLAN_B.md) independently of Plan A.
- Connected 526 NBA-named source artifacts and pinned R3/R4/V3, runtime and modeldata
  work through [the NBA index](docs/research/nba/README.md).
- Recorded 8,909-game/28-feature replay evidence; full original-V27/live certification is partial.
- Full source reconciliation/import into existing modeldata remains pending. No promotion
  or account import is implied by this documentation.

## Shared model-analysis reporting (2026-12-06)

- [x] Specify the per-run analysis report in `docs/engineering-policy.md` for every model workstream and overnight iteration, including blocked runs; preserve source and uncertainty distinctions. This changes reporting only, not scoring, model authority or actual cash P&L.

## Claude Code model and bet-sheet integration — proposed revision 2026-12-07

**Full cross-workstream plan:** `docs/migration/CLAUDE_CODE_MODEL_BETSHEET_INTEGRATION_2026-12-07.md`. This documentation-only update reflects newer work on separate development branches and **does not** assert that it is merged to `main` or approved for production.

- [x] Reconcile GitHub branch/PR status across core integration and NBA/NHL/NFL/NCAAFB/NCAABB research; identify recent recovered NBA R3 challenger, NHL V11 manual runner and NCAABB V5 frozen replay evidence.
- [x] Specify a common versioned input, model-run and all-row export contract for manual pasted Bovada lines, automated captures, CLI, Excel and future UI.
- [ ] Merge/verify the golden fixtures, Adapter v2, SQLite `md_*` store, frozen sport adapters, results and account branches in dependency order; do not merge research authority by implication.
- [ ] Integrate newer sport branch work and data provenance with frozen golden parity and per-market production/research authority intact.
- [ ] Complete validated manual-board ingestion, cash P&L linkage and per-sport dual-run acceptance; record independent cutover decision for each sport.
- [ ] Build a new Streamlit frontend over the shared APIs; optional cloud deployment remains a separate future decision.

No frozen scorer, price, tier, Kelly method, betting authorization, actual wager record or data migration was changed by this documentation update.
 
## Operational ownership and synchronization — 2026-12-07 (adopted 2026-12-08)

- [x] Document single operational owner, model research handoff, release/data checks and acknowledgement protocol in the existing migration plan.
- [x] User adopted the ownership change (2026-12-08: ChatGPT is not updated further; overnight jobs limited to research per `docs/research/JOB_SCOPE_RULES.md`). Claude acknowledged the transfer in `docs/migration/OPERATIONAL_TRANSFER_ACK_2026-12-07.md`.
- [ ] Reconcile actual operational PR dependencies and complete C0–C7, with research PRs kept separate.
- [ ] Verify implementation receipts, installed release and source snapshot manifests, per-sport cutover evidence and rollback.
- [ ] Establish recurring reconciliation report using existing decision records; verify any configured automation separately.

No runtime, schedule, source database, model authority or account data is changed by this amendment.

## Executed transfer parity (2026-11-24, Claude Code)

See `docs/research/implementations/2026-11-24-model-transfer-readiness.md` and the companion `2026-11-24-release-readiness-inventory.csv`.

- [x] Run per-release frozen replays with unchanged scorers: NFL Nov 10 (in-repo), NBA R4 Nov 12, NCAAFB Nov 2, NCAABB V4 Nov 1 and NHL Day-0 Nov 12 reproduce archived outputs exactly; NBA Oct 29 reference does **not** match (research question Q1).
- [x] Identify environment pin: NCAABB V4 binary requires scikit-learn 1.8.0.
- [x] B2–B3: pinned model environment (`requirements-models.txt`, scikit-learn 1.8.0) and golden replay harness with five hashed fixtures (`docs/golden-fixtures.md`); all five PASS in the pinned environment; CI `golden-replay` job added (NCAABB skips without external inputs).
- [ ] B1: external-input storage — superseded by the model-input database design (`docs/model-data/`).
- [ ] B4: readiness CLI.
- [x] B5–B7: adapter contract v2 (conditional probabilities, push states, NOT_EVALUATED_BY_MODEL, labelled complements per PR #4 decisions 3–4), push-aware EV/Full Kelly, Adjusted Kelly pass-through with method/certification, all-rows chronological CSV + Excel bet sheets (`tests/test_scoring_v2.py`, 22 tests).
- [x] NFL frozen-replay adapter (REV2-CAL + W8) with golden parity and 72/72 archived-row match; complete 144-row bet sheet.
- [x] NHL Day-0 frozen adapter (ML/PL/OU champions + V3/PL V1/V15 challengers) with golden parity: 132/132 archived rows, original 81 PASS / 44 UNSCORED / 7 RESEARCH_POSITIVE_EV split, model push probability on integer totals; no release wager-authorized.
- [x] NCAAFB Week 8+ frozen adapter (spread PP-V2 champion / continuous-V1 challenger, shared ML rule, shared OU research rule) with golden parity on the Nov 2 board: 186/186 archived tiers, probabilities, EV and Full Kelly unchanged; fresh scorer rerun identical within 1e-9; 496-row sheet with 6 PRODUCTION_QUALIFIED (registry-authorized) rows.
- [x] NBA R4 (V27) frozen adapter with golden parity on Nov 12: 12/12 archived rows (tier, P, EV, Full Kelly, shadow portfolio Adjusted Kelly) unchanged; rerun identical within 1e-9; scorer quote JSON rebuilt byte-identically from the capture; R3 challenger BLOCKED (artifacts missing); 48-row sheet, 2 PRODUCTION_QUALIFIED spreads.
- [x] NCAABB V4 frozen adapter with golden parity on Nov 1: 35/35 archived rows (P, push, EV, Full Kelly, evidence-factor Adjusted Kelly) unchanged; full rerun identical and preparer block reason recovered; 76-row sheet, 9 PRODUCTION_QUALIFIED from recorded `stake_eligible` (7 tier Lean, 2 tier B) — eligibility mapping flagged for ChatGPT/user review.
- [x] All five sports have frozen-replay adapters and complete bet sheets (NFL, NHL, NCAAFB, NBA, NCAABB).
- [ ] NCAABB live use: daily preparer on new captures (SportsDataverse schedule refresh, ESPN mapping), master results builder for the 76 master-only columns, V5 shadow adapter, reconcile Nov 6–10 user-database batches.
- [ ] NBA live use: automated completed-results source (scorer rejects history >7 days stale; Nov 6–11 finals were manual), R3 artifacts or retirement decision, Oct 29 pipeline (research Q1); reconcile Nov 6–11 user-database NBA batches.
- [ ] NCAAFB live use: weekly pregame features, posterior/quadrature refresh decision, published SRS gate source, results ingestion; reconcile Nov 6–10 `model_scores` batches in the user database against this adapter.
- [ ] NHL live use: control-file refresh decision (frozen through 2025), V15/PL V1 inputs, ChatGPT evaluation of Day-0 edge.
- [ ] NFL live pipeline: current schedule/results source and capture-to-board converter.
- [ ] Still missing: NBA R3, NHL ML V3/PL V1/V15, Grand Salami release evidence.
- [x] NBA daily pipeline (2026-11-27): `python -m gambling daily NBA --date D` — capture → frozen R4 scorer (history = frozen base + ESPN finals) → complete sheet + hashed manifest in a new run folder. `UNVALIDATED_GENERALIZED_WRAPPER`; golden Nov 12 reproduced through the pipeline.
- [x] NHL daily pipeline (2026-11-27): `python -m gambling daily NHL --date D` — slate rows of the capture → frozen Day-0 scorer on frozen controls → research-only sheet; recorded like NBA. Golden Nov 12 reproduced byte for byte.
  - [x] Record daily runs in `gambling.sqlite` (migration 0009 `pipeline_runs` / `pipeline_sheet_rows`, append-only, hash-verified).
  - [ ] Dual-run period (M3) and validation decision (M4).
  - [x] 2026-11-27 PC run: ESPN NBA finals Nov 12–25 recorded (115 total); migrations 0008–0009 applied to the live database after backup. Windows fixes: LF-byte scorer inputs/manifest (a22faea); real-scorer test compares within 1e-9 (unpinned numpy/scipy differ by 2e-17); Excel test tolerates a transient file lock.
- [x] NFL live pipeline (2026-11-28): nflverse `games.csv` identified as the frozen schedule source; capture→`board.json` converter; week driver (frozen `score.py`, only Week-10 literals parameterized); `daily NFL`. Week 10 reproduced. `UNVALIDATED_GENERALIZED_WRAPPER`.
- [x] 2026-11-28: ChatGPT NBA V4.14 reconciliation (`docs/reconciliation/2026-11-28-chatgpt-v414-nba.md`): R4 package byte-identical; R3 challenger and V3 full-market layer recovered (`legacy_models/nba_r3`, `legacy_models/nba_v3_full_market`); `python -m gambling.pipeline.nba_fullmarket` builds the full-market workbook (Betsheet, All Scored, Current Lines, P&L Summary, Status, Line Changes); Nov 28 handoff regression reproduces tiers and Full Kelly exactly and push-aware EV within rounding. Next: registry migration for R3 artifact status, NBA_LIVE_LEDGER import into model-data, Dunks & Threes capture, accounts Nov 11+ import.
- [x] 2026-11-28: NBA R3 consolidation (`feature/nba-r3-consolidated`; `docs/reconciliation/2026-11-28-chatgpt-v414-nba.md` §6): ChatGPT's `feature/nba-r3-recovery` (R3 adapter, opt-in `daily NBA --r3-release-dir`, contract tests) cherry-picked onto the V4.14 reconciliation; its pinned manifest equals the recovered `legacy_models/nba_r3`; duplicate scorer launcher removed; real-evidence R3 tests added. One NBA development branch replaces both (draft PR #24; ChatGPT branch superseded, tag `superseded/nba-r3-recovery-69a56c2`).
- [x] 2026-11-28: unified daily NBA sheet: migration 0010 (R3 artifacts + effective artifact status `COMPLETE`, V3 registered SHADOW; no R4/R3 authority change); one pin-verifying launcher for R4/R3 in daily and workbook paths; R3 scored by default when it verifies (else BLOCKED with reason); primary EV push-aware via the frozen V3 push table, conditional EV kept; daily `fullmarket.csv`; golden fixture `tests/fixtures/nba_consolidated_20261128` (verified Nov 28 capture). Next: actual segment P&L (accounts import Nov 11+), Dunks & Threes capture, Adjusted Kelly validation, R3 keep-or-retire decision.
- [x] 2026-11-29: portable offline NBA package `NBA_SCORING_RUNTIME.zip` (`gambling/pipeline/nba_export.py`, runtime `nba_runtime.py`): frozen R4/R3/V3 bytes + pins, current history, NBA tests, pinned wheels, per-file SHA-256 manifest with source commit; manual quotes JSON or capture CSV in, standard full-market workbook out; verify/score/test commands; no databases, captures, account records or credentials. Runtime rows = daily golden full-market rows (1e-9). Wheels are Windows x64 / Python 3.11 only.
- [ ] Still missing: NCAABB V5 freeze parameters, NHL ML V3/PL V1/V15, Grand Salami release evidence. (NBA R3 recovered 2026-11-28; registry status migration pending.)

No model was refit, re-tiered or promoted; no wager authorization changed.

## NHL standalone betsheet continuation (2026-11-28)

- [x] Parse complete pasted Bovada main lines and optional six Grand Salami sides with exact market mapping, schedule match and source hashes.
- [x] Replay Nov 28 with frozen V11 and existing state inputs: 13 games, 84 contracts, 240 rows, 43 positive research rows; parity to archived outputs.
- [x] Render 18-sheet workbook with inline positive/all rows, baseline EV, actual/paper P&L and GS scope; ZIP/row/error-cell checks passed.
- [x] Commit one-command wrapper and regression tests independent of database migration.
- [ ] Confirm clean-checkout wrapper and CI tests; authenticated native capture, safe partial-market handling, original GS totals/spread validation, adjusted Kelly recovery and prospective monitoring remain pending.
- Database synchronization/migration is explicitly deferred to its separate workstream.

### NHL standalone acceptance and partial-slate intake

- [x] Initial PR 23 GitHub CI passed; execute exact committed wrapper in local CSV mode, byte-identical Nov 28 score ledger.
- [x] Optional partial-board mode: isolate complete games, retain blocked model slots and disable Grand Salami on missing coverage.
- [x] Replay fault-injected board: 198 native rows exactly matched, 42 blocked, 240 conserved; partial Excel renderer verification passed.
- [ ] Confirm updated CI and complete one-command Excel acceptance in target environment. Within-game partial markets, native live retrieval, model-specific calibration/GS and adjusted Kelly remain separate gates.
- SQLite integration remains deferred.

### NHL market-level independence

- [x] Prior partial-slate CI run 47 passed.
- [x] Audit Day-0 market dependencies; support independently complete ML/OU pairs and PL with required ML pair.
- [x] Fault-test 39 archived scenarios: 130 recovered model records with exact frozen probability, EV, Kelly, tier, baseline and historical P&L parity.
- [x] Integrated wrapper CSV acceptance: 198 native + 2 recovered + 40 blocked = 240 conserved; 35 positive research records.
- [ ] Confirm updated CI, validate V15 and Week 8 partial-market dependencies, native live quote capture and Excel end-to-end acceptance.
- SQLite integration remains deferred.

### NHL standalone Excel delivery isolation

- [x] CI runs 54 and 57 passed for challenger partial-market and public-feed intake changes.
- [x] Separate scoring receipt, pinned delivery manifest, bounded renderer retry and atomic publication; initial CI run 61 passed.
- [x] Verify 23 actual archived delivery inputs and all 240 derived rows; forced timeout preserved scoring acceptance.
- [x] Correct recovered-row audit count and cross-check normalized board digest; add regression.
- [ ] Verify current CI and real one-command Excel success in target runtime (notebook renderer still failed); live Bovada HTTP verification, automated Grand Salami, original GS/adjusted Kelly remain outstanding.
- SQLite integration deferred.

### Grand Salami capture automation

- [x] Prior NHL delivery CI run 66 passed.
- [x] Commit strict raw aggregate capture adapter using selected shared capture attempt, explicit official-time rule, six paired main sides, source checksum and freshness.
- [x] Add six synthetic regression tests, including actual shared parser placeholder round trip and full-slate gate.
- [ ] Confirm current CI; obtain real pre-tipoff raw aggregate response and certify actual source rule/schema (not available in current archive); retain pasted fallback.
- [ ] Recover original aggregate spread/total authority and test parity separately; no model promotion, SQLite integration deferred.

### Original Grand Salami authority recovery

- [x] Capture CI run 73 passed.
- [x] Recover original V14 ZIP and authority workbook; verify nested and standalone copies identical.
- [x] Reproduce all five original bucket statistics and October 10 probabilities; exact numerical parity on the documented method, not certified settlement.
- [x] Recompute V11 margin PMFs from 2,621 rows, reproduce November 4 aggregate-winner checkpoint within 6e-17; compare two archived totals slates with V15.
- [x] Commit original-method replay and four synthetic tests; explicitly flag impossible half-line pushes.
- [ ] Confirm current CI, locate original V13 paired training source and independent spread checkpoint, evaluate coherent-lattice totals challenger with chronological holdout and actual paired quote coverage. No promotion or database migration.

### Grand Salami coherent totals lattice research

- [x] Correct V14 central authority documentation gate; golden replay already passed.
- [x] Develop integer-split and parity-matched distributions separately; test on 728 season-forward slates and compare original V14 plus market-sum Poisson proxy. Zero impossible pushes in both corrected challengers, no proven advantage over proxy.
- [x] Commit distribution, reproduction driver and three synthetic invariants; archive comparison probabilities against V15 on two saved slates.
- [ ] Confirm current CI and committed driver acceptance. Recover matched historical V15 pregame prediction evidence and direct GS paired price history; review calibration before any integration/promotion. SQLite remains deferred.

### Grand Salami matched V15 clone research and original V13 source

- [x] CI run 85 passed.
- [x] Recover exact original October 27 rollout/V13 training source; verify all 2621 game IDs, bin PMF and November 4 checkpoint.
- [x] Recover historical V15 clone and reconcile 536 full slates/3911 games; 49 fully observed-input slates, no advantage over market-sum Poisson established.
- [x] Commit pinned matched-evaluation driver and evidence; no model change.
- [ ] Execute committed driver and current CI, recover exact historical V15 and original spread checkpoints; investigate strictly chronological recency weighting and genuine direct aggregate quote evidence. SQLite deferred.

### Betsheet implementation focus reset

- [x] CI run 88 passed; recover real archived Excel retry (18 worksheets; 240 rows; 37 positive; 34 blocked; 35 fields).
- [x] Independently verify all 10,010 primary-view cells; commit schema and cell parity gate and regression tests.
- [ ] Confirm integrated gate CI/real delivery; full one-command score + workbook acceptance; certify native timestamped Bovada and Grand Salami live feed; recover existing validated adjusted Kelly only; cross-assistant parity and final review.
- Model research (including recency/seasonal calibration/new challengers) and SQLite/account migration are separate workstreams and not blockers for the existing frozen compatibility output.

### NHL archived one-command acceptance

- [x] CI run 93 passed; verify eight exact Git source blobs and integrated output gate.
- [x] Full archived one-command run returned 0 in 33.79s, 240 rows/43 positives, 18 sheets, 10,220 cells; exact reference CSV.
- [x] Partial 240-row CSV exact; independent Excel retry returned 0 in 19.78s, 10,010 cells. Outer execution timeout interrupted initial render; durable attempt-start evidence added.
- [ ] Current CI, uninterrupted partial execution on target runtime, actual timestamped Bovada and aggregate capture acceptance; existing validated Adjusted Kelly recovery; cross-assistant parity and merge review. Model research and SQLite remain separate.


### Approved cross-sport interactive betsheet delivery (2026-11-29)

- [x] Document user-approved shared interactive presentation requirements in `docs/betsheets/shared-contract.md`.
- [ ] Implement and test filters, confirmed-new logic, sorting, null display and distinct-contract counts across sport views; preserve full exports and evidence labels.
- [ ] Verify independent Grand Salami paired market intake with absent unrelated spread, and integrated November 29 NHL replay/export parity. Native output is a reference, not integrated certification.

### NHL display runner integration (Plan B)

- [x] CI run 123 and actual November 29 reference display/workbook parity recorded.
- [x] Add manifest-verified display sidecar publication to NHL daily runner; add regression tests for immutable output, counts and checksum failure.
- [ ] Verify integration CI and complete/partial archived one-command display delivery; then certify live baseline and Bovada retrieval. Statistical research remains separate.

### NHL Plan B native replay and omitted spread intake

- [x] CI run 137 passed both integration regression jobs.
- [x] Fresh frozen November 29 native replay (427 historical games, 40 scored records, 8 positives, 12 PuckCast comparisons); all reference native fields match within numeric tolerance.
- [x] Patch strict and partial intake to accept omitted Grand Salami spread with complete ML/totals; add four regression tests.
- [ ] Confirm new CI; execute one-command wrapper including display JSON and Excel against replay reference; continue automated feed acceptance.

### NHL Plan B strict one-command acceptance

- [x] CI run 143 passed; eight exact executable Git blobs verified.
- [x] November 29 strict one-command replay returned 0 in 23.04s; 40 scored rows, 8 positives, 4 GS contracts, display JSON, 18-sheet Excel with 1,925 primary-view cells verified. Reference parity except expected provenance labels. Input DB hashes unchanged.
- [ ] Certify partial-run display delivery, automated PuckCast/Bovada/GS capture, independent schedule provenance, persistent data integration and cross-assistant acceptance. No calibration in Plan B.

### ChatGPT manual sportsbook intake scope (2026-11-29)

User decision: sportsbook lines are always pasted by the user when operating through ChatGPT, including NHL Grand Salami. Automated Bovada and Grand Salami retrieval are excluded from ChatGPT acceptance requirements and deferred to the standalone scoring application. Earlier live sportsbook capture milestones are superseded for this interface only; retain existing capture code and manual intake validation. Automated official schedules, completed results and external forecast baselines remain in scope. Continue partial-slate delivery acceptance, baseline ingestion, modeldata integration and reproducibility; no statistical calibration or model promotion.

### Plan B official schedule evidence integration

- [x] Add official NHL date-score capture and strict pregame normalization, preserved official IDs and raw digest; offline regression fixtures including UTC rollover and tampering.
- [x] Integrate exact raw/normalized evidence verification before daily scoring, pin raw schedule in delivery manifests, retain compatibility game IDs.
- [ ] Verify current CI and genuine official raw response acceptance; support later-day partial slates safely, then implement completed-results ingestion. Container direct NHL API attempt failed DNS; no live certification. Manual schedule fallback remains explicitly caller-attested.

### Plan B historical results orchestration

- [x] Official schedule CI 165 passed.
- [x] Reuse frozen V11 sync_state.py through a staged, read-only-source SQLite backup, explicit date range, exclusive cutoff and per-day evidence; reject pending dates and failed imports before publication. Add five orchestration tests.
- [ ] Confirm CI and actual archive integration; verify live official response coverage, daily-run integration and persistent modeldata handoff. No automated sportsbook retrieval or calibration.


Verification follow-up: full `python -m unittest discover -s tests -v` completed 174 tests in 92.784 seconds, OK (skipped=1). NHL targeted suite: 71 passed. `python -m gambling audit` reported integrity ok and zero foreign-key errors; `python -m gambling replay --date 2026-11-11` completed. Publication fix synchronized to PR #23 at d7c3839a39e8c7afee334ba5c30ef3be980287b6. New remote CI remains unverified; no merge or live API certification claimed.


### Official API certification runner (2026-12-01)

CI run 197 passed the Windows-publication fix on the GitHub Linux runner. Added a separate official-schedule certification workflow for PRs changing its workflow file and manual dispatch. It fetches tomorrow's Central-date official schedule, saves raw bytes, retrieval time, URL, hash and a terminal receipt even on normalization failure; successful capture must pass the existing strict normalizer and raw-evidence verifier. Artifacts are retained for 30 days. No sportsbook retrieval, private state, model change or claim of completed-results coverage. Actual network acceptance remains pending execution.


Certification execution: standard CI run 198 passed. Official capture run 2 (46694816995) reached api-web.nhle.com from GitHub Actions but received HTTP 403 Forbidden for /v1/score/2026-12-02. Terminal BLOCKED receipt retained in artifact nhl-official-schedule-evidence (ID 15513181768; artifact digest sha256:926154dfbdfee6286422f11564400a77b95ac78e1ac11dc7e55c80fa2c4eae12). No successful raw game response or schedule certification. Local DNS and remote HTTP rejection are separate observed failures. No authentication or access-control workaround attempted. Existing manual schedule fallback remains caller-attested.


Official API certification resolved (2026-12-01): browser-compatible request headers (User-Agent, Accept application/json, NHL referer) allow GitHub Actions to fetch the official NHL score endpoint. Certification run 6 (workflow 46752448614) successfully fetched and normalized the next Central-date slate, verified raw response against normalized schedule, and uploaded raw JSON, normalized schedule and receipt as artifact 15543491006 (3578 bytes; digest sha256:fa5e65bcefe649f332bb7346e05b10f763106706d8780114ce835aec819e3e22; retained through 2026-12-31). Standard CI run 205 also passed. The endpoint is now certified for schedule capture under this request contract; completed-results coverage and integration into daily scoring remain separate gates. No sportsbook, model, account, or authorization changes.


PuckCast automated capture adapter (2026-12-01): `gambling.betsheets.nhl.puckcast` calls the documented PuckAPI `POST https://mcp.puckapi.com/v1/get_predictions` endpoint using `PUCKAPI_KEY` supplied at runtime. It retains raw response, normalized predictions and a redacted provenance receipt (endpoint, response URL, HTTP status, request/capture times, raw SHA-256, generated time, model version and row count). Validation rejects missing metadata, future or timezone-less timestamps, duplicates, invalid probabilities/grades and count mismatches. It does not alter frozen V11 scoring or automatically promote PuckCast values. Four synthetic tests pass; live capture requires a user-provided API key and remains unexecuted.


### PuckCast live capture diagnostic — 2026-12-02

The repository secret is available to GitHub Actions: the credential-check step passed in runs 4–6. The documented REST request reached PuckAPI, but the returned JSON did not contain the required `games` array, so validation correctly blocked publication. The adapter now preserves the raw response and writes a redacted `BLOCKED_VALIDATION` receipt even on schema failure. Run 6 artifact `nhl-puckcast-certification-46795149617` was uploaded (digest `sha256:bcadaaa54000a873c4053d5c1f06298090ba224eb0f3c4a5370d1ab340ea46d1`). Live forecast certification remains blocked pending interpretation/resolution of the provider response; no forecast values were ingested or promoted.


### PuckCast live capture certified (2026-12-02)

GitHub Actions run 9 (46796168397) successfully captured the live forecast after the adapter accepted the provider's `data` envelope. HTTP 200 response, model version `v2.0`, generated timestamp `2026-12-01T19:17:25.631683Z`, and 9 normalized games were recorded. Raw response SHA-256: `25cff07228b5de44b6f5bcfdf6b0ec3db7cebef09e71778314cdfc622315a6e8`. The redacted receipt and raw/normalized evidence were uploaded. Run 10 (46796183620) independently passed the same capture and adapter test suite. Standard Verify run 224 and official API certification run 21 also passed. PuckCast forecast ingestion is now certified at the capture/provenance boundary; downstream modeldata integration remains a separate approved task. No frozen model, tier, wager authorization, or account data changed.


### Plan B operational release boundary (2026-12-03)

The user approved treating Plan B as the operational NHL betsheet release. PuckCast capture/provenance and official NHL schedule capture are certified; the verification workflow now runs on pushes to `feature/nhl-pasted-betsheet` so partial-slate scoring, delivery, and frozen-regression tests are re-executed on the operational branch. Authoritative modeldata migration, automated completed-results ingestion, and cross-assistant replay are explicitly deferred follow-up work and do not block the manual daily betsheet. No model, tier, authorization, or account-boundary changes are permitted in this release.


### NHL modeldata follow-up — PuckCast evidence ledger (2026-12-03)

Follow-up PR #35 adds migration `0011_external_forecast_evidence.sql` and `gambling.db.puckcast.import_capture`. A successful, checksum-validated PuckCast capture is stored in append-only `external_forecast_captures` and `external_forecast_rows` tables. The importer is idempotent, rejects blocked or tampered captures, and deliberately does not write `model_scores`, release authority, wager records, or the separate actual-account database. This is provenance/modeldata integration only; it does not promote PuckCast or change frozen V11 scoring.


### NHL completed-results follow-up — official score evidence (2026-12-03)

Follow-up branch `feature/nhl-completed-results` adds strict normalization and provenance-backed import for completed NHL score API responses. Only `FINAL`/`OFF` games with valid IDs, teams, timestamps, and integer scores are accepted. Capture and row evidence is stored append-only in `official_result_captures` and `official_result_rows`; duplicate replay is idempotent, tampered evidence is rejected, and frozen scoring/history inputs are not overwritten.
## Model-input store (SQLite) — 2026-11-25

MySQL/Azure dropped by user decision ("we are using sqlite in the project").

- [x] M0: migration `0006_model_data` in `gambling/db/migrations`, applied by the existing migrator into `data/gambling.sqlite`. `md_*` tables reuse `model_releases` (no second registry), link runs to `capture_batches` / `quote_cohorts` / `model_scores`, carry `game_key` on rows. Importer for CSV/CSV.gz/Parquet/JSON/blob, time-safe retrieval, run pins, account/wager column guard, snapshot with SHA-256, CLI. All five golden fixtures replay identically from inputs materialized from a copy of the history database; the 19 pre-existing tables are byte-for-byte unchanged (`docs/model-data/README.md`).
- [x] Growing masters: `ncaabb/master` (base FULL + APPEND chain keyed by `game_id`, `produced_by_run`, supersede-by-key, as-of reads); the master stays in the live database per user decision. `append_run_to_master` (NCAABB adapter) appends a run's pregame inputs keyed by ESPN `game_id`; verified on the real master (29,008 + 13; rerun appends 0). It runs automatically once a daily NCAABB pipeline exists.
- [x] M1a: 0006 + master + golden import verified on a copy of the real `data/gambling.sqlite` (SHA-256 `ef84f3a0…`; 32 / 10,158 / 10,173); 18 existing tables unchanged; 5/5 PASSED (`docs/model-data/M1-verification-2026-11-25.md`).
- [x] M1b: live SQLite file migrated and NBA history master imported after a verified offline backup (December 3; see `docs/model-data/NBA-live-integration-2026-12-03.md`).
- [ ] M2: read-only import of capture history, ESPN finals and recovered feature inputs, keyed by `game_key`.
- [ ] M3: dual-run period: frozen outputs remain authoritative.
- [ ] M4: independent validation and recorded authority decision.

## NFL R2 shared-store integration (2026-11-28, draft)

- [x] Stage checksum-pinned NFL R2 candidate importer against the existing migration 0006 Store, with two RESEARCH run pins, STAGED dataset versions, transactional reconciliation and no authority changes.
- [x] Add regression tests for import, duplicate handling, materialization, bad checksum and rollback.
- [x] Execute four NFL importer tests from 32 hash-verified repository files; import actual R2 in a disposable migrated database, reconcile duplicates, and replay both slates from materialized inputs (276/276 scoring rows match).
- [ ] Validate on a verified populated history database copy and execute repository-wide tests/CI.
- [ ] Merge reviewed shared-store and NFL workstreams; integrate normalized live quotes and shared scoring output. Do not certify the candidate as production authority before all remaining gates pass.

## Cross-sport dataset synchronization (2026-11-28)

- [x] Verify existing architecture: SQLite, no configured MySQL target identified; account data separate.
- [x] Stage all 19 omitted research tables (35,638 typed records) from pinned rolling archive in populated SQLite copy; exact value checks, duplicate import, existing table preservation and integrity passed.
- [ ] Inventory and reconcile authoritative master/version coverage for every sport, including current external files, against the actual working database; document missing and conflicting inputs.
- [ ] Run reviewed imports on a backed-up local working database, verify checksums and refresh consistent private backups after each successful import. No release promotion; no public account data.
- [ ] Continue NFL capture bridge tests and production feature freshness certification; keep research rows outside authorized model_scores.

## NHL V11 source bridge (2026-11-28; draft)

- [x] Verify original V11 archive and 161 member hashes; match existing Day-0 scorer pin.
- [x] Add explicit private archive verifier, eight-model source import and shared-store readback, saved-board runner and public-safe regression tests on a dependent feature branch.
- [x] Independently replay Nov 23 with equivalent local staging: 126 individual rows exact, two Grand Salami rows, exit 0.
- [ ] Establish verified private remote artifact locator and import actual shared modeldata DB.
- [ ] Execute committed bridge tests and clean-clone parity; reconcile release IDs, shared chronology and accounts schema, all-row output contract and cross-assistant execution.
- [ ] Review/merge only after prerequisites and checks pass; no model promotion or live certification.

### NHL V11 continuation

- [x] Execute seven original bridge tests and five new runtime tests using Git-blob-verified local files.
- [x] Exercise content-addressed import/readback on a temporary SQLite source-table excerpt: 33 pinned runtime assets, repeat import no-op.
- [x] Remove full archive dependency from daily saved-board execution after registration; reconstruct only four needed nested members, exclude ledger rows.
- [x] Reproduce Nov 23 (126 individual + 2 GS) and Nov 24 (18 individual, PuckCast) from store-only runtime with zero frozen numerical differences.
- [ ] Full shared migrator regression and GitHub checks; actual operational DB import.
- [ ] Shared current-game chronology, forecast settlement and accounts-schema adapters; private archive backup accessible to both assistants; clean-checkout and cross-assistant validation.

### NHL research state compatibility checkpoint

- [x] Correct shared contract documentation gate.
- [x] CI confirmed all 13 V11 bridge/runtime tests including full-migrator registration; modeldata and golden-replay jobs passed.
- [x] Register and materialize explicit parent-linked NHL research state in the existing source store; repeat and row reconciliation checks.
- [x] Replay Nov 23 from derived state and store-only runtime (128 rows; identical scores and segment P&L).
- [x] Reconcile private test chronology to 414 games and paper history to 179 saved signals, preserve prior provenance.
- [x] Commit six state checkpoint regression tests; align legacy parity CI with pinned Python 3.13 after Python 3.11 last-bit failures (do not change fixtures).
- [ ] Confirm full CI at updated head; import actual shared operational DB and publish/reconcile release IDs.
- [ ] Implement normalized shared results and forecast data contracts, account-schema adapter, and cross-assistant parity. Keep draft until verified.

### Cross-sport authoritative dataset synchronization (2026-11-28)

- [x] Verify latest NHL PR #21 CI run 40 passed; no operational DB write.
- [x] Inventory current candidate source packages across all five sports and separate account sources; record blocked raw-byte access.
- [x] Verify 43 NFL research archive hashes; register two selected source CSVs in a temporary copy of the NHL source store (70,718 and 1,329 rows), verify byte readback and idempotence.
- [x] Commit explicit manifest-based atomic staged import/reconciliation command, NFL source pins and synthetic full-migrator tests.
- [ ] Confirm staged-import CI; run against backed-up actual shared local database. Complete reviewed imports for missing NBA, NCAABB, NCAAFB and rolling history sources.
- [ ] Profile/import/cleanse actual account exports in separate accounts DB; reconcile source coverage before integrating the NHL P&L adapter.
- [ ] Wire daily incremental updates for all five sports, verify parity, review and merge. No automatic promotion.

- [x] (2026-12-07) Search the full mounted workspace, Library, Shared with me, Google Drive and Gmail for current modeldata/accounts SQLite bytes and matching receipts. The workspace had no SQLite DB. The December 6 import receipt identifies the current PC database and verified backup, but both files remain outside this environment. A separate rolling archive passed CRC and embedded SQLite integrity checks and was not imported or substituted for the working DB. No account write occurred. See docs/model-data/dataset-sync-inventory-2026-11-28.md.
- [ ] Reconcile reviewed sources against a current consistent `data/gambling.sqlite` snapshot. The December 6 NCAABB import receipt identifies the PC database and pre-import backup. Access to either SQLite file is still pending.

## NCAABB November 28 research betsheet replay

- [x] Recover V5 freeze parameters and execute historical research scorer (private transfer archive; local installation and live scorer invocation remain pending).
- [x] Reproduce features, V4/V5 forecasts, T-Rank ML and all-contract workbook from clean directory; 680 EV checks, 24,155 worksheet cells matched, zero authorized rows.
- [x] Commit replay orchestrator, historical tier enrichment, XML validator and replay report under `scripts/research/ncaabb/` and `docs/research/implementations/`.
- [ ] Run repository CI and independent replay on developer machine with the verified private handoff archive and pinned dependencies. Research fixture only; not generalized daily scoring. Quote times, exact actual segment P&L and V5 Adjusted Kelly remain unavailable. Database integration is a separate plan. No promotion.

## NCAABB daily shadow adapter — 2026-11-28

- [x] Output mapping and 16 synthetic unit tests committed; user-supplied Claude Code log reports 16/16 PASS in 0.002 s at `9c4a42c` in detached `origin/sport/ncaabb` worktree (PR #13).
- [x] Strengthen invalid odds, missing lines and scoring timestamp gates; run expanded tests (25/25 focused operational tests passed; merged PR #34).
- [ ] Install checksum-verified private freeze artifacts, replay historical outputs through application adapter with explicit timing limitations, integrate scorer invocation and run full suite. No V5 authorization or database changes.

## NCAABB operational betsheet workflow — 2026-12-02

- [x] Synchronize the manual Bovada parser, cash-manifest validator, pregame gate, same-date replay/export interfaces, workflow documentation, acceptance record, and focused regression tests into `sport/ncaabb` (merged PR #33).
- [x] Verify the synchronized operational suite: 21/21 focused tests passed; NCAABB repository checks 5/5 passed; Python compilation passed.
- [x] Verify the existing December 1 research workbook: 51 games, 612 contract rows, V4/V5 research outputs, T-Rank baseline, cash attribution, and provenance limitations retained.
- [ ] Refresh newer ledger/provenance evidence, fresh-date feature acquisition, and T-Rank capture freshness before any live-use claim.
- [ ] Do not promote V5, authorize wagers, or treat quote timing as verified.

## NCAABB input-gate hardening — 2026-12-02

- [x] Reject empty parsed boards and invalid tip dates.
- [x] Validate required start timestamps and optional scoring timestamps as ISO-8601 values.
- [x] Add missing-total-price and timestamp regression cases; focused operational suite now passes 25/25.
- [ ] Fresh-date feature acquisition and quote-time verification remain open; this hardening does not authorize production wagering.
NBA Plan A retains 33 milestones. The manual runtime now preserves ambiguous Clippers quotes as blocked while continuing to score the other games. Reconciliation of the split historical identity remains open.

Environment setup: `environments.txt` installs the active research package, pinned model scorer stack and optional Parquet input. `uv.lock` and the README document a reproducible uv workflow; the archived v1 Streamlit requirements remain isolated because their pandas/numpy pins conflict with the current scorer. This changes packaging only, not the 33 NBA milestones or model authorization.

Environment verification (2026-12-02, Python 3.12.7, uv 0.10.8): `uv lock`, `uv sync --locked --all-extras --python C:\ProgramData\anaconda3\python.exe`, `uv pip check --python .venv\Scripts\python.exe`, `uv pip install --python .venv\Scripts\python.exe --dry-run --offline -r environments.txt`, and `uv lock --check` passed. `python -m unittest discover -s tests -v` passed 297 tests with 4 expected skips after setting `TEMP`/`TMP` to a workspace path without `#` (the first run had 31 SQLite URI errors caused by Codex's temporary-folder name). Frozen archive audit passed integrity with zero foreign-key errors; November 11 replay retained 41 games, 269 Pass, 11 production-qualified and 9 research-positive rows. This packaging change does not alter historical score, EV, tier or actual cash P&L.

2026-12-02 historical reconciliation advance: on an isolated copy of the results/modeldata store, the existing ESPN collector captured the December 1 NBA scoreboard (8 events, 8 finals, 0 conflicts; URL `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261201`, retrieval `2026-12-02T15:59:52.081101+00:00`, raw SHA-256 `fecf70a1…`). The existing history builder appended eight distinct finals to the verified November 30 modeldata export: 10,535 rows through December 1, SHA-256 `8c94901a…`. Modeldata version 4 is published with explicit postgame availability and reproduces the derived CSV byte-for-byte; preliminary version 3 without availability was retracted through an append-only status event. At the original December 1 09:32 CT cutoff, this modeldata store returns no later version. The original morning replay and frozen evidence were not changed. Split Clippers history still blocks that matchup, so no milestone or model authorization is promoted; Plan A remains 24/33.

Reconciliation verification: ESPN response SHA-256 `fecf70a153cacf77ea91a1eb2ed3a0e56b3692de965019d644377fee89b260cb`; November 30 input SHA-256 `e061df1161e00d98dd81230c65a208f8549c71efcccb4b8c3648636fa0ccf161`; eight-row modeldata delta SHA-256 `b91dfc1496e29fc973a5300f3b8468521e3c5d373fbc80c13e3c476c78459fb9`; derived history and modeldata master SHA-256 `8c94901ac352a6e51b24c068ecce211b1d3dac9d25b83ce7fc8cc77f7438dd95`. `python -m unittest discover -s tests -v` passed 299 tests (four skips) with workspace `TEMP`/`TMP`; `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` retained 41 games, 269 Pass, 11 production-qualified and nine research-positive rows.

2026-12-03 historical reconciliation advance: the existing ESPN collector, on a new isolated copy of the results/modeldata store, captured the December 2 NBA scoreboard (11 events, 11 finals, 0 conflicts; URL `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261202`; retrieval `2026-12-04T04:00:58.483388+00:00`; raw SHA-256 `7057f28aaf88860e1be7ad7e7940eff2efc679141da23738c631e5d5368385ee`). The existing history builder appended 11 distinct finals to the December 1 history: 10,546 rows through December 2, SHA-256 `7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`. Published modeldata version 5 stores only those 11 new rows, verifies losslessly, and exports a byte-identical master. At the December 3 16:20 UTC cutoff, version 4 remains selected (10,535 rows); after import, version 5 supplies 10,546. This is postgame history only, with no original December 1 or December 2 pregame score altered. Split Clippers identity and missing outside/account sources remain; Plan A stays 24/33. Validation: modeldata tests 28/28, ESPN results tests 11/11, NBA runtime tests 22/22 (one expected skip); modeldata version 5 lossless verification passed; derived and materialized master hashes match. No model P/EV/tier or real cash P&L changed.

2026-12-03 live SQLite integration: after a verified external SQLite backup and a copy-first proof, the existing modeldata importer published four NBA history versions into the user's local `data/gambling.sqlite`, through December 2 (10,546 rows, materialized SHA-256 `7291f54d…`). Migration 0010 applied without changing R4/R3 wagering roles. The live ESPN pipeline also added 41 November 28–December 2 NBA finals, zero conflicts. A fresh live-derived CSV differs from the earlier modeldata master only in 41 ESPN capture `source` identifiers; all 10,546 games, scores and model fields agree. Observed score, quote, batch, cohort and wager-link row hashes were unchanged by modeldata import. Full backup, source, timestamp and verification detail: `docs/model-data/NBA-live-integration-2026-12-03.md`. This advances existing historical/modeldata integration; split Clippers identity and remaining sources keep Plan A at 24/33.

2026-12-03 outside-forecast source audit: the official Dunks & Threes page listed December 4 games but exposed blank public upcoming `Win Prob.` and `pScore` fields; its game page states that boxscore predictions require a premium subscription. No time-aligned probability artifact was available. “Hoops” remains provider-ambiguous: local files have no capture or designated URL, and unrelated search results cannot be adopted under that label. The Forecast Card remains separately named research. No outside EV was fabricated; Dunks & Threes and Hoops milestones remain unfinished. Evidence: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-04 historical reconciliation advance: the existing ESPN collector fetched the December 3 NBA scoreboard (3 events, 3 finals recorded, 0 conflicts; retrieval `2026-12-04T06:07:50.488773+00:00`; raw SHA-256 `3b7f9f52f9753903d838ddba439b5cabdfaf4bad1f1ac24c179bebdfe53daa69`). The unchanged history builder appended the Washington–Miami, Cleveland–Chicago, and Utah–Portland finals to the December 2 history, producing 3 new rows through December 3 with output SHA-256 `2c3c1cc18468cd5895c66e28631ea973ba85f34ba0fe0d95c19b3b7ea6d86`. No unknown teams or duplicates were reported, and `python -m gambling results conflicts` returned no conflicts. This is postgame history for future cutoffs only; no December 1/2 point-in-time scoring, model P/EV/tier, quote, or cash P&L changed. Evidence: `docs/reconciliation/2026-12-04-historical-reconciliation.md`. Plan A remains 24/33 because the outside-forecast, strict tiered cash, and final operational certification milestones remain open.

2026-12-03 strict NBA cash attribution correction: the account cleanser records documented exact links as `PREBET_EXACT_CONTRACT_AND_PRICE`, but the workbook reader accepted only grades beginning `EXACT`. A regression using the real grade failed before the filter fix and passes after it. The reader now accepts that exact grade and legacy `EXACT`, while price-moved, missing-tier, ambiguous and post-bet score links stay excluded. A second golden case reproduced SQLite nearest-millisecond rounding of timestamps from the same linked capture; the reader now compares their common recorded millisecond and verifies the UTC second. On the actual accounts run 5, both NBA exact pre-bet wagers have NULL original frozen tier; the strict release/market/tier result remains empty. The two market-only wagers total -$110 and are not promoted to model cash P&L. No frozen model probability, EV, tier, or real ledger amount changed. Verification: the 299-test suite passed (four expected skips) after the exact-grade fix; after the timestamp refinement, all 17 full-market tests and 22 NBA runtime tests passed (one expected skip).

2026-12-03 open-exposure point-in-time correction: the workbook had used each ticket's latest `OPEN` flag for an older board. The December 1 09:32 CT replay consequently showed two tickets and $6 risk that were actually placed at 15:42 CT that day. Exposure now uses recorded placement/settlement times within a complete export coverage window. The morning board has zero open NBA tickets and $0 risk; December 2–3 boards remain `UNKNOWN_COVERAGE` because the account export ends December 1 at 20:06 CT. Missing potentially open placement times return `UNKNOWN_TICKET_TIME`. The user confirmed the separate recorded wager-tier requirement; the two exact-linked, tier-missing wagers' −$110 remains market-only cash evidence. Plan A remains 24/33.

Exposure verification: 39 NBA full-market/runtime tests passed (one expected skip), including a golden case where a now-settled ticket was open at the cutoff and a currently open ticket was placed later. The December 1 retrospective workbook `NBA_BETSHEET_2026-12-01_20261204T043454.xlsx` (SHA-256 `d3fad05b33fe24910e30ab3da74bee7d9849a112dcbea5d28bbe39c722ca148c`) uses the original supplied board and the Nov 30 history SHA-256 `e061df11…`. All 85 scoring rows retained the same Game, market, price, EV, tier, and production qualification as the preceding replay; only run metadata changed.

December 1 recheck record: `docs/reconciliation/2026-12-01-betsheet-recheck.md` preserves the 09:32 CT point-in-time boundary, the unavailable original workbook caveat, the user-supplied baseline signals, the corrected $0 morning exposure, and the separate Clippers identity-repair research replay. No post-cutoff result or outside forecast was substituted into the original morning score.

The December 1 comparison validated the manual-runtime change with the recovered 9:32 a.m. Central board. The existing ESPN collector recorded 22 finals for November 28–30 with no conflicts, and the local modeldata store verified both history versions losslessly. The direct CSV and modeldata export produced the same 85 scoring rows. Seven games scored, and all 48 prices remained visible, including the six blocked Clippers prices. This replay has no December 1 finals and no later baseline forecasts.

Verification: `python -m gambling audit` passed SQLite integrity and foreign-key checks. `python -m gambling replay --date 2026-11-11` reproduced 41 games with 269 Pass, 11 production-qualified and nine research-positive rows. The account attribution fixture now closes both SQLite handles before Windows removes the temporary files. The historical cash ledger, forecast feeds, and open exposure still need source coverage for operational certification.

The manual runtime can now attach reconciled historical USD P&L from a separate accounts database. It filters by settlement time at the earliest supplied quote, and reuses strict scoring links for release and tier attribution. The Nov 24–Dec 1 export was imported as accounts run 2 and DQ cleanse run 5 passed all hard gates. For the Dec 1 09:32 CT retrospective, strict attribution still has two market aggregates (Spread −$20, Total −$90) and no verified release/market/tier groups; point-in-time open exposure is covered at zero NBA tickets and $0 risk (corrected above). This is actual account evidence, not hypothetical quote settlement.

The updated workbook is `NBA_BETSHEET_2026-12-01_20261202T022936.xlsx` (SHA-256 `9ddadb0b7b54ea8cbdbf3b3b7b238b743774106c26d784a5736e4cb0fb7bd0ad`). It was scored explicitly offline against the verified history snapshot through Nov 30 because the live ESPN refresh was blocked by network/DNS failure; no Dec 1 result or later forecast was substituted. The run manifest records accounts run 5, `STRICT_PREBET_LINKS`, `OFFLINE_SNAPSHOT`, and `PROVISIONAL` verification.

The NBA cash-attribution cutoff and manual workbook regressions passed with `python -m unittest discover -s tests -p 'test_nba*.py' -k exact_prebet_cash -k split_clippers_blocks_only_affected_quotes -v` (2 passed). GitHub Actions run 46695261235 passed all four checks on the prior mixed-board fix.

The manual NBA workbook now reads open-ticket exposure from the separate account ledger when the export coverage reaches the quote time. It reports ticket count and risk only for covered windows and keeps exposure `UNKNOWN_COVERAGE` when the account export ends earlier.

The repository manual NBA command requires a history mode. Operational scoring checks ESPN from the last model history date through the day before the slate and blocks on discrepancies or unresolved results. Offline replay is explicit and the portable package remains offline by default.

The ESPN collector suite passed 11 tests and the two focused manual runtime regressions passed. An ESPN-backed December 1 replay retrieved seven November 30 finals and confirmed the modeldata export matched all of them. The replay had 85 scored rows and zero production qualifiers. The check used an isolated results database and stopped at November 30.

Branch validation after the exposure change: `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` reproduced the frozen 41-game result; NBA runtime/full-market regressions passed (6 tests); and modeldata store coverage passed (24 tests). The complete suite remains subject to the existing Windows temporary SQLite-handle behavior; no assertion failure was observed in the changed areas.

2026-12-04 NBA modeldata advance: after a verified off-repo SQLite backup and a copy-first proof, the existing append importer published the three reconciled December 3 ESPN finals as version 5 of the live NBA history master. All 10,546 earlier rows matched exactly; the new 10,549-row master is byte-identical to the independently derived history (SHA-256 `2c3c1cc1…`). Five versions verify losslessly, integrity/foreign keys pass, and observed score/quote/cohort/link tables are unchanged. The version was created after the December 4 board's quote time, so as-of retrieval for that board still selects 10,546 rows; its separately refreshed pregame ESPN history remains the correct point-in-time scoring input. The full suite passed 299 tests (four expected skips), audit passed, and the November 11 frozen replay retained its prior counts. See `docs/model-data/NBA-live-dec03-append-2026-12-04.md`. This advances the existing history/modeldata task without changing the frozen 24/33 Plan A certification or any model/cash output.

2026-12-05 NBA finals and manual-board rescore: official ESPN recorded Philadelphia 98–Atlanta 107 and San Antonio 129–Dallas 122, with two new finals and zero conflicts. A verified off-repo backup and copy-first proof preceded publishing the two-row December 4 modeldata append; the 10,551-row live master verifies losslessly (SHA-256 `545573c5…`). The saved December 5 manual lines were scored against separate pre- and post-December 4 histories. Both have the same two positive model rows on Detroit +4.5 −110 (R4 B qualified by frozen rule; R3 B research-only), EV +4.2146145%, with no tier or positive-EV change. The post-final forecast uses older saved prices and is research comparison only, not a current quote. Dunks & Threes and Hoops EV, actual model-tier cash P&L, and open exposure remain unavailable. Sequential focused tests passed after a disk-space failure in the first parallel attempt: modeldata 28, ESPN results 11, NBA runtime 22 (one expected skip). Audit and frozen November 11 replay passed. Evidence and point-in-time caveats: `docs/reconciliation/2026-12-05-dec04-finals-dec05-rescore.md`. Plan A remains 24/33.

2026-12-06 NBA results and modeldata advance: an approved network request restored access to the existing ESPN collector for this run. Boston 117–Detroit 103 and Memphis 102–Portland 88 matched the separately captured Basketball-Reference schedule. The two December 5 finals were published as live modeldata version 7 after copy-first verification. The 10,553-row master verifies losslessly, with zero result conflicts, and the December 5 as-of check still returns the earlier version. The December 6 Dunks & Threes capture had no public forecast values for its seven games. See `docs/reconciliation/2026-12-06-dec05-finals.md`. Plan A remains 24/33.

2026-12-06 Bovada source recheck: the November 24–December 1 export attached in the Gambling P&L project matches the source already stored in the separate accounts database byte for byte. All 32 stored files across 11 export records passed SHA checks; the original pages and run log were recovered from the database and the existing profile verified seven complete runs, 2,716 unique transactions, no changed transaction versions, and an unbroken USD balance chain. Accounts cleanse run 5 passed all 20 data gates. The Dec 1 09:32 CT cutoff has covered zero open tickets/$0 risk. The raw NBA ledger through that cutoff is −$454.12 across 123 settled tickets; this is actual market-level cash and not model attribution. The two exact-linked wagers remain −$110 at market level only because the wager records have no original tier. Dunks & Threes postgame values are visible after finals, but are not substituted for timestamped pregame forecasts; the Dec 6 pregame capture has null forecast fields. Hoops remains unidentified. Evidence: `docs/reconciliation/2026-12-06-account-source-recheck.md`. Plan A remains 24/33.

2026-12-06 outside-forecast source follow-up: Dunks & Threes' official methodology confirms game predictions include projected score, margin, and home win probability, with more frequent updates within 30 minutes of tip. It documents a paid API subscription; the terms permit personal/internal analysis with restrictions and require separate written authorization for certain commercial betting-decision uses. The blank public Dec 6 capture is therefore a time/access limitation, not proof that D&T has no forecasts. The viable next route is a user-authorized pre-tip capture with its own timestamp and hash, using the existing probability-file adapter; no credential or subscription was available in this workspace. “Hoops” remains provider-ambiguous, and no alternate product is relabeled. See `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`. No forecasts or EVs were fabricated; Plan A stays 24/33.

2026-12-06 live outside-source recheck: at 17:19Z, Dunks & Threes still had blank Dec. 6 win-probability/projected-score cells; a raw HTTP request at 17:22Z returned 403. HoopModel is a possible but unconfirmed match for the ambiguous “Hoops” label. Its public track record says forecasts are logged before tip, but the 17:22Z page capture had only Dec. 5 rows and no exact forecast timestamp. No source was substituted or marked complete. Evidence and captured page hash are recorded in `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`; Plan A remains 24/33.

2026-12-06 manual application replay: the existing runtime scored the user-entered Dec. 6 board against the Dec. 5 frozen history, producing 73 rows with zero native-tier mismatches; six matchups scored and the Clippers matchup remained blocked by the known split history. Four positive-EV rows and one R4 production qualifier were returned under unchanged releases. This was an offline, provisional replay, not live-refresh acceptance: account coverage ends Dec. 1 and open exposure is unknown. Reproducibility and output hashes are in `docs/reconciliation/2026-12-06-manual-runtime-replay.md`; Plan A remains 24/33.

2026-12-06 outside forecast source capture: a direct HTTP 200 capture of The Forecast Card's public Dec. 6 NBA page contains all seven games' team win probabilities and projected scores/totals. The page records its model update at 15:07:38Z, before the manual board's 16:56:52Z quote cutoff; raw response SHA-256 is `237e58e19159ee5b66528cf71fe5077f8d10513ac0c7d905b7758cfb299080f2`. This is a viable separately named research comparator for moneyline probabilities only; it is not Dunks & Threes or the unidentified “Hoops” provider, and its score projections do not define spread/total outcome distributions. No EV was inserted in the certified workbook, no source labels were substituted, and no model authorization changed. A separate 14-row moneyline-only research CSV recorded five positive source-comparison EV values; they are uncertified and use manual quote prices with no raw bookmaker response/quote IDs (details and hash in the source audit). Raw page/headers remain in ignored local `outputs/`; details: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`. Verification: `python -m unittest discover -s tests -v` passed 299 tests (4 expected skips) with `TEMP`/`TMP` redirected to the workspace because the default temp path contains `#`; `python -m gambling audit` passed integrity and foreign-key checks; `python -m gambling replay --date 2026-11-11` reproduced 41 games (269 Pass, 11 production-qualified, 9 research-positive); `git diff --check` passed. Plan A stays 24/33. The user-linked Basketball-Reference season page was fetched at 18:01:48Z (HTTP 200, SHA-256 `9b3b6b3b51de958cca697389863c52e710dcbadfae6194c5dfa0b1204943a93a`) but contained only October 20–31 rows; the month-specific December schedule is the page that independently matched all 26 Dec. 1–5 games. ESPN remains primary because current records are ESPN-keyed; BRef is the independent score validator. See `docs/reconciliation/2026-12-06-dec05-finals.md`.

2026-12-06 NBA alternate results-source advance: added an explicit `--basketball-reference` manual-runtime path (runtime ID `/2`) alongside the unchanged ESPN `--results-db` path. The adapter fetches complete month-specific schedules, archives raw HTML with URL/retrieval-time/hash/byte-count provenance in the new run, requires every final through slate−1 and exact last-history-day matchup/score agreement, and writes BRef-keyed additions only into a new run-local history. It never writes BRef IDs into ESPN SQLite or modeldata records and does not rewrite frozen history. Tested the actual archived December page against history through Dec. 2: 11/11 overlap games matched, 11 rows were already present, seven Dec. 3–5 finals were appended, no unknown teams remained, and one Clippers spelling was normalized only in the derived append while the split is still reported. No user board was rescored and no model P/EV/tier, authorization, or real cash P&L changed. New parser/runtime tests passed; the repository suite completed with exit 0 (305 tests discovered), six focused BRef tests then passed against the final parser/runtime version, `python -m gambling audit` passed (integrity ok, zero foreign-key errors), `python -m gambling replay --date 2026-11-11` retained 41 games (269 Pass, 11 production-qualified, 9 research-positive), and `git diff --check` passed. The BRef route does not resolve the unavailable current Dunks & Threes/identified Hoops captures, newer account coverage, original wager-tier gaps, or split-team review. Plan A remains 24/33; no milestone is being reclassified as complete.

2026-12-06 expanded outside-source search: the official Dunks & Threes Dec. 7 public page was checked at 22:33:52Z; all four upcoming games still had blank win-probability, projected-score, and update-time fields. A mixed-date search snippet was rejected after the direct page showed its Miami values belonged to the Dec. 3 final. Connected ChatGPT Gambling project threads, the latest Gambling P&L attachment, and Drive Gambling/Data folders yielded no named Hoops provider, newer account export, or pregame forecast file. HoopModel remains unconfirmed and showed only Dec. 4 predictions without per-forecast timestamps; the already captured Forecast Card is a separately named Dec. 6, moneyline-only research route. No EVs were added, no provider was relabeled, and Plan A remains 24/33. Detailed search scope and source links are recorded in `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-06 Dunks & Threes access-route correction: the official subscription page lists Basic ($24.95/year) with game win probabilities, boxscore predictions, and REST API access; the official API v2 announcement includes game predictions. Basic appears to provide the required access route, correcting the earlier Premium assumption. The API key is subscriber-specific and none is available in this workspace. Current API terms permit personal/internal use with restrictions and require separate written authorization for commercial use beyond internal research, including commercial betting decision systems. No purchase, API request, forecast, EV, or source substitution occurred. D&T remains open pending an authorized time-stamped capture; Hoops remains unidentified. Plan A stays 24/33. Evidence: `docs/reconciliation/2026-12-04-outside-forecast-source-audit.md`.

2026-12-06 Dunks & Threes browser access check: at `23:53:41Z`, the existing Chrome profile loaded the public Dec. 7 games page and showed a `LOGIN` link; all four upcoming games had blank public probability/projected-score fields. No login or credential use was attempted and no forecast was captured. The browser text is not a raw response, so no payload hash is claimed. This confirms the public-page route does not close the D&T gate; an authorized Basic/API account and a provenance-bearing capture are still needed. Plan A remains 24/33.


2026-12-06 extended NBA source audit (Dec. 7 UTC captures): project settings export confirms Dunks & Threes EPM as the named NBA outside baseline and does not name a Hoops provider. Direct D&T public page still showed login/locked forecast cells. The Hoop Ledger preserves dated live moneyline forecasts but has no Dec. 6 Milwaukee–Utah forecast and does not provide spread/total outcome probabilities; it remains a separately named, unapproved candidate, not a D&T/Hoops substitution. Local Gambling files and connected Drive/Gmail yielded no newer Bovada export than Nov. 24–Dec. 1. ESPN polled the Dec. 6 slate at 01:00Z: two already-recorded finals, five games still live or scheduled; no partial modeldata publication. Full tests passed 305 with 4 expected skips before these docs-only edits. No milestone advances; Plan A remains 24/33. Details: docs/reconciliation/2026-12-06-extended-source-audit.md.

2026-12-07 NBA source recapture: a second ESPN poll at 01:23Z still observed only the already-recorded PHX–HOU and MIL–UTA finals (zero new results/conflicts); the other five Dec. 6 games were in progress or scheduled. The 01:24Z Basketball-Reference month page was unchanged and still had null scores for all seven Dec. 6 games, so it has not independently confirmed the two finals. The separate accounts database passed a read-only integrity check and confirms the latest complete export remains Nov. 24–Dec. 1 (485 unique transactions). A read-only run of the existing Bovada exporter at 01:21Z failed HTTP 401 before page 1 because the saved browser session expired; no account rows were imported or modified. No partial history/modeldata append or scoring occurred. Existing 33 milestones remain 24 complete, 9 open; details and hashes: docs/reconciliation/2026-12-06-extended-source-audit.md.

2026-12-07 independent source retry: ESPN at 02:01:59Z had four Dec. 6 finals already recorded, zero new finals/conflicts, two games in progress and one scheduled. Basketball-Reference at 02:02Z still had null scores for all seven games; direct box-score requests returned 404, and the public NBA CDN feed returned 403. A late Drop Coverage capture still described the Dec. 6 slate after six games had started and lacked exact forecast-as-of times or spread/total probabilities; Machine Learning Ball’s current NBA page had no forecast. No result/modeldata append, score, provider substitution, or milestone change. Plan A remains 24/33. Evidence: `docs/reconciliation/2026-12-06-extended-source-audit.md`.

## Operational transfer and C1 integration — 2026-12-07 (Claude Code)

Record: `docs/migration/OPERATIONAL_TRANSFER_ACK_2026-12-07.md` (acknowledges the PR #45 ownership amendment).

- [x] Inventory and classify all 36 open PRs: C1 operational base, C2 follow-ons, competing (#32), security (#17), research, docs.
- [x] Integrate C1 (#5–#16, #18, #24) on `integration/c1-operational-20261207`; resolve the cross-branch migration collision (NHL 0006/0007 → 0011/0012; live 0001–0010 unchanged and now pinned in `tests/test_migration_freeze.py`).
- [x] Tests on the integrated tree: 411 unit (5 skipped), audit ok, golden + modeldata 36 (1 external skip).
- [x] Trial C2 (#21, #22, #20, #19, #29): no code conflicts; #19 carries 3 pre-existing test errors.
- [x] `gambling/sync`: `sync preflight`, `sync receipt`, `sync reconcile`; initial receipts from golden parity. No role changed.
- [x] Merge #17 (Odds API key removed from tracked files). User acknowledged the history exposure on 2026-12-08 and directed the removal without waiting for rotation.
- [ ] User: approve the C1 merge to `main`.
- [ ] C2 PRs rebased on the new `main`, one at a time; fix #19 tests; decide #32.
- [ ] One runtime per sport: fold NHL V11, NCAABB operational + Dec 1 package, NCAAFB R13 + Dec 1 package into `python -m gambling`; register V11 and recovered NHL ML V3/PL V1/V15 artifacts without role changes.
  - [x] NHL: `python -m gambling nhl <tool>` forwards to the 14 V11 research tools (`gambling/betsheets/nhl/commands.py`, tests `tests/test_nhl_cli_group.py`). `daily NHL` unchanged (Day-0). Artifact registration (ML V3/PL V1/V15) still open: needs the private archives.
  - [x] NFL: `python -m gambling nfl <tool>` forwards to the 11 standalone NFL tools (`gambling/betsheets/nfl/commands.py`, tests `tests/test_nfl_cli_group.py`, 8 tests). `daily NFL`, `morning NFL`, `reproduce` and `nfl-schedule` unchanged. NFL F9 data gate was already done (import applied live, runs pinned).
  - [x] NBA data gate (code): `gambling/modeldata/nba_runs.py` pins sealed slate runs (`md_model_runs`, `md_run_inputs`, `md_run_releases`) and `prove` reproduces them from the database alone; `daily NBA` / `morning NBA` pin each slate. Tests `tests/test_nba_data_gate.py`. Pinning existing runs and the Nov 12 / Nov 28 golden proof from pins: run on a copy of the live database, then apply (open).
  - [x] NHL V11 release and run pins (code): migration `0015_nhl_v11_challenger.sql` registers `NHL_V11_BETSHEET_AUTHORITY_20261128` as a CHALLENGER (no scoring authority, no wagering; user approval 2026-12-10) and `gambling/modeldata/nhl_runs.py` pins archived run folders as `RESEARCH` runs with account files excluded (name, CSV header and SQLite table guard; `pin --dry-run`); tests `tests/test_nhl_run_pins.py`. Open: register the Dec 5 research state (`v11_state`) on a copy, pin the Nov 23, Nov 28 and Dec 3-5 folders, store-only V11 replay, then the NHL gate.
  - [x] NHL recovered Dec 6-10 runs (code): `nhl_runs pin-recovered` verifies a ChatGPT recovery bundle against its SHA256SUMS and pins nine runs as `NHL_V11_RECOVERED_*` research runs with model-only score ledgers (7 account columns + `gs_pnl_scope` dropped); guard extended to workbooks and account-bearing JSON. Not replayable (original state, intake and logs missing). Reconstructed state not registered (paper/snapshots stop Nov 23). Open: apply to live on a copy first.
  - [x] NHL overnight rehearsal (code): `gambling/modeldata/nhl_overnight.py` + `scripts\nhl_overnight.bat` + `scripts\register_nhl_overnight_task.ps1`; copy-only, report with morning apply commands; tests `tests/test_nhl_overnight.py`. Open: NHL results dataset (gate NOT_STARTED), live apply of Dec 3-5 pins after review.
  - [x] NHL results candidate dataset (code): `gambling/modeldata/nhl_results.py` registers a results file as STAGED `NHL/GAME_RESULTS_CHATGPT_CANDIDATE` with a deterministic quarantine file and coverage report; tests `tests/test_nhl_results.py`. Rehearsal on a scratch database: Dec 10 file 498 rows, 494 imported, 4 quarantined; NHL gate PASS_WITHOUT_RUN_PINS there. Open: primary-source checks and per-day schedule counts from ChatGPT, live apply on the PC (single writer), publishing.
  - [x] NCAABB V4 champion confirmed (registry): migration `0016_ncaabb_v4_champion_confirmed.sql` appends a `USER_CONFIRMED` status row (user approval 2026-12-15; original `INFERRED` row kept; no tier, eligibility or sizing change); tests `tests/test_ncaabb_v4_confirmation.py`. Recorded, not implemented: fold the Dec 1 `ncaabb_betsheet` V1 package into `python -m gambling` after a comparison with `ncaabb_operational`; NCAABB master on Drive.
- [x] S2 data gate: `python -m gambling.modeldata gate` (`gambling/modeldata/gate.py`, tests `tests/test_modeldata_gate.py`) runs lossless, point-in-time, idempotent re-import, source, run-pin and authority checks on a private copy; NBA history on the Dec 7 backup: PASS_WITHOUT_RUN_PINS (no run pins yet). S0 Drive source search and S5 restore test done 2026-12-08 (reports kept privately in `data/catalog/20261208_drive/`).
- [x] S3 package exchange (**accepted 2026-12-22**): `python -m gambling sync status|pull|push|verify` (`gambling/sync/exchange.py`, tests `tests/test_sync_exchange.py`, docs `docs/model-data/exchange.md`); exchange folder `G:\My Drive\Analytics\Gambling\exchange`. Four of five exchange acceptance tests pass on synthetic packages; the cross-assistant output-hash test and the first real package are open.
  - [x] 2026-12-19 first real inbound package (ChatGPT → PC): `chatgpt-nba-r4-replay-20261112-4a72884d528e`, 47-row NBA R4 Nov 12 results bridge, IMPORTED on the live database as version 17 STAGED; no authority change.
  - [x] 2026-12-21 first Claude-originated model-only package `claude-nba-r4-replay-forecasts-20261112-a46d9745a0c3` (frozen NBA R4 Nov 12 replay forecasts, 12 rows) in the Drive inbox; `sync verify` ok, `pull --apply` IMPORTED/STAGED on a scratch database, Drive copy byte-identical.
  - [x] 2026-12-21 `python -m gambling sync replay` (`gambling/sync/replay_evidence.py`, tests `tests/test_sync_replay_evidence.py`): rebuilds a pinned run from a private copy of an outbox snapshot, replays it with the unchanged scorer and writes hash evidence. Scratch rehearsal: NBA_R4_20261112 PASSED twice; normalized forecasts `c965625c…` equal to the archived expected output.
  - [x] 2026-12-21 PC: Claude package IMPORTED live (version 18 STAGED); five golden fixtures registered after a verified backup (owner approval); NBA/NCAAFB/NFL/NHL golden replays from pins PASSED, NCAABB skipped (external package).
  - [x] 2026-12-21 first real snapshot `20261221T184117314540Z`: verify ok, NBA_R4_20261112 replay PASSED on Windows/Python 3.12.7 (max diff 7.8e-16; normalized hash `578aae52…` vs Linux 3.13 `c965625c…`).
  - [x] Snapshot withdrawn: NBA daily-run account context was not redacted (account check covered NFL only). Fixed in PR #117 (`inventory_account_pins`, all sports; push refuses leftover account data), tests `tests/test_sync_exchange_account_pins.py`.
  - [x] 2026-12-22 withdrawn snapshot deleted; corrected snapshot `20261222T050251632671Z` published (db `0f3dba40…`, catalog `f8a02760…`, 612 account pins withheld, 0 private paths in catalog, verify ok locally and on Drive); NBA_R4_20261112 replay PASSED (Windows 3.12.7, normalized `578aae52…`).
  - [x] 2026-12-22 Codex: Claude package verified; versions 17/18 STAGED and lossless; fixture replay PASS on Windows 3.12.7 (`578aae52…`, same as Claude's PC replay) and Linux 3.13.18 (`56d4c03d…`, one Adjusted_Kelly cell off the archive). Acceptance by fixture tolerance, not exact hashes.
  - [x] 2026-12-22 Codex independently verified snapshot `20261222T050251632671Z`; **S3 accepted** (Berg, 2026-12-21 23:57 CT). All five exchange acceptance tests met.
  - [ ] Codex: independent `sync replay` on the published snapshot; cross-assistant parity is declared only after Codex's hashes match.
- [ ] NFL ASOF decision; C4 single manual-board intake; C5 dual-run (3 slates per sport); C6 per-sport cutover.

No frozen scorer, probability, tier, Kelly method, authorization, wager record or live database was changed.

## NBA runtime migration — N1 parity (2026-12-07)

- [x] Plan: `docs/migration/NBA_RUNTIME_MIGRATION_PLAN_2026-12-07.md` (one runtime: `daily NBA` + runtime features).
- [x] N1 `tests/test_nba_n1_parity.py`: pasted vs captured board identical on model fields; daily sheet vs runtime identical on all evaluated rows and coverage (60 contract × release pairs). Divergences D1–D4 recorded.
- [x] N2 `gambling/betsheets/contract.py` + `tests/test_betsheet_contract_v1.py` (23 tests): `betsheet_run_v1` row contract (54 shared + 18 additive columns + `nba_*` extension), 66-column runtime map, `validate_v1`, `positive_ev_view`, `merge_nba_runtime`. D1–D3 resolved in the contract (not-evaluated stays `NONE`; one Adjusted Kelly vocabulary + exposure status; broad V3 probability as `research_*`, never authorized); D4 start-time status carried, intake is N3. Runtime outputs and scorers unchanged; no sport writes v1 files yet (N4).
- [ ] N2 `betsheet_run_v1` contract resolving D1–D3 · N3 single intake (D4) · N4 single writer · N5 joins · N6 retire duplicates · N7 dual-run (3 slates) · N8 cutover.
## Repository consolidation — 2026-12-07

Plan: research jobs produce research only; one local checkout, one `main` line, one runtime per sport. ChatGPT is not developed further as a platform.

- [x] Owner pasted the job scope rules into every scheduled ChatGPT job; Odds API key rotated; branch protection on `main` (PR + `contracts-and-offline-tests` required, admins included, no force pushes) verified via the GitHub API.
- [x] Research path guard: `scripts/check_research_paths.py`, workflow `research-path-guard`, tests `tests/test_research_path_guard.py`, rules `docs/research/JOB_SCOPE_RULES.md`. Replaces the proposed CODEOWNERS file, which cannot separate research-job commits made under the owner's account.
- [x] Consistent backups of all five databases with integrity checks and manifest: `data/backups/20261207T174056Z` (gambling `ccf8948a…`, accounts `254d2c66…`, pnl baseline `98ddc573…`, bovada_lines legacy `ef84f3a0…`, history legacy `8f0a498f…`). Legacy reconciliation: 28 tables, 0 rows only in legacy, 0 conflicts.
- [ ] Copy the backup set to `C:\Backups\sports-betting` (outside the repo and outside Drive sync).
- [x] Checked and emptied the six local worktrees (`sb-accounts`, `sb-wt-chatgpt`, `sb-wt-claude`, `sb-wt-consolidated`, `sb-wt-ncaabb`, `sb-wt-verify-597bce6`): 0 unpushed commits; changes were CRLF-only except `sb-wt-ncaabb` (V5 `v5_shadow.py` +27/-5, new `v5_frozen.py`), preserved on `archive/sb-wt-ncaabb-20261207`; every `data/history.sqlite` copy identical to the main checkout (`55e8774b…`).
- [ ] Owner: remove the empty folders and run `git worktree prune` on Windows.
- [ ] Decide the three `.local_archive` NCAAFB Plan A worktrees (two hold uncommitted research changes).
- [x] C1 (#46) merged to `main` as `f7292ea` with owner approval; the 14 included PRs (#5–#16, #18, #24) closed after verifying each head is contained in `main`.
- [ ] Merge C2 (#21, #22, #20, #19, #29); fold duplicate runtimes per sport; retire merged branches.

No model, score, tier, Kelly method, authorization or account record changed.

## Morning command — 2026-12-08 (Claude Code)

- [x] `python -m gambling morning NBA` (results → Bovada capture → sheet) and `scripts\morning_nba.bat`, taken from the `morning-command` handoff commit `c248c10` onto current `main` without the unmerged NBA N6–N8 / NFL slate-cutoff work (no migration). The user chose this over PR #49 (`daily --fetch`), which is closed. See `docs/operations/morning-routine.md`.
- [x] Docs corrected for `main`: the sheet is `betsheet.xlsx` (the v1 sheet and the Basketball-Reference fallback are on the unmerged NBA migration branches); `.venv` setup via `uv sync --frozen --extra models`.
- [x] User task `Gambling NBA morning`, daily 07:00 local (Central), registered with the documented `schtasks` command.
- [x] Verification (`.venv`, Python 3.12.7, `uv.lock` versions): `python -m unittest tests.test_cli_morning -v` 2/2 OK; `python -m unittest discover -s tests` 454 run, OK (5 skipped).

No frozen scorer, probability, tier, EV/Kelly method, authorization, wager record or account P&L was changed.

## NFL recovery candidate transfer (2026-11-28)

- [x] Verify numerical EV coverage classification and expose it in the positive-only interactive payload. Detected and tested the empty partial-coverage case.
- [x] Run native nfelo ingestion against the genuine pinned CAR-TB source. The actual capture was after kickoff and was rejected. A time-eligible quote-level benchmark remains pending.
- Frozen archive unit recheck: `python -m unittest discover -v` from the verified V1 extraction. Initial import failed without SciPy. With the existing local SciPy 1.18.1 dependency directory, 44/44 passed, including analytical parity and push refunds. The runtime verifier still reported a version mismatch (Python 3.12.14 and installed artifact_tool_v2 2.8.148 versus verified Python 3.13.5 and artifact_tool_v2 2.8.66). This recheck did not execute a full scoring replay or change model authority.
- [x] Recover and execute the attached Phase Y public-page research package. Adapter tests passed 18/18. Phase Y repricing tests passed 9/9. The repricer produced 16 games, 96 contracts, 192 Champion/Challenger research rows and 52 positive research rows, with 25 Champion and 27 Slope challenger rows. Registry observation timestamps are 2026-11-24T23:29:14.389Z. The repricer execution generated a new manifest at 2026-12-02T00:32:35.673Z. Market timestamps remain `NOT_PUBLISHED` and the result remains research-only.
- [x] Repair the recovered workbook's invalid generated sheet title. The original ZIP was structurally intact but could not be reopened because one worksheet name contained `/`. Rebuilt [NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx](<C:/Users/jberg/Documents/ChatGPT/Gambling/NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx>) from the verified CSV and manifest. ZIP integrity, 192 model rows and zero spreadsheet error cells passed.
- [x] Add and test a portable recovered-Phase-Y exporter that does not depend on artifact_tool. The exporter uses safe worksheet names, preserves the research-only fields and verifies ZIP integrity and spreadsheet error cells. The regenerated portable workbook is [NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_PORTABLE_20261124.xlsx](<C:/Users/jberg/Documents/ChatGPT/Gambling/NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_PORTABLE_20261124.xlsx>).
- [x] Add a reproducible CLI wrapper for the portable exporter. Focused regression coverage is 2/2 with the bundled interpreter; the CLI accepts only the verified model CSV, observation CSV, manifest JSON and a new output path.
- [ ] Complete Nov 30 replay and Plan A operational acceptance/package refresh. The Windows runtime check is mismatched, including absent artifact_tool_v2, SciPy, scikit-learn and joblib. The Dec 6-7 source has no verified manual quote receipt, updated chronology inputs were unavailable, and frozen history puts Chiefs-Rams on Dec 3. Keep frozen authorization and unavailable sizing and cash values intact.
- Verification: Python 3.12.14, `python -m unittest discover -s tests -v` with the hash-verified V1 exporter as NFL_FROZEN_EXPORT, NFL test module path on PYTHONPATH and an SQLite-safe temporary directory. Ran 265 tests, 232 passed, 33 skipped for unavailable model dependencies/fixtures. Frozen V1 archive and all 83 members passed hash checks. The strict Week 13 command stopped on missing operational inputs before scoring. Historical score, EV, tier, model authority and actual cash P&L were unchanged.
- Latest branch recheck: 265/265 runnable tests passed with 33 dependency/fixture skips. `python -m gambling audit` and `python -m gambling replay --date 2026-11-11` both exited 0. No model authority or historical cash P&L changed.
- Post-change focused recheck: `tests.test_nfl_recovered_phase_y_export` 2/2 passed. A repository-wide rerun in this Windows session reached 224 tests with 33 skips but could not complete because the sandboxed temporary SQLite URI was not openable and top-level discovery lacks the historical `tests` package import context; this is an environment/fixture invocation failure, not a recovered-export assertion failure. The previously recorded 265-test configured run remains the last complete repository-wide result.
- Acceptance recheck: `python -m gambling audit` and `python -m gambling replay --date 2026-11-11` both exited 0. The Dec. 6-7 blocked workbook reopened with 4 sheets, 84 contracts, 168 model records and zero spreadsheet error cells. Its missing-quote, missing-kickoff and unavailable sizing/cash states remain explicit; no authority or P&L was changed.
- Frozen-package replay attempt: a disposable extraction verified the 83 payload files, then stopped at the first replay because the bundled Windows interpreter lacks SciPy (`ModuleNotFoundError: scipy`). The 64 recorded replay-output hashes therefore remain unverified in this runtime; no bundled evidence was modified.
- Evidence boundary recheck: the repository and attached transfer area contain no reconciled Bovada account export or wager-settlement file. NFL forecast material is limited to archived Nov. 18 inputs plus a CAR-TB schedule review with blank forecast values; no time-eligible current benchmark was admitted.
- Current-state nfelo recheck (retrieved 2026-12-01): ingestion report records `accepted: 0`; the Dec. 1 CAR-TB candidate is explicitly rejected as `NOT_OBSERVED_PREGAME`. No benchmark or production score was populated.
- Settlement evidence recovered from the Gambling P&L chat: attachment `bovada_transactions_2026-11-24_to_2026-12-01.json`, 485 transaction records, SHA-256 `f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`. The export contains 19 settled NFL wagers plus corresponding placement records. It supports separate actual-cash accounting, but does not contain verified model prediction IDs, so wager-to-model attribution remains unassigned.
- Receipt handling decision: when neither chat history nor settlement evidence contains a pregame quote receipt, exclude the affected quote/wager from eligible scoring and attribution as `MISSING_PREGAME_RECEIPT`; retain it audit-only rather than waiting indefinitely or inventing provenance.
- Weekly cash workflow: reuse the recovered Nov. 24–Dec. 1 reconciled settlement export as the standing cash authority for weekly NFL sheets until a newer export supersedes it. No duplicate P&L upload is required; model links remain explicit-only.
- [x] Add a read-only weekly settlement adapter and regression coverage. It emits transaction-level settlement facts and wallet components with source hash, `SOURCE_SETTLEMENT_FACTS_ONLY`, and `NOT_INFERRED` model-attribution statuses; focused tests passed 4/4 with the recovered workbook exporter.
- Real-source adapter validation: the recovered 485-record export produced 213 settled sportsbook rows and 19 settled NFL rows. All NFL rows retained `SOURCE_SETTLEMENT_FACTS_ONLY` and `NOT_INFERRED`; no model cash P&L was synthesized.
- NFL-focused regression recheck: 60 tests passed with 29 skips for unavailable optional dependencies/fixtures, using the authority exporter and repository-root import path. No frozen evidence or model authority changed.
- Frozen replay dependency progress: installed the pinned model stack (`numpy 2.5.5`, `pandas 3.1.1`, `scipy 1.18.1`, `scikit-learn 1.8.0`, `joblib 1.6.0`). The disposable scorer reached workbook export through a temporary `artifact_tool_v2` alias and UTF-8 mode, but the artifact RPC daemon timed out even with a 60-second startup window; deterministic replay hashes remain unverified.
- [x] Add a CLI to the weekly settlement adapter. Running it against the standing export with `--sport NFL` produced 19 audit rows; focused cash-reference tests passed 3/3.
- [x] Resolve the Windows replay-archive newline defect: `manual_run.py` now writes normalized `paste.txt` as UTF-8 bytes, preserving the hashed LF payload. The regression test passed, and a real 13-game Dec. 6–7 replay registered its append-only archive receipt successfully.
- [x] Re-run the frozen scorer with the recovered artifact runtime outside the restricted process context. The 13 valid-kickoff games produced 78 contracts and 156 model rows, all explicitly `AUDIT_ONLY_BLOCKED` (`TARGET_KICKOFF_NOT_INDEPENDENTLY_VERIFIED;MISSING_PRIOR_FINALS`), with 0 numerical EV and 0 positive records; workbook inspection found no Excel error cells.
- The full 14-game workbook remains the existing audit-only deliverable: the KC–LAR row has no pasted kickoff and frozen history places it on Dec. 3, so it remains retained but blocked rather than assigned a date. No model score, adjusted Kelly, nfelo value, cash P&L, or wagering authority was invented.
- Chronology overlay recheck: an append-only external overlay recorded the official Week 13 schedule (NFL.com) and cross-checked all 16 Week 12 final scores against two secondary score pages. Frozen evidence stayed unchanged. With the overlay, the 13 date-bearing games were admitted to the research path, but the scorer failed closed with `NO_EXACT_RUN_CUTOFF`, `PRIOR_FINAL_AVAILABILITY_UNVERIFIED`, and `MISSING_EXACT_QUOTE_TIMESTAMPS`; no model rows or EV were emitted. The overlay explicitly contains no raw final receipts and no quote receipts.
- Windows runtime recheck: the disposable replay now aliases the installed `artifact_tool_v2` API as `artifact_tool`, forces UTF-8 for the frozen child process, and requests a 120-second artifact-daemon startup window. Focused regression coverage passed 11/11. The replay reached workbook creation but the restricted session still timed out waiting for the artifact daemon; no scoring or provenance gates were bypassed and the run remains blocked.
- Full-context replay acceptance: after the parent presentation import fallback, the 13-game chronology-overlay replay completed and registered an append-only receipt (`2aa57dc809e1cbfbe8d9fb727d4a89ec8c25ca47de2929944324e1f97817dc42`). It produced 78 contracts/156 model rows, 11 numerical EV rows and one positive research record, with a valid XLSX ZIP and zero spreadsheet error markers. Status remains `RESEARCH_REPLAY_NOT_CERTIFIED`; production authority, wagering authorization, nfelo and cash attribution remain unavailable because the chronology/receipt blockers are still explicit.
- NFL-focused acceptance rerun: 63 tests passed and 28 optional dependency/fixture tests skipped with the repository-root import context and pinned exporter environment. No frozen evidence or model authority changed.
- Windows release-builder recheck after merging CP65: the pinned release package now uses an exclusive rename on Windows because hard-link publication failed with `WinError 5` in this environment. The seven release-builder regression tests passed after the change. The fixed builder does not change pinned source, frozen evidence, or research-only authority.
- Dec. 6-7 combined scorecard: a local research workbook retains the original 14-game audit (84 contracts/168 blocked records) and adds the completed 13-game replay as a separate 156-record source sheet. Source audit tables and paste were value-identical on readback; ZIP integrity and zero Excel error cells passed. Output SHA-256 `23791a1197a55c5d4cd68089f91a017d8e56462f4daec1f64ddd9bc83f548c51`. The private workbook is not committed; no production or wagering authorization was added.
- Scorecard follow-up (2026-12-05): verified the standing reconciled Gambling P&L export against SHA-256 `f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`. The adapter matched all 19 NFL placements to settlements through their exact shared wallet references, validating risk amounts, and preserved `SOURCE_SETTLEMENT_FACTS_ONLY` / `NOT_INFERRED` model status. Historical settled wallet net is $76.86 ($49.02 BonusFunds; $27.84 LockedFunds). This is separately shown from board/model outcomes; current-board ticket-to-model P&L remains blocked because no verified prediction links exist. The private combined workbook has a separate `Cash settlements` sheet with all 19 exact links. Workbook SHA-256 `4b30296cf5a0a6edb1e1bf4335f616d22c7e9662874b75c04ff11188b3be99e2`; 6 sheets, original 84/168 audit rows and 156 replay rows preserved, ZIP integrity passed, 0 spreadsheet error cells. The file and account rows remain local-only.
- Verification after disk space was cleared (2026-12-05): the isolated SQLite archive-export test passed; configured repository discovery `python -m unittest discover -s tests -v` passed 293 tests with 29 optional skips. NFL-specific discovery passed 71 tests with 28 optional skips. `python -m gambling audit` passed with integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` exited 0. Replay output is the frozen Nov. 11 multi-sport historical batch and does not certify the Dec. 6–7 board.
- NFL Plan Part 4 execution (2026-12-06): tasks 4.4–4.9 are implemented and verified. The positive inline view exposes selected EV/basis, Champion/Challenger comparisons, original source action, current status/reason, authorization, and cash/paper coverage reasons. The combined research workbook preserves the original audit tabs and has separate replay, cash, and inline-display sheets. Rebuilt XLSX read-back matches the replay ledger, cash CSV (including exact ISO timestamps), and positive display CSV; JSON and CSV rows match; spreadsheet error search returned zero cells. The output remains `RESEARCH_REPLAY_NOT_CERTIFIED`, with production and wagering authority false. Manifest and workbook SHA-256: `06db3ad48ccdee0db04ff53b7b455045e3fe8b58f6a444bb883c18d6b4b3c4d2`. Repository verification: `python -m unittest discover -s tests -v` passed 296 tests with 29 optional skips; `python -m gambling audit` reported integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` exited 0. Full combined-plan complete count is now 17/48 (35.4%); phases 1–3 and 5 retain their prior statuses. The private scorecard and account facts remain local-only.
- NFL Plan A Part 2 data checkpoint (2026-12-06): tasks 2.1–2.9 complete within the plan’s recoverable-data scope. The 2026 results database has 180 completed finals through Dec. 3: 122 archive-derived results, 14 exact existing matches, and 44 results parsed from retained official NFL page responses. All 272 schedule rows passed unique-ID, weekday/date, kickoff-time and team-week uniqueness checks. The frozen feature function produced a 32-team Week 13 pregame research snapshot through Week 12; target-week mutation invariance passed. All 180 result records have valid values and source references; historical availability is left explicitly unknown where no timestamp exists. Re-aggregated 77 Challenger paper segments across 24,248 candidate rows and six market-policy summaries across 4,938 rows. Champion performance is available at aggregate market-policy level; exact Champion rule attribution is unavailable. Champion and Challenger paper counts/P&L per bet are recorded separately from the reconciled $76.86 cash wallet net, with no ticket-to-model attribution. The package output verifier still reports missing `replay11/all_contracts.csv`. No model authority or cash attribution changed. Full plan: 26/48 complete (54.2%); see `docs/handoff/NFL_PLAN_A_PART2_2026-12-06.md`.
- Verification after Part 2 refresh: configured `python -m unittest discover -s tests -v` passed 296 tests with 34 optional/external-input skips; `python -m gambling audit` reported integrity `ok` and zero FK errors; `python -m gambling replay --date 2026-11-11` previously exited 0. These are repository/frozen replay checks, not current-board certification.
- NFL Combined Plan Phase 1 checkpoint (2026-12-06): tasks 1.1–1.10 complete. The recovered V1 authority package’s 83 source payload checksums pass and its regression suite passes 44/44. Its hash-verified validation record documents four archived R8 frozen-scoring runs, 16/16 deterministic output matches per board, valid XLSX integrity and zero spreadsheet errors. A fresh R8 invocation in the configured Python 3.12.14 runtime generated a 12-game/72-contract/144-model-row ledger, then stopped at workbook export because `artifact_tool` is unavailable. The package output verifier also finds `replay11/all_contracts.csv` missing, preventing a new local output-hash rerun. Archived runtime execution completes task 1.10; current-environment export reproduction remains limited. No model files or frozen evidence changed. Phase 1 is 10/10; combined plan is 28/48 (58.3%). Evidence: `docs/handoff/NFL_PHASE1_CHECKPOINT_2026-12-06.md`.


- [x] Register external recovery candidate and transfer to shared migration folder; see `docs/handoff/NFL_RECOVERY_CHECKPOINT_2026-11-28.md`.
- [x] Stage provisional Excel/Markdown ledger exporter and synthetic regression tests on draft NFL checkpoint branch.
- [x] Run second-slate replay from R2 candidate with verified hashes; numeric event-ID ingestion fixed, Week 12 ledger unchanged.
- [ ] Run repository-wide tests and independent historical score parity (distinct from execution coverage).
- [ ] Integrate into shared modeldata and scoring interfaces with real quote provenance and current features.
- [ ] Resolve calibration coverage, benchmark and sizing inputs; certify release before naming NFL_BETSHEET_AUTHORITY_V1.zip.

No promotion or cash-account data publication.

## NFL Week 13 display authority review (2026-12-04 CT)

- [x] Audit the saved 312-row Week 13 display against its display script and source-row status; document the positive proxy-EV MIA +17 authorization conflict in `docs/research/decisions/2026-12-04-nfl-week13-display-authorization-gate.md`.
- [ ] Implement and test a separate effective display-eligibility gate without rewriting archived `source_action`; preserve the full board and keep research proxy EV separate from exact model EV.
- [ ] Verify the saved research inputs, exact quote receipts, frozen release parity and runtime before any production scoring or wagering-authority claim. Default `python.exe` could not start in this session; this review made no code change or model promotion.

## NCAAFB Plan A operational continuation (2026-12-01)

- [x] Connect configured EV-first sorting and same-quote negative and conditional EV comparisons to the daily interactive HTML and JSON projections.
- [x] Round-trip the standardized Excel export in the daily integration test. Require the NCAAFB golden replay to execute in CI.
- [x] Preserve a provenance-only Week 90 SP+ source capture with provider/model week separation and source timestamps.
- [x] Recover and SHA-verify the pinned R13 model-only archive; its untouched Week 11 replay reproduces 67 games / 201 market records and remains offline research-only.
- [ ] Recover standalone December 1 board and schedule evidence plus the original postseason executable/certification. Run exact committed Week 90 end-to-end scoring and reconcile the interactive view and workbook against those original inputs.
- [ ] Verify any applicable SP+ forecast and actual-cash cohort evidence before showing sourced benchmark EV or settled cash performance.

## NCAAFB Plan A operational completion — consolidated 2026-12-03

This section consolidates the existing NCAAFB Plan A continuation with the
approved operational completion request. It does not reopen completed work or
expand model research. Plan B statistical research remains separate.

- [x] Preserve frozen R13 authority, regular-season Champion, and approved
      postseason Challenger boundary.
- [x] Recover and SHA-verify the R13 model-only archive; keep it
      `OFFLINE_RESEARCH_ONLY` and never promote it automatically.
- [x] Verify the existing daily presentation, all-row ledger, negative and
      conditional EV comparisons, Excel/CSV/JSON export contracts, and fail-closed
      missing-data behavior.
- [x] Re-run the NCAAFB adapter, bridge, workbook, and daily integration tests.
- [x] Recover the surviving Dec. 1 Week 90 workbook and preserve its source,
      quote-timing, and research-only limitations.
- [x] Execute the integrated R13 research scorer against the latest supplied
      Dec. 5 board and project the 50-row ledger into dynamic HTML plus complete
      Excel, CSV, and JSON outputs. It is explicitly retrospective/research-only
      because the standalone schedule, results chronology, and quote timing are
      not verified; keep every missing field and reason intact.
- [x] Add the complete scored ledger to the committed daily interactive output,
      with a positive-EV view control; retain the chat summary as a separate view.
      Display Segment beside Model/Tier/Status; missing structural segments
      remain blank with their row reason available.
- [x] Label integer-line conditional Full Kelly as a single-bet diagnostic while
      preserving the frozen ledger and distinct adjusted-sizing authority.
- [x] Render the NCAAFB daily interactive chat and complete ledger as compact
      sortable tables with separate default views and mobile horizontal scrolling.
- [x] Carry a separately labeled retrospective SP+ moneyline EV estimate through
      the full export, interactive ledger, and numerical coverage receipt.
- [x] Surface all available model-specific EV comparisons side by side in the
      NCAAFB interactive all-record view, including negative/zero values and
      separately labeled conditional EV; keep unavailable comparisons blank
      with the source row status reason.
- [x] Exclude the unavailable postseason Champion from the current run at the
      user's direction. Use the available late-season regular-season models as
      research challengers only; keep production authorization `NO`.
- [ ] Finish numerical coverage where authenticated sources and quotes support it.
      Latest Dec. 5 research run: internal EV and Full Kelly 10/50; SP+ forecasts
      50/50 and retrospective SP+ ML EV 10/50; certified baseline EV and
      Adjusted Kelly 0/50. Keep every timing/release gap explicit.
- [x] Capture the exact published SP+ Week 14 forecasts for all five games on
      the Dec. 5 manual board from the identified `FBS Week 14` source sheet;
      retain the source URL, row identity, kickoff, source modification time,
      retrieval time, and unverified observation status. The existing 50-row
      ledger was then projected through the presentation renderer, populating
      separate retrospective SP+ ML EV for 10/50 records in the complete
      exports. This did not rerun R13 scoring; certified baseline EV remains
      empty and quote-timing reconciliation remains open.
- [x] Preserve record-level EV, Full Kelly, and Adjusted Kelly missing reasons
      in the complete NCAAFB export and interactive metadata. Existing reasons
      pass through; missing EV/Full Kelly reasons use the row's existing status
      reason; absent Adjusted Kelly defaults to `NOT_SUPPLIED_BY_RELEASE`. No
      missing value is converted to zero.
- [x] Reconcile the historical NCAAFB cash cohort from the Gambling P&L export:
      2 settled bets, $39.00 risk, −$39.00 P&L, and −$19.50 per bet. Keep it
      separate from the Dec. 1 Week 90 board because no verified pre-bet join
      exists.
- [ ] Reconcile the integrated outputs against a standalone, timestamped
      board/schedule; do not assign the historical cash cohort to current-board
      rows without a verified join. Postseason Champion scoring is deferred at
      the user's direction; late-season regular-season models remain research-only.
- [x] Synchronize the implementation and public-safe verification record to
      NCAAFB draft PR #29 without merging or promoting models.

Current blockers for an authenticated Dec. 5 run are the missing raw
Bovada response, quote IDs and capture timestamp; retrospective Week 13 results
retrieved after the board cutoff; unverified SP+ observation/quote chronology
(so certified baseline EV stays empty); no verified current-board wager join;
and no release-supported Adjusted Kelly for the current slate. The local shared
historical score store ends on Nov. 22 and does not fill these gaps. Postseason
Champion scoring is deferred at the user's direction. These limits do not block
the research-only late-season scorer or justify invented values.




## NCAAFB Scorecard Population Remediation — S20 verification (2026-12-05)

- [x] Re-run the targeted NCAAFB renderer, display, workbook, and SP+ tests: 42 passed, zero skipped.
- [x] Execute the archived `NCAAFB_20261102` golden replay with `--require-execution`: all eight output artifacts matched; no differing columns; maximum absolute numeric difference 2.08e-14.
- [x] Run full test discovery: 215 passed, zero failures, zero errors; one unrelated NCAABB golden fixture skipped because its external historical inputs are unavailable. Strict zero-skip validation remains red for that skip.
- [ ] Re-run the latest Dec. 5 manual board through the exact integrated scorer. It remains blocked by the missing authoritative Week 14 schedule.
- [ ] Populate certified SP+ EV only after quote/forecast timing is verified; current 10/50 retrospective SP+ ML values remain explicitly unverified.
- [ ] Recover Adjusted Kelly from an approved model-specific calibration; no calibration was inferred.
- [ ] Populate cash performance by score row only after verified pre-bet wager attribution; keep the reconciled historical cash cohort separate meanwhile.

Formal scorecard plan count is now 22/52 (42.3%) after reconciliation to the original task list: A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 6/9. Newly counted complete: C6 supported retrospective SP+ ML EV comparisons; D9 reconciliation of the current NCAAFB cash cohort to the authoritative accounts export; F5 NHL-style interactive table; F7 cross-format export parity. The complete coverage boundaries and exact commands are in `docs/research/ncaafb-scoring-completeness-s20.md`. Frozen R13 and Plan B separation are unchanged; PR #29 remains draft and unmerged.


Latest Dec. 5 board scoring, exact R13 archive rehash, and historical-source
coverage audit are recorded in `docs/operational/ncaafb-plan-a-20261201.md`.
The formal 52-task count remains 22/52 until evidence is mapped to its task
ledger. The Dec. 5 R13 run remains retrospective and research-only.


## NCAAFB export compatibility — 2026-12-06

- [x] Give complete-export source columns distinct names when they collide with display headers under case-insensitive CSV readers; preserve every value and validate the schema with regression tests.


## NCAAFB scorecard delivery — S22 (2026-12-06)

- [x] Regenerate and read back the complete Dec. 5 scorecard package with portable case-insensitive CSV headers and a separate reconciled historical cash cohort export. Preserve zero score-row cash joins and all missing-value reasons.
- [x] Verify 50-row key and numeric parity against the latest integrated retrospective run, validate all export formats, and run the 46-test focused local suite with zero skips.
- [x] Populate the available cross-model comparison columns in the regenerated all-record view and exports, preserving negative values and missing reasons (F6).
- [x] Execute and reconcile the fully regenerated 50-row scorecard package across the integrated ledger, HTML, Excel, CSV and JSON (F8).
- [ ] Certify repeatable daily scoring from authenticated point-in-time board, schedule, benchmark and model inputs (F9); no missing values are estimated or promoted.

Formal 52-task progress is 24/52: A 3/11, B 3/7, C 6/10, D 3/9, E 1/6, F 8/9. See `docs/research/ncaafb-scoring-completeness-s22.md` for coverage, hashes, and remaining evidence limits.


## NCAAFB scorecard delivery — S23 control wager separation (2026-12-06)

- [x] Separate the reconciled $1 Tulsa control ticket from the $38 primary historical wager in append-only cash CSV/JSON outputs and the updated Dec. 5 Excel workbook. Keep both outside current score rows and original-model attribution.
- [x] Read back the cash labels and amounts, confirm the 50 score rows are unchanged, and scan the workbook for formula errors (zero matched).
- [x] Run full test discovery: 219 passed, 1 skipped, 0 failures, 0 errors. Strict zero-skip gate remains open for the unavailable external NCAABB historical input.
- [ ] Certify repeatable daily scoring from authenticated point-in-time board, schedule, benchmark and model inputs (F9). Two repeated saved-bundle runs match, but their board and features are not authenticated point-in-time evidence.

Formal progress is 25/52: A 3/11, B 3/7, C 6/10, D 4/9, E 1/6, F 8/9. Newly complete: D5, isolate the $1 control. See `docs/research/ncaafb-scoring-completeness-s23.md` for verification, hashes, and limits. The Dec. 5 run remains retrospective/research-only, production is NO, and PR #29 remains draft/open/unmerged.

## NCAAFB Scorecard Population Remediation — S24 (2026-12-06)

- [x] Reconstruct the missing pre-wager linkage for the primary historical ticket from the recovered workbook, its pre-placement NCAAFB Betsheet report, and the reconciled settlement source. The local audit records a shared match to two research-only signals; private ticket detail stays out of Git, both signals remain unauthorized, and their shared cash result is not added twice.
- [x] Preserve the Dec. 5 score ledger unchanged while adding a local historical signal-match view; no current score row receives cash P&L.
- [x] Verify the eight-output frozen NCAAFB golden replay; all outputs are IDENTICAL. Focused suite: 59 passed, zero skipped. Full suite: 219 passed, one unrelated NCAABB external-input skip.

Formal NCAAFB scorecard progress: **26/52 (50.0%)** — A 3/11, B 3/7, C 6/10, D 5/9, E 1/6, F 8/9. Remaining: A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E2–E6; F9. F9 remains open pending authenticated point-in-time inputs. The Dec. 5 run is research-only; PR #29 remains draft/open/unmerged. No model promotion or merge.


## NCAAFB Scorecard Population Remediation — S25 (2026-12-06)

- Progress: **27/52 tasks complete (51.9%)**. See the [S25 checkpoint](docs/research/ncaafb-scoring-completeness-s25.md) for the full task status and evidence.
- Newly completed: E2 (archive search for an NCAAFB Adjusted Kelly optimizer; no NCAAFB-specific executable optimizer or Champion posterior-node archive was found).
- Cash timing correction: later v10/v14 account-time review supersedes the early v7 interpretation. Of 36 exact-contract archive matches, 34 are post-bet; the remaining two account rows are not independently verified. D6–D8 remain open. The reconciled two-ticket cash cohort stays separate from model attribution.
- Remaining: A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E3–E6; F9.
- Dec. 5 output remains research-only; zero current score rows receive historical cash. Adjusted Kelly, verified structural segments and certified SP+ spread/total EV remain unavailable.
- PR #29 remains draft/open/unmerged. No model promotion or wager authorization changed.

## Research PR consolidation — 2026-12-08

- [x] Imported research-only content (docs/research, scripts/research, research/, research tests and one fixture) from #26 (NCAAFB), #28 (NFL), #30 and #39 (NHL), #31 (parlays), #40 and #42 (NCAABB) in one PR per sport. Every imported test file passed on current `main`.
- [x] Dropped the platform edits those research branches carried (CLAUDE.md, AGENTS.md, CI workflows, policy, sport and model-authority docs, ROADMAP), per `docs/research/JOB_SCOPE_RULES.md`. Original branches are kept unchanged as the closed PRs' heads.
- No model, tier, authorization, frozen evidence or account data changed. Imported research does not promote any release.
## NBA master_betsheet_pos_ev — 2026-12-08 (Claude Code)

- [x] Every NBA run writes `master_betsheet_pos_ev.csv/.xlsx` with the user's requested columns, from the existing positive-EV rows. No score, EV, Kelly, tier, authorization or P&L changed.
- [x] Verification: `test_nba_master_view.py` 5/5; `test_nba_n6.py`, `test_nba_n7_dualrun.py`, `test_pipeline_nba.py` OK; `test_nba_n3_n5.py` 14 run with the known Windows-only temp-folder cleanup error. Live `gambling morning NBA` run `20261208T223311Z` wrote the sheet.
- [x] User change (2026-12-08): `master_betsheet_pos_ev` cash columns now show the labelled look-back figures; Bet status column removed. `test_nba_master_view.py` 5/5; `test_nba_n6.py` OK.
- [x] User change (2026-12-08): `gambling morning NBA` rebuilds the look-back cash report (`accounts/reports/retro-nba-<UTC>`) before the capture; failure is reported and the previous report is used. `test_cli_morning.py` 4/4; live run wrote report `retro-nba-20261208T231143Z` (accounts run 6) and the sheet read it.
- [ ] D&T EV / Hoops EV: no automated source. D&T needs a user subscription/API key and permission under its terms, and a research-approved margin-to-spread/total probability method; the "Hoops" provider is not identified.

## NBA betsheet authoritative fields — 2026-12-08 (Claude Code)

User-adopted requirements, shared with ChatGPT: `docs/betsheets/nba-authoritative-fields.md`. Evidence and findings: `docs/reconciliation/2026-12-08-nba-betsheet-requirements-audit.md`. No model, coefficient, tier, threshold or registry change.

- [x] `betsheet_v1` adds `nba_qualification`, `nba_bet_status` (actual wager status from the ledger, not attribution) and `nba_signal_status` (NEW/EXISTING/CHANGED/REMOVED); D&T and Hoops always carry a status. `test_nba_policy_fields.py` 13/13.
- [x] `master_betsheet_pos_ev` follows the required field list and adds an interactive HTML view. Actual pre-bet cash and look-back research cash are separate columns, superseding the earlier same-day look-back-only and no-Bet-status choices. `test_nba_master_view.py` 8/8. Real Dec 8 23:15Z rebuild: model columns unchanged.
- [x] `gambling morning` no longer captures Bovada; lines are supplied manually (`--board`). The 7 AM task prepares results and look-back cash only. `test_cli_morning.py` 6/6.
- [x] D&T history: 62 Nov 9–16 values, all retrospective (captured after tip); no pregame D&T ever captured. Forecast Card Dec 6 artifact verified (`237e58e1…`).
- [x] Hoops EV removed (user decision 2026-12-08); contract maps the runtime columns as `removed`; `daily --hoops-probabilities` withdrawn.
- [ ] D&T pregame source: the public page reveals a game's prediction only after it is final (live check Dec 9 ~04:45Z), so scraping cannot give pregame values; the subscription route awaits the user.
- [x] Hypothetical-unit backtest/paper columns removed from `betsheet_v1` (user decision 2026-12-08). `test_nba_policy_fields.py` 14/14; full suite 541 OK.
- [ ] Final certification after one week of clean daily runs with the new fields.

Full suite: 540 tests, OK (5 skipped).

## NBA morning run — 2026-12-09 (Claude Code)

- [x] User decision (2026-12-09): the 7 AM run records yesterday's results, refreshes look-back cash, captures Bovada lines, scores and writes the bet sheet. This supersedes the 2026-12-08 manual-only rule. `--board` still scores a pasted board instead. A failed capture stops the run. `test_cli_morning.py` 7/7.
- [x] The scheduled task registers with StartWhenAvailable and WakeToRun (`docs/operations/morning-routine.md`). The 12/9 7:00 start was missed and its next run had moved to 12/10.
- [x] Without `--date`, `morning` scores every slate in the capture from today onward. The 12/9 8:02 capture held only Dec 10 and Dec 11 games, and the old today-only run stopped `BLOCKED`. `test_cli_morning.py` 10/10.
- [x] `morning` runs `ingest --all` after the capture, so every capture reaches `quote_observations`/`line_movement`. They had last been fed on Nov 12; 13 captures were pending. Tested on a copy of the live database: 2 real Dec 8–9 captures ingested (48 NBA quotes). `test_cli_morning.py` 11/11.
- [x] Reproduction record per NBA run: `features_r4.csv` / `features_r3.csv` hold the 28 model inputs per game from the frozen core at the slate date, checked against the scorer. The run also keeps a copy of the capture and records the history file name, uncommitted code changes and the library versions. `python -m gambling reproduce RUN_DIR` re-scores a run and compares the results. Real Dec 8 23:15Z run: inputs hash-match; R4/R3 forecasts within 1e-9 (2 values differ by ~3e-17 across numpy/scipy builds); features not stored, since that run predates the change. `test_nba_reproduction.py` 4/4.
- [x] Rolling run archive (user decision 2026-12-09). Every NBA run stores the context outside the model/tier calculation: the accounts import and tickets behind cash, bet status and exposure; the look-back report; registry roles at quote time; the previous run's signals. It then seals the folder (`run_archive.json`). `archive verify` checks a seal; `archive backfill` seals older runs without overwriting anything. The morning task mirrors `data\daily` and `data\captures` to Google Drive. `test_nba_reproduction.py` 6/6.
- [x] Nightly database snapshot to Google Drive (user decision 2026-12-09). `db backup` uses the SQLite backup API, an integrity check, xz and SHA-256 manifests, and keeps 14. It runs from the 7 AM task. The repository and live data stay local, because SQLite and `.git` must not run from a synced folder. `test_db_backup.py` 2/2.

## NBA sheet shape — 2026-12-09 (Claude Code)

- [x] One sheet per run (`gambling/pipeline/nba_run.py`). `daily NBA` (no `--date`) scores every date in the capture from today into `data/daily/NBA/runs/<run date>/<run id>/` and writes one combined sheet; per-date records go under `slates/<date>`; the whole run is sealed. Signal Status compares each date with the latest earlier run that scored it. `test_nba_run.py` 6/6.
- [x] Research (broad V3) signals are shown once per contract under the V3 release with role Research. Segment/Tier lists the frozen releases' own tiers (previously mislabelled "broad V3 Pass").
- [x] Adjusted Kelly on every positive row with an `Adjusted Kelly Basis` column. Release values are kept; signals without one get an uncalibrated 1/4 x Full Kelly shadow until ChatGPT's calibrated V3 shrinkage is approved. `test_nba_master_view.py` 9/9. Full suite 561 OK.
- [x] Attribution workstream (spec `docs/betsheets/attribution-spec.md`, D1–D5 approved 2026-12-09): ticket → sealed sheet-row linker (`accounts link`), Actual Cash P&L and Bet Status from the links, broad V3 research look-back by EV bucket, weekly P&L package (`accounts weekly-report`). First real link: accounts import 6 reconciled; 1 signal (price difference) and 2 against-model NBA tickets; 20 NBA tickets fall in the Nov 29–Dec 7 run-archive gap. Tests: `test_sheet_links.py`, `test_weekly_report.py`, `test_nba_policy_fields.py`.
- [x] ChatGPT reviewed the weekly package format (2026-12-09): approved with adjustments, built (spec §10): reason codes, auditable links, EV bucket keys incl. negative/unavailable, CT Monday–Sunday weeks plus to date, expected P&L and calibration sums, reconciliation by ticket ID, stake and P&L. Open: ChatGPT to confirm `retrospective_shadow` and the unused `derived_complement`.
- [x] NBA sheet: "P&L Current To" column after Historical Bet Count: the last weekly P&L summary's cutoff, Central time (Berg 2026-12-09). Fixed 2026-12-10: the per-run sheet showed a dash because the date was read off the saved rows; it now comes from the run's archived accounts context.
- [ ] NFL adopts the attribution columns with the bet-sheet standard (linker already covers NFL runs).
- [x] The NBA sheet is the standard for all bet-sheet migrations (user decision 2026-12-09): `docs/betsheets/betsheet-standard.md`, with a per-sport adoption checklist.

## NFL model-data import (F9) — 2026-12-09 (Claude Code)

- [x] Stage `NFL_BETSHEET_AUTHORITY_V1` in the model-data store and replay its four boards from database pins: 157/157 exact. Applied to the live database after a verified backup.
- [x] Register the nflverse schedule and the pinned nfelo file as content-versioned datasets. Live import added 2 versions with no conflicts; `sync reconcile` lists no issues. Parameter files were already registered as release artifacts.
- [x] `daily NFL` pins each recorded run's inputs and outputs.
- [x] Pin a live NFL run: Week 14 run `20261210T142515Z`, 6 pins.
- [x] F8 part 2 (2026-12-10): NFL runs are sealed; `archive verify`, `reproduce` and `archive backfill --sport NFL` work on them. On copies of the two real Week 14 runs every bet-sheet probability, EV, Kelly and tier was identical, and backfill changed no existing file. `test_nfl_archive.py` 9/9.
- [x] NFL schedule: `scripts/register_nfl_task.ps1` registers daily and pre-kickoff runs through Week 18.
- [ ] Certify NFL after a week of clean scheduled runs (each `INTACT` and `REPRODUCED`).

No model role, tier, probability, sizing, recorded score or P&L changed. Details: `docs/model-data/README.md`.

## Authoritative project rules (2026-11-29)

- Reaffirmed the existing AGENTS.md rules as mandatory settings in `docs/engineering-policy.md`, with explicit authority links in both assistant entry points.
- Made provenance, pregame scope, parlay validation, immutable evidence, testing, and research/development workflow requirements explicit in the canonical contract.
- Added regression coverage for authority links and required workflow documents. No model outputs, tiers, EV/Kelly, frozen evidence, account records, or real P&L changed.
- Local verification: `python --version` failed because the WindowsApps executable is inaccessible. Local tests, audit, and replay remain unverified; GitHub CI and review are required before merge. See PR for actual whitespace-check and CI results.

## NHL history reconciliation (2026-11-28)

- [x] Reconcile the rebuilt NHL master against official 2020–21 through 2024–25 finals. See the [November 28 research decision](docs/research/decisions/2026-11-28-nhl-history-and-segment-readiness.md).
- [ ] Recover the frozen NHL v0.1 registry and provenance-complete historical ML/PL/OU pairs for the unchanged replay and subsequent chronological discovery.

## NCAABB Plan B cash-source checkpoint (2026-12-05 CT)

- [x] Compare the Dec. 4-5 research betsheet's Nov. 24 cash label with the prior Dec. 1 cash refresh and inspect the local accounts schema read-only. Record evidence and the schema mismatch in `docs/research/decisions/2026-12-05-ncaabb-plan-b-cash-freshness.md`.
- [x] Locate the Dec. 1 export in the local schema-4 accounts DB. The `wagers` view is the old 84-row baseline; `tickets_after_baseline` holds 194 later settled NCAABB rows. Three baseline rows lack Bovada references; their source-transaction lineages were independently matched while the missing references remain explicit.
- [x] In the local worktree, execute the read-only schema-aware baseline-plus-later cash manifest and add a synthetic schema-4 regression fixture. Open/void exclusions, source hash, backup, settled cutoff, IDs, integer cents, and market controls passed. No raw account ledger or database was added to Git.
- [x] Validate the saved Dec. 6 artifacts: all 336 JSON contracts match the Excel `All contracts` sheet exactly; the 22 positive rows match across JSON, CSV, and Excel exactly. Confirmed five worksheets and 28 matchups.
- [x] Audit original V4 score links against raw wager placement timestamps. Four later-settled singles pass exact quote, score-completion, placement, and segment checks across 3 groups; 21 baseline matches are excluded (11 scores after placement, 10 with file-modification time only). The remaining baseline-open match settled as a two-leg ticket and is outside the single-market cohort.
- [x] Join the verified subset to the private schema-aware cash export and reconcile coverage against 278 settled singles. Verified segment cash is [amount held privately] risk and [amount held privately] P&L; other wagers remain unattributed pending original prebet evidence.
- [x] Recover the Dec. 3 original paste/reference archive and the Dec. 5 102-game pasted board with all 55 embedded feature fields. The exact Dec. 5 paste matches all 1,122 team/line/price fields; frozen V4/V5 replay passes 5,100 checks. See `docs/research/implementations/2026-12-06-ncaabb-plan-b-input-recovery.md`. A new Dec. 7 paste is not needed for this archival research work.
- [x] Refresh the recovered Dec. 5 research board with the reconciled Dec. 1 settled-cash export. Verified 1,224 contracts, 90 positive signals, and five workbook tabs; Excel round-trip and JSON/CSV row parity passed. Added an interactive in-chat display for all 90 signals. Frozen replay and archival quote-timing limits remain explicit.
- [ ] Remaining Plan B gates: B5-B7 historical attribution coverage, B14 fresh feature-input certification, and B15 generalized fresh-date adapter certification. B18 display and B19 workbook generation are complete for the recovered Dec. 5 archive. Plan B stands at 34/39 provisionally complete (87.2%). See the input-recovery report and `docs/research/implementations/2026-12-07-ncaabb-plan-b-cash-export.md` for gate-by-gate status.
- [x] Adopt detailed reporting for every scheduled model-work run across all sports; policy and both assistant entry points updated. NBA/NHL automation prompts updated; NHL remains paused.

## NFL consolidation (PR #73 implementation, 2026-12-14)

- [x] C15 strict INTACT seal gate (linker /3), unconditional vs decisive probabilities, matched expectation cohorts (weekly report /3), canonical NFL look-back keys, full-contract semantic reproduction with archived authority, dual-run inventory hardening.
- [x] C23 model-only exchange view of sealed NFL runs; daily NFL pins use it; store inventory; `sync push` redacts account-bearing pins from the outbox copy.
- [x] C16 database-only reproduction of all 12 Week 14 runs on a live-DB copy (REPRODUCED_FROM_STORE, semantic EXACT).
- [x] C17 model-only exports + PR #73 comparator run (receipt `docs/research/nfl/2026-12-14-nfl-consolidation-model-only-receipt.json`).
- [x] Owner decision (2026-12-14, option a): live store keeps the 22 account-bearing NFL pins; `sync push` redacts them from the outbox copy (rehearsed on a live-DB copy: 22 pins, 11 runs, verify ok).
- [x] PR #79 independent verification findings corrected (explicit chronology, probability validation, common retro schema, typed semantics, full view conservation, new_vs_previous and v1 rebuild, whole-database outbox scan with private staging, tightened guard).
- [x] Scope change 2026-12-15 (personal app): privacy scans report instead of block; no further security work; only rule kept: no account data committed to the public repo.
- [x] PR #79 CI (2026-12-15): `tests/test_nfl_exchange.py` runs the frozen scorer, so it is skipped where the model environment is absent and runs in the `modeldata` CI job.
- [x] C18 real 2026-12-15 import with linker /3 (DQ run 7 PASSED, link run 1, weekly report balanced).
- [x] C19 watch week closed 2026-12-17: every completed run CERTIFIED; two stale-capture failures documented (owner accepted). C5 met on three Week 15 slates.
- [x] C20 repository consolidation authorized for integration via PR #79. [Independent C15/C17 verification](docs/research/decisions/2026-12-18-nfl-consolidation-verification.md) completed December 18. SQLite trailing-comment compatibility fixed without editing migrations. This workstream closes on merge.
- [ ] Separate operational follow-up for Claude Code: verify the deployed V4 commit and scheduled week. No change in release authority.

## NBA morning run: unpriced future date (2026-12-15)
- [x] A date whose games are all `NOT_OFFERED` is reported as `NO_PRICED_GAME` instead of stopping the run (`gambling.pipeline.common.priced_games`, `nba_run.run_nba_board`; test `test_unpriced_future_date_is_reported_not_fatal`).

## Temporary worktrees (December 18, 2026, local)

- [x] Adopt the [worktree checks](docs/branch-strategy.md#worktree-checks). Verified three merged tips against fetched `origin/main` at `895bb76` with `git merge-base --is-ancestor` and removed their checkouts. Moved NFL phases 1 and 2 under `.worktrees/Sports-Betting/`. Verified all five branch tips and matching SHA-256 hashes for the history database copies. No model or accounting changes.

## NBA betsheet priorities — December 21, 2026

- [x] [P0 attribution copy replay](docs/reconciliation/2026-12-21-nba-p0-verification.md) verified placement gates, sealed receipts, prior-version protection and cash conservation.
- [x] Independently checked the official game book against the original placement records and captured outcome IDs. Linker /5 preserves the original model views on replay.
- [x] Verify atomic publication by injecting a ticket insert failure and checking the prior link version remains intact.
- [x] [P1 NBA cash attribution](docs/reconciliation/2026-12-21-nba-cash-windows.md) calculates distinct ticket counts and settled net P&L for four complete Central weeks and YTD across local deliveries. Full-year reporting awaits continuous account coverage from January 1.

- [x] Adopted the [standing NBA chat layout](docs/betsheets/nba-inline-layout.md) for new and updated sheets. December 19–20 pasted board verified against 72 model rows, four active signals and two distinct contracts. Four NBA priority tests passed.

The 7 AM Central job recorded 6/7 clean mornings through December 21. All 35 original files verified intact on recheck. RC1 has 2/30 pairs and Kelly has 0/30 qualifying dates.
Both December 20 refreshes passed. The next check is the live closing-feed audit. See the
[NBA delivery contract](docs/betsheets/nba-inline-layout.md).

### High priority

- [x] Evaluate paired pregame markets on incomplete boards with frozen V3 research only. Keep incomplete native inputs unscored and retain all missing sides.
- [x] Include signed American odds alongside each selection in the short sheet, inline view, CSV and Excel.
- [x] Generate a standardized chronological interactive NBA chat view with filters, counts, comparison EV, Kelly, cash and evidence.
- [x] Generate a rolling seven-day dashboard from morning log attempts, capture receipts, sheet counts, seals and frozen replays.
- [ ] Review after seven consecutive clean mornings, December 22 at the earliest. Recheck capture receipts, archives, sheet counts and frozen replays before certification.
- [x] Reconcile the two Clippers names in research and preserve the frozen evidence. The production block remains active pending the separate RC1 evaluation below.

### Medium priority

- [x] Implement [closing-line tracking](docs/operations/nba-clv.md) with independent pre-tip observations, a same-line price comparison and separate point moves. The December 19 baseline had no qualifying close across 120 model rows.
- [x] Verified December 21 [closing recovery](docs/operations/nba-clv.md#recovery-after-a-missed-tip) and feed audit on 10 events. The sealed report covers 528 model rows, including 48 outside the closing window for Denver at LA Clippers. No pending rows. All 44 focused tests passed and the offline recovery reproduced the CSV and feed audit byte for byte.
- [ ] Compare overall and conflict-free coverage on additional slates before changing sampling.
- [ ] Calibrated research Kelly. Validate uncertainty and shrinkage on chronological held-out data before considering a versioned replacement for the labelled display shadow. Keep exposure/dependence gates and require separate approval.
- [x] Deploy independent noon and 5 PM Central refreshes with sealed snapshots, change reports and separate logs. Preserve the original pre-bet record and flag stale or absent prices.

[Implementation checks and historical replay results](docs/reconciliation/2026-12-18-nba-sheet-priorities.md)

## NBA certification — December 18, 2026

- [x] Keep manual tests and extra task launches in the dashboard audit table outside the scheduled streak. Preserve the morning log and replay gates. A manual pass never fills a missed or failed morning.
- Verification: python -m unittest tests.test_nba_priorities tests.test_cli_morning (15 passed). Includes delayed start, explicit manual, extra launch, missing day, failed scheduled run and exact legacy annotation matching.

## Worktree maintenance (December 18, 2026)

- [x] Install the [local Windows cleanup task](docs/operations/worktree-cleanup.md). Check origin/main every 15 minutes and verify a standalone recovery before retiring idle merged temporary checkouts. Preserve branch references and leave unresolved work in place.
- Verification on Windows with Python 3.12.7 passed all 12 tests using python -B -m unittest discover -s tests -p test_worktree_cleanup.py -v. The first scheduled run returned 0, observed the merged NBA checkout and protected the initial NFL checkout, locked deployment, active research and primary repository. Removal and recovery tested on disposable repositories. No scoring or accounting changes.

## NBA intraday and identity follow-up — December 18, 2026

- [x] Intraday implementation for noon and 5 PM CT with fresh Bovada snapshots, sealed movements and separate task logs. Noon passed. The 5 PM boundary fix merged in #103. Both December 20 checks are scheduled.
- [x] Research-only Clippers identity reconciliation and paired structural comparison on four sealed slates. [Evidence and next gate](docs/reconciliation/2026-12-18-nba-clippers-intraday.md).
- [ ] RC1 prospective shadow evaluation approved and active. December 19 had no Clippers matchup on the morning board, 0/30 pairs and no confirmed misses. Keep R4 unchanged pending finals, evaluation and separate approval.

### NBA inline and intraday verification — December 19, 2026

- [x] Carry the NBA evidence and multi-date rules into the permanent [eight-column chat layout](docs/betsheets/nba-inline-layout.md). Keep the full exports.
- [x] Reproduce the 5 PM tip boundary and isolate started or live events before scoring. The [isolated replay](docs/operations/morning-routine.md#nba-intraday-refresh-2026-12-18) preserved 18 upcoming quotes and recorded 36 model rows on a database copy.
- [ ] Check the next automatic refresh against its raw capture and exclusion report. The historical blocked attempt remains unchanged.

## NCAAFB postseason research refresh (December 18, 2026, local)

- [x] Verified all four missing Week 13 results. Repeating the original 480-row experiment changed 96 Shadow EVs and zero tiers.
- [x] Added [the 2026 refresh command](docs/sports/ncaafb.md#december-2026-postseason-research-refresh), fresh market and scoreboard archives, game coverage, and a fail-closed playoff opponent check. Original model authority is unchanged.
- [x] Ran `python -m gambling ncaafb-refresh` and `--replay data/daily/NCAAFB/2026-12-18/20261218T193002Z_ce5bd187`. Input and frozen output hashes matched. The run yielded 35 confirmed games, seven pending listings and one positive row. Verified both HTML views and reopened the workbook. Local evidence is in that run's analysis_report.md and run_receipt.json.
- [x] Ran `python -m unittest discover -s tests -p "test_ncaafb*.py"` (237 passed) and `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` (passed).
- [x] Recheck opponents on every pull and extend the research calculation to confirmed semifinal and title games.

The final December 18 snapshot is `data/daily/NCAAFB/2026-12-18/20261218T194143Z_4f427476`. It includes four bowl finals and excludes the live game. Replay `20261218T194154Z_52552656` matched and the positive set was unchanged. The wider suite ran 1,355 tests with 70 skips, three Windows temp database cleanup errors and three parlay hash failures from local line endings. All nine checked parlay assets matched their Git HEAD digests. See the final run's analysis_report.md for details.

### NCAAFB phases 3–5, December 18, 2026

- [x] Implement a pinned Windows morning job, archive separate source clocks, track changed prices, lines and new positives and support offline replay. See [deployment and test evidence](docs/research/implementations/2026-12-18-ncaafb-refresh.md).
- [x] Investigate ML restrictions and spread thresholds. Integrate published SP+ as an unverified comparison. Evaluate outcome-only margin, win and total candidates on 119 held-out games. [Keep the existing authority](docs/research/decisions/2026-12-18-ncaafb-bowls.md).
- [x] Grade eligible pregame research records, aggregate calibration and paper performance, and read verified account cash separately with an explicit reviewed-link gate. No history or account writes.
- [ ] Collect future finals and extend reviewed pre-bet links when evidence exists. Historical market validation requires authentic pregame Bovada prices for the seasons being tested.

## NBA betsheet priorities — December 20, 2026

- [x] [R3 shadow total consistency](docs/reconciliation/2026-12-20-nba-r3-shadow-total.md) · Reproduced the native probability mismatch, separated the V3 research row and replayed both December 21 inputs with R4 parity.
- [ ] December 21 after 7 AM CT · Verify the scheduled run, sealed exports, R3 coverage, input pins and certification dashboard. Preserve the audit trail if blocked.

The 7 AM Central job has **5/7 clean mornings** through December 20. RC1 has **1/30 pregame pairs** and Kelly has **0/30 qualifying dates**. Both studies remain research-only.
Both automatic refreshes passed. December 20 closing coverage was **7/10 games** under the existing calculation and **6/10** excluding disputed feeds. Next verify the December 21 morning run and first live conflict audit. See the

### Medium priority

- [x] PR #104 · December 20 verified 14 pulls and 21 sealed reports. Across 300 final model rows, 128 matched, 88 moved and 84 lacked a verified close.
- [x] P1 [closing feed audit](docs/operations/nba-clv.md#feed-status-audit) · Detect status conflicts, retain event modification times and flag reversed timestamp ordering. Replay flagged four games including Oklahoma City at Atlanta. All original fields matched across 5,640 row instances.
- [ ] Verify the sealed feed audit on the next live closing window. Compare both coverage measures over additional slates before changing sampling. Keep the five-minute timer and ten-minute window.
- [x] [Kelly calibration pilot #107](https://github.com/jbergmann56/sports-betting/pull/107) evaluated 55 games and 165 paired markets from Dec 8–18. Only six V3 signals qualified, five in development and one later. The development quarter-Kelly gain reversed without Dec 10. Keep the one-quarter display uncalibrated. Five synthetic checks and a repeat of the aggregate analysis passed.
- [x] [Kelly forward study approved](https://github.com/jbergmann56/sports-betting/blob/0dfdcd8cc473510fb2a3c23718dcb78fa2e3fbee/docs/research/decisions/2026-12-19-nba-kelly-forward.md). Collection checks at 8:20 AM, 12:20 PM and 5:20 PM CT from Dec 20. Initial count 0/30 distinct qualifying dates. R4 and the uncalibrated quarter display stay unchanged.
- [x] December 20 Kelly checks complete · Three public runs, nine original observations without a qualifying signal, 24 repeat records and one Clippers identity exclusion. **0/30** qualifying dates. Continue automated collection with no early validation review.
- [ ] Lock the research comparison after 15 qualifying dates with finals. Evaluate the next 15 separately and report after all 30. Require separate exposure, dependence and authorization review before any production sizing change.

## NBA certification — December 20, 2026

- [x] December 20 scheduled run `20261220T130321Z` exited 0. Capture `20261220T130318Z_635b38` matched the pinned input. SQLite confirmed 10 games, 60 distinct quotes and 120 model rows. The 7:07 AM CT dashboard recorded an intact archive and reproduced R4/R3 replay. Two more consecutive clean mornings are required for review.

- [x] December 16–19 were clean. December 19 scheduled run `20261219T130321Z` exited 0 with 48 rows, an intact archive and a reproduced replay. The December 18 evening manual failure remains visible and excluded.

## NBA intraday and identity follow-up — December 20, 2026

- [x] December 18 manual refresh passed. All 24 rows had no previous price for that slate.
- [x] December 19 noon refresh succeeded. The 5 PM capture `20261219T230002Z_6fa864` still offered Portland at Charlotte after tip. The isolated replay excluded those six sides, preserved 18 upcoming prices and recorded 36 model rows and 25 pins on a copy.
- [x] PR #103 · December 20 noon and 5 PM CT both exited 0 with intact archives and 27 verified pins each. Noon retained 60 prices and 120 model rows. At 5 PM two live and two tipped games were excluded, leaving 30 prices and 60 rows.
- [x] Retrospective RC1 comparison covered 15 Clippers games (3 morning pins and 12 reconstructions) and 116 controls. The owner approved [prospective shadow evaluation](https://github.com/jbergmann56/sports-betting/blob/3890447222847c51dfa6e4ab11584abf899b83b5/docs/research/decisions/2026-12-18-nba-lac-shadow.md).
- [ ] Collect 30 pregame pairs at the daily 8:10 AM Central check. **1/30** through December 20. December 19 had no Clippers game on the morning board. Indiana at LA Clippers (event `34938002`, 9 PM CT) froze at 8:11:12 AM CT using only the scheduled capture. Verified candidate pins, audit and pair seals, and capture quote hash. No confirmed misses, one pending final. Never backfill.
- [ ] After 30 matched finals, review paired Brier loss with weekly uncertainty, margin and total errors, and log loss. Keep R4 and its split guard unchanged unless separately approved.
- [ ] Continue [Plan B research](https://github.com/jbergmann56/sports-betting/pull/60) independently of certification and [RC1](https://github.com/jbergmann56/sports-betting/pull/96).

### NCAAFB morning comparisons · 2026-12-19

- [x] Integrate the existing 7 a.m. refresh (8d0260f) with main (3d47738)
  and publish both frozen phases separately from R13 and the 8 a.m. review.
- [x] With NCAAFB_DATA pointing to the private data root,
  `python -m unittest discover -s tests -p "test_ncaafb*.py"` passed 252 tests.
  `python -m unittest scripts.research.test_ncaafb_p6 scripts.research.test_ncaafb_p7 tests.test_chat_display`
  passed 34 tests. `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` passed.
- [x] Archived run 20261220T034301Z_f480a9cb reproduced 350 original rows
  and both sets of 204 priced forecasts. Twelve new rows remained unscored.
  The sealed 34-game commitment stays independent of all new daily quotes.
- [x] Integration check against e256769. The same commands above passed 253
  NCAAFB and 34 research/display tests plus the original replay.
  `python -S -m unittest tests.test_ncaafb_morning_phases` passed the core
  command test and skipped five model tests without NumPy and SciPy.
  Offline browser checks on the merged template passed for the 770-row view.

### NCAAFB morning postseason challenger · 2026-12-20

- [x] Add an outcome-only view to the 7 a.m. combined sheet on base
  `0ec240e7c637c026acb30aa652cf543704aea259`. Preserve both 8 a.m. validations.
  See [study and hashes](docs/research/decisions/2026-12-20-ncaafb-postseason-challenger.md).
- [x] With `NCAAFB_DATA` set, `python -B -m unittest discover -s tests -p "test_ncaafb*.py"`
  passed 258 tests. The December 20 board was blocked before the seal.
  A later selection simulated in memory matched all 31 forecasts and four exclusions.
  The staged combined view matched the archived 770-row ledger, 166 positive
  signals and coverage CSV byte for byte on run 20261220T135033Z_24fd1e67.
- [x] `python -B -m unittest scripts.research.test_ncaafb_postseason scripts.research.test_ncaafb_p6 scripts.research.test_ncaafb_p7`
  passed 24 tests. `python -B -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution`
  passed. No historical price, score, authorization or cash changes.

### NCAAFB combined morning report · 2026-12-21

- [x] Make the combined betsheet primary for fresh runs. Preserve root R13
  history, both original 8 a.m. validations and independent verification.
  Base `1c3f89b141a2367a383e0f66af3eea3edea7163e`. No historical score,
  eligibility, sizing, role or cash changes.
- [x] `python -B -m unittest discover -s tests -p "test_ncaafb*.py"`
  passed 263 tests with the model environment and private archives. The
  December 21 run `20261221T130003Z_8051da27` replayed 0 positive R13
  rows and 170 combined signals, 90 distinct sides and 35 games. The
  original and combined ledger hashes matched. The original golden replay
  `python -B -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` passed.
- [x] The private Phase 7 archive test tried to create a new pregame lock
  after kickoff and correctly refused it. Running the Phase 6, Phase 7,
  matched and postseason tests with a temporary copy of the verified
  original commitment in place of new lock creation passed 31 tests.
  Neither the lock function nor the validation checkouts changed.

## 2026-12-21 — NCAABB original cash attribution

Implemented an opt-in running account history store and independent 4W and calendar coverage checks. The backup replay and synthetic chronology, duplicate, authorization and new-settlement checks passed. Broader calendar history still requires complete reconciled account evidence. No promotion of a new model or changes to original settlements.

### NCAAFB postseason challenger moneylines · 2026-12-21

- [x] Add eligible, post-seal moneyline EV and diagnostic Full Kelly to
  combined comparisons, filters, workbook, CSV and positive counts. Preserve
  zero allocation, original records, both 8 a.m. cohorts and Phase 6/7 overlap.
  Base `d6d1c0c0582ce4309b36077314d253840e1ae228`. The existing 7 a.m.
  task remains pinned until a separate deployment.
- [x] `python -B -s -m unittest discover -s tests -p "test_ncaafb*.py" -v`
  passed 264 tests with private data, including 62 priced sides and eight
  blocked sides on the 7 a.m. snapshot. `python -B -s -m tests.golden.replay
  --fixture NCAAFB_20261102 --require-execution` passed with identical results.
  `python -m gambling audit` and `python -m gambling replay --date 2026-11-11`
  exited 0.
- [x] Reprice a private copy of `20261221T165526Z_3c52c491` with
  `morning_phases.publish_daily` and `morning_report.publish_primary`.
  Parent receipt SHA-256 `963ef47e6a4cfdbd81e32914098552c47e183892a7cf51d2cf5d3561eb525ef3`.
  Selection 16:55:41 UTC, quote 16:50:37 UTC, comparison 18:46:18 UTC.
  All 748 existing records matched apart from the new scoring clock.
  Of 68 challenger rows, 60 scored and 26 were positive. Four repeat
  appearances stayed blocked. CSV, interactive board and Excel matched on
  all 191 positive rows and 89 distinct sides. No settlement, retroactive
  authorization, new probability model or validation change.
- [x] `python -B -s -m unittest discover -s tests -v` ran 1,623 tests.
  1,550 passed, 70 skipped and three unrelated parlay SHA-256 checks
  failed with Windows CRLF conversion. Verified those files differ from
  Git only in line endings. All five `test_parlay_research_v3.py` tests
  passed in a separate copy using unconverted `git show d6d1c0c:<path>`
  bytes. Archived evidence was left untouched.

### NCAAFB shared betsheet · December 26, 2026

- [x] Install the reconciled version 16 task. Verify the same six historical
  CSVs against the integrated version 17 build and the effective-time display
  against the approved postseason role decision.
- [ ] Include this reconciliation in the next coordinated main runtime
  deployment with migration 0017. Verify the first fresh primary receipt.

- [x] Reconcile the December 21 consensus work with the operational combined
  refresh. Share ticket, signal and role evidence across the master, workbook
  and eight-column views. Retain both 8 a.m. validators and the 7:30 a.m. task.
- [x] Verify the original consensus and the later 24-game board. Record
  [commands, releases and results](docs/reconciliation/2026-12-26-ncaafb-betsheet-parity.md).

### NCAAFB three-model moneyline consensus · December 21, 2026

- [x] Add an optional eight-column consensus view, linked HTML, workbook
  tab, CSV and report count to combined morning runs. Keep Positive EV as
  the default. Preserve original scoring, eligibility, EV, tier, allocation,
  cash, the R13-only path and both 8 a.m. validations.
- [x] Base `f670ddc8c4a4198fce3aa8fdadd75d31194e2cf6`. On a private copy
  of `20261222T051819Z_de87e139` (Bovada 05:15:01 UTC on December 22,
  original combined score 05:18:37 UTC), replayed the same frozen releases
  through `publish_daily` and `publish_primary` at the archived scoring time.
  22 selections, 66 rows, exact match to prior filtered CSV SHA-256
  `7b287c9e3ee6b3b25e75d38cbb6801ca41733a339d85d8c59039a789c82fb568`.
  The 792-row combined ledger, 179 positives, coverage and original R13
  outputs matched. Old archives were left in place.
- [x] With private data, `python -B -s -m unittest discover -s tests -p "test_ncaafb*.py" -v`
  passed 265 tests. `node tests/inline_boards.cjs`, `python -m gambling audit`,
  `python -m gambling replay --date 2026-11-11` and `python -B -s -m tests.golden.replay
  --fixture NCAAFB_20261102 --require-execution` passed. Python 3.13 offline
  `python -B -s -m unittest discover -s tests -v` with openpyxl and tzdata
  ran 1,634 tests with 230 skips and no failures.

## NCAAFB moneyline internal-SRS gate (2026-12-22)

- [x] Gate input decision (Berg 2026-12-22): engine SRS, cutoff 10 unchanged.
- [x] `internal_srs.py` and `ml_rule.py` with tests; frozen-feature parity on the 2026-12-22 run.
- [ ] Recalibrate or confirm the cutoff on the engine scale (needs the Week 12-13 archived rows and ChatGPT review).
- [ ] Decide whether to add the rule as a release in the 7 AM `ncaafb-refresh` combined sheet (pinned hashes and row counts need their own change).
## 2026-12-22 · NCAAFB ticket linker and 4W / YTD cash

- [x] `gambling/accounts/ncaafb_rows.py` reads sealed NCAAFB run ledgers. `sheet_links.SPORTS` adds NCAAFB.
- [x] `gambling/betsheets/ncaafb/cash_view.py` fills the inline 4W and YTD cells and the daily ledger cash columns from verified links.
- [x] `python -B -m unittest tests.test_ncaafb_links -v` passed 22 tests on synthetic fixtures. The NCAAFB subset passed 286 tests (4 skipped).
- [ ] Not yet run against the private accounts database. Run `accounts import`, `accounts link`, then a daily refresh, and check the link counts.
- [ ] The 7 a.m. task needs its deployment refreshed before the new cells appear in scheduled runs.
- [x] 2026-12-22: NCAAFB cash cells accept `VERIFIED_TRACKED`; `python -B -m unittest tests.test_ncaafb_links` passed 23 tests, NCAAFB subset 287 (4 skipped). First real link run on a scratch copy of the accounts data: one NCAAFB signal ticket, Western Michigan ML +425, Phase 6 and Phase 7 cohorts.

- 2026-12-22: NCAAFB daily workbook carries all cash datapoints (typed 4W/YTD columns, Hist. P&L/$/Bet from verified windows, `Account cash` and `Cash link coverage` sheets). Inline view development paused at Berg's direction. Tests: `tests.test_ncaafb_links` 26 OK; NCAAFB subset 290 OK (4 skipped).

- 2026-12-22: NCAAFB Model Comparison and SP+ Benchmark workbook sheets; artifact reconciliation recorded in `docs/handoff/NCAAFB_ARTIFACT_RECONCILIATION_2026-12-22.md` (five ChatGPT files not yet received; Adjusted Kelly still BLOCKED). Tests: NCAAFB subset 292 OK (4 skipped).

- 2026-12-22: SRS roles recorded: internal SRS gates the NCAAFB moneyline rule; published SRS is comparison only (Berg). PR #133 still to merge.



### NHL Plan B operational follow-up — 2026-12-08

PR #58 follows the already merged PR #23. Readiness publication, late-slate intake, independently dated history/scoring dispatch, and combined verified CSV/JSON/Excel delivery have passed offline acceptance. Native archived replay verified 90 quoted model records across 900 fields and 7,172 combined workbook cells; independent partial-market replay verified 24 numeric scores and 7,035 primary-view cells. B15/B16 are accepted for the manual offline release, not live quote freshness or complete results coverage. B13 (newer actual-settlement ledger and exact attribution) remains open; stale or unavailable actual P&L is explicitly labeled, not inferred. B17 follows final PR verification. Existing separate official-results, PuckCast and cross-assistant research work is preserved. No frozen model, tier, Kelly or authorization changes.

## NHL Plan B follow-up merged to main (2026-12-22)

Merges `sport/nhl` (`796e036`, includes `feature/nhl-pasted-betsheet` `993a57a`) into `main` (`8bd1b46`). This brings the code the ChatGPT-side Dec 14-18 NHL betsheets ran on: readiness and late-update (remaining pregame slate), mixed-date ledgers and verified mixed-date workbook delivery, newer `run_paste`, `partial_board`, `output_contract`, `official_schedule`, `inline_export`. No model, tier, release role, Kelly method or authorization change. Code merged without conflicts; the three documentation conflicts (this file, `docs/betsheets/shared-contract.md`, `docs/sports/nhl.md`) were additive and resolved by keeping both sides.

- [x] `python -m unittest discover -s tests -p 'test_nhl*.py'`: 288 tests OK.
- [x] `python -m unittest discover -s tests`: 1,890 tests OK (74 skipped), Python 3.13, 614 s.
- [x] Ported (PR after #148): the two NHL capture fixes from `codex/nhl-plan-b-continuation` — browser request headers on the score-endpoint capture, and `gameWeek` schedule-endpoint schema support in `official_schedule.normalize`/`verify_saved` (source `NHL official schedule API`); `run_paste` verifies saved evidence for both sources. `tests/test_nhl_official_schedule.py` 7 OK; NHL tests 290 OK; full suite 1,893 OK (74 skipped).
- [ ] Not merged: `codex/nhl-plan-b-continuation` (`a43c127`, Dec 1) as a branch. It rewrites shared core files (`gambling/db/migrate.py`, `gambling/modeldata/store.py`, `gambling/scoring/sheet.py`, `tests/golden/replay.py`) that `main` has since developed differently. Its two NHL capture fixes are ported (#150).
- [x] R4 (2026-12-22): ChatGPT Dec 14-18 runs pinned (7 `RESEARCH` runs, MATCH), Dec 14-18 pregame paper snapshots archived into child state checkpoint `c976ca27…` (5 single-game, 4 Grand Salami; Dec 11-13 have no run), 50 PuckCast/MomentumNHL/NHL score capture files registered. `scripts/nhl_r4_chatgpt_transfer.py`; details in `docs/sports/nhl.md` (R4). Pin guard: CSV per-column check (model ledgers no longer excluded for `authorized_stake_usd`), JSON link/zero-string rules, display/log text scan. `scripts/modeldata_delta.py` moves verified appended rows into the live DB natively (backup, one transaction, refuse on conflict, re-hash). Tests: `tests.test_nhl_run_pins` 13 OK, `tests.test_modeldata_delta` 3 OK, full suite 1,917 OK (74 skipped).
- [ ] R4 live apply: run `data\nhl_inline\r4_transfer\apply_r4.cmd` on the PC (delta `e364d256…`); rehearsed on a live copy (identical tables, re-apply 0, 16 NHL runs MATCH).
- [x] R5 (2026-12-22): official NHL finals Sep 29-Dec 22 (599 games, browser fetch, per-date hashes) registered as `NHL/GAME_RESULTS_OFFICIAL` (STAGED, 0 quarantined); quarantine rule respects distinct official game IDs. Tests: `tests.test_nhl_results` 10 OK.
- [x] B (2026-12-22): V11 state child checkpoint `2a26188d…` (Dec 5-21 finals; 110 Dec 14-18 paper settlements); `scripts/nhl_state_continue.py`. Grand Salami Dec 14-17 pending native HTTP finals (first `morning NHL` run).
- [ ] R5/B live apply: `data\nhl_inline\r5\apply_r5.cmd` (delta `ffb3a1c0…`). `scripts/modeldata_delta.py` now covers dataset tables; tests `tests.test_modeldata_delta` 4 OK; full suite 1,932 OK (74 skipped).
- [x] C (2026-12-23): `gambling/betsheets/nhl/master_sheet.py` writes the standard `master_betsheet_pos_ev` (columns 1-24 + NHL additions) and `betsheet_v1.csv` in every `paste` run; Signal Status vs `NHL_PREVIOUS_RUN`. `python -m gambling nhl momentum` parses the current MomentumNHL page into the V11 external spec (all games on six real captures; frozen V11 `load_spec` accepts it). Tests: `tests.test_nhl_master_sheet` 3 OK, `tests.test_nhl_momentum` 3 OK; full suite 1949 OK (74 skipped).
- Reconciliation evidence: `docs/inventory/NHL_RECONCILIATION_20261222.md` (private PC copy) / project doc `claude/NHL_RECONCILIATION_20261222.md`.

- 2026-12-22: NBA D&T EV from a games-page capture in the existing daily run (`--dunks-page`/`--fetch-dunks`, `gambling/pipeline/nba_dunks.py`); moneyline only; contract keeps specific D&T reasons. Public pregame Win/margin cells verified subscriber-only and scripted fetches 403, so the real 12/22 run had 0 of 36 rows with D&T EV (4 locked, 8 not pregame, 24 no spread/total conversion). `tests.test_nba_dunks` 16 OK; NBA/contract subset 197 OK.

## Bet-sheet schedule and `_current` copies (2026-12-22)

- [x] Revised the same evening: timetable is a setting file, `scripts/betsheet_schedule.json`, regular season only; NFL and NCAAFB 7:30 AM once a day; NBA (and NHL, NCAABB when they get a task) 7:00 AM and 4:30 PM. `set_betsheet_schedule.ps1` reads it, ends triggers on the last regular-season day and disables a task whose season is over (NCAAFB, regular season ended 2026-12-12). Tests: `tests.test_betsheet_schedule` 3 OK; full suite 1,925 OK (74 skipped).
- [x] (Superseded by the line above) Owner setting: every sport's bet sheet at 7:00 AM and 4:30 PM Central. `scripts/set_betsheet_schedule.ps1` sets the NBA morning (7:00), NBA intraday (4:30 PM; was noon and 5 PM), NFL (7:00, 4:30 PM; game-window and one-off runs removed) and NCAAFB (7:00, 4:30 PM) tasks after backing them up; installers updated to the same times; NFL waits for either NBA task.
- [x] `gambling/pipeline/current_copy.py`: each new NBA (morning and intraday), NFL, NHL (`daily NHL`) and NCAAFB sheet is copied to `data/daily/<SPORT>/<SPORT>_betsheet_*_current.*` with `<SPORT>_current.json`; a locked file keeps its previous copy; never fails a run. Tests: `tests.test_current_copy` 5 OK; full suite 1,922 OK (74 skipped).
- [ ] Apply on the PC: `scripts\apply_betsheet_update.ps1 -Commit <sha>` (copy with the commit filled in: `data\ops\20261223\run.cmd`; runtime deploy at the merged commit, NCAAFB runtime install, triggers).
- [ ] NHL (build A) and NCAABB automated runs: call `current_copy.publish` and register at 7:00 AM / 4:30 PM when built.

- 2026-12-22: NCAAFB schedule window extended to the 2027-01-25 CFP final (was 2026-12-12, which disabled the task during bowl season). Proposed; awaiting Berg's confirmation of the setting change. Tests: test_betsheet_schedule 3 OK.
- 2026-12-22: NCAAFB standard short sheet (master_betsheet_pos_ev, columns 1-24 plus additions) in the daily workbook and run folder. Tests: NCAAFB subset 312 OK (5 skipped). Not yet done: look-back columns (research), reproduce check, certification.

- 2026-12-23: `morning NBA` records sealed slates and relinks when the link run is stale (no hand-run `accounts link` after a linker change or Tuesday import); stale portable-runtime text in `docs/sports/nba.md` marked historical. `tests.test_cli_morning` 20 OK; scratch-copy relink 4 → 5, second call no-op.

- 2026-12-23 NHL A+E: `nhl morning` orchestrator plus the `Gambling NHL morning` task (7:00 AM and 4:30 PM, regular season). The offline rehearsal passed; the first live run is pending on Windows. Tests: test_nhl_morning 4 OK, test_betsheet_schedule OK.
- 2026-12-23 NHL D: account linker /7 adds NHL (sealed `nhl morning` runs only, research attribution). The master sheet fills actual cash columns 12–15 (YTD cohort) and Bet Status. Tests: test_nhl_links 9 OK; linker and weekly-report fixtures updated (the NHL ticket moves from UNSUPPORTED_SPORT to PRE_ARCHIVE).
- 2026-12-23 Linker /8 `user_paste_prebet` (approved separate basis, NHL and NCAAFB): `gambling/accounts/paste_links.py`, accounts migration `0007_ticket_paste_links`, weekly report /4 (`user_paste_links.csv`, `user_paste_segment_pnl.csv`). Strict `ticket_sheet_links` rows identical to /7 on a copy of the live accounts DB (1,845 rows); 84 NHL tickets gain paste links (66 exact, 17 price difference, 1 against model), 0 NCAAFB. Tests: test_paste_links 7 OK; with the linker, NHL, NCAAFB and weekly-report suites 86 OK.
  - [ ] Deploy to the scheduler checkout before any `accounts link` applies `0007` to the live accounts DB.
- 2026-12-23 NCAABB daily preparer, first pieces ([details](docs/sports/ncaabb.md#current-season-ratings-and-v4-feature-rows-in-progress-2026-12-23)):
  - [x] Point-in-time current-season SRS/OSRS/def-allowance generator (`gambling/features/ncaabb_current_srs.py`).
  - [x] V4 feature-row builder from a parsed Bovada paste (`gambling/features/ncaabb_feature_row.py`).
  - Tests: `tests/test_ncaabb_current_srs.py` 3 and `tests/test_ncaabb_feature_row.py` 5 (unittest; moved from `scripts/`). 8/8 OK on Windows; the CI golden-replay job runs them with the pinned model environment.
  - [x] `season_week` definition confirmed by Berg on 2026-12-23 (1 + whole weeks since the season's first game; decides V4's week-8 cutover).
  - [ ] Replace the zero prior anchor with the historical 2021–2025 rebuild, or measure its effect on V4.
  - [ ] Compute `srs_slope_28d`.
  - [ ] Score a live row set end to end on the pinned environment.
  - [ ] Wire into a daily NCAABB pipeline (not started).


- 2026-12-24: NCAAFB scheduled run records finals first and ingests the capture afterwards (scripts/morning_ncaafb.ps1). Not yet done: NCAAFB run archive seal and reproduce.

- 2026-12-24: NCAAFB runs are sealed with run_archive.json after publish; archive verify works on them. Not done: NCAAFB reproduce comparison, backfill of older runs.

- 2026-12-24: NBA morning relinks when slates were recorded after the latest link run (12/23: eight slates recorded three hours after link run 7). Rehearsal on live-database copies: every cohort equals the verified 12/22 figures. `tests.test_cli_morning` OK.
- 2026-12-24 NHL F prep: `scripts/nhl_certify_run.py` (structural checks plus a pinned-stack rescore; the Dec 14 real run reproduced within 2.2e-16). `nhl morning` exits as `NO_GAMES` on days with no games, and `morning_nhl.bat` logs a structural check. Tests: test_nhl_certify 3 OK, test_nhl_morning 6 OK.

- 2026-12-25: `deploy_runtime_main.ps1` finds a task's runtime from its program path when it has no working folder (NBA morning), so a redeploy from `runtime-main-20261224` no longer stops at the checks. Simulated on the four real task definitions; `tests.test_deploy_runtime_detect` OK (PowerShell not run in CI).

- 2026-12-25: NBA sheet shows one V3 research row per contract even when the per-release Signal Status or V3 EV differ (12/25 LAL −1 was listed twice). Real 12/25 run: one row. `tests.test_nba_master_view` OK.

- 2026-12-25: NCAAFB 12/24 and 12/25 scheduled runs are incomplete (no primary publication, no seal); error visibility added (refresh_error.txt, cmd redirect). Cause not yet confirmed.

- 2026-12-25: **NBA D2 signed off** by Berg: seven clean daily runs 12/19–12/25 (archive INTACT, replay REPRODUCED). Record `docs/research/decisions/2026-12-25-nba-d2-seven-day-signoff.md`. Next NBA item: per-sport snapshot after NFL's.

- 2026-12-25: NBA postseason out of scope (same approach as NFL, Berg): `run_nba_board` refuses dates after the regular season end in `scripts/betsheet_schedule.json`. `tests.test_nba_run.PostseasonOutOfScope` OK; NBA run, intraday, data-gate, morning and schedule subsets 70 OK.

### NCAABB shared calendar and captured comparisons • December 26
- [x] Integrated #177 via #186 at 25081a5. All four checks passed. Replayed 30 capture rows and 852 manual rows from the isolated install with runtime assets. Verified 1,764 historical windows. No matching Established history for the December 23 control.
- [x] Shared calendar across both paths. Checked 56 dates against the 2027 schedule. Added pinned capture evidence for V5 and T-Rank with a research worksheet. Ran python -m unittest with all tests/test_ncaabb*.py modules and tests.test_cli_morning on the pinned interpreter. 512 ran, 510 passed, 2 skipped.
- [ ] Full feature certification needs original timed transition vectors and parity of prior and slope inputs. Live comparison coverage needs the original same-capture V5 and T-Rank receipts. See [NCAABB](docs/sports/ncaabb.md).

- 2026-12-26: NCAAFB master sheet adds REMOVED rows (standard Signal Status); tests: NCAAFB subset 346 OK (5 skipped). Interactive filters (Role, Signal, Status, Bet status) come from the shared inline template.
- 2026-12-26 NHL betsheet parity (decision PR #189), items 2–5:
  - Shared projection plus a sealed board delivery. Week 8 display roles, original roles kept.
  - 4W and YTD cash, with an exact totals view; Grand Salami unavailable.
  - Instant ordering. Momentum note from capture status.
  - Grand Salami accepts pregame status `U`. Board check in certification.
  - Results: Dec 22 (198/37) and Dec 17 against ChatGPT (150/26), exact on identical inputs.
- 2026-12-26 NHL intake: alternate-ladder warnings no longer reject every game, and the Grand Salami rule is read from the event notes. The real 4:30 PM capture replays to 11 games, 204 rows, 35 positive, board VERIFIED. Tests: capture intake and Grand Salami 18 OK.

- 2026-12-28: NBA intraday (4:30 PM) relinks before scoring, as the morning run does, so import-day sheets show current cash. `tests.test_nba_intraday`, `tests.test_cli_morning` 34 OK.
