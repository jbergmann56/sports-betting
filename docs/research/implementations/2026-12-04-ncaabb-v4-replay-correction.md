# NCAABB November 10 V4 replay correction

**Date:** 2026-12-04  
**Workstream:** Plan A, A3/A5  
**Status:** exact V4 parity passed after complete preprocessing

## Correction to the initial diagnostic

The initial diagnostic in
`2026-12-04-ncaabb-nov10-v4-replay-diagnostic.md` did not reconstruct the
scorer's required pregame moneyline no-vig anchor before calling the frozen
`score_bundle`. That incomplete preprocessing changed moneyline structural
segments and made the first comparison invalid. The initial attempt remains
in the repository as an audit trail; this document supersedes its parity
conclusion.

## Corrected method

The first November 10 cohort was loaded from the immutable rolling archive.
Each embedded `raw_board_json` row was assigned its archived Bovada event ID
as `game_id`; the archived season-week and timing fields were retained; and
the away/home moneyline pair was converted to the required no-vig anchor using
the unchanged `odds_profit` implementation. The unchanged legacy V4
`score_bundle` then ran with:

- artifact: `legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib`
- artifact SHA-256: `0F5F198FDC448755FD4DD0BE48E32434097D14635AA9B868F093D1C402E4FD90`
- scorer source SHA-256: `6468A97B1506F6F2F314C69753A15A9E7F815BF4496B49C3517FDAA5954B11F4`

No outcomes or postgame fields were added. Outputs were paired to saved
`NCAABB_V4_THROUGH2025` rows by event, market and selected side.

## Corrected result

| Measure | Result |
|---|---:|
| Replayed market rows | 168 |
| Selected-side keys matched | 168 / 168 |
| Missing selected-side keys | 0 |
| Maximum absolute probability difference | 1.1e-16 |
| Mean absolute probability difference | 1.2e-17 |
| Tier differences | 0 |

The corrected replay therefore passes the exact V4 probability/tier parity
gate for this cohort. This certifies only this named cohort and this frozen
V4 release; it does not certify November 15, V5, feature timing generally,
segment profitability, calibration, Kelly, or production promotion.

No model release, tier, wager authorization, historical score row or actual
cash P&L changed. Daily betsheet operations remain unaffected.
