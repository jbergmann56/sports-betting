# NCAABB November 10 result-join coverage audit

**Plan A:** A10/A11 prerequisite. **Evidence class:** retrospective outcome coverage and provenance only; no segment profitability or calibration computed.

## Objective and hypothesis

Determine whether the 56 physical games in the named November 10, 2026 pregame cohort can be joined to subsequently observed official final scores without treating duplicate exports as independent evidence. Hypothesis: the saved board has complete ESPN-ID outcome coverage, but results require a distinct postgame source and do not establish actual cash performance.

## Source, population and chronology

Source archive: `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Pregame member: `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`, captured 2026-11-10 13:26:10 UTC, with 56 embedded event rows, 336 quote rows, and 657 saved observations (331 `NCAABB_V4_THROUGH2025`, 326 `NCAABB_V5_PROSPECTIVE_SHADOW`). The other two November 10 cohorts repeat these 56 event IDs at separate quote captures; they are not additional independent games. The board records inferred week 2 and prior-season rating metadata; original feature build cutoff and full bookmaker quote chain are not independently certified.

Result members:
- `nov11_research/NOV10_FINAL_RESULTS_ESPN.csv`, SHA-256 `861d4c0e33aed6d439cc79c02314985acb95c912538200b851155641e8b276b0`, 85 all-sport rows.
- `exports/official_game_results.csv`, SHA-256 `a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c`, 209 all-date/all-sport rows.

Filter both result files to sport NCAABB and game date 2026-11-10, then inner join to the board by `espn_game_id`. Include all 56 board events; exclude other sports, dates, 13 NCAABB results outside the board, hypothetical wagers and account fields. Do not use final scores as model features.

| Check | November 11 research export | Official-result export |
|---|---:|---:|
| NCAABB November 10 results | 69 | 69 |
| Board IDs joined | 56/56 | 56/56 |
| Joined rows with status Final and numeric away/home scores | 56/56 | 56/56 |
| Joined source file / observed UTC | `NCAABB_espn_nov10.json` / 2026-11-11 06:50:08.952166 UTC | Same |

All 56 joined away/home score pairs agree across the two exports. Across all 69 November 10 NCAABB result IDs, the only raw text discrepancies between exports are `away_id` and `home_id` formatting (integer text versus decimal-form text, e.g. `265` versus `265.0`). The exports therefore provide two serializations of one recorded result source, **not two independent official confirmations**. The pregame board itself has 0/56 populated away/home scores or actual-margin/total outcomes, and each canonical batch contains zero settlement rows.

## Interpretation and next gate

This establishes a usable named 56-game retrospective outcome join for future A10/A11 diagnostics, subject to per-market/side identity, push grading, score-time and quote-time checks. It does not establish segment stability, calibration, ROI, EV validity or actual cash P&L. The sample is one calendar date; 56 rows are not 56 independent temporal blocks. Before any probability or segment-performance claim, deduplicate the three capture cohorts by physical game, preserve capture-specific quotes, select one predeclared prediction/quote pairing per model/market/side, verify pregame timestamps and push conventions, and compute paired V4/V5 metrics with uncertainty appropriate to one date. Actual cash requires separately reconciled account transactions. No model, frozen score, tier, authorization or private account record changed.
