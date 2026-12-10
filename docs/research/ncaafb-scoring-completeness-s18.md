# S18 — Dec. 5 SP+ scorecard population

## Result

Recovered the five published Week 14 SP+ matchup forecasts for the Dec. 5,
10:01 AM CT Bovada board and carried them through the existing NCAAFB scorecard
renderer. This populated a separate retrospective SP+ moneyline EV estimate
for 10 of the 50 existing model records. The existing score ledger was
projected; frozen R13 scoring was not rerun.

The forecasts came from the `2026 SP+` Google Sheet, `FBS Week 14` tab (sheet
ID `2052151302`). The source metadata says it was modified at
`2026-11-30T16:52:21.852Z`; that does not establish when the forecast values
were observed. The manual Bovada quote capture time is also unverified, so all
SP+ EV estimates remain `RETROSPECTIVE_UNVERIFIED`. Certified baseline EV,
R13 values, model tiers, Kelly, cash attribution, and production authorization
were not changed.

Source capture: `data/benchmarks/ncaafb/spplus_20261205_week90_source_capture.csv`
(SHA-256 `80c52f609f43d50aaee65c79a511bb487dd5721c576c51402639d61dc9c6440b`).

## Scorecard coverage

| Field | Populated | Current interpretation |
|---|---:|---|
| Model and tier | 50/50 | Existing source workbook values |
| Published SP+ probability and margin | 50/50 | Forecasts expanded over five games |
| Internal EV | 10/50 | Existing source workbook values |
| Full Kelly | 10/50 | Existing source workbook values |
| Retrospective SP+ ML EV | 10/50 | New estimate; observation timing unverified |
| Certified SP+ baseline EV | 0/50 | No time-verified benchmark/quote pair |
| Adjusted Kelly | 0/50 | Not supplied by the frozen release |
| Historical cash P&L by score row | 0/50 | No verified wager-to-score join |
| Actual production-authorized rows | 0/50 | Research output only |

The separate historical cash cohort remains two settled losses, $39.00 risk,
−$39.00 P&L and −$19.50 per bet. It is not allocated to these Dec. 5 rows.

## Execution and verification

- The fresh Dec. 5 runner remains blocked: the Gambling project receipt records
  `FAILED` / `Missing nominal week schedule` with `production: NO`.
- The display reconstruction produced a complete three-sheet Excel workbook,
  complete CSV and JSON exports, and interactive all-record and positive-EV
  views. Workbook SHA-256
  `7f9176f29453b64594c7c6cf9055e9db5884bb5aa170607506947ed3e2fe248a`;
  CSV SHA-256
  `e404eb6a8bdbd1f38832632c5fe3d4b77ba1e9f0e937b0816d42e17bd71ca9c0`.
- Targeted NCAAFB renderer, display, workbook, and SP+ tests: 41 passed, zero
  skipped.
- GitHub Actions NCAAFB operational regression: passed on code commit
  `f0cf089e323b0a28a88c6f376c88f88db7a7b0b2`. The later S18-only documentation
  commit did not trigger a new workflow run.

## Plan position

Last formally reconciled remediation count remains 18/52 (34.6%): A 3/11,
B 3/7, C 5/10, D 2/9, E 1/6, F 4/9. The new SP+ capture/population work is
recorded here, but is not added to that total until mapped to the existing
52-task ledger. No scope or model authority changed.

Remaining work is to recover the nominal Week 14 schedule and point-in-time
scoring inputs; verify quote/forecast chronology for certified benchmark EV;
recover structural segment identifiers and a valid wager-to-score join for
row-level cash P&L; and use an existing release-provided Adjusted Kelly result
where available. Do not derive or promote any missing value.

PR #29 remains open and draft. The changes are synchronized to
`feature/ncaafb-r13-authority`; no merge or model promotion was performed.

