# Historical parity recovery — December 11, 2026

Objective: test whether the V27.1 historical parity artifact establishes identity with previous frozen forecasts. Source NBA_V27_1_HISTORICAL_PREDICTION_PARITY.csv, backing file_00000000fed081f5b8e6b7793836dbbc, catalog Library ID libfile_fc43a7e5fea88191b688575a20ab7270; SHA256 014d9d28ceecdb49a3e4b1cef136c2a6392f1f725b82299c3619d01fa8493463; 1151362 bytes. Original privately materialized, no raw rows committed.

All 8909 rows included; date coverage 2018-10-16–2025-06-22. CSV includes date/away/home, rebuild and previous margin/total/home ML probability and differences. No frozen release IDs, training cutoff, score timestamp or quote timestamp columns. This source cannot by itself identify previous as R4 or rebuild as R3. No outcome-based model comparison performed.

Method: parse CSV; compare stored rebuild/previous differences as retrospective forecast disagreement. Nonzero disagreement is not predictive improvement and contains no actual cash evidence. Existing walk-forward records remain a separate artifact; equal population sizes do not prove identical prediction identity. Model selection/fit provenance and exact mapping to NBA_R3_20261029 / NBA_R4_V27_20261030 still required. V3 unchanged.

Decision: filename parity is insufficient to certify release identity. No OOS certification, promotion or operational change. Exact next task: recover fitting/reconstruction manifest or original parity-generation script establishing these column meanings and source hashes, then reconcile by game keys. Feature/quote availability unverified; calibration/error/return/Kelly/cash metrics unavailable for this parity file. Validation: CSV parse, source hash and full-row difference aggregation; no frozen scorer or suite tests run.

Plan unchanged: MOD-01 in progress/OOS blocked; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Reporting requirements already present in engineering policy.
