# Week13 saved outcome source coverage — 2026-12-14

## Objective and hypothesis

Continue PR #26 branch `research/ncaafb-plan-b-20261129` from `ba02cff83b2c22ceac28c38bf2cb16d0340b7056`, after reading VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first. The next task is saved-artifact outcome coverage and receipt chronology for the exact69 Week13 targets. Hypothesis: the old retained schedule's0/69 score coverage may reflect snapshot age rather than absence of a later saved outcome source.

**Result:** original saved `week13_finals.csv` has69/69 matching target IDs and score pairs. The recovery subtask is complete; independent outcome authentication, date provenance and forecast timing qualification remain open. No model evaluation is executed.

## Sources and inclusion/exclusion

| Source | Exact identity | Coverage / use |
|---|---|---|
| R13 archive | `NCAAFB_RESEARCH_AUTHORITY_R13.zip`, saved ID libfile_d47bc04203d88191b521455ffa796894, SHA256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e` | Original `data/feature_audit/cfb_retrospective_schedule.csv` and `cfb_rebuild_receipt.json`; exact69 target roster |
| Recovered outcomes | `/Sports-Betting/week13_finals.csv`, saved ID libfile_a0e96d2368088191a47050e93e1d7679 | SHA256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`;69 rows |
| Saved Shadow research output | `NCAAFB_SHADOW_V3_WEEK13_RESEARCH.csv`, saved ID libfile_fb93182c6ad48191a4b59ed0785e05da | SHA256 `229891558cad532386756bad3439cdfc7df777c3b88c79cd4898332b221bbef3`;100 rows/50 game IDs, identity coverage only |
| Later feature export | `SPORTS_PLATFORM_V084_CFB_RESEARCH_FEATURES.csv`, saved ID libfile_8f726c0b85fc8191a0b92547132fc414 | SHA256 `f107933608c7bd6a21b100e9724fae215794318b63cfd0a58eb6a9ff50ab1a05`;67 unique targets, RETROSPECTIVE_FEATURES_ONLY |

The target population is all69 R13 schedule rows coded 2026 regular week13, source-coded FBS/FBS. Saved scheduled starts run Nov24 05:00 through Nov29 04:00 UTC (Nov23–28 CT); scheduled metadata includes TBD-derived clocks and is not independently authenticated event time. The69 outcome rows contain no date column: the population date range comes from the roster, never from an invented outcome timestamp.

Library filename/content searches and local saved-artifact inspection were both used. The generic `official_finals_reconciliation.csv` is NFL (150 rows, NFL IDs and nfl.com URLs), and is excluded. Recovered S26/S31 ZIPs contain5/6 code/test/document members, no outcome dataset; no bundled code runs. The Nov25 recovered workbook's roster/market-coverage sheets do not contain score columns; account/financial sheets are excluded. R13's five MAC final-review rows belong to week12, and its four flex-review rows are schedule evidence, so neither is treated as new Week13 final coverage. All source bytes and older evidence remain unchanged.

## Model identity, cutoff and provenance

This is source research, with no new release, fitting, scorer execution, settlement evaluation or promotion. The existing PFPA fixed averaging model is unchanged. Saved Shadow lineage remains `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; this run does not re-certify its vectors. Frozen Champion/Continuous/Challenger boundaries and unresolved distinct Challenger2 identity persist.

R13 declares cutoff Nov24 00:00 UTC and observation Nov27 03:50 UTC, explicitly retrospective. All67 rows of the later feature CSV declare the latter observation and RETROSPECTIVE_FEATURES_ONLY. Neither the later67-row file nor the recovered69 outcomes replaces the original65-feature snapshot or derived376 component ledger.

Saved-file metadata records outcome-file creation at Nov29 17:35:58.653291 UTC (11:35:58 CT). That records persistence, not independent source observation. The CSV has exactly six columns: game_id, away_team, home_team, away_points, home_points, source. It lacks gameday, season, observed_at, source response bytes, checksum receipt, completed status and per-event primary URLs. Every row cites the same undated/yearless secondary URL: `https://www.on3.com/college/football/scoreboard/?filter=fbs&phase=week-13`. The URL was not fetched or authenticated in this source inventory. Presence of that string does not prove when or what the website showed.

