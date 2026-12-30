# NFL Plan B — 2026-12-30 06:00 CT overnight close

## Overnight summary

This close covers the Dec 29 10 PM through Dec 30 6 AM Central night. All nine scheduled slots were completed: 10 PM opening, 11 PM, midnight, 1 AM, 2 AM, 3 AM, 4 AM, 5 AM, and 6 AM close. The prior Dec 28 night’s 10 PM missed-slot condition is historical and is not counted again.

## Opening plan reconciliation

1. B11/B12 canonical orientation and SRS chronology: completed to the evidence boundary. The recovered NFL Model artifact confirms HFA +1.5; Weeks 1–7 prior-season SRS; Week 8+ current-season pregame SRS through the prior week; floating-point chronology agreement; and spread orientation/grading as the incident rather than SRS leakage.
2. B12 2024 audit reconciliation: not completed. The corrected-orientation 21–18–1 baseline and quarantined price-clean 23–16–1 result still lack row-level population membership.
3. B01/B13 Champion/Nested admission: not completed. The required October 28 keyed holdout/current modeldata export and independent quote/feature receipts were not located.
4. Independent Plan B evidence: completed to the available boundary. The preserved segment workbook, research replay workbook, and two same-day quote snapshots were reviewed and recorded without treating them as prospective validation.

## Sources accessed

- Original Gambling-project NFL Model recovered artifact, including canonical orientation, 2024 conflict, corrected 2025 record, SRS chronology, and authoritative corrected-SRS file status. This is a recovered file/excerpt, not a verified full transcript.
- NFL_SEGMENT_RESEARCH_20261128.xlsx: 974 distinct games, 70,718 scored records, 376 segment tests, zero segments meeting the screen.
- NFL_MODEL_RESEARCH_AND_ALL_BETS_20261122.xlsx: 72/72 Champion research contracts, zero authorized new stakes, exact quote receipt unavailable.
- NFL_ALL_SCORES_DUAL_EV_20261118_080446CT.xlsx and NFL_CURRENT_ALL_SCORES_20261118_191501CT.xlsx: two 13-game/78-contract/156-row quote snapshots.
- Live PR #209, PLAN_B.md, SOURCE_INDEX.json, and the Dec 28 restart protocol.
- Bounded searches for the named October holdout and row-level 2024 audit exports.

The original NFL Data Clean transcript and full model transcript remain unavailable. Cleanup README/workbook provenance was previously verified but was not newly read as a complete transcript in every slot. Private source IDs and links were excluded from public Git.

## Numerical findings versus baseline

| Evidence | Verified result | Change versus prior baseline |
|---|---|---|
| 2025 corrected spread control | 38 grades in 272 games; 20–17–1 | Unchanged |
| Corrected historical Tier A | 2020–23: 73–60–3; 2024: 21–18–1; 2025: 20–17–1 | Unchanged; 23–16–1 remains quarantined |
| Champion/Nested replay | 29 Champion games; 195 Nested games; both intervals include zero | No new matched comparison |
| Segment research | 974 games; 70,718 records; 376 tests; 0 segments passed screen | New verified retrospective boundary |
| Champion research replay | 72/72 contracts; 0 new authorized stakes | New coverage evidence; no promotion |
| Quote snapshots | 13 games, 78 contracts, 156 rows at each snapshot; positive-in-model count 12 at 8:04 AM and 13 at 7:15 PM | New quote-drift evidence |

## Methods and interpretation

All work was model-evidence review only. No fitting on inspected outcomes was performed. The required Champion/Nested comparator remains defined by exact game, market, side, line, price, and information cutoff. The quote snapshots show that changing quote time and line state changes EV/status fields, so quote-time identity is an admission requirement.

The segment and research-replay results are retrospective diagnostics. They are not prospective validation, untouched out-of-sample evidence, or actual cash P&L.

## Tests, commits, and checks

Nine research-only checkpoint commits were written on branch research/nfl-plan-b-recovery-20261228, including this close. Remote readback was performed after each write. PR #209 remains open, draft, mergeable, and unmerged. GitHub combined-status responses remained empty at the latest verified head, so no CI pass is claimed. No production code, model probabilities, tiers, Kelly inputs, registry, allocation, or cash-P&L artifacts changed.

## Full 14-workstream close status

| ID | Close status |
|---|---|
| B01 | Blocked: no authenticated paired Champion/Challenger prospective cohort |
| B02 | Partial: six annual checks and quote-drift boundary; immutable calibration export missing |
| B03 | Descriptive push audit only; no calibrator |
| B04 | Descriptive total-push audit only |
| B05 | Tie calibration unresolved |
| B06 | Blocked on authenticated keyed prior/projected vectors and settlement cells |
| B07 | Defect identified; keyed candidate remains research-only |
| B08 | Uncertainty adjustment not computed |
| B09 | Exposure evidence unavailable |
| B10 | nfelo export unavailable |
| B11 | Chronology/orientation verified; feature chronology remains ongoing |
| B12 | Retrospective no-promotion boundary verified; 2024 21–18–1 vs 23–16–1 unresolved |
| B13 | Blocked: no disjoint prospective cohort admitted |
| B14 | Promotion unsupported |

## Most important finding

The strongest new evidence is the quote-drift boundary: identical 13-game/78-contract/156-row frames changed from 12 to 13 positive-in-model contracts between the morning and evening snapshots, with line-change and time-conflict flags. This confirms that quote-time identity must be preserved before any Champion/Nested comparison is admitted.

## Carry-forward and next priority

Carry forward the fixed SRS chronology/orientation and the quarantined 2024 price-clean result. The next priority is to obtain the authenticated October holdout/current modeldata export and original quote/feature/settlement receipts. If those remain unavailable, advance another independent research task without changing production authority.
