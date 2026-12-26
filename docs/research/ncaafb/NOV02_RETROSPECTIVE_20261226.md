# November2 stored-forecast retrospective evaluation — N25-3b

Night beginning December25, December26 04:00 Central checkpoint. Baseline 9bc24d8e398e01b12e619adc2d2fc7160e4a6c88, branch research/ncaafb-plan-b-20261129. PR26 closed/unmerged, historical only.

## Objective and hypothesis
Evaluate unchanged November2 stored forecasts against same-quote no-vig market probabilities after participant/final/contract joins. Hypothesis: the frozen continuous spread challenger improves descriptive probability error relative to partial-pooling V2 and market on its supported stored rows. Shared ML/totals are separately described. No fitting, probability imputation, policy change or claim of independent pregame possession.

## Sources, population and inclusion
Sources are the pinned nested GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip from migration archive (outer SHA dcb419a078af9848d80fb7da23146e410cfc8186fb1ee207d52b3697e23e2968; nested77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a). November2 original results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv, results/CURRENT_PRICED_FEATURES.csv and inputs/quoted_lines.csv match their recorded FILE_HASHES.json pins. Evaluator refuses conflicting forecast quote, duplicate forecast/target, mismatched participant or game date. Archived November8 week10.json,nov7.json and26summaries supply source finals; individual hashes retained in result.json. No external fetch or primary-source certification added.

62target Week10 games, quoted November2 for November3–7, yield62exact numeric-ID/participant/date joins and0listed-start changes. Ten explicit name aliases plus punctuation/accent/rank normalization are recorded; unknown names fail. Repeated final scores and participant IDs must agree. Previous audit found0IDoverlap with111/119completed cohorts. This is a distinct retrospective cohort.

186original market rows contain only14paired nonmissing probability rows across13games (Marshall ML/total overlap). Missing rows remain56spread,56ML,60total. Selection rule is stored probability availability regardless of original betting eligibility, not later outcome. Original tiers remain in evidence and are not overridden.

## Model and chronology
Spread Champion NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 and Challenger FROZEN-CONTINUOUS-v1-20261023. ML EXISTING-W8PLUS-ML-UNCHANGED is shared; totals EXISTING-OU-RESEARCH-UNCHANGED is shared. Declared quote2026-11-02T15:13:19.962243Z,features completedWeek9/Oct31. Training construction/independent historical possession remain unresolved. Four derived-feature/rating/provenance manifest mismatches persist; those variants did not generate new probabilities. The original stored forecast and quote files match pins. This does not certify original execution or prospective validity.

## Method
Settle original selection and signed line against archived final scores using Decimal arithmetic. A zero margin is PUSH and excluded from conditional decisive scores. ML ties likewise refund/exclude. No push probabilities or unconditional EV inferred. No observed push among14evaluated rows. Market baseline normalizes two reciprocal-American-price implied probabilities to sum1 at the same archived quote. Score Brier squared error and natural-log loss; lower is better.

Paired Brier differences are candidate minus baseline. Nominal95percentile intervals use10000 within-market game bootstrap samples,seed20261226. No pooled market sample, as markets overlap. Leave-one-game-out compares challenger versus market. These intervals omit season/model-family selection/parameter/multiplicity/interim uncertainty. Especially n2 totals cannot establish calibrated uncertainty.

## New numerical results
| Market | Available /62 | Missing | W–L–Push | Champion Brier | Challenger Brier | Market Brier |
|---|---:|---:|---|---:|---:|---:|
| Spread | 6 | 56 | 5–1–0 | 0.237727 | 0.205415 | 0.251832 |
| ML | 6 | 56 | 0–6–0 | 0.060228 | 0.060228 | 0.053138 |
| Total | 2 | 60 | 0–2–0 | 0.297521 | 0.297521 | 0.252174 |

| Market | Champion logloss | Challenger logloss | Market logloss |
|---|---:|---:|---:|
| Spread | 0.668364 | 0.603219 | 0.696811 |
| ML | 0.281096 | 0.281096 | 0.261460 |
| Total | 0.788457 | 0.788457 | 0.697496 |

| Paired Brier contrast | Difference | Nominal95interval |
|---|---:|---|
| Spread Challenger−Market | -0.046417 | [-0.078050,-0.004674] |
| Spread Champion−Market | -0.014104 | [-0.044234,+0.002561] |
| Spread Challenger−Champion | -0.032313 | [-0.061084,+0.004443] |
| Shared ML−Market | +0.007091 | [+0.004115,+0.009095] |
| Shared Total−Market | +0.045346 | [+0.043172,+0.047521] |

Leave-one-game-out Challenger−Market Brier ranges:spread[-0.065915,-0.035477],ML[+0.006569,+0.008509],total[+0.043172,+0.047521]. This sign stability describes this selected sample only. Spread challenger beats market point scores; its paired difference against Champion remains uncertain. Shared ML and total point errors exceed market. Identical ML/total columns are shared calculations, not corroboration. No calibration slope/intercept, robust season uncertainty, portfolio sizing, ROI or actual cash P&L estimated. No promotion supported.

## Change from prior checkpoint and validation
Prior checkpoint established only62ID/final-state coverage. This checkpoint binds identities/contracts and adds first performance diagnostics on14stored rows. Count62source-outcome joins separately from13games with forecast evaluation. No re-evaluation of completedWeek12/111/119cohorts or postseason8-game study. Postseason8admitted/25pending/1quarantined remains separate and unchanged.

python3 -m unittest test_n25g_retrospective -v passes8tests,0skips,covering aliases/unknown identities,spread/push signs,total/ML tie refund,invalid selection,no-vig oracle,invalid probability,push exclusion/Brier and conflicting finals. Independent Decimal checks verify Brier and all leave-one-out differences within1e-14,plus62/14/13coverage assertions. Tests rerun after adding participant conflict checks and influence code. Night unique focused methods47,earlier39notrerun. No archived scorer/fetcher/fitter executed. No full-suite/frozen-regression/CI-pass claim. Safe evidence/code/docs read back fromGitHub and workflows/status availability checked afterpublish.

## Full plan and next task
N25-1savedarchive/chronology/quote audits complete for inspected scope,with missing original identities/receipts explicit. N25-3b November2 retrospective comparison complete. N25-2later observations/independent timing remains open;N25-3remaining multiweekvalidation incomplete;N25-4hourlycheckpoint/sync ongoing,06:00close pending. B1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending. Originalmanual writer/P6runtime/fullorderedtraining/Activefitidentity/Texas–Wake/start-changeblockers persist. No model,tier,eligibility,sizing oroperationalbetsheet authority changed.

Fresh saved daily-root screen still24direct entries,latestdatedDec24,no newpostseasonfinals. NEXT N25-3c locate saved original outcome sources for67November8targetIDs and seek producer/status evidence forits201-rowexport before additionalforecast evaluation. Preserve all201originalUnscored statuses and missingprobabilities; do not infer valid execution from populated cells. Continue independent new-onlytiming/source leads. No user decision needed for read-only source research.
