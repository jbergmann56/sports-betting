# NFL Plan B overnight close — 2027-01-01 06:00 CT

## Overnight summary

Tonight’s analysis plan was to continue NFL Plan B in Work Mode toward completion, prioritizing the Champion-versus-Nested comparison and B01/B02/B11–13, while preserving production authority and the separation from NBA work. The eligible evidence was limited to recovered NFL model artifacts, the authoritative historical master/derived lineage, the Oct. 28 joint holdout, Phase 6/prospective protocol records, and model-only research outputs. The admission standard required matched game, market, side, line, price, quote/cutoff identity, source/feature provenance, and independently linked outcomes. No Odds API, account data, allocation computation, production changes, or inspected-outcome fitting was allowed.

All nine scheduled slots completed: 22:00 opening, 23:00, midnight, 01:00, 02:00, 03:00, 04:00, 05:00, and this 06:00 close. No scheduled run failed or was skipped. The original full “NFL Model” and “NFL Data Clean” transcripts remain unavailable; the night used recovered excerpts/file-origin artifacts and preserved files, explicitly not full-transcript evidence.

## Verified results

| Slot | Verified work |
| --- | --- |
| 22:00 | Re-read the recovered NFL Model continuation artifact and contemporaneous production decision register; preserved the original source gap and the research-only incumbent decision. |
| 23:00 | Materialized and checked the authoritative consolidation and Oct. 28 holdout. Confirmed original 2,808-row master preservation, derived W8+ lineage, research-only status, 14 frozen games/42 markets, and 0 settled games. |
| 00:00 | Matched Champion and Nested holdout contracts on game, market, selection, line, and odds: heldout 2023–25 Champion 30 contracts/29 games, Nested 224/195, exact overlap 9; all nine were 2024 moneyline, with no spread/total overlap. |
| 01:00 | Reconciled seven source-present unique games versus 14 repeated source observations. Confirmed away/home orientation and quarantined legacy Std HFA 1.7 versus current derived HFA 1.5. |
| 02:00 | Computed the separate moneyline calibration slice: Champion 2023 n=7, 2024 n=13, 2025 n=7; Nested 2023 n=11, 2024 n=87, 2025 n=4. Wilson intervals are wide; this is retrospective only. |
| 03:00 | Completed row-level lineage audit: 14 observations, 7 unique source-present games, 4/14 Date+Time values populated; both Week 17 keys absent from the source extract. |
| 04:00 | Audited prospective protocol and frozen hashes. Week 8 is frozen research only; 0 settled, 0 new observations, no completed-week inference, and no actual P&L. Correctness flags passed but are synthetic/protocol checks. |
| 05:00 | Reconciled the checkpoint against PR #209, CI, and the live Page. No new cohort, quote ledger, settlement cells, attribution vectors, or CI result appeared. |

The prior recovered 974-game Week 8+ replay remains a retrospective diagnostic: slope spread probability bands were pooled over 2018–2025, with n=556 in the 0.45–<0.50 band and n=391 in the 0.50–<0.55 band; proper scores were Brier 0.5220, log loss 0.7701, decisive Brier 0.2497, and direction accuracy 0.6786. These values were not refit or promoted this night.

## Interpretation by evidence class

- **Retrospective diagnostics:** 9 exact Champion/Nested contract overlaps; 974-game replay calibration and proper scores; 2020–23 season-keyed segment rows; chronology and orientation checks.
- **Synthetic correctness:** prospective freeze, immutable hashes, no-future-outcome checks, idempotent corrections, and no-P&L-inference checks.
- **Prospective validation:** unavailable. The Week 8 board has 14 frozen games/42 markets and 0 settled games.
- **Actual cash performance:** unavailable. No account exposure, settlement ledger, stake authority, or P&L was accessed or inferred.

No decision to change the Champion, tier, probability layer, sizing, registry, production model, allocation, or cash authority is supported.

## Full 14-workstream status

B01 partial retrospective comparison; B02 partial season/bin calibration with Wilson uncertainty; B03 descriptive integer-spread research; B04 unresolved totals/push calibration; B05 descriptive moneyline overlap; B06 blocked on keyed prior/projected vectors and settlement cells; B07 research-only adjusted-Kelly evidence; B08 Wilson intervals recorded but admitted cohort absent; B09 blocked on keyed attribution vectors and settlement cells; B10 train-max chronology verified but quote/cutoff export incomplete; B11 repeated observations separated from unique games, with 4/14 source timestamps and HFA 1.7/1.5 quarantined; B12 2024 21–18–1 versus 23–16–1 remains quarantined with source and derived versions separate; B13 14 frozen/42 markets/0 settled with no prospective result; B14 promotion unsupported and incumbent retained.

## Tests, artifacts, and repository state

- Prior Oct. 28 holdout reproduction exited successfully with 43/43 behavioral checks.
- The authoritative consolidation checks passed in the recovered package.
- The 04:00 protocol/status/validation/frozen-hash records were re-read.
- Checkpoints: [22:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2026-12-31-overnight-run-2200.md), [23:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2026-12-31-overnight-run-2300.md), [midnight](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2026-12-31-overnight-run-0000.md), [01:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2027-01-01-overnight-run-0100.md), [02:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2027-01-01-overnight-run-0200.md), [03:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2027-01-01-overnight-run-0300.md), [04:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2027-01-01-overnight-run-0400.md), and [05:00](https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-recovery-20261228/docs/research/nfl/2027-01-01-overnight-run-0500.md).
- PR [#209](https://github.com/jbergmann56/sports-betting/pull/209) remains open, draft, unmerged, and mergeable. The connector reports no CI statuses.
- `docs/handoff/MODEL_ANALYSIS_REPORTING.md` was unavailable on the branch; its required reporting fields were applied manually.
- No private links, Library IDs, account data, or source IDs were written to Git.

## Carry-forward

The next priority is to preserve the fail-closed admission gate: B01/B13 cannot advance without the authenticated model/quote/feature/settlement bundle; B06/B07/B09 cannot advance without keyed vectors and settlement cells; B12 remains unresolved until the 2024 membership difference is identified. The incumbent production authority remains unchanged.

