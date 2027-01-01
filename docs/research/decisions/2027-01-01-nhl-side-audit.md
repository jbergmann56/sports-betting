# Did the choice of moneyline side affect the December comparison?

**No ranking or reported score changed when all four sources were evaluated on the recorded away win.** The 22 games support a comparison on that side. The preserved native win and loss vectors cannot tell us whether separately generated home selection forecasts would agree.

| Source | Away Brier | Away log loss | Home evidence |
|---|---:|---:|---|
| Day-0 ML V1 | .248454 | .689289 | Away selection loss |
| Week 8 Structural | .258662 | .713030 | Away selection loss |
| PuckCast | .246131 | .684670 | Published home field |
| MomentumNHL | .237680 | .667550 | Displayed home value |

## Comparison

Followed the [side audit plan](2027-01-01-nhl-paired-loss.md#next-comparison) from PR #80 at 359750640e3b0ab203ae386196b6dbc4f44407ff. Used only the [previously graded panel](2026-12-26-nhl-three-date-external-ml.md) of nine, eight and five games on December 19, 20 and 21 respectively. Excluded Ottawa at Chicago (2026020577) for missing native forecasts. No native holdout results were inspected. Each physical game enters once per model. The home outcome is reversed for away scoring. Both probability fields are read directly from the archived evidence. No missing field was filled by subtraction.

Recomputed binary squared error and negative natural log probability of the result. The largest absolute change in any game’s Brier was 1.67 × 10⁻¹⁶ and in log loss 2.22 × 10⁻¹⁶, consistent with numerical precision. All eight pooled values reproduce to six decimals. The [16 summaries](../reproduction/nhl-2026-12-04/side_audit_scores.csv) include each whole-date omission. Even excluding December 19, whose completion time is uncertain, the remaining 13 games rank MomentumNHL (.249525), PuckCast (.253966), Day-0 (.259602) and Week 8 (.270665) in ascending Brier order.

Three adjacent dates with unequal forecast lead times and repeated teams provide little independent information. The omissions are sensitivity checks. There was no fitting, significance testing, multiple-comparison selection, independent validation, market-relative calibration or promotion. No bookmaker price enters these scores. They imply no betting return. Keep model authority, tiers, sizing and the daily app unchanged. v0.1 and dependent discovery remain blocked.

## Evidence and gaps

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The original historical master, its previously inspected holdout and subsequent rebuilds are separate from these December forecast records. No training set or new fit was reconstructed. Native labels are NHL-ML-DAY0-V1-2026-10-25 and Week 8 Structural (Legacy SegmentChampion, research). The [88-row ledger](../reproduction/nhl-2026-12-04/side_audit.csv) records the exact evidence digest, time type, timestamp, scheduled start and side interpretation per game and source.

- [December 19](2026-12-21-nhl-two-date-native-external-ml.md) uses the expansion and San Jose at Vancouver supplement at 66d9f2d. Run start 15:47:44 UTC preceded the first game. The reported history boundary excluded December 19. Actual completion and model fitting cutoffs remain unverified.
- [December 20](2026-12-21-nhl-dec20-native-external-ml.md) uses the preserved cohort at d559a59, captured at 13:55:25 UTC with 575 prior finals through December 19. [December 21](2026-12-22-nhl-full-slate-paired-loss.md) uses first pairs preserved at 16:04:29 UTC with 584 prior finals. Both were preserved before the earliest included game. Exact native fitting dates remain unverified.
- The 44 native away-win entries come from retained vectors with zero pushes. Their loss entries equal the complement within tolerance. Whether separate home rows were produced coherently remains unresolved. Searches of Gambling, local data, Downloads and Drive did not recover the named December 19 run archive or December 20–21 original JSON exports. The ledger hashes the retained research records for native rows.
- [Publisher replays](2027-01-01-nhl-publisher-by-date.md#verification) verify both fields against the captured pages, with each page hash and receipt carried into this ledger. PuckCast uses game-day awayWinProb and homeWinProb. MomentumNHL uses the pregame displayed pair for nhl-poisson-v2.2, excluding later revisions and unrounded estimates. Publisher binaries and training cutoffs remain unknown. Having both fields does not establish independent estimation.

## Verification

From docs/research/reproduction/nhl-2026-12-04 run `python -m unittest test_side_audit -v` and `python side_audit.py OUTPUTS` with OUTPUTS pointing to Gambling/outputs. All four focused tests passed. [Full run and source checks](2026-12-29-nhl-prospective-watch.md#january-1-historical-forecast-side-audit) cover 1,357 tests. The replay requires full Git history and the private publisher and scoreboard captures. It rejects changed records, inconsistent sides and timestamps at or after scheduled start.

| File | SHA-256 with LF line endings |
|---|---|
| side_audit.py | a3bafab8bd58702d2ce4f8ab944b3c27ec195d2021b31dc09f6aa764b0d1f492 |
| test_side_audit.py | 1966fc68d930d9c38ffc33a23e2e2b27d8da7266f8f9530c8c72098f20b1a1cf |
| side_audit.csv | b29bb3b96c3c2db9ce8be14560a05a86f9984f776d26d37d9f935c0407bad236 |
| side_audit_scores.csv | d114cc2ea7057c525d19a169304cc41252c2ab7af692c79a7360723d15955aee |

## Next comparison

On the same 22 games, remove each game and then each team’s entire schedule in turn. Report paired Brier and log loss differences against Day-0, counts of direction reversals and the most influential omissions. Keep all exclusions and editions fixed. Overlapping team omissions are descriptive only. Do not open the native holdout.
