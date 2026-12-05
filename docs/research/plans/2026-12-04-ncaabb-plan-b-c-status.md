# NCAABB betsheet — Plan B and Plan C status

Status as of Dec. 4, 2026 (America/Chicago). The percentages below are the user's provisional assessment, not a new certification. Plan A model research stays separate.

## Plan B — operational betsheet

Provisional: 32/39 complete (82.1%). B38 is complete and shown for reference; it is not an open task.

| ID | Task | Status |
| --- | --- | --- |
| B5 | Historical wager matching | Partial; older baseline audit only |
| B6 | Historical structural segment extraction | Partial |
| B7 | Exact structural segment cash P&L coverage | Partial |
| B14 | Fresh daily pregame model inputs | Transferred to Plan C |
| B17 | Fresh T-Rank forecasts | Transferred to Plan C |
| B36 | Historical cash validation | Market reconciliation complete; segment audit open |
| B37 | Excel and interactive chat value parity | Partial |
| B38 | GitHub synchronization | Complete for operational source |

## Plan C — data sourcing

Provisional working estimate: 57.5%; percentages below come from the user's Dec. 4 plan.

| ID | Task | Status |
| --- | --- | --- |
| C1 | Reliable schedule/results access | 75%; one-day ESPN access succeeded, bulk retrieval blocked |
| C2 | Historical results backfill | 80%; missing results not fully reconciled |
| C3 | Schedule, event IDs, venues | 75%; official schedules located for 24 Dec. 3 games |
| C4 | Refresh existing model features | 85%; mapping and sensitivity tests done, fresh inputs pending |
| C5 | Fresh T-Rank forecasts | 30%; Nov. 26 archive only |
| C6 | Latest actual wagering ledger | 45%; Dec. 1 report reconciled, daily source access unreliable |
| C7 | Integrate sourcing with Plan B | 35%; automated daily input preparation incomplete |
| C8 | Validation and betsheet delivery | 35%; research output works; verified-input output open |

## Dec. 4 audit

- Read-only SQLite inspection found that local `data/accounts/accounts.sqlite` exposes `pnl_baseline_sportsbook_wagers`, with 84 settled NCAABB tickets and latest settlement Nov. 9. The Dec. 2 file modification time does not make those wagers current. The source schema does not match the `sportsbook_wagers` table expected by the operational cash exporter.
- The separate Dec. 1 operational acceptance report records 281 settled tickets, $3,685.14 stake, -$1,152.03 net P&L and three voids excluded. The refreshed source or validated manifest must be recovered before a new daily cash import; no private wager data is committed.
- The older baseline has 122 score-to-wager match rows across champion and challenger roles. Sixty-eight have exact prebet contract and price grade; these are model-role match rows, not 68 distinct certified wagers. Forty-five of 84 baseline tickets have no verified prebet recommendation. Exact segment P&L remains unverified.
- Sports-Reference's Dec. 2 index gave 71 men's game blocks and 63 parsed final rows, leaving eight unclassified. The 31-day extraction was rejected by automatic approval review because an unrelated Visual Studio telemetry request might disclose environment or command metadata. Do not route around that rejection. No historical archive was imported.
- The retrievable Dec. 3 evening JSON contains only 18 of the user's 24 games, and 80 of the 108 available market-side quotes disagree with the later pasted board. It cannot certify a complete latest-price workbook.


## Dec. 4–5 saved-output parity check

- The saved Dec. 4–5 research JSON has 276 all-contract rows and 28 positive rows. Its positive CSV has 28 rows and 27 columns. Comparing every corresponding field (756 field comparisons; numerical tolerance 1e-9, null represented by empty CSV cell) found zero differences. This is evidence for the JSON/CSV portion of B37 and C8 only; it does not establish Excel or interactive chat parity.
- The saved workbook could not be read by Library's file-content reader, so workbook cells and formulas were not compared. The JSON explicitly says `research_only: true`, results archive latest UTC date Nov. 28, T-Rank capture Nov. 26 13:48:22 UTC, and cash snapshot Nov. 24. The positive CSV's consistency does not make those inputs current or verified. Keep B37 and C8 partial.

## Execution order and acceptance gates

1. C1–C2: Reconcile completed games with source URLs, game identity, final scores and complete day coverage; then establish an authorized daily update.
2. C3–C4, C7: Prepare date-stamped pregame features from reconciled history, preserving as-of and matchup provenance.
3. C5: Capture actual T-Rank forecasts with source timestamps; leave baseline EV blank when unavailable.
4. C6 and B5–B7/B36: Locate the refreshed actual-wager source, validate totals and voids, then attribute wager-level prebet scores and structural segments without presenting retrospective assumptions as exact evidence.
5. C8/B37: Replay scoring against the exact pasted prices, reconcile Excel/CSV/JSON/chat values, run operational regression tests, and deliver verified labels only for rows whose inputs pass.
6. Close B/C when evidence and tests satisfy those gates. Continue Plan A separately.

See [Dec. 3–4 input verification](2026-12-03-ncaabb-pregame-verification.md) and [operational acceptance](../../betsheets/ncaabb-operational-acceptance-2026-11-30.md) for subsidiary checks.
