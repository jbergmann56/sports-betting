# NFL in-chat betsheet

Use the [shared eight-column betsheet](all-sports-inline.md) directly in chat with nfelo in the external EV column. This replaces the earlier NFL review template for all new boards and refreshes.

## NFL shared publication · December 26, 2026

Use the exact recorded and pinned NFL run for both the full review and its compact companion. For nfl/5 the scheduled publisher and both assistants use the same command path, `scripts.nfl_inline.export_inline`. Open the matching `data/daily/NFL/inline/<season-Www>/<run_id>.html` or regenerate it to a new private location with the command below. Preserve the eight columns, ten filters, Central sort and expanded details. Never substitute a nearby run.

~~~text
python -m scripts.nfl_inline RUN_DIR DATA_DIR PRIVATE_HTML
~~~

Keep the sealed ticket status, strict sample, 4W and tracked YTD coverage, opening and change from open. Phase 8 inputs are refused for nfl/5. Only an explicit retrospective request may refresh account fields. The overlay uses the shared NFL snapshot and row functions and keeps the sealed values if the link runs disagree. See the [verification and rollout plan](../handoff/NFL_BETSHEET_PARITY_2026-12-26.md).

## Historical nfl/4

Verify the sealed v4 archive against the actual board. Keep user read time separate from the feed timestamp and report mismatches or exclusions. Read the verified review payload after `const data=` in betsheet_interactive.html. Match ledger entries by unique contract ID and release ID. Keep roles separate, including shadow. Preserve conditional probability, diagnostic Kelly, prior prices and verified settlement cutoffs. Retain the complete Excel, CSV and JSON exports.
## Phase 11 verification

The NFL v4 projection is an offline presentation step. Use the current reviewed checkout, a verified sealed run and SQLite history. Verify the board against the actual source first. The command accepts a private, previously reconciled Phase 8 report and its independently recorded digest. Omit both cash arguments if no matching report exists. Use a new output path outside the archive.

~~~text
python -m scripts.nfl_inline RUN_DIR DATA_DIR PRIVATE_HTML --phase8 PHASE8_JSON --sha256 REPORT_DIGEST
node tests/nfl_phase11_browser.cjs PRIVATE_HTML
~~~

Requires the NFL environment including openpyxl, and Node with Playwright and Chromium for browser checks. CHROME_PATH may point to a local Chrome installation. The browser fixture expects a mixed board with positive EV. Embed the generated section using the shared in-chat protocol. The board ID derives from the run ID. Saved filter and sort settings use host widget state. Reset restores positive EV, all roles and start time. Standalone files support filtering within the open page.

The renderer verifies the archive, pinned inputs, replay, run identity and row parity. The full CSV, JSON and workbook retain the original Adjusted Kelly value, including null. Display the existing review diagnostic with an asterisk when applicable. Show original release permission separately from the individual signal status. Show the original segment sample and P&L per bet in expanded details, with its own coverage. The 4W column requires the last complete four-week settlement window. Use the Phase 8 cumulative window only when its start matches the [tracked cash rule](tracked-cash.md). In subsequent years a complete calendar YTD window also qualifies. Otherwise leave YTD unavailable. Match original signal cohorts by release, role, market, tier and segment. Never sum across overlapping groups.

### December 19, 2026 evidence

- Base 0a92fa6ec2544fb402397627641ebf66e2a58741. Deployed v4 f9bbae63f316dcbd18da350eb43ac4fdc8c466e9, Week 15 run 20261220T031425Z. Archive index SHA-256 434c963b99a1d4061f5d2d085fbc66ddd9e556b0d7c9ba2e115e75114fab7e08. Phase 8 JSON SHA-256 635915721d82b3047458117d3e328e29aa7d9bcf18bdf61973e40bb2b16207da. No changes to scores, authority, original tiers, P&L or runtime.
- Both commands above passed on the private run. Strict replay and export comparisons covered 312 records, 78 contracts and two positive research rows. Four-week evidence ends December 13. Coverage starts September 20, so a full YTD window is unavailable. No ticket totals are inferred across rows.
- Chrome at 390 and 1366 CSS pixels passed eight headers, ten controls, frozen matchup, access to the final column, expanded history, role and status filtering, Kelly display checks in unit tests, chronological ordering, EV and cash sorting and reset. The private HTML SHA-256 is e0816c6b1e222ce651ae5d264d87a328cb19d6cf3a0652ed2ebf13716ce18ec5.
- With tests on PYTHONPATH and the bundled frozen ZIP in the isolated data directory, python -m unittest tests.test_db tests.test_bovada tests.test_nfl_inline_layout tests.test_nfl_phase4 tests.test_nfl_phase11 passed all 57 checks including independent widget state. The initial isolated directory lacked the ZIP. The first targeted rerun also needed the tests import path. No archive was edited.


