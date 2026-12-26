# NCAABB 94-game paired moneyline research projection

**Date:** 2026-12-13 America/Chicago (artifact dated 2026-12-14 UTC)
**Status:** retrospective research; no model, tier, sizing, wager or account change.

## Objective and hypothesis

Reproduce the previously reported November 8–10 V4/V5 moneyline comparison from exact archived rows, then calculate per-game paired loss differences, date sensitivity and coarse probability-bin diagnostics. Hypothesis: V5 improves Brier versus the frozen V4 champion on the fixed paired cohort. The comparison baseline is the same-quote Bovada no-vig away-win probability. This inspected cohort cannot be an untouched holdout.

## Sources, population and chronology

The read-only input is `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Embedded `GAMBLING_ROLLING_SCORING_HISTORY.sqlite` SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`; `exports/official_game_results.csv` SHA-256 `a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c`. The output [model-only projection](2026-12-14-ncaabb-ml94-projection.csv) SHA-256 is `115384da3d54c99988ab1ba53c2308e8b999e2fc92c5edb7767afa4ee67fd5ed`. It contains game/event IDs, probabilities, a binary outcome, source hashes and explicit cutoff-status fields; no account, stake, wager or balance field.

Frozen saved releases: `NCAABB_V4_THROUGH2025` (champion) and `NCAABB_V5_PROSPECTIVE_SHADOW` (challenger/research). Fix one pregame batch per date: `NCAABB_20261108_133817Z_UPDATE`, `NCAABB_20261109_203707Z_UPDATE`, `NCAABB_20261110_132610Z_UPDATE`. Among 16/34/56 board events, respectively, include only rows with recorded verified-pre-tip moneyline status, one original tier-bearing V4 selected-side row, one V5 Away row, two prices, and an ESPN-ID-matched later Final result. Exclude 2/5/5 missing-moneyline games and all repeated same-day captures; the resulting 14/29/51 games are 94 distinct physical games across **three** dates. All included saved quote and score times precede scheduled tip; recorded result observation follows tip. Original feature-build cutoff, original `WEEK` source, full raw bookmaker response chain and quote-native timing remain **unverified**. The CSV marks those limitations on every row.

## Methods and results

Orient V4's original selected-side probability to away win (Away `p`; Home `1-p`); use saved V5 Away probability. Convert both American prices to raw implied probabilities and normalize the away probability by their sum for the market baseline. Grade away win from later final scores, never as a model input. Compute per-game binary Brier `(p-y)^2` and log loss using exact saved probabilities; all lie strictly in (0,1), so no clipping was needed. Differences are paired on the identical games and quotes. Pooled means weight games, not date blocks.

| Date | Games | Away wins | V4 Brier | V5 Brier | No-vig Brier | V5−V4 Brier | V5−V4 log loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nov 8 | 14 | 3 | 0.208126 | 0.201215 | 0.204588 | **−0.006911** | −0.015573 |
| Nov 9 | 29 | 4 | 0.077935 | 0.080626 | 0.080097 | +0.002690 | +0.010219 |
| Nov 10 | 51 | 10 | 0.110505 | 0.111809 | 0.112619 | +0.001304 | +0.007304 |
| **Pooled** | **94** | **17** | **0.114996** | **0.115504** | **0.116283** | **+0.000508** | **+0.004796** |

V4 minus market Brier is −0.001287 pooled; V5 minus market is −0.000779. Removing Nov 8 yields V5−V4 Brier **+0.001806** on 80 games; removing Nov 9 yields **−0.000465** on 65; removing Nov 10 yields **−0.000436** on 43. These are descriptive leave-one-date-out sensitivities, not three independent validation folds or a confidence interval. The sign changes twice, so the small pooled V4 advantage is unstable to a date block's removal.

Fixed descriptive away-probability bins (lower inclusive, upper exclusive) expose limited calibration support:

| Probability bin | V4 n / mean p / away frequency | V5 n / mean p / away frequency | No-vig n / mean p / away frequency |
|---|---|---|---|
| [0, .10) | 43 / .028922 / .000000 | 44 / .039139 / .000000 | 36 / .046738 / .000000 |
| [.10, .25) | 16 / .172920 / .250000 | 15 / .165987 / .266667 | 19 / .148219 / .105263 |
| [.25, .50) | 19 / .387574 / .315789 | 19 / .353111 / .315789 | 23 / .356018 / .347826 |
| [.50, 1) | 16 / .599733 / .437500 | 16 / .608973 / .437500 | 16 / .601800 / .437500 |

The bins are descriptive, differ in membership across probability sources, and have only three date blocks. They do not certify a calibration curve or indicate a shrinkage rule. No game-level bootstrap is reported: treating 94 games as independent would understate shared-date and selection uncertainty; three blocks are insufficient for a credible clustered interval. No parameter was fit or tuned to these outcomes.

## Decision, limits and reproducibility

The hypothesis that V5 improves this fixed cohort is not supported pooled, but neither model has demonstrated a stable future advantage. These are **retrospective diagnostics** on already inspected data. Out-of-sample and prospective metrics are unavailable. No ROI, EV validation, Kelly performance, segment profitability or actual cash P&L is inferred; the archive does not contain reconciled wager links for these games. The T-Rank Nov 26 artifact is a later board and is excluded. Frozen roles and authorization stay unchanged.

`scripts/research/ncaabb/paired_ml_projection.py` is importable analysis code with no CLI, database write or runtime integration. Call `build_projection(output_path, archive_path)` with paths inside the research workspace. It rejects changed hashes, cohort coverage, multiple selected V4 sides, missing paired scores/results, invalid probabilities and failed chronology. The next task is to acquire a genuinely distinct, predeclared later cohort with independently certified feature/quote cutoffs. Freeze the analysis plan before scoring that cohort; report it separately from these retrospective results.
