# Week13 primary outcome batch6 — 2026-12-15

## Objective and hypothesis

Continue from `3cfae4706268cd8468297b2c7094c8b194294e2b` on research/ncaafb-plan-b-20261129 / PR26 after reading VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first. Test whether official date/orientation/final evidence corroborates the next three queued retained games. Keep event timing distinct from quote/feature/training capture.

## Sources, population and selection

Original saved /Sports-Betting/week13_finals.csv (libfile_a0e96d2368088191a47050e93e1d7679), SHA256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`, supplies 69 unique target scores citing one undated/yearless secondary On3 URL. Original saved NCAAFB_RESEARCH_AUTHORITY_R13.zip (libfile_d47bc04203d88191b521455ffa796894), SHA256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`, supplies data/feature_audit/cfb_retrospective_schedule.csv, member SHA256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`. Both originals are present locally and checksum verified; no missing-source claim is made.

Population: 69 source-coded 2026 regular/FBS Week13 rows, retained starts Nov24 05:00–Nov29 04:00 UTC (Nov23–28 CT). Inclusion follows retained start_date/game_id order, excluding prior15 IDs; these exact next3 were queued in PLAN_B. No outcome or model-performance selection. Source division labels are preserved provenance, not independently certified classification/domain authority. Four LOCAL_REVIEW provider gaps remain. Private account/wager data are excluded.

## Primary evidence and comparisons

All six linked pages were opened Dec15,2026. These are current official final observations, not recovered native producer captures.

| Retained ID / matchup | Saved and official away–home final | Official date | Retained CT date / TBD | Result |
|---|---:|---|---|---|
|401856880 West Virginia @ Utah|28–52|Nov27|Nov27 / false|Score/date agree|
|401856757 Auburn @ Alabama|30–23|Nov28|Nov27 / true|Score agrees; date conflict|
|401856758 LSU @ Arkansas|25–10|Nov28|Nov27 / true|Score agrees; date conflict|

Utah's [game center](https://utahutes.com/game-center/24554) and [recap](https://utahutes.com/news/2026/11/28/football-dampier-makes-heisman-case-as-no-2-utah-completes-perfect-regular-season) confirm West Virginia as visitor, Nov27 and28–52. The recap URL publication date Nov28 is not the game date. Its unlabelled7PM display receives no UTC assignment. Unrelated player-stat display differences are outside this final/date review.

Alabama's [box score](https://rolltide.com/sports/football/stats/2026/auburn/boxscore/21649) and [game center](https://rolltide.com/game-center/21649) confirm Auburn as visitor, Nov28 and30–23. Explicit scheduled6:30PM CT converts to Nov29 00:30UTC; box-score actual kickoff06:49PM has no explicit timezone label and is not assigned authenticated UTC. Neither display proves an original pregame capture.

Arkansas's [official postgame notes](https://arkansasrazorbacks.com/wp-content/uploads/2026/11/12-LSU-Postgame.pdf) and [LSU recap](https://lsusports.net/news/2026/11/28/football-beats-arkansas-25-10-keeps-golden-boot-in-baton-rouge) confirm LSU's25–10 road result in Fayetteville on Nov28. No exact kickoff is asserted.

Retained Utah start Nov28 02:00UTC converts to Nov27 8PM CT. Both retained TBD starts Nov28 05:00UTC convert to Nov27 11PM CT, conflicting with official Nov28 event dates. Preserve originals and all six cumulative conflicts. Official school IDs do not authenticate retained numeric provider IDs.

## Model identity, chronology and method

No scorer, fit, calibration or importer runs. Frozen ChampionV2, Continuous/Challenger1 `FROZEN-CONTINUOUS-v1-20261023`, fixed PFPA formula and Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` remain unchanged. Distinct Challenger2 identity remains unresolved.

R13's declared feature cutoff Nov24 00:00UTC (Nov23 6PM CT) and observation Nov27 03:50UTC (Nov26 9:50PM CT) remain retrospective declarations. Independent historical training, feature-observation/build/execution and native quote-as-of receipts are still unverified. Event-date agreement cannot supply those clocks.

Method: inspect official final/date/orientation pages; compare exact recorded observations to original hashes/IDs/names/scores; independently convert dates with America/Chicago and recompute cumulative membership/counts from five immutable supplements. Comparator is the saved secondary declaration, not a forecast or market baseline.

## Findings, uncertainty and decision

| Gate | Previous | New batch | Cumulative |
|---|---:|---:|---:|
|Unique reviewed targets / primary score matches|15 /15|3 /3|18 /18|
|Score conflicts|0|0|0|
|Retained CT date concordance|11|1|12|
|Retained CT date conflicts|4|2|6|
|Not yet reviewed in supplements|54|—|51|
|New timing-qualified / performance / prospective admissions|0/0/0|0/0/0|0/0/0|

Coverage rises21.74%→26.09% of69. Chronological selection and clustered TBD rows prevent treating6/18 as a population error-rate estimate. Score agreement for18 does not authenticate the remaining51, resolve conflicts or establish as-of feature availability. No predictive improvement, calibration or superiority conclusion follows.

Evidence is retrospective source corroboration. Brier/log loss, calibration slope/intercept, MAE, ROI, Kelly/drawdown and actual cash P&L are not calculated. Missing probability vectors remain unsupported/unscored rather than0.5 or losses; probability coverage and eligibility stay distinct under PROBABILITY_OUTPUT_CONTRACT.md.

## Validation, plan and next task

Local Python assertions pass original/member hashes; all prior reference hashes; planned order and exclusion of prior15; exact ID/name/orientation/score comparisons; Central-date conversion;18 unique cumulative IDs with12 concordant/six conflicting dates; Alabama's explicit scheduled conversion; and next3 selection. Manual opened-page review supplies source corroboration; assertions validate the recorded comparison. Documentation/evidence only: no executable repository code change, new unit-suite or production-regression claim.

[Append-only supplement](evidence/20261215_week13_primary_batch6/review.json), SHA256 `f726c5aaddaf85333ec658c1e2f3b31bb1d80494711f157af2941fffe27fd517`, retains null authenticated clocks, prior hashes and zero admissions. It is not an evaluator-compatible replacement ledger. Fixed61 verification/integration and originals are preserved.

All broad statuses stay unchanged: B1 sixPartial; B2 sixPartial/tiersPending; B3 threePartial/threePending; B4 twoPartial/fourPending; B5 tenPartial; B6 fivePending; B7 Pending; B8 eightPartial. Independent forecast chronology, original outcome-producing receipt (unrecovered in previously documented bounded search), four LOCAL_REVIEW provider crosswalks, Challenger2 identity and original R47 native90-row ledger with matching inputs/run receipt remain blockers. Standing all-model reporting is already persisted in docs/handoff/MODEL_ANALYSIS_REPORTING.md and was verified.

Next unblocked batch7:401856760 Georgia Tech@Georgia,401856761 Louisville@Kentucky,401856763 Oklahoma@Missouri, excluding prior18 and preserving conflicts. No model/probability/tier/eligibility/sizing/operational authority or modeldata import changes. Read back all four synchronized files and inspect current branch/PR/check contexts; absent CI is not a pass. Preserve PR26's observed closed/draft state.
