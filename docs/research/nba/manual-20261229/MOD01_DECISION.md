# NBA MOD-01 R3 versus R4 comparison decision — December 29, 2026 Central

## Decision

The frozen R3 challenger has a consistent retrospective margin-error advantage over frozen R4 in both reconstructed seasons, but MOD-01 is not prospectively certified and does not authorize promotion. Preserve R4 as the frozen comparison baseline, R3 as the research challenger, and keep Plan A operational scoring, tiers, probabilities, sizing and registry unchanged.

## Objective and hypothesis

Objective: compare NBA_AUTHORITATIVE_R3_20261029 with NBA_PREVIOUS_PRODUCTION_R4_20261030 on matched games under prior-date, seven-day freshness and fixed release rules. Hypothesis: R3 reduces margin error relative to R4 without worsening the other primary probability metrics. The decision criterion is descriptive only unless a genuinely untouched, source-authenticated prospective cohort is admitted.

## Sources, population and provenance

Read PR #60, NBA PLAN_B.md, the MOD-01 prospective protocol, release-content selection review, same-day R3/R4 replay, nested-population review, V3 ledger review and prospective source-coverage review.

Pinned releases and repository content were byte-matched. The comparison used:

- 2024/25: 1,321 source games; 2 stale opening games excluded; 1,319 paired games.
- 2025/26: 1,315 source games; 2 stale opening games excluded; 1,313 paired games.
- Total paired structural replays: 2,632 games per release.
- All 2,632 forecast triples were invariant to reversing within-date prediction/history order.
- Ten December 25 games matched separate prior-history rebuilds exactly.
- Zero target-outcome conflicts.

The nested population audit independently mapped 8,439 ledger rows to 8,909 master games. Candidate arithmetic matches 1,523 spread and 1,502 total observations, but original executed folds, fit receipts and selection history remain unverified.

## Quantitative comparison

Lower is better. Differences are R3 minus R4.

| Season | Metric | R3 | R4 | Difference | 95% interval |
|---|---|---:|---:|---:|---:|
| 2024/25 | Home-win Brier | 0.210093 | 0.213814 | -0.003721 | [-0.006355, -0.001154] |
| 2024/25 | Home-win log loss | 0.606544 | 0.615383 | -0.008839 | [-0.014709, -0.002978] |
| 2024/25 | Margin MAE | 11.066108 | 11.315867 | -0.249760 | [-0.366493, -0.135593] |
| 2024/25 | Total MAE | 15.082004 | 15.080871 | +0.001134 | [0.000000, 0.003768] |
| 2025/26 | Home-win Brier | 0.205598 | 0.206703 | -0.001105 | [-0.003701, +0.001510] |
| 2025/26 | Home-win log loss | 0.598521 | 0.601587 | -0.003066 | [-0.008785, +0.002585] |
| 2025/26 | Margin MAE | 11.409894 | 11.562710 | -0.152816 | [-0.257844, -0.052304] |
| 2025/26 | Total MAE | 15.407267 | 15.402215 | +0.005052 | [0.000000, 0.016665] |

Intervals are Monday-week cluster bootstrap intervals with 3,000 draws, seed 2911, and are descriptive within each reconstructed season. They do not account for prior model selection or establish live value.

## Same-day and historical diagnostics

On 1,321 reserved 2024/25 V27 reconstructed predictions, replacing league_avg_total with a prior-date season mean changed 1,107 later rows. Mean absolute shift was 0.002049 total points; maximum 0.129411. MAE changed from 15.081853 to 15.082041 (+0.000188) and RMSE from 18.816705 to 18.817003 (+0.000298). This is a conditional feature sensitivity, not proof of training contamination.

The V3 ledger reconciliation reproduced all twelve stored Brier/log-loss values within 4e-15. Reserved validation counts were 352 decisive spread observations plus 4 pushes, 352 decisive total-under observations plus 4 pushes, and 347 moneyline observations. These V3 ledger results are separate from the R3/R4 structural comparison and do not certify nested execution.

## Uncertainty, limitations and missing evidence

