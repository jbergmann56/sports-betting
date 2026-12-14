# Week13 primary outcome batch4 — 2026-12-14

## Objective and hypothesis

Continue `research/ncaafb-plan-b-20261129` / PR26 from `d442ad3a08957afa1dcaba43e32eee522cadf855`, after reading VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first. Review the next3 queued games without repeating prior9 or fixed61 verification. Hypothesis: official final/date evidence can corroborate the recovered scores and non-TBD roster dates while leaving forecast availability and training chronology as separate gates.

## Sources, population and selection

Original saved `/Sports-Betting/week13_finals.csv` (libfile_a0e96d2368088191a47050e93e1d7679), SHA256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`, is the outcome comparator. The retained roster is `data/feature_audit/cfb_retrospective_schedule.csv` inside saved `NCAAFB_RESEARCH_AUTHORITY_R13.zip` (libfile_d47bc04203d88191b521455ffa796894), SHA256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`. Both originals remain available locally after saved-artifact recovery and pass their exact checksums.

Population:69 source-coded 2026 regular/FBS Week13 targets, retained starts Nov24 05:00–Nov29 04:00 UTC (Nov23–28 CT). Include only the next3 in retained timestamp/game_id order excluding prior9 reviewed IDs. Exact IDs were named in the latest GitHub plan before source review, with no performance filter. This batch's official dates are all Nov27,2026. Four LOCAL_REVIEW provider keys remain outside the batch; no account/wager data is used.

Prior [batch1](evidence/20261214_week13_primary_batch1/review.json), [batch2](evidence/20261214_week13_primary_batch2/review.json) and [batch3](evidence/20261214_week13_primary_batch3/review.json) stay immutable. They supply cumulative membership/counts only; their primary pages and the producing-receipt search are not repeated.

## Primary source comparisons

| Retained ID / physical game | Saved and official away–home final | Official date | Retained CT date |
|---|---:|---|---|
|401866473 Toledo @ Ohio|34–31|Nov27,2026|Nov27,2026|
|401869930 App State @ South Alabama|13–20|Nov27,2026|Nov27,2026|
|401856759 Florida @ Florida State|26–10|Nov27,2026|Nov27,2026|

