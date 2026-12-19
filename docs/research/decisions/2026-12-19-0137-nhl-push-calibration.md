# NHL totals push calibration across five archived slates

December 19, 2026 at 01:37 UTC. PR #80 base 770782322671918d074636653278458d1a295505. The preceding study attributed a later-board log-loss difference to probability assigned to pushes. This run tests that component directly using paired push probabilities for NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. The dedicated v15_all.csv files add 28 paired V15 forecasts on December 3–5. The empty V15 entries previously observed in the combined Day-0 files were specific to that export.

| Integer totals | Pushes/games | Mean push probability Day-0 / V15 | Binary push Brier Day-0 / V15 |
|---|---|---|---|
| Dec 3–5 | 2/14 | 10.91% / 16.00% | .123591 / .122668 |
| Dec 15–16 | 0/7 | 9.65% / 15.72% | .010258 / .024759 |
| Both weeks | 2/21 | 10.49% / 15.91% | .085813 / .090032 |

Lower Brier is better. The observed integer-line push rate was 9.52%. On the separate half-goal cohort, all 22 lines had zero push probability from both models and zero realized pushes (14 early, eight later). These structural zeros are excluded from integer-line calibration. The pooled paired Brier difference (V15 minus Day-0) was +.004218. Omitting one entire calendar week in turn gives differences from −.000923 to +.014501. Ranking changes with the retained week. Two calendar blocks and two pushes cannot support a reliable week-level confidence interval or a release decision.

The [reproduction driver](../reproduction/nhl-2026-12-04/december_totals_push_audit.py) takes the private Gambling outputs directory. It pins full SHA-256 values for all five delivery manifests and the December 18 final-score snapshot through December 17. All ten source forecasts matched their manifest hashes. Filter one Over row per release, date, physical game and exact line. Join ordered teams and date uniquely to the final goals and dated NHL score source. All 86 probability vectors passed bounds and normalization checks. Average squared error for the binary push indicator, counting each game once in its line group. The two date windows were previously evaluated, with no fitting, selection, fresh holdout or multiplicity test. Archived completion times and quote capture times remain unverified. V15 archive parity remains unverified. Results concern observed outcomes only.

The saved driver reproduced all subgroup counts and metrics. All 22 NHL research tests passed. Previously recorded wider-suite exceptions remain open. Retain the frozen releases and current authorities. Next compare full three-outcome V15 and Day-0 losses on the newly paired 28 early games to determine whether directional performance also changes across weeks.
