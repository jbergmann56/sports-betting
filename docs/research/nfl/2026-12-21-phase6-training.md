# Phase 6 NFL training evidence · December 21, 2026

**Retain both December releases.** The W8 selection and fitted parameters
can be reproduced from the archived 2018–25 reconstruction. The registry
still has no training cutoff for either December release. No prospective
row qualifies on these checks. Preserve the [paired export request](../decisions/2026-12-18-nfl-phase6-paired-export.md)
and the separate October admission protocol.

## What was verified

At 15:46–15:50 UTC, on main 1c3f89b141a2367a383e0f66af3eea3edea7163e,
read the modeldata archive from SQLite in a read-only transaction. Check its
SHA-256 against [the frozen audit](2026-12-18-phase6.md). Both registered
configuration hashes match the corresponding archive members byte for byte.

- NFL_W8_FULL_SLOPE_SLATE_20261208 uses the primary2018 reconstructed file.
  Re-rank the archived inner-season aggregates separately by market, taking
  only completed prior years. Require positive aggregate profit, growth and
  growth difference, then take up to three rules by growth per game. All
  15 recorded selections for 2021–25 match. The 2026 ranking includes the
  2019–25 inner evaluations. It matches the two selected positive relative
  slope rules, spread underdogs and moneylines at +400 or above. No total
  rule qualified. This check takes the archived inner returns as given.
- NFL_REV2_CAL_SLATE_20261208 has a preserved configuration dated October 24,
  2026. Its own source description includes recoverable 2026 snapshots through
  October 24. This is a declared date. No row-level refit or timestamp
  authentication for REV2 is claimed.
- The morning Phase 6 inventory through 20261221T133109Z had 28 public runs,
  27 capture hashes and 945 repeated game-market observations with zero
  identical original forecast pairs. No use of Weeks 16–18 outcomes.

## Independent coefficient check

The primary sample contains 1,273 games in Weeks 8–18 of 2018–25. Preserve
the two signed sides per market and use one canonical home label per game.
Require a feature cutoff week before the game week for the selected markets.
Omit missing binary labels. Using the canonical anchor log odds as offset,
solve the penalized logistic score equations by Newton iteration with ridge
precision 4. Compare the fitted coefficients and inverse penalized Hessian
against the archive's BFGS results at absolute tolerance 0.000001. Check
the slope, structural and global fits for each selected market.

| Market | Decisive games | Missing binary labels | Largest absolute coefficient difference | Largest absolute covariance difference |
|---|---:|---:|---:|---:|
| Spread | 1,234 | 39 | 1.13e-9 | 6.99e-14 |
| Moneyline | 1,271 | 2 | 9.17e-11 | 1.86e-12 |

Values are rounded upward. These are numerical parity checks on shared inputs.
No predictive uncertainty, clustered inference, selection-adjusted performance
or independent calibration follows from them. A week index cannot prove
when source records were available. The archive does not authenticate the
original training execution or final correction chain. Preserve missing refund
mass, conditional probabilities and all original authorities. No change to
scores, tier, EV, sizing, release roles, actual P&L or Phase 5 certification.

## Reproduction

Use [review](../../../scripts/research/nfl_phase6_training.py) with the private
data root. Two evaluations returned equal dictionaries. Keep private evidence
outside Git. The following commands passed locally with 29 tests including
the sealed archive test.

    python -c "import os; from scripts.research.nfl_phase6_training import review; print(review(os.environ['GAMBLING_DATA_DIR']))"
    python -m unittest scripts.research.test_nfl_phase6_training scripts.research.test_nfl_phase6_overlap scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6 tests.test_nfl_phase6_grades

| Input | SHA-256 |
|---|---|
| Archive | 498536495d1f86e5771862bfa8ff60ee2096f8127463d2bfa90a9e63d45a439f |
| REV2 configuration | eba7e74904c17f0695f31afdc8965bf4d7de90b81f74e68def87332a46c05506 |
| W8 frozen models | 326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc |
| Reconstructed sides | 3a9ccaf3143af5cd5ce7de71cc3042f11265498b4f33174b7f0880183126ae69 |
| Inner history | ed94e29ef4583b0de6ad770c7cc374a020d086f72e235789b1a54650ee6cd841 |
| Fold selection | 2f5aac9842570f3d90e21b6fb139bc227c152360af6fe5419640fee16eea0f11 |
