# NCAABB November 10 paired away-moneyline diagnostic

**Plan A:** A11/A12. **Evidence class:** one-date retrospective descriptive diagnostic; no promotion, profitability, prospective validation or cash attribution.

## Objective and hypothesis

Compare frozen V4 champion and V5 shadow away-win probabilities on identical physical games and captured moneyline quotes. Hypothesis: V5 improves probability scoring over V4 on this fixed cohort. Test against both V4 and a same-quote Bovada no-vig away probability; include a 0.50 reference only as a weak uninformed comparator.

## Source, inclusion, chronology

Read-only archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Pregame member `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json` (2026-11-10 13:26:10 UTC capture). Saved releases: `NCAABB_V4_THROUGH2025` champion and `NCAABB_V5_PROSPECTIVE_SHADOW` challenger. Later final scores: `nov11_research/NOV10_FINAL_RESULTS_ESPN.csv`, SHA-256 `861d4c0e33aed6d439cc79c02314985acb95c912538200b851155641e8b276b0`, observed 2026-11-11 06:50:08.952166 UTC. This result file shares its source with `exports/official_game_results.csv`; it is not a second independent observation.

Start with 56 distinct `espn_game_id` board events. Require one saved Away Moneyline probability from both models, nonmissing away/home American prices, archived `moneyline_time_status='Verified before scheduled tip'`, and a joined Final away/home score. This leaves 51 games, with 10 away wins and 41 losses. Five games are excluded because their moneyline status is Missing and V5 has no ML pair: Detroit U–Xavier, Southern–Iowa State, Bucknell–Virginia, Northern Arizona–Arizona, UL Monroe–TCU. Use only the earliest named capture cohort; later November 10 cohorts repeat the same physical games and are not extra observations. All 51 included rows have archived quote time before score time and both before scheduled tip. `model_probability_asof_utc` is null on the inspected saved score contract; score completion time is recorded, but feature construction cutoff and the full bookmaker response chain are not independently certified. The source-row week is inferred as 2 and 28-day slopes are absent.

## Method and descriptive findings

For each paired game, set y=1 if away_score>home_score, else 0. Compute binary Brier mean (p-y)^2 and mean negative log likelihood. Convert American odds to raw implied probabilities and normalize away by away+home implied probabilities for the no-vig quote baseline. All methods use the same 51 away-win outcomes. These are probability diagnostics, not betting returns.

| Probability source | Role | n | Mean away P | Away wins | Brier (lower better) | Log loss (lower better) |
|---|---|---:|---:|---:|---:|---:|
| Frozen V4 | Champion | 51 | 0.238806 | 10 | 0.110505 | 0.332949 |
| Frozen V5 | Shadow challenger | 51 | 0.233588 | 10 | 0.111809 | 0.340253 |
| Same-quote no-vig ML | Market baseline | 51 | 0.248975 | 10 | 0.112619 | 0.348511 |
| Constant 0.50 | Reference | 51 | 0.500000 | 10 | 0.250000 | 0.693147 |

Paired V5 minus V4 Brier is +0.00130388 (higher/worse); V4 has lower squared error on 36 games, V5 on 15, none tied. V4 minus market Brier is -0.00211429; V5 minus market is -0.00081040. These are descriptive differences on one selected date and market subset. No date-cluster interval is estimable from one date; a game-level interval would not represent temporal generalization. The 0.50 reference is not a competitive market baseline. No reliability curve is warranted for 51 selected games and 10 away wins.

## Decision and remaining evidence

The hypothesis that V5 improves this cohort's away-ML probability scoring is not supported here. This does not establish that V4 is generally better: the sample is selected by shared quote/model coverage, one date, one side, and includes ten wins. No spread/total comparison or push grading is included. Archived quote status is a recorded claim, not independent raw-response timestamp certification. Neither release, tier, probability, EV, Kelly, wager authorization nor historical evidence is changed. ROI, segment profitability, actual cash P&L, out-of-sample and prospective metrics remain unavailable. Next: lock a reproducible per-game pairing/grade artifact, extend to independently dated cohorts with verified cutoffs, then assess calibration with date-block uncertainty and market-specific push conventions.

## Reproduction checkpoint

The read-only runner `python scripts/research/ncaabb/nov10_ml_paired.py` reproduces the 51-game paired table from the two hash-pinned archive members. It fails on changed archive/result hashes, changed 56/51 population coverage, non-pregame quote/score order, moneyline ties, or invalid probabilities. `tests/test_ncaabb_nov10_ml_paired.py` pins the named cohort, release comparison and Brier values; it does not claim general calibration. Focused test: 1/1 passed. Full suite and frozen audit are reported in the run checkpoint. Source data and account records remain outside new Git files.
