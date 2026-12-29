# NFL Plan B restart | December 28, 2026, Central

Manual continuation of [the December 19 night](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-20261129/docs/research/nfl/2026-12-19-overnight-run-0200.md). PR #28 closed without merge. The original [14 priorities](PLAN_B.md) remain in scope. The new work supports B02, B11–13. The NBA release comparison MOD-01 belongs to PR #60.

## Recovered evidence

The Gambling project supplied the cleanup workbook and historical rules. Conversation search returned excerpts, without verification of the complete NFL Model and NFL Data Clean transcripts. Both original master CSV copies match byte for byte. We counted 2,808 rows and 2,239 distinct recorded game keys, with 559 repeated keys. The historical cleanup retains multiple observations and flags 2013–17 as legacy. Do not pool the partial 2025 records with the corrected full season.

Run [review](../../../scripts/research/nfl_recovered_history_20261228.py) with local paths to the three private inputs in this order. Hashes in the function pin the source bytes. Read only the named model columns. No account sources.

1. NFL_DB_CLEAN_REBUILT_FINAL(1).csv
2. NFL_2025_FULL_SEASON_SRS_COMPLETE_CORRECTED.csv
3. NFL_JOINT_KELLY_HOLDOUT_VALIDATION_2026-10-28.zip, NFL-JOINT-CAL-0.2

### 2025 historical control

Use the September 29 v1.1 REV1 convention and the frozen pre-2025 spread rule. Home margin equals home SRS minus away SRS plus 1.5. Subtract the away spread. Positive difference favors home. Keep absolute differences from 5 inclusive through 7 exclusive. Regrade from scores and spread, refund ties. Across all 272 unique regular season games the 38 flags and 38 grades reproduced with zero discrepancies. Weeks 1–7 recorded prior SRS and went 9–10. Weeks 8–18 recorded pregame SRS and went 11–7–1. Combined 20–17–1, or 54.05% of 37 decisions. This single historical diagnostic cannot establish an advantage. Original input availability and the construction of the recorded ratings still require independent verification.

### Joint probability check

Hypothesis that coherent calibration reduces decisive Brier loss within each policy. Compare source with coherent scores on the same contract in the archive. Include all 2023–25 evaluation seasons, omit 2021–22 construction data and exclude refunds from decisive loss. Checks passed for duplicate contracts, push masks, both recorded training maxima strictly earlier than evaluation and all six fold game counts. The archived means reproduced. For uncertainty resample all observed season-week blocks with replacement within policy 10,000 times using seed 2911. Keep all games and contracts in each selected week together and weight contracts equally. Intervals are descriptive and conditional on observed weeks. Policies have different market mixes and populations.

| Policy | Games | Decisive / total | Weeks | Source | Coherent | Difference and 95% interval |
|---|---:|---:|---:|---:|---:|---|
| Champion replay | 29 | 30/30 | 18 | 0.196609 | 0.200574 | +0.003965 [−0.000182, +0.008948] |
| Nested slope | 195 | 223/224 | 33 | 0.221209 | 0.219545 | −0.001664 [−0.006045, +0.003223] |

Both intervals include zero. Keep existing models. The archive reports prior exposure to these historical outcomes. Recorded years alone do not authenticate feature times, original quote times, fit membership or independent selection. The 974-game V1 tail audit needs its own keyed vectors and settlement cells. The October package does not establish that linkage. No new prospective games or cash results.

## Next actions

1. Compare Champion replay and Nested slope only where game, market, line, selected side, price and information cutoff can be reconciled. Report overlap and exclusions first. Separate historical evidence from prospective validation. If overlap is insufficient, examine calibration by season within policy.
2. Independently check pregame SRS construction, prior-week cutoffs, and reconcile the early 2024 spread audit with the corrected REV1 orientation before pooling anything.
3. Check current Phase 6 evidence for eligible matched records, original forecast receipts and nfelo. Keep B01/B13 and the separate B06 attribution open when evidence is absent. Keep all 14 items visible.

The research function and report are the only additions. No production, registry, permissions or sizing changes.