Ohio's [official recap](https://ohiobobcats.com/news/2026/11/27/ohio-football-falls-to-toledo-in-regular-season-finale) and Toledo's [official box score](https://utrockets.com/sports/football/stats/2026/ohio/boxscore/24561) establish Toledo as visitor,Nov27 and34–31. The box score displays Ohio first; match scores by team identity,not page order. Ohio's recap explicitly displays noon ET, equivalent to17:00 UTC and the retained scheduled time. The box score's12:03PM actual kickoff display is unlabelled; no exact actual-kickoff UTC is certified. The recap is postgame evidence,not proof of a captured pregame schedule or forecast.

South Alabama's [official recap](https://usajaguars.com/news/2026/11/27/football-jayvon-henderson-interception-seals-senior-day-win-over-app-state.aspx) and [2026 schedule](https://usajaguars.com/sports/football/schedule/2026) confirm App State as visitor,Nov27 and13–20. No exact kickoff UTC is asserted from those selected displays.

Florida State's [official recap](https://seminoles.com/news/2026/11/27/football-seminoles-fall-to-no-20-florida) and [2026 season statistics](https://seminoles.com/sports/football/stats/2026) confirm Florida as visitor,Nov27 and26–10. The recap's3:30PM display lacks an explicit timezone; do not infer a new exact UTC from venue alone.

All six pages were opened Dec14,2026. School-owned page IDs do not authenticate ESPN numeric crosswalks; retained IDs are linkage keys only. Current page inspection corroborates dated finals but is not an immutable original response/capture receipt.

All3 roster clocks are non-TBD:Toledo17:00 UTC,App State20:00 UTC,Florida20:30 UTC on Nov27,or11AM/2PM/2:30PM CT. Their dates agree with the official event dates. Preserve all original clocks and the4 prior date conflicts; no score or schedule is repaired.

## Model, cutoff and method

Source review only. No scorer, fitting, recalibration, model-performance evaluator or importer runs. Fixed PFPA averaging and frozen Champion/Continuous/Challenger authority are unchanged. Saved Shadow lineage remains `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; distinct Challenger2 identity remains unresolved.

R13 declares feature cutoff Nov24 00:00 UTC (Nov23,6PM CT) and observation Nov27 03:50 UTC (Nov26,9:50PM CT),explicitly retrospective. Native quote-as-of,authenticated feature-observation/build/execution and historical training clocks remain unresolved. Official game dates or a scheduled time conversion cannot populate those missing fields.

Manually inspect official date/final/away-home evidence; compare recorded observations against checksum-pinned source rows; independently convert roster UTC dates to America/Chicago; exclude prior IDs and recompute cumulative counts. The baseline is the saved secondary declaration,not a model forecast or market prediction. No hypothetical wagers or predictive losses are graded.

## Results, uncertainty and decision impact

| Gate | Before batch4 | New batch4 | Cumulative |
|---|---:|---:|---:|
| Unique reviewed target IDs |9|3|12|
| Primary final-score matches |9|3|12|
| Score conflicts |0|0|0|
| Retained CT date concordance |5|3|8|
| Retained CT date conflicts |4|0|4|
| Targets not yet reviewed here |60|—|57|
| New timing-qualified/performance/prospective admissions |0/0/0|0/0/0|0/0/0|

These supplements now cover12/69 (17.39%). The57 remaining targets are not assumed correct. Four conflicts among selected early roster rows do not estimate population error; chronological selection and TBD metadata are clustered. Eight concordant dates do not establish pregame feature/quote availability or remove the4 earlier conflicts.

This is retrospective source corroboration,not validated OOS/prospective evidence or a model comparison. Brier/log loss,calibration intercept/slope,MAE,ROI,Kelly/drawdown and actual cash P&L are not computed. [PROBABILITY_OUTPUT_CONTRACT.md](PROBABILITY_OUTPUT_CONTRACT.md) keeps probability support and betting eligibility separate; missing vectors and conditional-only states remain unchanged.

Batch4 source review is complete. Next unblocked batch5:401864549 North Dakota State@San José State,401856756 Texas@Texas A&M,401858544 Minnesota@Wisconsin,selected by retained chronology after excluding prior12 IDs. Retain source-coded division labels as provenance,not independent classification; append official date/orientation/final evidence and conflicts. Do not repeat prior12/fixed61,integrate an evaluator replacement,fit outcomes or bypass forecast-timing gates.

All broad Plan B statuses stay unchanged:B1–B5/B8 Partial at workstream level,individual Pending tasks retained;B6/B7 Pending. Producing outcome receipt,historical independent forecast chronology,four LOCAL_REVIEW provider-number gaps,distinct Challenger2 identity and R47 native90-row ledger/input/run receipt remain separate blockers. No frozen source/model/probability/tier/eligibility/sizing/operational authority,wager,actual cash P&L or modeldata import changes. Standing every-run detailed reporting remains persisted in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

## Evidence and actual validation

[Append-only batch4 supplement](evidence/20261214_week13_primary_batch4/review.json) records primary URLs,both original hashes,prior-supplement hashes,new/cumulative IDs,date/timezone caveats,null authenticated clocks and zero admissions. It is NOT an evaluator-compatible replacement ledger.

Local checks pass2 original hashes;next3 planned membership excluding prior9;3 exact ID/name/orientation/score/date matches;12 unique cumulative IDs,8 concordant/4 conflicting dates;Toledo explicit scheduled UTC conversion;next3 selection and zero-admission fields. Manual primary-page inspection supplies source evidence;assertions validate the recorded comparison only. Documentation/evidence only,no repository executable code change,new unit suite or production-regression claim. Inspect exact GitHub readback/status/check contexts after synchronization;absent CI is not a pass. Preserve PR26's observed closed/draft state.
