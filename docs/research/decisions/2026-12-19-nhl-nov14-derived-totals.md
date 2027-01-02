# November 14 totals benchmark construction and replay

Base 9f439105497fd24b51c393721b04ab42fad2179f on PR #80. The recovered external table records a goal mean and home-win probability. Its provenance field describes the mean as the sum of displayed team goal means rounded to two decimals. The package builder converted this mean into a Poisson distribution and evaluated it at the recorded game total. Attribute the goal means to MomentumNHL and the three-way totals probabilities to the benchmark reconstruction.

Independently summed Poisson masses for integer scores below each total. For integer lines the probability of exactly that score supplies the push mass. For half-goal lines it is zero. The remainder supplies the Over probability. All 42 reconstructed probabilities across the 14 unique games matched the archived vectors to within 4.45e-16. Compare the Day-0 Champion and V15 Challenger rows in the same original archive at identical lines. Score each outcome once using the independently reconciled final goals. Six games went Over and eight Under.

| Forecast | Three-outcome Brier | Natural-log loss |
|---|---:|---:|
| Poisson from MomentumNHL goal mean | .539149 | .801054 |
| Day-0 Champion | .519391 | .762423 |
| V15 Challenger | .508284 | .768756 |

Lower is better. Removing each game in turn gives Poisson minus Day-0 log-loss differences from +.027260 to +.048415 and Poisson minus V15 from +.016917 to +.046980. One calendar date supplies no independent week-level uncertainty interval. The native models rank differently under the two proper scores. This retrospective single-date study supports no promotion or recalibration.

Run the [extended verifier](../reproduction/nhl-2026-12-04/november_external_paired_ml.py) using the private ZIP directory and the December 18 results CSV. It pins the original and graded ZIP hashes and results snapshot, checks that the update embeds the original bytes, and joins by ordered matchup, release label, date and line. The [source recovery](2026-12-19-nhl-november-external-paired-ml.md) and [official score reconciliation](2026-12-19-nhl-migration-chat-november-baselines.md) document model and outcome provenance. The external snapshot was checked on November 17. Its displayed publication time precedes the slate, but independent pregame capture remains unverified. No model fitting, fresh holdout, multiplicity test, price validation or tier selection was performed.

The extended verifier reproduced the three archived totals log losses to four decimals and the prior moneyline comparisons. All 24 NHL research tests passed. Wider-suite exceptions remain as previously recorded. Next check whether dated timestamp evidence is recoverable for the original forecasts or obtain an independent slate before drawing general calibration conclusions. The frozen segment replay still requires original v0.1 authority evidence.