- The season replays are retrospective reconstructions, not untouched prospective validation.
- Original fold membership, fit execution logs, original selection clocks and complete feature/quote availability remain unresolved.
- The latest checked backup contained 57 NBA LIVE manifests and zero December 29–January 25 candidates; the source refresh found no newer timestamped backup.
- Certified untouched paired sample remains zero.
- Earlier external/original conversation retrieval was inaccessible in this session; repository and archived-file evidence were used instead.
- Total-error differences are small and consistently favor R4 numerically, while R3's margin advantage is the robust retrospective finding.
- No actual cash P&L, fill evidence, ROI, Kelly result or promotion evidence was computed.

## Interpretation and decision impact

The supported conclusion is: R3 is better than R4 on retrospective margin MAE in both reconstructed seasons, with intervals below zero in each season; home-win probability metrics also favor R3 in 2024/25 and are inconclusive in 2025/26; total-error metrics slightly favor R4. This supports further research, not a production change.

MOD-01 remains **in progress**, not complete as a prospective comparison. Completion requires an authenticated, outcome-blind paired cohort admitted before outcomes, with original fit/selection chronology and source/feature/quote evidence. The synthetic chronology/admission/evaluator interfaces are now verified as engineering substeps. The December29 6AM source refresh and whole-night close are verified; next opening is December29 22:00Central (night20261229). Actual Dec29–Jan25 candidates require authenticated source/feature/clock evidence, normalization, report binding and private admission locks before their unique finals. Original fit/selection execution, nested forecasts and historical availability remain open; no prospective criterion is met by synthetic fixtures or retrospective supplements.

## Verification and links