## Phase 12 price history

Use the Phase 11 command above on the original board. Expand a matchup for the observed opening, previous and current prices and their Central timestamps, then open Price history for the individual observations. The eight columns and ten controls stay fixed. The prior scored sheet may differ from the previous observed market quote.

- Query SQLite read-only for public Bovada main game quotes for that event and for the same week's archived scoring runs through the selected run. Verify the original response bytes and offer against the market, side, line, price and identifiers. Check scored captures and sheet hashes against SQLite. Preserve distinct price observations when the price ID is reused. Skip manual pastes and post-start receipts. A missing source file suppresses history. A hash conflict fails verification.
- Opening means the first qualifying observed price. Use the signed line change and decimal odds difference for spread, total and price movement. Each tick shows its capture attempt and Bovada price ID. New or lost positive EV requires two numeric values on consecutive observations from the same event, market, side, release, role and EV basis. Label changed lines. Keep missing EV blank, including quote-only observations. Leave the sealed signal classification and the approved model permissions intact.
- The current pregame view uses the run start as its information cutoff. Limit receipt delay, CDN age and current quote age to 15 minutes as a reporting safeguard. Missing, stale and conflicting inputs never supply substitute prices. Historical observations stay visible at their original timestamps.
- For a separate retrospective review append `--closing-as-of 2026-12-20T05:00:00Z` or another explicit past timestamp with offset, and use a fresh output path. After kickoff, the comparison uses the last verified later SQLite market quote received before the earliest known start with a snapshot in the final 15 minutes. This 15-minute window is a display convention. It does not certify an official bookmaker close. Do not search backward for a more favorable matching line. Report the observed closing price and withhold CLV if the line changed. For identical contracts compute displayed decimal odds divided by observed closing decimal odds minus one. This is a quote comparison. Keep actual ticket results separate. Neither observations after the board nor CLV enter pregame EV, model fitting or filters.
- A positive EV transition, CLV, stale indicator or diagnostic does not authorize an action. Opening and closing displays are limited to retained, verified receipts. No model parameters, account records or original exports change.

### Verification on December 19, 2026

Based on 66ff4607a61788a7356c53393765a2bc78160ad7 after PR #106. Deployed NFL v4 and Phase 8 report pins match Phase 11. No schedule or runtime changes. Generated private artifacts stay outside Git.

- Ran `python -m scripts.nfl_inline` as above with run 20261220T031425Z. All 312 model rows across 78 contracts showed 7–11 observations. Both positive research rows remained positive. Six EV changes were withheld for different bases. SHA-256 d8c850e0800ea498aab2bfa2af752e22ab4ef9abb6b6a967e84a68e929a68504.
- Replayed run 20261219T210106Z with the retrospective cutoff above. Archive index SHA-256 8384a4c32085fde992c84a51613acb5b130ae44196cafe2e884fd48bad5eaaff. Of 360 rows, 312 had pending closes and 48 had no qualifying later price. HTML SHA-256 05aec3b90afb8da705f7ae9b14305a3e02e1f3a5497c92d1b4d0f39670034390. Repeat outputs matched both hashes.
- `node tests/nfl_phase11_browser.cjs PRIVATE_HTML` passed 390 and 1366 px after updating the EV cell assertion for its new label. Includes descending 4W cash order, history expansion, filter reset, scroll and sort checks.
- `python -m unittest tests.test_nfl_phase5 tests.test_nfl_phase6_grades tests.test_nfl_phase6 tests.test_nfl_phase7 tests.test_nfl_phase8 tests.test_nfl_phase9 tests.test_nfl_phase10 tests.test_nfl_phase11 tests.test_nfl_phase12 tests.test_nfl_kelly_guard tests.test_nfl_inline_layout tests.test_nfl_phase4` passed 80 tests. Synthetic cases cover new and lost edges, changed basis, duplicate stamps, delayed receipts, stale observations, digest disagreement, missing sources, kickoff timing and same-line CLV.
- Earlier Phase 11 local discovery finished with four missing fixture errors and three Windows line-ending hash failures. Using the bundled data and original LF content at the merged commit, `python -m unittest tests.test_db tests.test_bovada tests.test_offline tests.test_parlay_research_v3 tests.test_nfl_inline_layout tests.test_nfl_phase4 tests.test_nfl_phase11` passed 67 checks including all affected modules. No original evidence was modified.

