# NBA Plan B checkpoint 1 — frozen R3/R4 structural diagnostic

Recorded December 4, 2026. This is a research-only continuation of MOD-01 in
[Plan B](../PLAN_B.md). GitHub is the authoritative record for the protocol and
safe summary evidence; raw game-level rows and the private source package stay
outside this public repository.

## Scope

- Releases: frozen R3 and frozen R4, replayed without editing their source,
  coefficients, registry entries or production data.
- Outcomes: the corrected 8,909-game historical reference used by the feature
  compatibility checkpoint (source SHA-256 is in `manifest.json`).
- Evaluation cohort: 7,597 games from 2019-10-22 through 2025-06-22 after the
  chronology warm-up period. Games were keyed uniquely and checked for valid
  scores, same-day team collisions and target/score agreement.
- Segmentation: both teams under ten games, a mixed early-season boundary, and
  both teams at least ten games. Playoff status was not available in the source
  and is therefore not used for a playoff claim.
- Uncertainty: paired differences summarized by 203 calendar-week blocks,
  deterministic seed 2911, 3,000 bootstrap draws, and a descriptive 95%
  interval. Blocks with fewer than eight paired games are not used.

## Results

See [`summary.csv`](summary.csv) and [`manifest.json`](manifest.json) for the
machine-readable record. The paired difference is R3 minus R4, so negative
values favor R3 for loss metrics.

| Metric | R3 | R4 | R3 − R4 | Descriptive 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Margin MAE | 10.819446 | 11.004093 | -0.184647 | [-0.236785, -0.130707] |
| Total MAE | 14.956987 | 14.957346 | -0.000360 | [-0.001265, 0.000491] |
| Moneyline Brier | 0.218238 | 0.221671 | -0.003432 | [-0.004640, -0.002173] |
| Moneyline log loss | 0.625808 | 0.633323 | -0.007515 | [-0.010209, -0.004678] |

These are retrospective structural diagnostics. They use historical model
outputs and outcomes with no authentic price cohort, no cash settlement and no
refit or threshold optimization. They are not evidence of positive EV,
profitability, calibration superiority or promotion. Totals show no material
difference in this diagnostic; R3's lower margin and moneyline losses require
chronological OOS confirmation before any decision.

## Reproduction and next gate

The private replay workspace retains the per-game paired CSV, the frozen
release verification log and the exact runner. The public record intentionally
contains only this safe summary. To reproduce, materialize the pinned feature
source through the existing `gambling/modeldata` source handling, resolve the
runtime commit in `manifest.json`, verify the two frozen release manifests, and
run the checkpoint runner against the same corrected reference. A future
implementation PR must add the runner and tests before this checkpoint can be
treated as an independently reproducible OOS result.

Next gate: run a chronological, pre-registered OOS comparison on an untouched
holdout with authentic spread, moneyline and total prices; report calibration,
push handling, market coverage and simulated returns separately. No automatic
promotion is permitted.
