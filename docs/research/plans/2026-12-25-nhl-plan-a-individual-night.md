# Tonight’s analysis plan

`nhl-plan-a-individual|2026-12-25|PR99|23-CT` · A3–A5 · Opening recovery. No matching 22 CT receipt on #99. Prior nights beginning December 22–24 also lack receipts in the pinned PR paths. Preserve the gaps.

Starting #99 head 3d0a23af5aff371b027a93d2cbf9c525ae9699ab. The last verified [December 21 night close](../results/2026-12-22-nhl-plan-a-individual-06ct.json) matches SHA-256 `d872ec41c383a1b04808b5ee035e6f599d4769062fa6d681d821d19823fec59a`. Five December 21 games already scored, including 2026020588 and 2026020589. Early and game-day December 22 PuckCast editions are frozen for 11 IDs. Read-only #80 is bf1e776a5178f8ef94205c76c76dc2e7c50686b5. [#94 status only](https://github.com/jbergmann56/sports-betting/pull/94) at 2ed222d2d78f4de4c79bf29106c374bd468d900e.

1. A3.11/A3.12. Check official December 22 finals against the 11 frozen individual ML games. Hypothesis: the game-day display improves average probability loss over the early edition. Verify date, NHL ID, ordered teams and pregame chronology. Estimate game-day minus early binary Brier and natural log loss on common games. If official finals and paired editions cannot be reconciled, record exclusions. Show omission sensitivity and describe one-date uncertainty. Week 8 Structural leads Week 8+ native comparisons with Day-0 as comparator, conditional on eligible releases. Keep V15 for totals only and both totals studies sealed.
2. A4. Advance only with original approval, exposure state, timing and independent validation.
3. A5. Require dated v0.1 rules, eligible original prices and timely issuance. Retain the sealed holdout.
4. Record dated results, source SHA-256 values and tests, and verify delivery. Reconcile at 06 CT.

The authoritative engineering policy already sets the standing reporting standard.
