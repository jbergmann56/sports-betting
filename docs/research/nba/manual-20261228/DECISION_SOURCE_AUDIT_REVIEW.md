# MOD-01 — Decision source trace and citation repair checkpoint

Manual continuation December29,2026 after midnight Central, night **20261228**. Same nightly plan; latest scheduled checkpoint remains midnight. Resume the evaluator interruption checkpoint and newer MOD-01 descriptive decision. The live Page contained no Agent Instructions.

## Objective and hypothesis

Verify the evidence trace of the newer [MOD-01 decision](../manual-20261229/MOD01_DECISION.md), without rerunning reviewed game cohorts. Hypothesis recorded in [the audit protocol](DECISION_SOURCE_AUDIT_PROTOCOL.md): the three pinned document links resolve and eight comparison rows match existing verified aggregates. This is a reporting/evidence validation step, not new forecasting or prospective performance.

R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline; R3 NBA_AUTHORITATIVE_R3_20261029 remains challenger; V3 remains separate/frozen. Prior-date history and maximum seven-day freshness are the existing replay rules. Original fitting/selection execution and complete historical feature/quote timing remain unverified. No role, scoring, feature, tier, sizing, capture, runtime or PlanA change.

## Sources, coverage and method

- Original decision `docs/research/nba/manual-20261229/MOD01_DECISION.md` at **798e5cb01ed8013a3653ed5a88bff987c770dec7**, read from GitHub.
- Saved aggregate `docs/research/nba/manual-20261228/TIMING_RESULTS.json` at **6b6f310df3555f7dc56e8429afc7331547303ff9**. No underlying private rows or model inputs read.
- Source documents at verified actual commit refs in the table below. Compare GitHub-returned content and blob identity with the existing branch document, then use the actual source-file commit history to pin the URL.
- Parse eight decision-table rows, each containing R3,R4,difference,lower95,upper95. Require all40 numeric cells to match saved aggregates within half a six-decimal unit. Check source, excluded and paired counts independently against the aggregate.
- Historical population remains2024/25:1,321 source games,2 stale opening games excluded,1,319 paired; and2025/26:1,315 source games,2 excluded,1,313 paired. Paired dates are October23,2024–June22,2025 and October22,2025–June13,2026. Total2,632 pairs per release. No new inclusions, exclusions or pooled cohort.

## Finding and correction

**All three original evidence URLs returned GitHub404.** The refs were valid file blob IDs, but were used where GitHub's document URL requires a commit/tree ref. This did not indicate lost source documents. All three replacement commits resolve to the exact intended document bytes.

| Source | Incorrect blob used as commit | Verified commit ref |
|---|---|---|
| SAME_DAY_R3_R4.md |a9f9df0315550bc8e347f44a66f393f0da2d3187|6b6f310df3555f7dc56e8429afc7331547303ff9|
| NESTED_POPULATION_REVIEW.md |b8639697603505ec9edabf2fe610719bb31c2a9c|da83b02cdc98be07efe2fc87a9773c4ebbf1ee31|
| PROSPECTIVE_SOURCE_COVERAGE_REVIEW.md |aaac3c0314f6110068e1cd59687744263d1e11db|965ddac0d809565d82ab892c8d5031913d7ed6b2|

The [repair commit](https://github.com/jbergmann56/sports-betting/commit/f5daff3c3d4a94f4b2c41e398de97f54e62ece18) changes only the three URLs and adds a source-trace verification note. Numerical decision content and its in-progress/no-promotion conclusion are preserved.

**All8 rows /40 numeric cells match** at the stated precision. Maximum absolute representation difference is **4.970499e-7**, within six-decimal rounding. No unexplained numerical change was found.

## Existing numerical evidence, unchanged

Lower is better; differences are R3 minusR4. These values were checked against saved aggregates, not recomputed from games.

| Season | Paired N | Margin MAE R3 | Margin MAE R4 | Difference | Existing descriptive95% interval |
|---|---:|---:|---:|---:|---|
|2024/25|1,319|11.066108|11.315867|−0.249760|[−0.366493,−0.135593]|
|2025/26|1,313|11.409894|11.562710|−0.152816|[−0.257844,−0.052304]|

The remaining checked rows are each season's Brier, natural-log loss and total MAE. Their existing results remain mixed: probability metrics favor R3 clearly in2024/25, intervals span zero in2025/26, and small total-error differences favor R4. Intervals were previously computed using Monday-week clusters,3,000 draws,seed2911;35 and34 season week clusters. This audit does not rerun or independently recalculate those intervals, account for model selection or convert retrospective results to prospective evidence.

The checked source counts remain1,321/1,315, paired1,319/1,313 and four stale opening exclusions. Existing within-date order checks remain2,632 per release, two ten-game prefix checks and zero aggregate outcome conflicts. These are source-confirmed earlier diagnostics, not new tests of games.

## Tests and reproducibility

[Read-only JavaScript audit](../../../../scripts/research/nba_mod01_decision_trace_audit.js) passed **13 check groups** including changed point estimate, interval, denominator, duplicate/missing row, missing aggregate, unmatched target bytes and a blob reused as commit. A full repeat from the GitHub-saved script and original pinned decision/aggregate reproduced the complete audit and test result exactly. An initial local regex-escaping parse error was corrected before publication; the revised module's controls pass. A subsequent call lacked the proof object because the failed construction had not initialized it; it was initialized and the full suite rerun successfully.

[Safe results and source proofs](DECISION_SOURCE_AUDIT_RESULTS.json) distinguish original404 observations, exact replacement targets and the numeric trace. The function only checks provided evidence; GitHub commit/file retrieval supplied the independent link observations. Source links were repaired in the existing decision, not by replacing the decision or changing its numerical analysis.

Reproduce by reading the original decision at798e5cb..., TIMING_RESULTS.json at6b6f310..., and the saved safe proof records, then importing/calling `audit` and `runTests`. No original game data, target outcomes, accounts or executor are required.

## Separate executor blocker

The recovery probe failed before process creation with **409 environment_offline — Environment is not connected**. The earlier55-group Python evaluator suite remains the latest executed version. Its expanded61-group command was never created, and no GitHub-source Python execution repeat or six-additional-control result is claimed. The new13-group JavaScript source audit does not substitute for those Python tests. [Exact evaluator recovery task](PROSPECTIVE_EVALUATION_REVIEW.md) remains open.

## Decision, status and next task

Decision: evidence URLs repaired; retrospective numerical interpretation unchanged. No cohort re-evaluation, target outcome query or new performance result. Certified untouched R3/R4 pairs remain **zero**. Preserve2,632 historical pairs,154 graded retrospective captures (65+89,unpooled),four pending Dec28 finals and no actual cash-P&L claim.

N28-01 scoped discovery and N28-03 eligibility controls complete. N28-02 original fitting/selection execution open. N28-04 source trace repaired and13 groups verified; prospective source admission and evaluator completion still open. N28-05 is the December29 6AM close; this is a separate manual checkpoint, not another scheduled slot.

Full39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress; MOD-02–05,MOD-07–08,FEAT-01 partial. MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next priority: briefly recheck executor availability at the next run. If recovered, first repeat the saved55-group Python sources, then implement/test the six specified additions and two guards and verify the saved successor. At scheduled slots inspect scoped newer-source metadata and authenticate/lock private future admissions before querying target finals. If offline, advance a bounded independent evidence review rather than repeating completed cohorts or claiming unexecuted results. No user action required for that next check.

Keep the existing nightly schedule active and update/read back the same Page, preserving both headings, last completed night, all dated manual notes and all39 tasks. No frozen release or PlanA changes.
