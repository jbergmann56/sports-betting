# NBA R3/R4 checkpoint 1: retrospective diagnostic only

Decision: retain as research evidence. Do not promote R3, retire R4, refit
probabilities, change tiers/EV/Kelly, or alter Plan A operational scoring.

The checkpoint replayed frozen R3 and R4 against the same corrected historical
outcome reference. On 7,597 evaluated games, R3's retrospective margin MAE and
moneyline Brier/log loss were lower; total MAE was effectively tied. Paired
calendar-week bootstrap intervals are descriptive and are not a multiplicity-
corrected model-selection test. The result has no authentic odds cohort and no
cash P&L.

The evidence is sufficient to prioritize a chronological OOS comparison, not to
make a production decision. The exact safe summary and provenance are in
[`checkpoint-1`](../nba/checkpoint-1/README.md). Raw per-game output remains in
the private research workspace and must be materialized through the existing
modeldata source process before an independently reproducible implementation
PR is opened.

## Required next evidence

1. Freeze an untouched chronological holdout and scoring cutoff before looking
   at outcomes.
2. Attach authentic spread, moneyline and total price cohorts, including push
   handling and market coverage.
3. Report calibration and simulated returns separately from retrospective
   structural loss metrics.
4. Submit a reviewed implementation/handoff PR if a challenger is proposed;
   promotion remains an explicit user decision.
