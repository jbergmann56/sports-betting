# NCAABB three-date V4 moneyline segment density

**Plan A:** A10/A12. **Evidence class:** retrospective descriptive segment coverage and probability scoring; no cash profitability or production tier change.

## Objective and hypothesis

Assess whether original V4 selected-side structural segments in the fixed November 8–10 paired moneyline cohort have enough repeated dated observations to support segment stability or a V4/V5 comparison within segments. Hypothesis: coarse core segments repeat, but exact full segments are sparse.

## Sources, population, chronology and method

Read-only rolling archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`; embedded SQLite member SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`; final-score export `exports/official_game_results.csv` SHA-256 `a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c`. Fixed one-capture-per-date batches: `NCAABB_20261108_133817Z_UPDATE` (14 paired games), `NCAABB_20261109_203707Z_UPDATE` (29), and `NCAABB_20261110_132610Z_UPDATE` (51). Inclusion requires pre-tip-status ML prices, one original non-null-tier V4 selected side, a V5 Away probability, and later Final score joined by ESPN game ID; 12 missing-moneyline games are excluded from the 106 board events. Repeated same-day captures are excluded. These are three independent calendar-date blocks, not 94 independent temporal blocks.

Read `core_segment` and `full_segment` from the original selected `NCAABB_V4_THROUGH2025` source row. Orient selected V4 p to away win (Home: 1-p); use V5 `NCAABB_V5_PROSPECTIVE_SHADOW` Away p. Grade away win from later official scores and compute mean binary Brier within each V4-defined core segment. This is a retrospective, V4-defined subgrouping, not an independent V5 segment system. Original feature-build cutoff, source WEEK and complete bookmaker quote provenance remain unverified.

| Original V4 core segment | Nov 8 | Nov 9 | Nov 10 | Total n | Away wins | V4 Brier | V5 Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dog <+250 / Early | 11 | 5 | 17 | 33 | 11 | 0.233797 | 0.234845 |
| Dog +250–<400 / Early | 2 | 3 | 5 | 10 | 5 | 0.212698 | 0.211159 |
| Dog +400–<700 / Early | 0 | 3 | 5 | 8 | 1 | 0.113962 | 0.114045 |
| Dog +700+ / Early | 1 | 18 | 24 | 43 | 0 | 0.001295 | 0.001944 |
| **All paired** | **14** | **29** | **51** | **94** | **17** | **0.114996** | **0.115504** |

V4 original selected tiers are Pass 79, Lean 7, B 8; these counts are labels, not proof of wager placement. There are **59 distinct full segment strings across 94 games**: 37 occur once, 12 appear on more than one date, only one has five or more games, and the largest has six. Full-segment date stability and cash profitability are not estimable. The +700+ group has zero away wins in 43 observed games; its very low Brier reflects a selected rare-event outcome in three dates and does not establish future calibration or wagering value. Differences within small core segments can reverse and are unqualified by clustered uncertainty or multiplicity adjustment.

## Decision and blockers

A10 descriptive core coverage is available; segment profitability and full-segment stability remain blocked. The embedded `wager_links` table has zero rows, and hypothetical quote outcomes are not actual cash. V5 matched-side segment IDs cover only 2/94 paired ML rows, so this V4-defined grouping must not be relabeled V5 tier evidence. No ROI, actual cash P&L, Kelly, out-of-sample or prospective segment metric is supported. Next acquire additional independent dates and separately reconciled Bovada wager/settlement evidence; fix source-week/feature/quote cutoffs before any production inference. No frozen model, historical score, tier, authorization or private account record changed.
