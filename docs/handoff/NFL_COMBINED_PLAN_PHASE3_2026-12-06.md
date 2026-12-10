# NFL Betsheet combined plan — Phase 3 checkpoint (2026-12-06)

Branch: `sport/nfl-checkpoint-20261128`  
Scope: execute combined-plan Phase 3 tasks 3.1–3.12. Frozen Champion and Challenger releases, original tier/action, and wager authorization were not changed.

## Phase 3 task status

| ID | Task | Status | Evidence / remaining blocker |
|---|---|---|---|
| 3.1 | Recover and verify manual Bovada parser | Complete | The parser now preserves an unmatched game as six blocked contract rows with blank event ID/kickoff. Five new regressions cover schedule mismatch, normal schedule match, export retention, preflight status and two-model blocked-ledger assembly. Parsing the saved 14-game source produced 84 contract rows; every contract side, line and price reconciles to the existing audit. The original manifest source hash does not match the workbook-source reconstruction; this provenance discrepancy remains recorded locally. |
| 3.2 | Execute Champion scoring | Blocked | The 14-game board admitted 0 scorer rows. Exact pregame quote receipts and run cutoff are unavailable; 13 schedule kickoffs are not independently verified, and KC–LA has no Dec. 6 schedule match. |
| 3.3 | Execute Challenger scoring | Blocked | Same board-level gates as Champion; 0/84 rows scored. No research predictions were promoted. |
| 3.4 | Populate model tiers and segments | Blocked | No current-board scores exist to support tier/segment values. Historical segment results remain separately identified research data. |
| 3.5 | Populate model EV with push refunds | Blocked | Current-board EV coverage is 0/168. Push and tie refunds remain represented in the saved sheet; no EV was fabricated. |
| 3.6 | Populate nfelo comparison EV | Blocked | No verified nfelo comparison input was supplied. |
| 3.7 | Populate Full Kelly | Blocked | No current-board model probability was admitted, so Kelly remains blank. |
| 3.8 | Populate Adjusted Kelly where supported | Blocked | Calibrated probability, uncertainty and exposure inputs are unavailable; Adjusted Kelly remains blank with a blocker status. |
| 3.9 | Populate historical cash performance fields | Partial | Historical paper performance is available at the archived segment/market-policy level. Reconciled settlement facts remain on a separate cash sheet. No current-board ticket-to-model links exist, so model cash P&L remains blocked. |
| 3.10 | Populate bet status and eligibility | Complete | All 168 current-board Champion/Challenger records have `BLOCKED_NO_SCORING`, `NOT_CERTIFIED`, and explicit input blockers. |
| 3.11 | Populate previous-betsheet comparisons | Blocked | No verified prior board was supplied; rows say `NO_VERIFIED_PREVIOUS_BOARD`. |
| 3.12 | Reconcile all scored and unscored records | Complete | 84 parsed contracts reconcile to the saved 84-contract audit and exactly 168 model rows. The separate 13-game replay retains 156 records. CSV/XLSX read-back parity passed; the nine-sheet workbook has zero spreadsheet error cells. |

## Phase 3 evidence and limits

The saved `Source paste` worksheet was used as the available copy of the 14-game board. Re-parsing retained all 84 market-side quotes: 13 match the frozen schedule by matchup/date, but lack independently verified kickoffs; one KC–LA matchup has no matching Dec. 6 schedule event and remains unassigned. Every current-board contract therefore has both Champion and Challenger rows, but no model scorer row was admitted. Source odds, model probabilities, EV, Full Kelly and Adjusted Kelly were not altered or invented.

The audit’s original source SHA-256 differs from the reconstituted `Source paste` worksheet SHA-256. The parsed contract values still match all 84 rows in the saved contract audit; the byte-level source discrepancy is unresolved. The exact hashes remain in the local manifest and parser audit.

The existing separate 13-game archived research replay contains 156 model rows and 11 numerical EV rows, marked `RESEARCH_REPLAY_NOT_CERTIFIED`. It is not the current 14-game board and does not provide production or wagering authority. A later strict replay recorded 0 scorer rows and blocked all 156 records. Optional nfelo was not supplied. Historical settlement facts remain separate from model rows; attribution was not inferred.

The Phase 3 workbook at `outputs/nfl-phase3-2026-12-06/NFL_Betsheet_2026-12-06_to_07_PHASE3.xlsx` is local-only and excluded from Git. It has nine sheets, including `Parsed quotes` and `Phase 3 model ledger`. XLSX integrity, read-back row counts, contract reconciliation, CSV-to-XLSX parity and a zero-error-cell scan passed. No settlement rows or workbook were synchronized to GitHub.

## Verification executed

