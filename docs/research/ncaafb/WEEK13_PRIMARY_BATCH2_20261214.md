# Week13 primary outcome batch2 — 2026-12-14

## Objective and hypothesis

Continue `research/ncaafb-plan-b-20261129` / PR26 at `ca44ab17f9fd037f9edc31e76bf9d6f83268a0d6`, after reading VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first. Review the next3 explicitly queued physical games without repeating batch1/fixed61. Hypothesis: official outcome/date evidence can corroborate saved scores while keeping stale TBD timestamps separate from observed final dates and forecast availability.

## Exact sources, population and selection

Workspace maintenance removed the earlier scratch sources. Both originals were recovered again from saved project artifacts, with exact byte hashes matching the preceding checkpoints:

| Original | Saved identity | SHA256 |
|---|---|---|
| `/Sports-Betting/week13_finals.csv` | libfile_a0e96d2368088191a47050e93e1d7679 | `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3` |
| `NCAAFB_RESEARCH_AUTHORITY_R13.zip` | libfile_d47bc04203d88191b521455ffa796894 | `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e` |

Use archive member `data/feature_audit/cfb_retrospective_schedule.csv` as the retained roster. The source population is69 source-coded 2026 regular/FBS Week13 targets; retained starts Nov24 05:00–Nov29 04:00 UTC (Nov23–28 CT). Include only the next3 rows in retained start_date/game_id order after excluding the3 prior review IDs. These are the exact3 games named in the prior GitHub plan; no outcome-performance filter. Official dates for this batch are Nov27–28. Four LOCAL_REVIEW keys remain outside the batch; account/financial records are not used.

[Batch1 supplement](evidence/20261214_week13_primary_batch1/review.json) remains unchanged. Its retained ID references and review facts are used only for cumulative membership/counts; its sources are not reverified. The previous13-archive/707-member producing-receipt search is not repeated and is not broadened into a global absence claim.

## Primary source observations

| ID / physical matchup | Saved away–home score | Official game date | Retained CT date | Result |
|---|---:|---|---|---|
|401862837 Florida Atlantic @ East Carolina|42–16|Nov28,2026|Nov26,2026|Score agrees; date conflict|
|401862838 Temple @ Memphis|35–31|Nov27,2026|Nov26,2026|Score agrees; date conflict|
|401862839 Tulane @ South Florida|24–34|Nov28,2026|Nov26,2026|Score agrees; date conflict|

Florida Atlantic's [official recap](https://fausports.com/news/2026/11/28/football-special-plays-from-special-teams-lift-owls-to-victory-at-ecu) establishes the away orientation, date and final; its [box score](https://fausports.com/sports/football/stats/2026/east-carolina/boxscore/24587) independently exposes the dated final table. Its box-score header lists ECU first, so scores are matched to team labels rather than copied in display order.

Memphis's [official game center](https://gotigersgo.com/game-center/20067) and [box score](https://gotigersgo.com/sports/football/stats/2026/temple/boxscore/20067) identify Temple as visitor and confirm Nov27 and35–31.