Exact native quote, feature-observation, model-build/execution and historical training clocks remain unresolved. Scheduled starts and file creation cannot fill those fields.

## Method and quantitative findings

Match exact target IDs first, then check away/home orientation against retained display names (both normalized and independent exact-string comparison). Require finite nonnegative integer score fields; do not compute wins, residuals, calibration or model losses. Preserve LOCAL_REVIEW identity states. A separate in-memory SQLite primary-key join verifies the population independently.

| Coverage gate | Retained schedule | Newly recovered CSV |
|---|---:|---:|
| Target IDs represented |69|69|
| Duplicate, extra or missing target IDs |0|0|
| Available score pairs |0|69|
| Away/home name-orientation conflicts |—|0|
| Numeric provider IDs retained |65|65|
| LOCAL_REVIEW IDs retained |4|4|
| Explicit outcome dates / observation timestamps |—|0 /0|
| Newly primary-verified outcomes |—|0|

All69 recovered pairs are nonnegative integers. The original schedule has no Week13 outcome values to reconcile, so this is not a zero-score-conflict finding against an independent outcome source. The four local-review rows retain their exact synthetic keys; no numeric crosswalk is invented and no rematches are merged by team pair alone. Existing [official identity corroboration](WEEK13_IDENTITY_AUDIT_20261206.md) remains separate from outcome verification.

| Available source population | Unique games | With recovered score fields | New qualified performance admissions |
|---|---:|---:|---:|
| Whole Week13 roster |69|69|0|
| Saved Shadow research CSV |50 (100 side rows)|50|0|
| Later retrospective feature CSV |67|67|0|

The remaining19 roster games outside the50-game Shadow CSV do not acquire probabilities from recovered scores. The67 later-feature rows are a different source population, not a newly authorized model output. Existing unsupported and conditional-only contract states remain intact under [PROBABILITY_OUTPUT_CONTRACT.md](PROBABILITY_OUTPUT_CONTRACT.md).

## Uncertainty, decision impact and next task

This is descriptive recovery and schema/identity coverage, not retrospective model-performance scoring, validated out-of-sample evidence or prospective evidence. Brier/log loss, calibration intercept/slope, MAE, ROI, Kelly and cash P&L are not calculated. No sample interval or model-superiority conclusion is justified by file coverage.

Changed since the preceding run: the exact69 outcome source is recovered and hash-pinned, removing the need to claim Week13 scores missing merely because the earlier schedule has none. The gate now is dated, independently corroborated event/outcome evidence and source observation provenance, followed separately by quote/feature/training chronology. Do not treat matching names and IDs as proof of score accuracy or independent chronology.

All broad Plan B statuses remain unchanged: B1–B5/B8 Partial at workstream level, their Pending tasks preserved; B6/B7 Pending. No frozen source, model probability, tier, eligibility, sizing, operational authority, wager, actual cash P&L or modeldata import changes. Standing detailed reporting remains in [MODEL_ANALYSIS_REPORTING.md](../../handoff/MODEL_ANALYSIS_REPORTING.md).

Next: search saved producer/capture artifacts for a dated raw response and matching receipt for the exact `a3d0d315…fc9b3` outcome file. If no receipt is recovered, document that bounded search and begin a bounded primary-source Week13 date/orientation/final review, preserving all4 LOCAL_REVIEW provider gaps. Do not repeat the fixed61 Week12 verification or integrate an unverified replacement ledger. Independent historical chronology and the original R47 native90-row ledger/input/run receipt remain separately blocked.

## Evidence and actual checks

[Per-ID coverage and input references](evidence/20261214_week13_outcome_coverage/evidence.json) and [independent check](evidence/20261214_week13_outcome_coverage/verification.json) contain no account data or model performance. Temporary read-only `python3 week13-outcome-work/audit.py` passed archive/outcome checksums,69 unique-ID equality,orientation,integer-score-field and50/67 coverage assertions. Two runs were byte-identical. Independent in-memory SQLite join returned69 matches,zero exact display-name/orientation conflicts and zero invalid score pairs. It did not import modeldata or read account records.

Documentation/aggregate evidence only; no repository executable code changes, source scorer execution, new unit-test suite or production-regression claim. GitHub branch readback and available checks are inspected after synchronization; absent checks are not a pass. PR26's observed closed/draft state is preserved.
