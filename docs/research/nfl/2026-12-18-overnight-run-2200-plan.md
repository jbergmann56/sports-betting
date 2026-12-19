# NFL Plan B overnight analysis plan — 2026-12-18 22:00 America/Chicago

This plan is recorded before the opening-run analysis. It preserves the approved Plan B scope and frozen-output restrictions.

## Objective and hypothesis

Objective: continue B06/B07/B09 joint-tail research by tracing observed zero/near-zero joint settlement probabilities to immutable prior score support versus the frozen V1 projection constraint, then preserve an ex-ante prior-only fitting/validation boundary before any tail candidate is tuned.

Hypothesis: a joint cell with zero prior support must remain zero under the V1 positive-support projection; a positive prior cell can become zero or near-zero only through the projection boundary. Any support-expansion candidate must be generated and tuned only on an earlier chronological training sub-split and evaluated on disjoint later games.

## Baseline, eligible data and exclusions

- Baseline: unchanged V1 projected physical distribution versus its immutable empirical prior support; the independent product is only a comparator for the already completed dependence audit.
- Eligible data: authenticated row-level prior/projected weight vectors, keyed settlement cells, forecast/feature/quote/outcome timestamps and source hashes for the existing 2020–2025 retrospective cohort (974 games, 2,922 branch/game cases, 8,766 pair cases).
- Exclude: account data, actual exposure, actual cash P&L, 2026 prospective claims, unverified quote/feature receipts, operational models, tiers, Kelly allocations, production probabilities and any refit or smoothing selected on inspected outcomes.

## Priorities

1. B06/B07/B09: obtain or verify the authenticated row-level export and run the existing tail-attribution runner; classify origin by branch/pair and row.
2. B06: if row-level evidence becomes available, report prior/projected support counts and mass changes without tuning.
3. B06/B11: preserve the pre-registered C0 diagnostic and C1 prior-only candidate boundary; do not choose a smoothing constant.
4. B01/B13: keep the private current modeldata/quote/feature receipt gate separate; no cohort admission.
5. B07/B08/B09: keep keyed optimizer, uncertainty and exposure validation separate from tail attribution.
6. B02–B05/B10–B12/B14: preserve existing research-only statuses; do not promote or alter operational artifacts.

## Validation and decision criteria

For row-level attribution, require candidate identity, non-empty source manifest, point-in-time ordering, unique row IDs, keyed settlement cells and audit cutoff. Report exact origin counts and masses. For any later C1 candidate, use disjoint games; all training outcomes must precede validation forecasts; no validation outcomes/prices/post-kickoff features may enter fitting; compare unchanged V1, C0 and C1 on joint log loss, nine-cell Brier, marginal-preservation error and support violations. No promotion unless independent chronological validation, provenance, uncertainty and exposure gates are complete.

## Expected deliverables

- Dated run report/checkpoint with exact attempted step, blocker, results and next action.
- If evidence is available: aggregate row-level attribution receipt and report.
- If evidence is unavailable: no synthetic attribution, no smoothing guard and an explicit missing-evidence record.
- Current-head verification links and test status.

## Full 14-item status at opening

| ID | Status at opening |
|---|---|
| B01 | Pending/blocked — private modeldata snapshot, SHA256 and original quote/feature receipts required |
| B02 | Partial — marginal/joint-tail diagnostics complete; validated calibration remains |
| B03 | Promising candidate — descriptive audit complete; replacement unvalidated |
| B04 | Unresolved — descriptive audit complete; independent validation remains |
| B05 | Unresolved — descriptive audit complete; independent validation remains |
| B06 | Pending — physical/dependence audit and attribution boundary complete; row-level attribution blocked |
| B07 | Identified — keyed candidate and physical integration tested; adoption/independent validation remain |
| B08 | Pending — calibrated joint uncertainty and exposure evidence required |
| B09 | Pending — same-game retrospective diagnostic complete; cross-game/real exposure validation remains |
| B10 | Pending/blocked — authenticated paired nfelo export required |
| B11 | Ongoing — independent validation design/provenance remain |
| B12 | Pending — archive recovered; independent validation required |
| B13 | Pending/blocked — private snapshot and original receipts required |
| B14 | Pending — promotion gates not met |

Planned first action: inspect the current branch head and latest verification status, then determine whether any new authenticated row-level evidence is present.