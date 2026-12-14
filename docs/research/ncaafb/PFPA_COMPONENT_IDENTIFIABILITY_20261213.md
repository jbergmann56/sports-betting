# PFPA component variation and identifiability — 2026-12-13

## Objective and hypothesis

Determine whether the derived offense/defense components contain variation beyond the fixed PFPA total,and identify redundant designs before any outcome modeling. Hypothesis:the newly available components may support a distinct descriptive feature direction even though the combined scalar alone cannot recover them.

Read VERIFICATION_LEDGER_EVALUATOR.md and PLAN_B.md at branch head9e6ba8c17eac77a048d9267a92145bcfc6fc288f first. This completes the next unblocked component-design task. No finals verification,original-ledger integration,component derivation,scorer execution or previous predictive scores are repeated.

## Sources,population and chronology

Exact input: [derived component ledger](evidence/20261214_pfpa_components/ledger.json),as committed at9e6ba8c17eac77a048d9267a92145bcfc6fc288f,SHA-256946f0c59db4543348dd3c1c2ee171d175520f9da9331dd965e86d7bc96477e91. The complete Git-backed research artifact is used directly;no original source is declared unavailable because of scratch loss.

Upstream source is saved NCAAFB_RESEARCH_AUTHORITY_R13.zip,SHA-2565f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e. Prior research derived components from its765-row regular FBS/FBS schedule,using only completed same-season games in earlier nominal weeks,and reconciled all376 feature IDs. That derivation is not repeated here.

Include every376 unique ID,2026 weeks8–13,with no tier,price,outcome or feature-magnitude exclusions. Source scheduled dates span October20–November29UTC;the six nominal-week counts are56/56/62/67/66/69. Only one season is represented. Repeated teams and overlapping histories mean unique game IDs are not independent observations.

No quote is fetched or paired. Inherited feature declarations remain cutoffNov24 00:00UTC,source observedNov27 03:50UTC,retrospective=true;independent historical feature/training/quote chronology is unverified. No prospective admission follows.

## Definitions and method

Let O=(away prior scoring average+home prior scoring average)/2,and D=(away prior allowing average+home prior allowing average)/2. The existing fixed total is T=O+D. Define S=O-D solely as a descriptive contrast,not a released predictor. Inverse identities are O=(T+S)/2,D=(T-S)/2.

Reference baseline:the unchanged PFPA total from EXISTING-OU-RESEARCH-UNCHANGED. No probability model or release is created for S. Existing selective Under gate,research54/99,Lean/zero allocation and conditional-only integer-line treatment remain unchanged.

Compute source means,sample SDs,ranges,correlations and matrix ranks. Designs include an intercept plus the named predictors. For numerical comparisons,center each predictor and scale it to unit Euclidean norm;normalize the intercept to unit norm. SVD rank tolerance is1e-10. Condition numbers therefore describe this explicitly normalized feature design,not raw-unit regression conditioning.

Within-week calculations subtract each week's feature means. Projection of S on T is feature-only algebra;no game result,forecast error or response is fitted. Report residual feature-variance fractions,not predictive R-squared. Leave-one-week deletions check geometric stability,not confidence intervals.

## Numerical findings

| Feature,points | Mean | Sample SD | Minimum | Maximum |
|---|---:|---:|---:|---:|
| O,offense pair mean | 26.059901 | 5.209675 | 10.928571 | 41.901786 |
| D,allowing pair mean | 26.134410 | 5.108528 | 12.183333 | 41.250000 |
| T,existing PFPA sum | 52.194311 | 5.645061 | 41.000000 | 72.950000 |
| S,component contrast | -0.074509 | 8.637640 | -26.916667 | 25.571429 |

O/D correlation is-0.401504. T/S correlation is+0.021404. After removing an intercept and T,99.9542% of S's feature variance remains. After removing week means and T,99.9595% of within-week S variance remains;within-week T/S correlation is+0.020122.

These percentages concern **input-feature variance only**. They are not outcome variance explained,forecast improvement,calibration or returns.

