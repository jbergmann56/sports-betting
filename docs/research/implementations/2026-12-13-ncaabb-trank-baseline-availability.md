# NCAABB T-Rank baseline availability for Nov 8–10 research

**Plan A:** A15. **Status:** BLOCKED for the 94-game paired away-moneyline cohort; source inventory only.

## Objective and hypothesis

Test whether a point-in-time T-Rank moneyline forecast exists for the same 94 November 8–10, 2026 physical games used in the frozen V4/V5 paired diagnostic. A valid baseline must name its release/source, team/event mapping, forecast capture/build time before each tip, and covered game IDs. Hypothesis: the later documented T-Rank workbook is not a contemporaneous baseline for these earlier dates.

## Sources searched and coverage

Repository branch `feature/core-ncaabb-research-plan-a`: filename search for `trank`, `t.rank`, NCAABB November 11–15 and baseline artifacts returned no matching in-repository raw baseline file. Text search of `docs/research`, `docs/sports/ncaabb.md` and `ROADMAP.md` found the 2026-11-28 replay/acceptance records. Those records identify a November 26 T-Rank moneyline forecast snapshot and a hash-pinned external `run28/trank_baseline.csv` (SHA-256 `63436bbdd0d57fb27c43b5a8a7912db795508c027aec51b5aa45f65edc44e7b0`) for a later 58-game board. They do not identify a Nov 8–10 forecast artifact, coverage mapping or pre-tip cutoff. The later snapshot is excluded from this earlier cohort.

Pinned source archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`: 93 members; zero member names containing `trank` or `t-rank`. The archive's named NCAABB JSON imports are Nov 9 and three Nov 10 captures; its embedded SQLite includes Nov 7–10 board dates. There is no separately named T-Rank member in the archive. This filename inventory is not a proof that no other external package exists.

Connected Drive metadata searches for `trank_baseline.csv` and `NCAABB_20261115` returned no exact-title results. Broad `T-Rank` search returned later November 22–26 workbook leads, including `NCAABB_NOV22_FULL_BETSHEET_TRANK_EV_ALL_SHEETS.xlsx` and `ALL_SPORTS_BETSHEET_20261126_USER_BOARD_FEATURE_REPLAY.xlsx`. These are metadata leads only; their contents, source snapshots, pregame cutoffs and Nov 8–10 coverage were not verified or treated as a baseline. No private workbook or account ledger was ingested into Git.

| Baseline candidate | Date/coverage evidenced | Nov 8–10 eligible? | Reason |
|---|---|---|---|
| Frozen V4/V5 archive | 94 paired ML games, Nov 8–10 | Comparison models only | No named T-Rank forecast |
| External `run28/trank_baseline.csv` in Nov 28 record | Later Nov 26 board, 58 matched games | No | Different board and time; raw member absent from repository |
| Drive T-Rank workbook leads | Titles dated Nov 22–26 | Not established | Metadata only; no validated same-game, pre-tip forecast |

## Decision and next task

A15 calibration/Brier/log loss against T-Rank on these 94 games is **unavailable**; no EV, ROI, Kelly or actual cash comparison can be inferred. Preserve the existing two- and three-date V4/V5 descriptive metrics without adding a T-Rank column. Recover a dated raw T-Rank Nov 8–10 forecast snapshot and its source/build time, hash it, map exact ESPN game/team identities and test pre-tip chronology before scoring. If such a snapshot cannot be recovered, assess T-Rank only on a separately named later cohort with paired frozen V4/V5 predictions and matching verified quotes. Frozen models, historical evidence, tiers and wager authorization are unchanged.
