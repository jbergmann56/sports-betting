# NCAABB week-7/week-8 controlled feature sensitivity

**Plan A:** A9. **Evidence class:** synthetic branch sensitivity on archived pregame rows, not historical week reconstruction.

## Objective and hypothesis

Test whether the frozen V4 feature/structural path switches from prior ratings to current ratings at week 8. Hypothesis: perturbing current rating fields has no effect when the model week is 7, but changes the rating-dependent outputs at week 8.

## Source and population

Read-only `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`, member `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`. All 56 embedded November 10 pregame event rows are included, with no outcomes, saved scores or account records used. Original capture: 2026-11-10 13:26:10 UTC. The original week field is inferred as 2, original WEEK source unavailable; week 7/8 values below are synthetic and are not asserted to be historical dates. Feature-build cutoff and bookmaker quote chain remain unverified. Frozen V4 code: `legacy_models/ncaabb_v4/ncaabb_models.py` `week_early`/`rating_input`/`feature_table` and `legacy_models/ncaabb_v4/ncaabb_matchup.py` `prepare`.

## Method

For each synthetic week, copy all 56 rows, set `season_week=model_week` to 7 or 8, `model_early_season=(week<8)`, `model_postseason=False`. In a second in-memory copy add 10 to away current SRS/OSRS/defensive allowance and subtract 10 from corresponding home current fields. Leave prior ratings, quotes, outcomes and saved scores unchanged. Compare frozen feature tables for Spread, Moneyline and Total plus selected spread structural fields against the unperturbed same-week baseline. Count a row changed when any feature cell differs, treating paired missing cells as equal.

| Synthetic week | V4 regime | Spread feature rows changed | Moneyline | Total | Spread core/full segment changed | Spread cover edge changed |
|---|---|---:|---:|---:|---:|---:|
| 7 | Early, 56/56 | 0/56 | 0/56 | 0/56 | 0/56 each | 0/56 |
| 8 | Established, 56/56 | 56/56 | 56/56 | 56/56 | 55/56 each | 56/56 |

At week 8, the feature-table rating gap changed on 56/56 rows in each market. The 55 segment changes depend on this deliberately large perturbation and are not an estimate of real segment drift. This checks the frozen code branch, not historical source-week assignment. It does not test a real week-8 date, independently reconstructed current SRS, slopes, probabilities, tiers, EV, Kelly or model release parity.

## Decision and validation boundary

A9 remains partial until original WEEK source and dated week-7/week-8 feature snapshots are recovered. A6/A7/A8 remain open. The earlier November 10 V4/V5 exact replay is a separate retrospective named-cohort result; it is not generalized by this synthetic test. No calibration, forecast error, returns, out-of-sample/prospective validation or actual cash P&L is available. No frozen model, historical observation, tier, wager authorization or private account data changed. Reproduce with in-memory pandas copies of the pinned archive member and the frozen functions above. The repository unit suite and frozen audit results are reported with this checkpoint.
