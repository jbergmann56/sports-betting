# S21 — Corrected historical archive timing

## Result

Cross-checked the 36 archived score-to-cash contract matches against placement
timestamps in the local accounts database. The earlier cash-cohort output
incorrectly described all 36 workbook archives as prebet. The timestamp audit
shows only 2 archives predate placement; 34 were created after placement and
cannot support model attribution.

All 36 contracts and cash amounts agree within the local accounts database,
but every matched account row retains `NOT_INDEPENDENTLY_VERIFIED`. The two
pre-placement archive matches therefore remain temporally matched but not
independently verified model attribution. All 34 post-placement rows are
explicitly excluded from model attribution. The account cross-check does not
join cash P&L to any of the Dec. 5 scorecard's 50 rows.

Created a local-only, versioned v10 delivery that corrects the historical cash
tabs and carries a row-level timing status in the archived score rows. The
complete Dec. 5 score ledger is unchanged. The workbook, CSV, JSON, interactive
HTML, and cash reconciliation details remain in the local ignored `outputs/`
directory; wager identifiers and account-level records were not added to Git.

## Verification

- Cash audit assertions: 36 unique contract matches, no in-database cash/result
  disagreements, 2 pre-placement archive timestamps, 34 post-placement archive
  timestamps.
- Workbook export/readback: all 7 tabs retained; all 50 Dec. 5 score rows and
  five non-cash tabs' values unchanged; corrected archived score statuses are
  2 `PREBET TIME MATCH / ACCOUNT UNVERIFIED` and 34
  `POSTBET / NO MODEL ATTRIBUTION`.
- Focused NCAAFB/display suite: 39 passed, zero skipped.
- Full suite: 219 passed; 6 checks skipped because SciPy/model dependencies
  were unavailable or the NCAABB golden replay's separately archived external
  feature input was absent. This local run does not satisfy a fail-closed
  golden-replay gate.
- No model scoring, calibration, authorization, or frozen evidence was changed.

## Plan position

The latest repository checkpoint records 22/52 tasks complete (42.3%). This
audit strengthens the evidence for the historical cash work but completes no
additional task: external account verification remains unavailable, current
score-row cash coverage remains 0/50, and structural segment reconstruction,
SP+ point-in-time certification, and Adjusted Kelly recovery remain open.

No merge or model promotion was performed. The local v10 output is not a fresh
Dec. 6 board; it is a corrected presentation of the latest manually supplied
Dec. 5 board, whose R13 scoring receipt remains retrospective/research-only.
