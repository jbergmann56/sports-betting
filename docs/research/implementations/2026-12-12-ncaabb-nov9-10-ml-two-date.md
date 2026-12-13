# NCAABB November 9–10 paired away-moneyline comparison

**Plan A:** A11/A12. **Evidence class:** two-date retrospective descriptive comparison, not untouched holdout or prospective validation.

## Objective and hypothesis

Extend the fixed away-moneyline V4-versus-V5 comparison to one independently dated earlier cohort. Hypothesis: V5 improves probability scoring over frozen V4 on a paired, same-game, same-quote cohort. Evaluate each date separately before pooling; compare to the same-quote Bovada no-vig probability.

## Source, population and time boundaries

Read-only archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`.
- November 9 pregame member `NCAABB_20261109_203707Z_UPDATE_CANONICAL_IMPORT.json`, member SHA-256 `72126778c9a077c997a85349653233c3b4bc0cbc602e359c6c905c187029b7a5`: 34 event rows, 204 quotes, 393 saved observations (199 `NCAABB_V4_THROUGH2025` champion, 194 `NCAABB_V5_PROSPECTIVE_SHADOW` challenger).
- November 10 pregame member `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`: 56 event rows, 336 quotes, 657 saved observations (331 V4, 326 V5). Later November 10 captures repeat these 56 games and are excluded.
- Final results: `exports/official_game_results.csv`, SHA-256 `a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c`. Its November 9 NCAABB rows were observed 2026-11-10 13:26:04.322989 UTC from `espn_20261109.json`; November 10 rows were observed 2026-11-11 06:50:08.952166 UTC from `NCAABB_espn_nov10.json`. These result sources are later than their pregame captures and are used only for grading.

On each date, require a saved Away Moneyline probability for both releases, both American odds, recorded `Verified before scheduled tip` moneyline status, and a Final result joined by ESPN game ID. Exclude five missing-moneyline games on each date. This yields 29/34 November 9 games (4 away wins) and 51/56 November 10 games (10 away wins), 80 distinct physical games over **two** date blocks. Both model score rows on all included November 9 games satisfy quote time < score time < scheduled tip (58/58 model records); the earlier November 10 check passed 102/102. Original feature-build cutoff, archived source week provenance and full raw bookmaker response chain remain unverified.

## Method and numeric findings

For away-win outcome y, calculate mean binary Brier `(p-y)^2` and log loss. The no-vig quote baseline normalizes the captured away implied probability by the sum of away and home implied probabilities. The two frozen releases and market baseline are evaluated on identical games per date. Pooling weights by game count and is descriptive only.

| Date | Paired games | Away wins | V4 Brier / log loss | V5 Brier / log loss | No-vig Brier / log loss |
|---|---:|---:|---:|---:|---:|
| Nov 9 | 29 | 4 | 0.077935 / 0.239030 | 0.080626 / 0.249249 | 0.080097 / 0.258082 |
| Nov 10 | 51 | 10 | 0.110505 / 0.332949 | 0.111809 / 0.340253 | 0.112619 / 0.348511 |
| Pooled, descriptive | 80 | 14 | 0.098699 / 0.298903 | 0.100505 / 0.307264 | 0.100830 / 0.315731 |

V5 minus V4 Brier is +0.002690 on Nov 9, +0.001304 on Nov 10, and +0.001806 pooled. The direction favors V4 on both dates, but the data do not establish reliable future superiority: only two independent date blocks, selected away side, early-season games, and limited away wins. A date-cluster interval with two blocks is not a credible promotion gate; no multiplicity or untouched holdout qualification is claimed. Nov 10 values reproduce the frozen named-cohort runner; Nov 9 was calculated with the same inclusion and scoring formulas. The Nov 9 extension is now incorporated into the hash-pinned read-only runner `scripts/research/ncaabb/nov10_ml_paired.py`; call `audit(date="2026-11-09")` or `audit(date="2026-11-10")`. Both named cohorts have regression checks in `tests/test_ncaabb_nov10_ml_paired.py`.

## Decision and open gates

The V5-improvement hypothesis is not supported on these two retrospective away-ML cohorts. Retain frozen roles and authorization. No spread/total push grading, calibration reliability curve, segment profitability, ROI, Kelly, out-of-sample/prospective performance or actual cash P&L is calculated. A10 remains pending separately reconciled cash and stable segment coverage. Next obtain additional independent dates and certified pregame feature/quote cutoffs before any broader calibration or V5 decision. No historical row, model artifact, tier, wager authorization or private account record changed.

## Selected-side attribution correction — 2026-12-13

The Nov 9/10 saved V4 Away probabilities used above include 65 opposite/non-selected rows with null original tier (25/29 and 40/51). For all 80 games, these probabilities equal the away orientation of the original V4 selected-side probability within 2.5e-16; the Brier/log-loss values are unchanged. The original selected V4 rows have 4 Away/25 Home sides on Nov 9 and 11 Away/40 Home on Nov 10. Tier and segment research must use those original selected rows, not the opposite Away rows. The runner now enforces this identity. See `docs/research/implementations/2026-12-13-ncaabb-ml-segment-cash-boundary.md`.
