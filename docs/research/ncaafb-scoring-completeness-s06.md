# S06 — calibration evidence inventory and sizing recovery (2026-12-04)

Betsheet release remains paused. No new model fit, forecasts, sizing, or authority changes.

Read R13 archive members:
- data/recovered/20261126/NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv SHA-256 3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30
- data/recovered/20261126/NCAAFB_COHERENT_SLOPE_VALIDATION_ROWS_V3.csv SHA-256 194138cce5659b1498c15b5de2fb83bf705dc353b0ff8318a38ee0eabf230833

Compared rows in archive order, asserting identical cohort, game and game_key for all 971 paired rows. TRAIN_2018_2022: 762, HOLDOUT_2024: 142; all 904 lack finite Z and have chronology flag 0. FORWARD_2026_WEEK11: 67 unique game IDs, 67 finite Z, 65 abs(Z)<1.243, all 67 chronology flag 1 and declared quote <= score < kickoff with no missing timestamps. Archive timestamps not independently authenticated. All 971 have populated coherent-MLE Shadow cover probability. This is archived Shadow research evidence, not Champion/Challenger calibration for weak groups or new out-of-sample evaluation. Do not fit or promote in this checkpoint.

Sizing: Week11 archive inputs/authority.json SHA-256 9e5e0678171b31fc595a72d8396aa5437259545b1ba044fb0446dddf36fb96bb specifies original joint expected-log optimizer integrating shared mu and group Beta uncertainty; conditional decisive settlement and existing exposure matter. Explicitly forbids arbitrary fractional sizing and extra N_eff multiplier. Scanned named members of available top-level ZIPs for Kelly, posterior_nodes, optimizer, oct28, oct31 (excluding other-sport entries), and targeted NCAAFB/CFB Python/Markdown/JSON content in platform archive for expected-log/joint Kelly/posterior_nodes references. Seven NCAAFB authority copies and one parlay discussion reference; original standalone NCAAFB joint optimizer source and posterior_nodes not located in this bounded search. Not a claim that no copy exists anywhere; nested archives not exhaustively recursively scanned. Do not substitute another sport's optimizer or historical account exposures. R13 blockers explicitly include original joint Kelly optimizer and exposure.

Next: recover missing historical inputs and original sizing package from authoritative archives or prior records; obtain pregame SP+ forecast source and exact provenance. Keep original release policy and scoring coverage unchanged (18/90 unconditional EV per S03; no new actual ledger execution in S06).
