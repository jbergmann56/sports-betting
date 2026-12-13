# PFPA offense/defense definitions,coverage and domain — 2026-12-13

## Objective and hypothesis

Inventory the original PFPA total feature,its offense/defense ingredients,stored coverage and released rule domain before testing independent feature effects. Hypothesis: separate prior scoring and allowing information may be available for research,but must not be inferred from a combined scalar or current-game outcome fields.

**Finding:** the original and R13 formulas use the same equal-weight prior-points construction. Audited feature exports store its total scalar,not the four prior team averages or their denominators. Separate effects are not identifiable from that scalar alone. Raw retained prior-game schedules offer a source for a new explicitly derived research ledger;no such ledger or model is generated this run.

Read VERIFICATION_LEDGER_EVALUATOR.md and PLAN_B.md first at branch head `3ad2ab5db3738b5343d29be7b111b06209c31263`. This is the next unblocked B4 task. Prior final verification,ledger integration,PFPA cross-file parity,SRS/Z normalization and probability-performance experiments were not repeated. The blocked native Week14 ledger search remains separate.

## Exact source and inclusion

Use saved NCAAFB_RESEARCH_AUTHORITY_R13.zip,`libfile_d47bc04203d88191b521455ffa796894`,SHA-256:
`5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`.
The existing local original was read directly and its previously reviewed outer hash checked. No input was reconstructed from Git or fetched live. The source package's prior byte-lineage audit remains [R13_SOURCE_LINEAGE_20261213.md](R13_SOURCE_LINEAGE_20261213.md);its352 manifest checks were not rerun.

Inspected members:
- src/sports_platform/models/cfb_features.py;
- tools/score_all.py;
- data/feature_audit/cfb_retrospective_features.csv;
- data/feature_audit/cfb_board_features_research.csv;
- data/feature_audit/cfb_retrospective_schedule.csv;
- data/feature_audit/cfb_rebuild_receipt.json;
- data/snapshots/20261126/features_NCAAFB.csv;
- original models/NCAAFB_week11_complete_dual_score.zip,including ratings_tail.py,score_both.py,build11.py and results/features_weeks8_11.csv.

Exact member hashes and counts are in [evidence.json](evidence/20261213_pfpa_source_inventory/evidence.json). Include all rows in each named frame without price,tier,outcome or positive-signal filtering. Count source rows separately;do not pool overlapping frames. Source code is read as text and never imported/executed. Financial/account/sizing values are excluded from published evidence.

## Feature formula and comparison baseline

For teams A,H,let PF_t and PA_t be cumulative points scored/allowed in the included **prior nominal weeks**,and G_t the number of included prior games. Original ratings_tail.py and R13 cfb_features.py both contain:

```text
PFPA = (PF_A/G_A + PA_H/G_H + PF_H/G_H + PA_A/G_A) / 2
```

This is a total-points estimate,not points-for minus points-against. Define offense_pair_mean=(PF_A/G_A+PF_H/G_H)/2 and defense_pair_mean=(PA_A/G_A+PA_H/G_H)/2;then PFPA=offense_pair_mean+defense_pair_mean.

Each of the four team averages has fixed coefficient1/2. There are no separately fitted offense/defense coefficients,opponent adjustments,pace variables or neutral-site adjustments in this PFPA expression. The SRS/slope calculation is separate and does not enter PFPA. PFPA uses cumulative prior nominal-week game history,not the separate four-rating-snapshot slope window.

The source-defined denominator counts prior included same-season regular FBS-versus-FBS games,not every NCAA game. The strict R13 builder requires one season,regular-season FBS/FBS input,week>=8,complete prior nominal weeks,valid prior finals and future incomplete target games. Caller-declared source-observed timing is checked unless retrospective mode is requested;it is not independently authenticated. The generic controller can consume externally supplied features,but that does not certify their domain.

Synthetic algebra only:prior average inputs30,20,24,28 give PFPA51,offense mean27 and defense mean24. Adding c to the offense mean and subtracting c from the defense mean preserves the same total. Thus one stored scalar cannot identify the components or their independent effects. This is an identifiability fact,not a new game forecast or fitted result.

## Numerical coverage and date ranges

| Saved frame | Rows | Finite PFPA values | Source weeks | PFPA range,points |
|---|---:|---:|---|---|
| Original nested features_weeks8_11.csv | 241 | 241 | 8–11 | 41.0000–71.8333 |
| R13 cfb_retrospective_features.csv | 376 | 376 | 8–13 | 41.0000–72.9500 |
| R13 cfb_board_features_research.csv | 67 | 67 | 13 | 41.1455–72.9500 |
| Saved November26 features_NCAAFB.csv | 67 | 65 | Not stored in this frame | 41.1455–72.9500 |

The376-row frame has56/56/62/67/66/69 rows in weeks8/9/10/11/12/13. Its IDs all match the same retained schedule. The241-row original and67-row board frame are contained in those376 IDs,not additional independent game samples. No provider identity was independently reverified.

Same-saved-schedule target starts range2026-10-20T23:00UTC–2026-11-29T04:00UTC for the376 frame,and2026-10-20T23:00UTC–2026-11-15T04:59UTC for the241 frame. The67-row board range is2026-11-27T01:00UTC–2026-11-29T04:00UTC. These are scheduled-time metadata,not feature observation receipts.

The November26 snapshot's two missing PFPA values are Boston College at Miami Florida and Marshall at UL Monroe. They remain missing in that original snapshot;the separate67/67 retrospective board frame is not used to repair or silently replace it.

