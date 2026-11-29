# Parlay Research V3 — dependence stress test (2026-11-29)

**Status:** EXPERIMENTAL / research only; **not** a production betting model, authorized stake estimator, or correlation estimate.

## Question

The November 10, 2026 frozen six-game cohort contains 41 theoretical instruments (6 singles, 15 pairs, 20 triples), but only six unique outcome events. The V1/V2 base comparison assumes independent win/push/loss outcomes between games. How sensitive are the shadow portfolio results to **within-slate dependence** without changing any leg's pregame marginal probability or price?

## Reproducible method

`NOV10_DEPENDENCE_FIXTURE.json` derives six unconditional marginal probabilities, archived single-leg decimal odds, and two **frozen, hypothetical** portfolio stake-fraction vectors from the original V1 authority records. It includes SHA-256 fingerprints of the original 41-observation ledger and quote audit.

`dependence_sensitivity_v3.py` enumerates the full 3^6 = 729 independent W/P/L outcome states, then constructs a *common-rank* extreme with a single Uniform(0,1) latent rank across all six legs. Each leg maps shared `u` to L, P, W using its own fixed marginal thresholds; this is an intentionally strong, aligned **scenario**, not an empirical claim that games have this dependence. Mixtures between exact independence and this extreme are identified by a **scenario weight q**, *not a Pearson correlation coefficient*. All marginal p(win), p(push), and p(loss) remain unchanged.

Partially pushed parlays drop pushed legs; all-push refunds; any loss kills the ticket. Parlay payouts are **multiplications of the frozen singles' prices, not observed offered parlay quotes**. No account credentials, bonus qualification, sportsbook browsing, or actual wagers are involved.

## Results: frozen portfolio fractions, $1,000 research bankroll

| Common-rank scenario mixture q | P(all 35 parlays lose) | Mixed minus singles: expected log growth | P(mixed loss exceeds 20% of bankroll) |
|---:|---:|---:|---:|
| 0.00 (independent) | 11.17% | +0.000074 | 7.27% |
| 0.10 | 14.55% | +0.003903 | 11.04% |
| 0.25 | 19.62% | +0.009648 | 16.68% |
| 0.50 | 28.07% | +0.019222 | 26.10% |
| 1.00 (perfect aligned rank) | 44.96% | +0.038370 | 44.96% |

Under this aligned-dependence stress, *both* portfolios become substantially more volatile. The mixed portfolio's expected net return and relative log-growth can improve because simultaneous wins increase the expected payout on positive-side parlays, **even while the probability of a large loss increases sharply**. This is not an empirical advantage: the correlations, offered parlay payouts, and calibration uncertainty have not been estimated. A negative or disaligned dependence scenario could reverse the effects. A six-game slate cannot identify a dependence model; ticket counts do not create additional outcome samples.

The q=0 case **reproduces** the original V1 point-probability expected log growth: singles 0.009513036 and mixed 0.009586863. With the *post-hoc* equal-gross-stake rescaling of the mixed policy, the q=0 difference is -0.000059840 (mixed worse). Neither comparison is authorization for betting.

## Run

Requires **Python 3.10+ standard library only**:

```bash
python research/parlays/v3/dependence_sensitivity_v3.py
python -m unittest discover -s research/parlays/v3/tests -v
python -m unittest discover -s tests -v
```

Optionally execute full historical replay from V2 by supplying `AUTHORITY_ZIP` pointing to the *immutable* canonical authority archive; that archive intentionally is **not committed to this public GitHub repository**.

## Promotion decision and next work

- **No model promotion, no Kelly sizing authorization, no changes to singles champion models.**
- Freeze a **multi-slate, same-book, timestamp-matched** cohort with genuine offered parlay odds; pre-register matched-exposure and risk criteria.
- Measure calibrated per-leg probability uncertainty and within-slate dependence across independent days. Until then, report a stress-envelope instead of a single estimated correlation coefficient.
- Score overlap-aware portfolio tail risk / drawdown alongside incremental expected log-growth; count independent games and dates, not overlapping tickets, as independent evidence units.

## Traceability

- Research methodology V1: `research/parlays/v1/original_assets/parlay_core/` (original preserved source files, no edits).
- Settlement replay V2: `research/parlays/v2/` (original 2026-11-28 addendum, byte-preserved).
- Public GitHub copy excludes the 175+ MB authority SQLite/ZIP, all personal account exports, and credentials; source artifacts stay in the Gambling Library.
- Source authority canonical Library file: `libfile_5d1408a5ee8081919992fa996312cf98`, version 87 as of this research freeze; V2 addendum `libfile_aa214ade8b4081919893e7451d16a3ed`.
