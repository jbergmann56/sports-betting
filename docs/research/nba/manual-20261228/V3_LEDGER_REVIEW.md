# MOD-07 • Historical frozen V3 ledger reconciliation

December 28, 2026 manual goal continuation, same night 20261228. [Protocol](V3_LEDGER_PROTOCOL.md), [schema decision](V3_LEDGER_SCHEMA.md), [results](V3_LEDGER_RESULTS.json), [JavaScript research audit](../../../../scripts/research/nba_v3_ledger_audit.js) at 7dd6f87cb925abf88911bf7aafebbbb9d5e1dcc6. [PR60](https://github.com/jbergmann56/sports-betting/pull/60).

All twelve declared Brier/log-loss values were reproduced from the stored ledger to within 4.00e-15. No model fit, operational scorer execution or new prospective evaluation. The reconciliation confirms the reported calibration scorecard while preserving its limitations.

The source is legacy_models/nba_v3_full_market/NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv at immutable b20b5cbc80ec68cb9698a1297a8f8628790260ed, Git blob 5e87931e1c9f07c9399c30dbb153fc3cdd235489, 1,517,685 bytes. Original November config and scorer match the version inspected in V3_MECHANISM_REVIEW.md. The CSV contains 8,439 unique game/market observations across 2,854 games from October 22, 2019 through December 14, 2024. No duplicate game/market keys.

Use all supplied priced observations, classify development versus reserved 2024/25 by explicit Holdout flag, exclude pushes from decisive binary metrics and retain their counts. Development contains 7,380 total market records and the reserved group 1,059 including pushes. The reserved priced sample spans October 22 through December 14, 2024. It does not cover the full 1,321-game score-history holdout season. Price coverage and observation selection limit generalization.

Spread is home-cover probability, Total_Under is under probability, Moneyline_Home is home-win probability. W/L/P map to win/loss/push. Spread edge is forecast margin minus stored market line, total-under edge is stored line minus forecast total. Both edge equations match exactly. The frozen spread/total formulas reproduce all stored probabilities within 1.12e-16.

|Market / population|Decisive N|Pushes|Brier|Log loss|Ten-bin calibration error|
|---|---:|---:|---:|---:|---:|
|Spread / development_fit|2454|43|0.249808|0.692760|2.22 pp|
|Spread / reserved_validation|352|4|0.248904|0.690953|4.11 pp|
|Total_Under / development_fit|2405|45|0.249513|0.692109|0.68 pp|
|Total_Under / reserved_validation|352|4|0.249964|0.693037|1.88 pp|
|Moneyline_Home / development_fit|2433|0|0.214569|0.618350|2.76 pp|
|Moneyline_Home / reserved_validation|347|0|0.207778|0.602602|6.16 pp|

For spread reserved validation, Brier improves over a 50% forecast by 0.00109643. Total-under improves by 0.00003609. These are small differences. No significance interval was newly computed here, and no profitability conclusion follows from these binary errors.

In the reserved sample, spread p has a standard deviation of 1.23 percentage points, mean 50.07% and observed home-cover rate 51.42%. Total-under p has standard deviation 1.62 points, mean 49.89% and observed under rate 48.01%. Ten-bin calibration errors are 4.11 and 1.88 points respectively. Averages and variation alone do not prove poor calibration; bins, sample sizes and matching price population matter.

All 2,780 ML Market_Line fields are blank. Stored broad ML p equals structural forecast minus residual Edge within 5.56e-17. This is residual consistency, not an independent reconstruction of original two-way moneyline prices. The source lacks those price pairs, so it cannot support historical ML quote-authentication or return reconstruction by itself. Actual cash P&L and simulated price returns were not computed.

The development probabilities are from calibrations fitted on development outcomes. Their fit metrics do not substitute for nested out-of-fold validation. The config separately declares nested spread Brier 0.250884 on 1,523 records, worse than 0.25, and nested totals Brier 0.249752 on 1,502. Those are inherited reported aggregates. This ledger has no nested-fold IDs, train cutoffs or nested prediction columns, so those figures were not reproduced or replaced by full-fit predictions.

A connected search found the original NBA_MODEL_AUTHORITY_V3_FULL_MARKET_MANIFEST.txt, recorded November 22, 2026 at 18:13:46 UTC. It explicitly retains broad ML as the no-vig market anchor, leaves the continuous blend unpromoted and labels broad spread/total as complete-scoring shadow/watch probabilities. It notes inconsistent nested spread results and small totals improvements. Original tier authority remains unchanged. This original record corroborates both model identity and the intended decision boundary.

Two targeted metadata searches returned eight NBA_V3 artifacts and six NBA_MODEL_AUTHORITY_V3 artifacts, with no pagination. They identified original workbook/config/manifest and a 370,500-byte authority package. These are metadata candidates for nested-validation recovery, not verified nested prediction files. Package contents remain uninspected while executor access is unavailable. Do not call the missing nested records absent from the entire project.

The CSV parser and binary-score calculations passed twelve controls, covering quoted fields, malformed CSV, duplicate headers, ragged rows, known Brier/log-loss/calibration values, push exclusions and invalid probabilities. All 8,439 row identities, holdout seasons, numeric domains and market encodings were checked. Re-running the exact GitHub-saved JavaScript source yielded identical result JSON. JavaScript ran through the available tool runtime while Python remained offline. No source rows were published.

MOD-07 historical scorecard reconciliation is complete at substep level. Original frozen probabilities are reproduced, no new fit, promotion, threshold, tier or sizing change. Formal Plan B remains 0 complete, MOD-01 in progress, MOD-02–05/MOD-07–08/FEAT-01 partial, MOD-06/MOD-09/EXT-01–10/FEAT-02–11/SIZE-01–09 pending. Existing 154 graded retrospective captures, four pending December 28 outcomes and 2,632 historical pairs stay separate; zero prospective pairs added.

Next, inspect the original full-market package and workbook for nested-fold predictions or the actual build/validation source when executor access returns. Verify fingerprints and schema before metric comparisons. If only summary aggregates exist, document the nested reproducibility gap precisely, keep original releases frozen, and avoid promoting a replacement calibration. In parallel inspect the latest connected NBA model-data backup for target-window admissions under PROSPECTIVE_PROTOCOL.md. Preserve the current Page and all 39 tasks.


Follow-up on connected original records. The original V3 workbook was read completely through the file service, all 146 rendered lines across seven tabs (AUTHORITATIVE_STATUS, FULL_MARKET_RULES, VALIDATION, PUSH_MODEL, TIER_AUTHORITY, NOV22 FULL SCORE DEMO, SCORING_PROTOCOL). Its validation tab contains the same nested summary metrics and Watch decisions, with no per-game nested prediction ledger or fold membership. This establishes the workbook's supplied content, not absence elsewhere. The full-market ZIP read returned File content could not be retrieved for the requested mode. Its metadata remains a candidate, and local archive inspection is pending executor recovery. The original manifest and workbook both recorded November 22 authority boundaries and no broad-calibration promotion.