- `python -m unittest discover -s tests -p test_nfl_manual_parser.py -v`: **5 passed**.
- `python -m unittest discover -s tests -p test_nfl_early_board.py -v`: **3 passed**.
- `python -m unittest discover -s tests -p test_nfl_manual_run_bytes.py -v`: **4 passed**.
- `python -m unittest discover -s tests -p test_nfl_adapter.py -v`: **8 passed, 1 skipped** (fresh model rerun needs unavailable SciPy/model dependencies); archived Champion/Challenger parity tests passed.
- Configured `python -m unittest discover -s tests -v`: **301 passed, 33 skipped, 0 failures**. Optional skips require external model dependencies or recovered fixtures. A bare first invocation had setup errors because the test import paths and workspace temp path were not configured; the configured rerun passed.
- `python -m gambling audit`: integrity `ok`, **0 foreign-key errors**.
- `python -m gambling replay --date 2026-11-11`: exited **0**; historical multi-sport replay, not certification of this board.
- Artifact-tool workbook rebuild: exited **0**; nine sheets; all 84 parsed contracts and 168 model rows read back; all 84 source contracts matched; **0 spreadsheet error cells**.

Historical scores, release authority, original authorization and actual cash P&L attribution did not change. Moneyline ties and applicable spread/total pushes refund.

## Full combined-plan progress

Verified complete tasks: **31/48 (64.6%)**. Status counts: **31 complete, 1 partial, 8 blocked, 8 pending**. Only complete tasks count toward the percentage.

### Phase 1 — Initialization and authority: 10/10 complete

| ID | Task | Status |
|---|---|---|
| 1.1 | Recover authoritative betsheet settings | Complete |
| 1.2 | Establish dynamic inline display | Complete |
| 1.3 | Identify authoritative Champion model | Complete |
| 1.4 | Identify authoritative Challenger model | Complete |
| 1.5 | Identify authoritative GitHub branches | Complete |
| 1.6 | Recover NFL-specific display requirements | Complete |
| 1.7 | Locate frozen scoring package | Complete |
| 1.8 | Download frozen scoring package | Complete |
| 1.9 | Verify package and member checksums | Complete |
| 1.10 | Execute frozen scoring runtime and regression tests | Complete |

### Phase 2 — Historical and current data population: 9/9 complete

| ID | Task | Status |
|---|---|---|
| 2.1 | Recover authoritative historical NFL dataset | Complete |
| 2.2 | Identify latest available historical results | Complete |
| 2.3 | Refresh missing 2026 season results | Complete |
| 2.4 | Validate game chronology and schedule | Complete |
| 2.5 | Generate current pregame model features | Complete |
| 2.6 | Recover historical model and segment performance | Complete |
| 2.7 | Recover historical actual cash P&L | Complete |
| 2.8 | Populate historical bet counts and P&L per bet | Complete |
| 2.9 | Validate data completeness and provenance | Complete |

### Phase 3 — Betsheet scoring and population: 3 complete, 1 partial, 8 blocked

See the Phase 3 task-status table above for individual IDs and blockers.

### Phase 4 — Display and delivery: 9/9 complete

| ID | Task | Status |
|---|---|---|
| 4.1 | Dynamic inline betsheet framework | Complete |
| 4.2 | Positive-EV default display | Complete |
| 4.3 | Market and model filtering | Complete |
| 4.4 | Populate dynamic display from scoring output | Complete |
| 4.5 | Distinguish Champion and Challenger signals | Complete |
| 4.6 | Validate missing-data and eligibility indicators | Complete |
| 4.7 | Generate Excel betsheet | Complete |
| 4.8 | Generate CSV and JSON outputs | Complete |
| 4.9 | Verify consistency across all output formats | Complete |

### Phase 5 — Operational acceptance: 0/8 pending

| ID | Task | Status |
|---|---|---|
| 5.1 | Recover and reproduce an existing historical betsheet | Pending |
| 5.2 | Validate frozen model scoring parity | Pending |
| 5.3 | Execute current Week 13 betsheet | Pending |
| 5.4 | Validate partial-slate scoring | Pending |
| 5.5 | Validate repeat scoring and updated lines | Pending |
| 5.6 | Verify automatic execution when lines are pasted | Pending |
| 5.7 | Resolve remaining operational blockers | Pending |
| 5.8 | Certify betsheet readiness | Pending |

## Standing execution rules

- Preserve frozen authoritative models and the original recorded action/tier/authorization.
- Use manually pasted Bovada odds; never substitute a different sportsbook or a late quote.
- Keep missing quote, kickoff, feature, scoring, nfelo, cash-link and previous-board data as explicit `BLOCKED` or `UNSCORED` states.
- Treat ties and pushes as refunds; do not fabricate model probabilities, EV or Kelly.
- Keep actual cash settlement facts separate from model/paper outcomes; never infer ticket-to-model attribution.
- Keep the workbook and account-level rows local-only; do not include them in Git synchronization.

## Next step

Phase 3 is blocked on current-board provenance and scoring inputs. Continue with the next phase only after those inputs are verified or the plan is explicitly accepted as an audit-only blocked run.

