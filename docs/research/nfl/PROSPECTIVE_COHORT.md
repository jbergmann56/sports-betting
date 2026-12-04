# NFL-B01 — prospective paired-cohort admission

Recorded December 3, 2026 (America/Chicago). Research-only specification and [evidence inventory](2026-12-03-cohort-inventory.json).

## Question and unit

Compare the frozen Champion `NFL_REV2_CAL_20261024` with the frozen Challenger `NFL_W8_FULL_SLOPE_20261026` on the **same genuine pregame bookmaker quote**. A paired quote is the admission unit; physical game ID is the independence unit. Spread, total and moneyline are separate markets. Only the canonical Home side (spread/moneyline) and Over side (total) enter a cell; opposite sides remain in the audit as exclusions. Do not select only positive EV, recommended bets or settled winners. Preserve original Pass and negative EV observations.

The [source index](SOURCE_INDEX.json) pins the separate operational adapter and shared-modeldata dependencies. Export reviewed, immutable original forecast observations from the existing `gambling/modeldata` authority; do not assemble forecasts from postgame features or use a parallel database. No private account ledger is needed for predictive evaluation.

## Required evidence before admission

Each export row supplies immutable `forecast_id`, `game_id`, `capture_id`, `quote_id`, `release_id`, `role`, `market`, `side`, `line` (null for moneyline), American `odds`, `bookmaker`, pregame evidence kind, verified source/feature attestations, SHA256 references for the quote payload, feature snapshot and model code, and unconditional `p_win,p_push,p_loss` summing to one. It must supply offset-aware `kickoff_utc`, `quote_received_utc`, `scored_at_utc`, `feature_cutoff_utc`, `source_available_utc`. Keep original quote receipt and source availability records with the export manifest. A pasted quote or merely accepted manual input is not itself an authenticated bookmaker receipt.

The standalone [admission module](../../../research/nfl/prospective_cohort.py) rejects missing/invalid evidence, unapproved releases, after-kickoff quotes or scores, future evidence relative to audit cutoff, source/feature availability after scoring, duplicate conflicting identities, unmatched roles, or mismatched quote provenance. It pairs one forecast of each role at identical game, market, canonical side, line, odds, bookmaker, capture, quote ID, receipt time, kickoff and quote payload hash. The earliest complete pair per game/market/side is primary; later refreshed captures remain audited. The attestation flags and hashes are **claims provided by an upstream reviewer**: this code does not authenticate a bookmaker website or recalculate the hash of source bytes.

Run after a reviewed export exists:

```bash
python -m research.nfl.prospective_cohort --input reviewed_export.json --output new_audit.json --asof 2026-11-18T18:00:00Z
```

The output path must be new. Commit a safe, deidentified manifest and audit summary with verified source identities to GitHub; keep restricted source bytes and account records off public Git. Do not publish raw sensitive exports.

## Evaluation after admission

Pin a prospective cohort manifest **before** final outcomes are retrieved, or establish independently verifiable, immutable pregame capture chronology for an already frozen cohort. Audit actual final scores with official and independent evidence, including corrections and availability times. Freeze outcome linkage separately from forecast admission. Never repair missing pregame fields with a postgame reconstruction.

For each market and physical game, compare all eligible original model probabilities with proper three-outcome scoring rules (Brier and log loss with a documented floor), calibration bins and uncertainty intervals. Record push/tie rates and the applicable whole-point line strata. Use paired game-level resampling, effective distinct-game counts and a chronological walk-forward split; avoid treating refreshed quotes, sides or correlated markets as independent games. Compare nfelo only on documented exact same-game, same-line, timely compatible quotes; mark unsupported totals and unspecified tie handling unavailable. Profit and ROI analyses require explicit predeclared selection, price, settlement and accounting rules. Actual realized cash P&L comes only from the separate reconciled accounts store and must be labeled separately from hypothetical backtests. No tier, probability, Kelly or production change follows automatically.

## Present evidence boundary

The [inventory](2026-12-03-cohort-inventory.json) records 234 benchmark rows over 13 game keys across three captures and checkpoint 51's strict blocked replay. The benchmark alone lacks paired internal forecasts, and the checkpoint's manual admission does not establish complete bookmaker/source chronology. A November 19 Week 11 report froze 13 registered games before kickoff but had no settled revisions **at that freeze**. Those records warrant a separate immutable-record reconciliation; none is reported here as a completed performance sample.

This module tests admission behavior on synthetic fixtures only. It does not query the live store, certify source receipts, collect outcomes, calculate performance or promote a release.