None of these four feature frames stores separate prior points-for/points-against averages or per-team game-count denominators. The raw retained schedule has765 rows for2026,all coded regular FBS/FBS:weeks1–13 plus one week15 row. It contains695 rows before nominal week13,all flagged completed. These source flags/scores are not new primary verification or proof of historical availability. The schedule is an input population,not765 predictions.

The original241-row frame also contains same-event away_points/home_points columns. Those are event outcome fields,**not pregame scoring/allowing averages**. Any derived components must join strictly earlier included team games;using same-row outcomes would introduce leakage. No components or new feature values are derived this run.

## Existing total rule and release boundary

Model/source label:`EXISTING-OU-RESEARCH-UNCHANGED`. The original nested scorer labels it a shared OU research component,no distinct current totals challenger. It does not become two independently validated models because Champion/Challenger display columns share it.

| Source rule element | Audited behavior |
|---|---|
| Market/domain | Full-game totals;original feature construction is W8+ regular FBS/FBS |
| Side | Under-only selective output |
| Gate | PFPA minus offered total <= -5,valid price and supported total increment |
| Research scalar | 54/99 |
| Tier/allocation | Lean;zero normal allocation in source |
| Half-point total | Research win scalar with zero push;not general totals calibration |
| Integer total | Conditional decisive scalar;unconditional win/push/loss unavailable |
| Over row | Legacy exporter emits no probability |
| Broad offense/defense release | None established by these sources |

The original score_both.py and current adapter contain the same gap<=-5 and54/99 research rule. The99 is a saved scalar denominator,not a newly authenticated99-game validation cohort. Its original membership/timing is not evaluated here. No historical calibration or probability fitting follows from reading it.

The adapter preserves integer totals in conditional_probability and does not substitute zero push or unconditional EV. It retains missing/gated estimates separately from eligibility. No global Over complement or missing Under probability is backfilled;any future complementary research representation must remain tied to an exact supported contract and push convention. Source P/eligibility fields remain governed by PROBABILITY_OUTPUT_CONTRACT.md.

This inventory is limited to the reviewed R13/W8+ research path and does not redefine other frozen authorities. The builder does not certify early-season,FCS,bowl,CFP or conference-championship calibration. A stored point total or externally supplied feature row cannot expand the frozen probability model's domain. Existing research-only championship outputs and provider/model week labels are not new authorization.

## Timing,uncertainty and decision implications

The retained R13 feature receipt declares cutoff2026-11-24T00:00UTC,source observed2026-11-27T03:50UTC,retrospective=true. Its67-row board carries source_observed_utc2026-11-27T03:50Z and RETROSPECTIVE_FEATURES_ONLY. Those declarations do not independently authenticate historical feature or quote timing. Row-level clocks are absent from the scalar-only376 and original241 feature exports.

No new quote is obtained or paired,so there is no new quote cutoff for this inventory. Original model/scoring artifacts and their declared quote timing remain unchanged. Historical training chronology,Week13 native quote/feature evidence,newer SP+ snapshot identity and the exact native Week14 ledger remain open. No performance or prospective games are admitted.

This run estimates no accuracy,Brier/log loss,calibration coefficient,reliability interval,feature importance,ROI,EV,Kelly,drawdown or cash P&L. Counts,ranges,algebra and source-code comparisons are descriptive diagnostics. They cannot determine whether separate offense/defense effects improve forecasts or warrant new tiers.

B4 offense/defense feature evaluation advances Pending to **Partial—definitions/coverage only**. Current PFPA remains the fixed baseline;no coefficient,feature,probability,tier,eligibility,sizing or operational behavior changes. The source exposure/account values are not included. No wager,promotion or modeldata import.

## Checks and persistence

Read-only assertions passed for the archive hash,both source formula expressions,original/adapter Under gate,frame coverage/finite values,exact saved-schedule ID membership,subset relationships and missing-row identities. A synthetic decomposition/nonidentifiability identity passes. A second complete inventory produces byte-identical evidence. This is source/data validation,not a new unit test or full scorer regression;no repository code or archived runtime is executed/changed.

[Allowlisted evidence](evidence/20261213_pfpa_source_inventory/evidence.json),SHA-256 `429666aecfadaa28da12c37ff1a1d82dcb65f198e9a61d428bbfc742f7b67202`. GitHub readback/checks are inspected after synchronization;no CI pass is presumed.

## Full Plan B status and next task

| Area | Status | Remaining work |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons |
| B2 | Six Partial;tiers Pending | independent comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Evaluation,SRS calibration,favorite/underdog Partial;three Pending | independent subgroup validation;odds optimization,coherence,tiers |
| B4 | PFPA and offense/defense evaluation Partial;four Pending | independent feature-effect validation;over/under,total calibration,line ranges,tiers Pending |
| B5 | All10 Partial | backtests,walk-forward,OOS calibration,scores,coefficients,uncertainty,stability,prospective,SP+,historical returns need independent breadth/chronology |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,explicit approval |
| B8 | All8 Partial | broad probability/eligibility separation,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

Next:derive a **new,explicitly retrospective research-only component ledger** for the original376 feature IDs from the retained765-row schedule. Preserve the exact prior-week,FBS/regular-season population;record four prior team PF/PA averages and denominators,and reconcile their sum to the stored PFPA scalar. Do not regenerate SRS/Z,execute the scorer,replace original inputs,fill the two missing snapshot values,fit coefficients or expand model authority. This derived ledger must not be presented as the missing native Week14 ledger or as historical pregame availability evidence. Standing detailed reporting instructions remain intact.