PR #108 review follow-up. Require scored receipt metadata to match every stored SQLite fetch field. For private matched captures outside an ingested batch, check the pinned CSV, attempt, server timestamp and age. The separate local receipt time for these copies lacks an independent fetch record. Check all known kickoff revisions through the retrospective cutoff before returning pending. Rerunning the command above with the two new regression cases passed 82 tests. Both private HTML hashes above reproduced exactly.

## December 22, 2026: retrospective restatement and three fixes

Restating a sealed board on a newer reconciled export:

~~~text
python -m scripts.research.nfl_phase8 DATA_DIR WEEKLY_PACKAGE PRIVATE/NFL-Phase8-<date>.json
python -m scripts.nfl_inline RUN_DIR DATA_DIR PRIVATE_HTML --phase8 PRIVATE/NFL-Phase8-<date>.json --sha256 DIGEST --retrospective
~~~

- `--retrospective` first checks the sealed values exactly as recorded. It then takes cash, the segment sample and bet status from the latest reconciled link run, using the same `nfl_view.apply_links` rule as the retrospective overlay, on copies only. The Phase 8 report must match that accounts run, link run and export cutoff. The board note names both the restated and the original account runs. Model values, tiers, Kelly and permissions are unchanged, and the archive is never written. Without the flag, the Phase 8 report must match the run's own account snapshot, as before.
- The first run of a week archives a previous-run context that names no sheet, and the replay reports it as `EXACT` with no previous run. `verify_certification` now accepts that, as well as a missing context, when the manifest names no previous run. It still requires a named previous run when the manifest has one.
- Price history maps recorded Windows capture paths (`...\captures\<batch>\quotes.csv`) onto the data folder in use, so a cloud copy works. The capture hash check is unchanged.
- Price history skips `UNSCORED` and `BLOCKED` rows, which have no score time. Before, one unscored game stopped history for the whole board.

Evidence (12/22): Week 16 run `20261222T133110Z`, accounts run 8, link run 4, Phase 8 JSON SHA-256 `ea7ef0ee8ebf5d0c711e31c602ab31da7688c0e9d0a96eea3496ad722b41946d`. 384 rows, 3 positive; 4W through 12/20; YTD unavailable (coverage starts 9/20). Browser checks passed at 390 and 1366 px. Bet status remains `UNKNOWN` unless a ticket is strictly linked to a row of the same run; export tickets carry no Bovada event ID. Tests: `tests/test_nfl_inline_retrospective.py` and the extended `tests/test_nfl_phase10.py`.

## December 22, 2026: Bet Status on the inline board

The inline board now shows actual wager status per contract. It applies in both modes: the run's own link run, or with `--retrospective`, the latest one.

- The source is that link run's primary NFL ticket links (`ticket_sheet_links`). The linker has already resolved each ticket's Bovada event ID, market and side, including tickets that never matched a sheet (`NOT_ON_SHEET`, `PRE_ARCHIVE`). The board joins on that identity. It never matches by team, day or price, and it ignores parlays, secondary links and other sports.
- Same rule as NBA. A ticket on the side gives `OPEN` or `SETTLED_<result>`, adding `(bet at …)` when the line or price differs; several tickets are listed. With no ticket, a row is `NOT_BET` when the export covers its quote time, `NOT_BET as of the MM/DD export` when the quote is later, and `UNKNOWN: no account export imported` without an export.
- Status belongs to the contract, so every release row of that contract shows it. Attribution, segment cash and the 4W/YTD columns are unchanged.
- This is the chat board only. The scheduled sheet's `nfl_bet_status` is unchanged.

Evidence: Week 16 `20261222T133110Z` on link run 4: 384 `NOT_BET` (no Week 16 NFL tickets by the 12/22 10:11 CT cutoff). Week 15 `20261219T011116Z`: NE ML `SETTLED_WIN` on all four releases, 356 `NOT_BET`. Browser checks passed. Tests: `tests/test_nfl_inline_bet_status.py` (8).

## Historical December 22 calendar rule (superseded by tracked cash)

Phase 8 now adds a `ytd` window, starting January 1 Central of the cutoff's year, but only when the reconciled export coverage reaches back to that date. The inline YTD column uses it. Before, YTD needed the export itself to start on January 1, and coverage starts 2026-09-20, so the column could never fill. 2026 boards are unchanged: the 12/22 board was rebuilt and its rows are identical. From the first reconciled export in 2027, YTD covers January 1 through the cutoff, and 4W keeps advancing with each complete Monday–Sunday week. Test: `CalendarYTD` in `tests/test_nfl_inline_bet_status.py`.