- [PR #60](https://github.com/jbergmann56/sports-betting/pull/60)
- [Same-day R3/R4 replay](https://github.com/jbergmann56/sports-betting/blob/6b6f310df3555f7dc56e8429afc7331547303ff9/docs/research/nba/manual-20261228/SAME_DAY_R3_R4.md)
- [Nested population review](https://github.com/jbergmann56/sports-betting/blob/da83b02cdc98be07efe2fc87a9773c4ebbf1ee31/docs/research/nba/manual-20261228/NESTED_POPULATION_REVIEW.md)
- [Prospective source coverage review](https://github.com/jbergmann56/sports-betting/blob/965ddac0d809565d82ab892c8d5031913d7ed6b2/docs/research/nba/manual-20261228/PROSPECTIVE_SOURCE_COVERAGE_REVIEW.md)

No production model, tier, probability, sizing, registry, runtime or account data changed.


## December29 source-trace verification

Three original source URLs used file blob IDs as commit refs and returned GitHub404. The links above now use verified commits containing the exact same source documents. All eight comparison rows (40 numeric cells) match the saved TIMING_RESULTS.json within six-decimal rounding, maximum absolute difference4.971e-7; paired counts remain1,319+1,313=2,632 per release. No historical games or target outcomes were rerun/read. This is evidence trace verification, not new model validation. See [the source audit](../manual-20261228/DECISION_SOURCE_AUDIT_REVIEW.md). No decision, release role or operational behavior changes.


## December29 current evidence and criterion application

Manual reconciliation after the05:49supplement,night20261228;not a6AMcheckpoint. The [four-game supplement](https://github.com/jbergmann56/sports-betting/blob/d57bfba864efd80c60b3c8acfa39ef51ac11316d/docs/research/nba/manual-20261228/PENDING_DEC28_REVIEW.md) atd57bfba864efd80c60b3c8acfa39ef51ac11316d fixedfourDecember28identities/forecastpins before newfinalqueries andevaluatedonlythosefour,usingunchangedarchivedstructuralR3/R4forecasts. TheNBAresults-tool finalfeed is a new separate source class;directESPNfinalbodies wereunavailable. The originalpinnedextract's89grades/fourmissingfinals were notrewritten.

| Supplemental December28 endpoint,N=4 | R3 | R4 | Difference |
|---|---:|---:|---:|
| MarginMAE,points |6.316422|7.332196|−1.015774|
| TotalMAE,points |16.527105|16.527105|0|
| TotalRMSE,points |18.031392|18.031392|0|
| Home-winBrier |0.135244|0.167641|−0.032397|
| Natural-logloss |0.441989|0.516976|−0.074987|
| Fixed-bandECE |34.23pp|16.22pp|+18.01pp|

One date/week provides no reliable cluster interval. R3 has lower observed proper losses/margin error in this small supplement,whilefixed-binECE favorsR4. This is descriptive,no generalwinner orpromotion.

Currentcaptureevidence is **158unique games=65earlier+89Dec15–27+4Dec28feed-supplement**,threeunpooledcohorts. The2,632historicalpairs remainseparate;certifieduntouchedpairs0. Futureprimary-sourceconfirmation reconciles thefourwithoutnewgamecredit. No oldcohort,papergrade,sourceaudit orhistoricalattribution rerun. ExactGitHub-source reconstruction/analysis matched;no newscoring/refit/returns/cash inference.

| Agreed decision gate | Current evidence | Result |
|---|---|---|
| Retrospective frozen-release comparison | Historical1,319+1,313pairs;65/89/4capturecohorts separate | Descriptive evidence available |
| Original executed fit/selection/nested provenance | Data/reconstructedfolds verified;original execution not recovered | Open |
| Historical feature/quote availability | Source-content/recordedclock checks advanced;independent limits explicit | Open |
| Actual authenticated untouched/prospective sample | CertifieduntouchedN=0;no Dec29–Jan25admission established | Open |
| Fixed-window primary criterion | Dec29–Jan25endpoint;conclusion onlyafterwindow/finals;no eligible interval yet | Not reached |
| Operational promotion | Not authorized byresearch;PlanA frozen | No action |

Original-source qualification also showedablation.py/reduced.py useC0.1/alpha100ratherthanfrozenC10/marginalpha10/totalalpha1000. The recoveryproducer'sOriginal_Fold_IDcolumnwritesNOT_IN_MASTER;itsunrecoveredledgerflags are unexecutedsource literals. These findings prevent mislabeledprovenance;they do notproveoriginalrecordsabsenteverywhere. NamedGamblingchats remainunaccessed.

**Decision unchanged:continue research;MOD-01inprogress,no prospective superiority orpromotion conclusion.** Formal39tracker0complete/1inprogress/7partial/31pending;MOD02–05/MOD07–08/FEAT01partial,otherspending. Latestactualtarget-sourceinventoryremains5AMobservation04:57:40Central,latestDec28;2AMunverified. At6AMrefreshsources/reconcilethe same night andupdatePagebothheadings/lastnight/manualnotes/all39tasks.

The original eight-rowhistoricalcomparison table anditscitations remainbyte-for-byteunchanged. The prior13-groupcitationaudit andhistoricalcohorts were notrerun for thisdecision edit. No frozenrelease,registry,runtime,capture,tier,sizing,PlanA orprobabilitychange.


## Verified 6 AM close — night20261228

[Closing evidence](https://github.com/jbergmann56/sports-betting/blob/1f11f18b12adb00a0d2583f70d52afbdc71177f3/docs/research/nba/night-20261228/CLOSE_0600.md) reconciles 8/9 research checkpoints, with 2AM unverified. Seven prior completed runtimes plus the saved current closing checkpoint are distinct from eventual runtime delivery status. Fresh scoped metadata at06:03:47Central remains16backupfolders/latestDec28T160646Z,23NBAdatefolders/latestDec28,120captures/117date-named/zero newer and no cursors. Latest model backup metadata remains70,823,064bytes/SHAe116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f. Prior57LIVE/zero target records carried,notrescanned. No newgame evaluations or target finals in the closing slot.

Whole-night retrospective capture increment is **+93=89+4**, from65to158unpooled;2,632historicalpairs separate,certified untouched0. Same four-game metrics were independently cross-checked against existingPython metrics:19scalar endpoints/20calibration rows,maximum difference8.881784197001252e-16;no additional cohort credit. No historicaltable/cohort orunchanged suite rerun.

Next scheduled opening reads thisclose and records night20261229 plan;inspect changed target-source metadata,then authenticate/normalize/bind/private-lock eligible candidates before unique finals. Follow original executed fit/selection/nested evidence independently. Later primary confirmation ofthe4Dec28supplement games is source reconciliation only,not4new games. Fullformalstatus and research-only decision unchanged.
