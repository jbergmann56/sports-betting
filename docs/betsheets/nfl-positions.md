# NFL Phase 14 ticket activity and exposure

The [performance dashboard](nfl-performance.md) reports settled results. This separate private report shows primary ticket links, original pricing, wallet history and gross risk at selected times. It does not contact a sportsbook, change account records, recommend sizing or modify the production sheet. The eight-column chat layout stays unchanged.

## Reproduction

Use the matching accounts and scoring databases, the latest balanced weekly package and a **new private directory outside Git**. Use the actual board timestamp with offset. Do not infer an observation time from a file name. Run separately for boards with different quote times.

~~~text
python -m scripts.nfl_positions DATA_ROOT PACKAGE PRIVATE_DIRECTORY --as-of 2026-12-20T13:30:37Z
node tests/nfl_phase14_browser.cjs PRIVATE_DIRECTORY/NFL-Positions.html
~~~

The browser check requires Playwright and Chromium. CHROME_PATH optionally selects local Chrome. Keep both HTML and JSON local. They contain private ticket terms and amounts. The report assigns local ticket labels for display only. These labels can change on refresh. Do not join reports on them. Source references remain in the original database.

## What counts

- Use the Phase 8 checked weekly package, passed import and verified original links. Restrict to NFL single tickets. Multiple release links never multiply cash or risk. Original model signal, against-model and unmatched records stay distinct. Group model exposure only by the primary signal release. Other risk is unattributed.
- Reconcile the ordered ticket lifecycle with the latest raw USD wallet events and their source references. Count identical repeated transaction sightings separately. Block duplicate transaction use, conflicting versions, unsupported transitions, mismatched debits, unbalanced settlement reversals and incorrect refunds. Void refunds are gross credits. Final net includes the original debit. A missing placement cannot establish an accepted price or verified net.
- A ticket is open from placement up to settlement or void. An unsettlement reopens it until the next final event. Use only events through the chosen instant. Report UNKNOWN_COVERAGE outside verified account history and UNKNOWN_TICKET_TIME when a missing placement could change exposure. Neither state provides risk or count. The ledger always shows the export's final status, including when a historical open-set filter is active.
- The requested board time, export cutoff and last covered NFL placement are distinct snapshots. Each shows gross risk by event, market and primary signal release. Shared game, identical contract and opposing-side flags identify overlaps among open tickets. Distinct wagers on one contract remain separate. Opposing sides can differ in line. No offsets or portfolio optimization are applied.
- Compare verified accepted odds with scored odds and later public Bovada offers. Restrict to the same event, market and side for eligible pregame contracts. Require receipt by the requested time and before the earliest known start. Use a fresh quote within 15 minutes of the requested pregame time or, after kickoff, the last observed price within the final 15 minutes. Require the same line to calculate observed CLV as accepted decimal odds divided by observed closing decimal odds minus one. Preserve changed lines and show no CLV for them. Never infer a close or substitute a stale price. Price columns use the requested time even when a different exposure snapshot is selected.
- Preserve the sealed release, run, original full and adjusted Kelly fields, method, certification and unavailable reason. The existing quarter-Kelly display is explicitly diagnostic when a released adjustment is missing. Broad research links never inherit the parent release's authorization or sizing.

## Verification on December 20, 2026 CT

Base 31c118cd8bf118b9dcd3e22b8c08fa0cc08081b8 after PR #110. Deployed v4 f9bbae63f316dcbd18da350eb43ac4fdc8c466e9. Week 15 run 20261220T133108Z, archive index SHA-256 faed1630edf360b50f6664053dec5188f2051f5cee28d4b9a36904c368c6d805. The December 15 package remains the standing reconciled source. The account, package and source hashes are in the private report. No schema, release, model decisions, historical scores, P&L, schedule or runtime changes.

- The two reproduction commands passed. Offline Chrome verified controls and row counts at 390 and 1366 CSS pixels. The browser test uses the option's native disabled property after the initial Playwright check misreported its state.
- All three exposure snapshots agreed with the existing exposure summary. A second evaluation matched the saved JSON after removing generation time and normalizing JSON arrays. The Phase 8 and Phase 13 reporting windows reproduced. Neither file contained any raw NFL ticket or transaction ID.
- The source package supported historical open exposure, repeated imports and a full void refund. It did not cover the requested board time or provide qualifying post-placement closes. Reversals, opposing sides and comparable closing prices were tested on synthetic fixtures. New evidence requires another append-only report.
- `python -m unittest tests.test_nfl_phase14 tests.test_nfl_phase13 tests.test_nfl_phase8 tests.test_sheet_links tests.test_weekly_report tests.test_wager_attribution tests.test_nfl_cash_reference tests.test_nfl_phase12 tests.test_nfl_phase11 tests.test_nfl_inline_layout tests.test_nfl_phase4 tests.test_nfl_phase5 tests.test_nfl_phase6 tests.test_nfl_phase6_grades tests.test_nfl_phase7 tests.test_nfl_phase9 tests.test_nfl_phase10 tests.test_nfl_kelly_guard` passed 151 checks.
- `python -m unittest discover -s tests -p "test_accounts*.py"` passed 47 checks.

### Review follow-up · December 20

Require a strictly later quote than placement. Every visible pregame tick for the
event constrains the earliest known kickoff across markets and sides. Only the
ticket side supplies a comparable price. Later receipts cannot affect an earlier
snapshot. Both new regression cases exposed the previous behavior. After the fix
python -m unittest tests.test_nfl_phase14 tests.test_nfl_phase13 tests.test_nfl_phase8
tests.test_nfl_phase12 passed 34 tests. The reproduction above reconciled 106
tickets and preserved UNKNOWN_COVERAGE. Both 390 and 1366 pixel checks passed.
