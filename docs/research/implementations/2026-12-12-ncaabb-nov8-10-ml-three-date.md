# NCAABB November 8–10 moneyline coverage and three-date diagnostic

**Plan A:** A11/A12. **Evidence class:** retrospective exploratory comparison; no out-of-sample/prospective or promotion certification.

## Objective and hypothesis

Search the immutable rolling history for an additional independent dated V4/V5 pregame cohort with later final scores, and test whether the two-date V4 advantage persists. The November 8 saved V4 moneyline representation differs: one selected side per event, versus V5's two sides. Orient V4's selected probability to the away-win outcome using p_away=p_selected for Away and 1-p_selected for Home, conditional on binary no-push moneyline semantics.

## Source, coverage and inclusion

Archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Embedded SQLite `GAMBLING_ROLLING_SCORING_HISTORY.sqlite`, SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577` (41,566,208 bytes), queried read-only after extraction outside Git. November 8 batch `NCAABB_20261108_133817Z_UPDATE`: 16 event rows and saved V4/V5 scores. The archive's `exports/official_game_results.csv` (SHA-256 `a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c`) records all 16 as Final, observed 2026-11-09 14:54:38.807067 UTC from `espn_20261108.json`. November 9 and 10 source/member details and cutoffs are in the two-date diagnostic. The current SQLite has no November 7 official-result joins and no November 10 results; Nov 10 later outcomes come from the CSV export. Do not count repeated capture batches as independent games.

For Nov 8, include the 14/16 events with recorded `Verified before scheduled tip` moneyline status, both prices, one saved V4 selected-side probability, V5 Away probability, and joined final score. Exclude two missing-moneyline events. Nine included V4 selected-side records are Home and five Away; V5 has 14 Away records. All 14 V4 and 28 V5 included score records satisfy quote time < score time < scheduled tip. There are three away wins. V4 label `NCAABB_V4_THROUGH2025` is Champion; V5 `NCAABB_V5_PROSPECTIVE_SHADOW` is challenger. The archived week-1 source is inferred; original WEEK and independent feature-build cutoff remain unavailable. Recorded quote status does not independently certify the full bookmaker response chain.

## Method and descriptive findings

Grade away win from the later official score. Use binary Brier and log loss, with V4 selected-side probabilities reoriented as specified and same-quote Bovada no-vig away probability as baseline. Nov 9/10 continue to use saved Away rows for both models. All comparisons are paired within date.

| Date | Games | Away wins | V4 Brier / log loss | V5 Brier / log loss | No-vig market Brier / log loss |
|---|---:|---:|---:|---:|---:|
| Nov 8 | 14 | 3 | 0.208126 / 0.601462 | **0.201215 / 0.585889** | 0.204588 / 0.593190 |
| Nov 9 | 29 | 4 | **0.077935 / 0.239030** | 0.080626 / 0.249249 | 0.080097 / 0.258082 |
| Nov 10 | 51 | 10 | **0.110505 / 0.332949** | 0.111809 / 0.340253 | 0.112619 / 0.348511 |
| Pooled descriptive | 94 | 17 | **0.114996 / 0.343965** | 0.115504 / 0.348761 | 0.116283 / 0.357054 |

New finding: the date-level direction **reverses** on Nov 8; V5 minus V4 Brier is -0.006911 there, versus +0.002690 on Nov 9 and +0.001304 on Nov 10. The pooled +0.000508 V5-minus-V4 Brier is fragile and does not establish a stable ranking. Three early-season date blocks, 17 away wins, differing V4 representation, selection by quote coverage and unverified original feature cutoffs prevent a credible clustered promotion inference. No confidence interval, reliability curve or model calibration certification is claimed. Nov 8 orientation is now regression-pinned in `tests/test_ncaabb_nov10_ml_paired.py`; this validates reproduction of the named archive calculation, not temporal generalization. No spread/total push grading, ROI, Kelly, segment profitability, actual cash P&L, untouched holdout or prospective result is available.

## Decision and next task

Retain frozen roles and authorization. The two-date V4 direction does not generalize even across this third archived date. The read-only `scripts/research/ncaabb/nov10_ml_paired.py` now exposes `audit_nov8()` and checks the archive/SQLite hashes, 16/14 coverage, 9 Home/5 Away V4 orientation, result source and chronology. Next seek further independently dated cohorts and verify feature/quote cutoffs. No frozen model, historical row, tier, wager authorization or private account record changed.
