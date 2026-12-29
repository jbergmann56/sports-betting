# NFL Plan B manual continuation — December 29, 2026 00:19 Central

This is a manual continuation of the overnight job, triggered because the exact 1 AM scheduled slot had not yet published. It does not replace the scheduled slot or alter the recurring schedule.

## Tonight’s analysis plan

1. Verify the B01/B13 prospective admission contract from the recovered Source Index and protocol.
2. Verify the B06/B07/B09 row-level attribution boundary and determine whether an admissible private export is present.
3. Compare only matched frozen releases and pregame evidence; do not infer prospective performance from labels, aggregates or retrospective reconstruction.
4. Record the blocker, refresh the NFL Page, and carry the unchanged production boundary forward.

Hypothesis: an authenticated modeldata bundle could admit a genuine Champion/Challenger cohort and row-level tail attribution only if release, probability, feature, quote, source-availability and outcome identities all pass chronology and hash checks. Baseline: zero admitted paired cohorts, zero row-level tail results, and the midnight exact-ledger gap. Decision criterion: admit no result unless every required field and cutoff is verified.

## Sources and provenance

Read the live draft PR #209 and branch, JOB_SCOPE_RULES.md, latest NFL PLAN_B.md, the December 28 restart record, docs/research/nfl/SOURCE_INDEX.json on both the recovery and original research branches, PROSPECTIVE_COHORT.md, MODELDATA_RECONCILIATION.md, the archived prospective-evidence report, and the B06/B07/B09 tail-runner report/receipt. Recovered original Gambling-project NFL Model/NFL Data Clean file-origin evidence remains the required historical source; exact full transcripts and exact titles remain unverified.

## Verified findings

B01/B13 require an immutable export containing: frozen release IDs and unconditional p_win/p_push/p_loss; per-forecast feature cutoffs and source hashes; quote capture and bookmaker receipt times plus payload/source hashes; and independently linked outcomes with chronology. Missing any of these fields blocks admission.

The source index records four archived snapshots, 19 quote candidates and six physical game keys per snapshot, zero complete original-role vector pairs, zero admitted archive pairs, and no live shared-store query. These snapshots cannot be pooled as independent observations.

The B06/B07/B09 runner is executable and synthetic-tested, but the private row-level export is absent. The carried-forward aggregate floor counts are 34 calibration Spread/ML, 9 market Spread/Total, 3 market ML/Total and 9 market-only Spread/Total. These counts are diagnostics, not new row-level attribution results.

No new paired model result, calibration estimate, prospective cohort, tail-origin classification, uncertainty estimate, or cash-P&L result was computed. The 23–16–1 artifact remains quarantined. The corrected 2025 20–17–1 control remains separate.

## Limitations and decision impact

The available records establish a fail-closed admission boundary, not model superiority or failure. Retrospective aggregate receipts cannot identify row-level support origins, and role labels cannot authenticate the nominated frozen releases. No outcomes were used for fitting or selection. No prospective validation, actual cash performance or production decision is supported.

Decision: keep B01/B13 and B06/B07/B09 blocked pending the authenticated private bundle. Continue the overnight schedule. The next distinct task is to reconcile any newly published private export against the protocol; absent that external change, do not repeat empty audits.

## Full current Plan B status

| ID | Status |
|---|---|
| B01 | Pending; paired private modeldata/receipts absent |
| B02 | Partial; six seasonal analyses, intervals include zero |
| B03 | Promising candidate; descriptive audit only |
| B04 | Unresolved |
| B05 | Unresolved |
| B06 | Pending; row-level vectors absent |
| B07 | Identified; adoption blocked |
| B08 | Pending |
| B09 | Pending; settlement evidence absent |
| B10 | Pending; authenticated paired nfelo export absent |
| B11 | Ongoing; SRS chronology reproduced |
| B12 | Pending; no new eligible segment result |
| B13 | Pending; no cohort admitted |
| B14 | Pending; promotion unsupported |

## Verification and handoff

- B01 prospective protocol: https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-20261129/docs/research/nfl/PROSPECTIVE_COHORT.md
- Source Index: https://github.com/jbergmann56/sports-betting/blob/55a9251567f78732a7236e21e6df716298077d9c/docs/research/nfl/SOURCE_INDEX.json
- B06/B07/B09 tail-runner report: https://github.com/jbergmann56/sports-betting/blob/research/nfl-plan-b-20261129/docs/research/nfl/2026-12-05-tail-attribution-runner.md
- Draft PR #209: https://github.com/jbergmann56/sports-betting/pull/209

No models were refit, no probabilities/tiering/sizing/registry changed, no accounts were accessed, and no allocations were computed.