| Normalized design | Columns | Rank | Condition number | Interpretation |
|---|---:|---:|---:|---|
| Intercept,O,D | 3 | 3 | 1.530264 | Full column rank |
| Intercept,T,S | 3 | 3 | 1.021638 | Equivalent full-rank span |
| Intercept,T,O,D | 4 | 3 | Unavailable:structural redundancy | T=O+D exactly |

Thus O,D are distinguishable in the derived feature data,while T,O,D together cannot have separately identifiable unconstrained linear coefficients. Full feature rank does not establish that a response can be modeled reliably or that any component has predictive value.

| Nominal week | Rows | SD of S,points | Rank(intercept,O,D) |
|---|---:|---:|---:|
| 8 | 56 | 10.136516 | 3 |
| 9 | 56 | 9.797236 | 3 |
| 10 | 62 | 8.763910 | 3 |
| 11 | 67 | 8.746951 | 3 |
| 12 | 66 | 7.040477 | 3 |
| 13 | 69 | 7.738198 | 3 |

All six leave-one-week designs retain rank3 for both O/D and T/S parameterizations. Week dummies plus T/S have rank8 for8 columns. Contrast variation is not solely a week effect. These are overlapping deletion diagnostics,not six independent replications.

## Uncertainty,unsupported states and decision

One season,six week clusters,shared teams and nested prior histories severely limit later inferential claims. Team/history overlap is not quantified by this ledger,which omits team labels;the retained source schedule is needed for that audit. No SE,p-value,confidence interval or cluster-robust response estimate is assigned to this feature-only analysis.

No outcomes,market totals,probability calibration or forecast residuals are read. Accuracy,Brier/log loss,ROI,EV,Kelly,drawdown and actual cash P&L are not estimated. No fitted coefficient,probability rewrite,threshold optimization,component release or sizing rule follows. A potentially usable feature direction can still have zero or unstable predictive value.

B4 offense/defense remains Partial. Existing PFPA coefficients remain fixed;this is descriptive geometry,not retrospective predictive validation,OOS evidence or prospective evidence. Probability and eligibility remain separated under PROBABILITY_OUTPUT_CONTRACT.md. Source scalar/conditional-only/unsupported states are not filled by new estimates.

Historical independent observation/execution receipts,Week13 native timing,exact native Week14 ledger and newer SP+ snapshot identity remain blocked. No new performance/prospective games or modeldata import.

## Validation and persistence

Input hash,376 unique IDs,scalar identity,rank assertions and all per-week/deletion ranks pass. Independent Python statistics mean/SD/correlation calculations agree with NumPy results;the correlation-based closed-form two-predictor condition number agrees with SVD within1e-12. A complete second run is byte-identical.

Documentation/aggregate evidence only;no repository scorer or research CLI is changed. These are numerical/data assertions,not a new unit/full regression pass. Financial values are not used or exported. GitHub readback and checks are inspected after synchronization;no CI success is presumed.

[Exact aggregate results](evidence/20261213_pfpa_component_design/results.json) retain per-week and deletion summaries. The original376-row ledger remains immutable.

## Full Plan B status and next task

| Area | Status | Remaining scope |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons |
| B2 | Six Partial;tiers Pending | independent comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Three Partial;three Pending | evaluation/calibration/role validation remain partial;odds optimization,coherence,tiers Pending |
| B4 | PFPA and offense/defense Partial;four Pending | independent feature effects;over/under,total calibration,line ranges,tiers |
| B5 | All10 Partial | broader independent chronology,backtests,walk-forward,OOS calibration,scores,uncertainty,stability,prospective,SP+,historical returns |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,approval |
| B8 | All8 Partial | broad coverage/eligibility separation,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

Next:use the retained source schedule to inventory team and underlying-history reuse across candidate chronological week splits,including weeks8–12(307 rows) versus week13(69 rows). Check identity separation,feature-history overlap and source outcome availability without new finals verification,outcome fitting or choosing splits from results. Do not label the later week an untouched/prospective holdout or bypass existing timing gates. Standing detailed reporting requirements remain intact;all frozen models,tiers,eligibility,sizing and operational authority remain unchanged.
