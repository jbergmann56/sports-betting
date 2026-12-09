# NFL-B06 recovered target-conflict diagnosis — December 4, 2026

## Research question and decision

Can the archived joint-target matching failures be explained by incompatible
market probability targets, rather than insufficient optimizer iterations?

The exact November 28 reproducibility archive was recovered and independently
checked. All 345 flagged model/game target vectors are infeasible on the
diagnostic score grid. All 196 independent-calibration targets were independently
reconstructed from the archived outer-fold coefficients and features. This
completes recovery and reproduction of that diagnosis. NFL-B06's overall status
remains Pending because constrained repair and comparative validation remain.

## Sources and integrity

- Archive: NFL_SEGMENT_RESEARCH_20261128_REPRODUCIBLE.zip.
- Archive SHA256: b105902a493fb578d29d94ecad202d9e6b886dcf58df9c7d4218ba688ef82aa7.
- All 43 members listed in PACKAGE_SHA256.json match their recorded hashes.
- The original ledger has 70,718 rows and 974 unique games in 2020–2025.
- Ledger SHA256: 0c2d933eaf4755aba772460373e0aaf079aa24893f3b0b1c06a7f65cc5c042a9.
- The ledger is byte-identical to the nested November 22 source ledger.
- The nested November 22 ZIP hashes to c54ac0fd586b7b3a3adada28cf14db1165a2199563c885230c9ff5f14e2a2092,
  matching the independently recovered November 22 package in the previous run.
- Relevant saved inputs: ANCHOR_FEASIBILITY.csv, ALL_ORIGINAL_SCORED.csv,
  PREGAME_FEATURES.csv and nested OUTER_FITS.json.

Internal manifest integrity and cross-package identity are established here.
Original pregame availability and publication times remain unverified.

## Method and population

Select the saved Home/Spread records with joint calibration residual above
1e-6. Verify exact model/game membership against the flagged target table.
The population is flagged cases only; unflagged cases are not certified by this
test. Counts below are physical games per model, not six contracts per game.

For independent calibration, reconstruct each conditional spread, moneyline
and total target directly from the corresponding saved season-fold logistic
coefficients and feature values. Reconstruct the frozen Jeffreys tie estimate
from that fold's tie count and training-game count. Maximum difference from the
196 saved target vectors is 9.80e-17. No model was refitted.

For every flagged target vector, generate physical nonnegative integer final
scores from 0 through 100 for each team. Collapse equivalent settlement patterns
and solve a linear feasibility problem for nonnegative scenario weights that
sum to one. For each of the three markets, impose

    win_mass = requested_conditional_probability * decisive_mass

and impose the frozen tie mass simultaneously. HiGHS primal/dual feasibility
tolerances are 1e-9. The frozen empirical-support LP was not rerun; this run
independently checks the broad grid and a support-independent containment rule.
No probability adjustments or fitted distributions are produced.

## Reproduced findings

| Archived branch | Flagged games | Broad-grid infeasible | Share of 974 games |
|---|---:|---:|---:|
| Independent calibration V2 | 196 | 196 | 20.12% |
| Market-adjusted V1 | 18 | 18 | 1.85% |
| Slope-increment V2 | 21 | 21 | 2.16% |
| OLS-slope feature | 18 | 18 | 1.85% |
| Rest feature | 17 | 17 | 1.75% |
| Recent-form feature | 19 | 19 | 1.95% |
| Opponent-adjusted feature | 19 | 19 | 1.95% |
| EPA feature | 18 | 18 | 1.85% |
| Defense-slope feature | 18 | 18 | 1.85% |
| Market-only control | 1 | 1 | 0.10% |

These are failure rates for the saved matching procedure. The grid test has
finite bounds and does not prove infeasibility over all unbounded scores for
every case. A simpler bound-independent contradiction is verified in 71 of the
196 independent-calibration cases, plus one slope and one recent-form case.

For a positive half-point home spread, winning or tying necessarily covers.
Therefore P(cover) >= P(home win) + P(tie). The moneyline target is conditional
on a decisive result, so its unconditional win probability is q_ML*(1-p_tie).

| Example | Home spread | Requested cover probability | Required minimum | Contradiction gap |
|---|---:|---:|---:|---:|
| 2020 IND at DET | +3.5 | 47.154% | 55.551% | 8.397 percentage points |
| 2020 LA at MIA | +3.5 | 46.961% | 57.573% | 10.612 percentage points |
| 2020 NO at CHI | +5.5 | 47.316% | 51.243% | 3.927 percentage points |

No number of solver iterations can satisfy these containment contradictions.
The requested targets and the saved achieved forecast probabilities are
different quantities; the examples above describe the requested targets.

## Verification and limitations

The archived segment suite was rerun: 13 tests passed, covering chronology,
future-outcome mutation, exact comparator prices, duplicates, Holm correction,
payoffs/refunds and feasibility examples. The new independent solver also
passed known feasible and infeasible controls. Archive bytes remained unchanged.
The aggregate receipt is 2026-12-04-anchor-feasibility-recheck.json.

This run did not repeat the 50,000-draw segment bootstrap or its profitability
screen. The recovered report's finding that none of 376 overlapping cuts passed
is an archived finding, not a new statistical result from this run. The source
prices may be closing prices, years were already inspected, and this adds zero
prospective games. These limitations prevent promotion or tradable-edge claims.

## Next experiment

Build a separate constrained target-reconciliation candidate. Parameterize a
single nonnegative physical-score distribution; define the objective, weights,
tie treatment, support and tolerances using training data only; record each
requested-versus-achieved target and solver status. Conditional market targets
overlap and cannot be repaired by normalizing them as a categorical vector.
Retain original forecasts and evaluate the candidate with the same contract
prices, refunds, chronological folds and market benchmark. Measure both proper
loss changes and the size of target adjustments before considering promotion.

No model release, operational scorer, tier, probability, Full/Adjusted Kelly
allocation, actual cash P&L or account store was changed. No modeldata import
was executed. The next task is now concrete repair design and validation, rather
than further recovery of the 196 vectors, which are available and verified.
