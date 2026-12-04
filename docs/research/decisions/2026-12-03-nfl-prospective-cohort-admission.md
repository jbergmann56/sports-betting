# NFL-B01 admission protocol and evidence boundary — 2026-12-03

## Decision

Add a standalone, research-only pregame Champion/Challenger admission gate and a source-limited inventory to the draft Plan B PR. Preserve the frozen release and original records. This is preparation for prospective performance evaluation, not completion of it. The user's 14 original statuses remain unchanged.

## Evidence

See [inventory](../nfl/2026-12-03-cohort-inventory.json) and [protocol](../nfl/PROSPECTIVE_COHORT.md). Checkpoint 51's reported strict 144-record manual replay scored zero and identified missing exact quote timestamps and prior-final availability. A benchmark CSV has 234 rows in three 78-row captures but only 13 physical game keys; it has nfelo comparison fields on Champion-labeled rows and lacks the full paired internal forecasts. The older Week 11 audit registered 13 games before the freeze and reported zero settled at that time; present-day finals were not audited.

These sources cannot establish comparative accuracy, calibration or profitability as reviewed. No raw CSV bytes, runtime SQLite, account ledger, remote receipts or source ZIP are committed. Source/document results are carried as previously reviewed evidence; this commit does not claim a new full rehash or a live scoring run.

## Implementation and limits

`research/nfl/prospective_cohort.py` consumes a reviewed JSON export, writes a new deterministic audit file and retains explicit rejection reasons. `tests/test_nfl_prospective_research.py` uses synthetic forecasts to check chronology, provenance, paired matching, duplicate/refresh handling, push/tie probabilities and unchanged operational authority. This code neither constructs the reviewed export nor independently authenticates upstream attestations. GitHub Actions validates the repository code; a passing unit test is not evidence of predictive performance.

Next: reconcile original modeldata records and quote/source receipts, freeze a real eligible paired cohort, link verified outcomes, then conduct game-clustered chronological comparisons. Record separate release/integration decisions for any validated improvement.