South Florida's [official recap](https://gousfbulls.com/news/2026/11/29/hamiltons-pick-six-seals-usf-footballs-victory-over-tulane-in-final-game-in-raymond-james-stadium), [box score](https://gousfbulls.com/sports/football/stats/2026/tulane/boxscore/14396) and Tulane's [official recap](https://tulanegreenwave.com/news/2026/11/29/football-suffers-34-24-road-loss-to-south-florida) confirm Nov28 and24–34 away–home. Article URL dates are not substituted for the explicitly stated game date.

All three retained clocks are `2026-11-27T05:00:00Z`, marked start_time_tbd=True, converting to Nov26 at11PM CT. Preserve these originals and record PRIMARY_FINAL_CORROBORATED_ROSTER_DATE_CONFLICT. Do not silently shift dates or treat score agreement as passing the original date gate.

## Independent schedule evidence and chronology limits

USF's [Oct12 announcement](https://gousfbulls.com/news/2026/10/12/football-bulls-game-vs-tulane-scheduled-for-nov-28) states that the previously flexed Tulane game would be Nov28. Tulane's [Nov16 announcement](https://tulanegreenwave.com/news/2026/11/16/footballs-start-time-and-network-announced-for-south-florida) explicitly gives Nov28 at2:30PM CT, equivalent to20:30 UTC. These dated primary publication labels support the event schedule independently of the old TBD row and precede the declared feature cutoff. They do not prove that the original model observed those pages or authenticate an immutable pregame capture.

FAU's recap displays1PM and its box score1:02PM; Memphis's game center displays2:30PM and box score2:35PM. Those displays lack explicit timezones, so no exact UTC is assigned. Scheduled versus actual kickoff remains distinct. The USF/Tulane recap displays differ by one hour; the explicit CT pregame announcement supplies the recorded scheduled conversion, not an assumed timezone correction.

## Model identity, cutoff and method

No scorer, model fitting, probability recalibration, outcome-performance evaluator or importer runs. PFPA fixed averaging is unchanged; saved Shadow lineage remains `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`. Frozen Champion/Continuous/Challenger release and authority boundaries persist, including unresolved distinct Challenger2 identity.

R13's declared cutoff remains Nov24 00:00 UTC, observation Nov27 03:50 UTC, explicitly retrospective. Native quote-as-of, authenticated feature-observation/build/execution and historical training clocks remain unverified. This review cannot fill those fields from game dates or publication labels.

Method: inspect opened official pages for final/date/away-home identity, compare their recorded facts to checksum-pinned CSV rows, and independently convert retained UTC starts to America/Chicago dates. Compare source declarations, not predictions. Retained numeric game IDs are linkage keys; school-owned URLs do not authenticate provider numeric IDs.

## Numerical coverage, interpretation and uncertainty

| Gate | Before batch2 | New batch2 | Cumulative |
|---|---:|---:|---:|
| Unique reviewed target IDs |3|3|6|
| Primary final-score matches |3|3|6|
| Score conflicts |0|0|0|
| Retained CT date concordance |2|0|2|
| Retained CT date conflicts |1|3|4|
| Targets not yet reviewed in these supplements |66|—|63|
| New timing-qualified/performance/prospective admissions |0/0/0|0/0/0|0/0/0|

Counts describe these append-only review supplements, not all evidence elsewhere in the project. Score corroboration covers6/69 (8.70%);63 remaining targets are not assumed accurate. Four date conflicts among6 selected early roster rows are a source warning, not an estimated population error rate: the chronological selection includes clustered TBD metadata. No original outcome/roster/feature/verification ledger bytes are changed.

This is retrospective source corroboration, not validated OOS/prospective evidence or a model comparison. Brier/log loss, calibration intercept/slope, MAE, ROI, Kelly/drawdown and actual cash P&L are unavailable/not computed in this audit. Missing vectors, conditional probabilities and eligibility states remain distinct under [PROBABILITY_OUTPUT_CONTRACT.md](PROBABILITY_OUTPUT_CONTRACT.md); no new probabilities or authorizations follow.

## Decision, plan and next task

The prescribed batch2 source review is complete. Advance batch3 without repeating prior6 IDs:401856762 Mississippi State@Ole Miss,401858536 Nebraska@Iowa,401866472 Buffalo@Akron. Check official date/orientation/final evidence and append cumulative IDs/conflicts while preserving the unmodified old source clocks. Do not integrate an evaluator replacement,fit outcomes or clear forecast-timing gates.

All broad Plan B statuses remain unchanged: B1–B5/B8 Partial at workstream level with their Pending tasks preserved; B6/B7 Pending. The original69-row outcome-producing receipt, historical independent forecast chronology, four LOCAL_REVIEW provider-number gaps, distinct Challenger2 identity and R47 native90-row ledger/input/run receipt remain separate blockers. No source/model/probability/tier/eligibility/sizing/operational authority, wager, actual cash P&L or modeldata import changed. Standing detailed every-run reporting remains persisted in docs/handoff/MODEL_ANALYSIS_REPORTING.md.

## Evidence and actual checks

[Batch2 supplement and cumulative membership](evidence/20261214_week13_primary_batch2/review.json) records URLs, all3 original/official dates, score agreement, prior supplement hash, explicit conflict statuses, source publication/timezone bases, null authenticated clocks and zero admissions. It is NOT an evaluator-compatible replacement ledger.

Local checks pass both original source hashes; exact next3 planned membership excluding prior IDs;3 exact ID/name/orientation/score matches;3 independently converted CT date conflicts;6 unique cumulative IDs,2 concordant/4 conflicting dates and next3 selection. Manual opened primary-page inspection provides source authentication; programmatic assertions only validate the recorded comparison. No repository executable code changes, new unit suite or production-regression claim. GitHub exact-file readback and available status/check contexts are inspected after synchronization; absent CI is not a pass. PR26's closed/draft state is preserved.
