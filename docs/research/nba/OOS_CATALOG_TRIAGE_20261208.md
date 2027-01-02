# NBA OOS source-catalog triage — December 8, 2026

Objective: locate candidate fold-membership and prediction artifacts for MOD-01 without mistaking inventory for verified OOS evidence. Hypothesis: existing catalog contains targeted recovery leads. Source: docs/research/nba/source-catalog.json on main, Git blob 07124ccec0aeecb45a377f00a744f68185d50859; inventory as_of 2026-11-29. Reproduce by parsing objects and case-insensitive filename regex fold|oos|holdout|prediction|training|reconstruct.*v27. All 526 objects included in inventory audit; 30 filename matches. All 526 checksum_status NOT_MATERIALIZED; all 30 matches CATALOGED_NOT_IMPORTED and NOT_MATERIALIZED. Verified source-byte coverage from this catalog: 0/526. This does not mean files are absent elsewhere.

Priority recovery leads, exact names:
- NBA_V27_1_INDEPENDENT_WALK_FORWARD_PREDICTIONS.csv
- NBA_V27_1_FOLD_POPULATION_AUDIT.csv
- NBA_V27_1_HISTORICAL_PREDICTION_PARITY.csv
- NBA_V27_FROZEN_COEFFICIENT_FOLD_METRICS.csv
- NBA_V27_2024_25_HOLDOUT_REFERENCE_VS_RECONSTRUCTION.csv
- NBA_V27_FOLD_COMPARISON_DIAGNOSTIC.csv
- NBA_RECONSTRUCTION_V27_AUTHORITATIVE_MANIFEST.txt
- NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv

Exact source identifiers for recovery remain in source-catalog.json; do not infer which suffixed master copy matches either known source SHA256. Filename 'independent walk forward' is not certification. Next task: materialize the first two candidates privately, hash bytes, inspect game IDs/fold dates/training cutoffs, reconcile membership to archived 6276 OOS +1321 holdout counts and checkpoint reference. Preserve originals; compare identifiers before using outcomes. Later prospective ledger may be inspected separately, with pregame timestamps required.

No game data processed; exact candidate date coverage, game counts, feature availability, quote timing and model identity unverified until bytes are read. Frozen NBA_R3_20261029, NBA_R4_V27_20261030 and V3 unchanged. No OOS model comparison, calibration, EV, simulated returns, Kelly or cash P&L newly available. Prior retrospective superiority is unchanged and cannot support promotion.

Validation: catalog JSON parsed; complete 526-entry status aggregation and deterministic filename filter returned 30 matches; no forecast execution or suite tests. PR #60 remains draft. Scope only docs/research; no raw/private/account bytes committed. Existing engineering-policy reporting standard already present.

Full plan unchanged: EXT-01–10 pending; MOD-01 in progress/OOS blocked; MOD-02–09 pending; FEAT-01 partial; FEAT-02–11 pending; SIZE-01–09 pending. This independent discovery step advances recovery specificity; it does not complete a model gate.
