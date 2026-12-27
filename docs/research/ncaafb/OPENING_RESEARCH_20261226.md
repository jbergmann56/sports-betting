# December26 opening — fixed-rule audit and new outcome-source lead

Night beginning December26,2026. Plan recorded before analysis in commit efa9eddd0deda0639ccfdd4c7b83a782343c56a8, from baseline91d7e4223b37a9e70d447efe4727305f35d5f056. Authoritative branch research/ncaafb-plan-b-20261129. PR26 closed/unmerged, historical only.

## Objective and hypothesis
N26-1 tests whether13already-populated November8 ML/total values agree with their archived quote,gate andfixed-rule inputs. Agreement supports value lineage;it cannot establish original execution,pregame possession orcalibration. N26-3also screens only newer saved outcome sources. All original201Unscored statuses,missing probabilities,tiers,eligibility,sizing andoperationalauthority remain unchanged.

## Sources and coverage
The required evaluator,PLAN_B,probability contract andreporting instructions were read first. Use the original November8 export,quoted_lines.csv,published_srs_gates.csv andscore_both.py from the previously recovered hash-pinned package. The auditor checks all four file hashes against the prior committed chronology inventory before calculations. Exact hashes/sizes are in evidence/20261226_fixed_rule/result.json andauditorEXPECTED_PINS. No archived code is executed;the SRS dictionary is read with AST literal evaluation only. No current odds ornew forecasts are fetched.

Population is67games/201market rows from November8,declaredquote2026-11-09T03:31:31Z,features completedWeek10/Nov7. All201rows have the originalUnscored—Week11featuresrequireupdate status. Existing probability coverage is0spread,11ML and2total rows perrole. Exclude188rows where both roles lack estimates;refuse asymmetrical role coverage. No missing value receives a substitute.

Historical spread labels areNCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 andFROZEN-CONTINUOUS-v1-20261023. AuditedMLrows carryEXISTING-W8PLUS-ML-UNCHANGED withsharedMLchallengercomponent;totals carryEXISTING-OU-RESEARCH-UNCHANGED withsharedtotalcomponent. No distinct independentML/totalchallenger is inferred.

## Method and results
Derive the no-vig anchor from the original two American prices. For a stored favoriteSRS below10,check logit(p)=logit(anchor)+0.10 using independent50-digitDecimal arithmetic. AtSRS10orabove,check the unchanged market anchor. Compare published gate CSV,scorer literal value andexport gate value/URL. For two stored Under rows,check original line/price,PFPA gap atmost-5 andfixed54/99 probability. Compare onlyexistingvalues;save residuals,notreplacementforecasts.

| Existing rule state | Logical rows | Champion/Challenger cells checked | Result |
|---|---:|---:|---|
| Fixed +0.10 log-odds | 6 | 12 | All match within1e-12 |
| Unchanged no-vig anchor | 5 | 10 | All match within1e-12 |
| Shared totals54/99 | 2 | 4 | All match within1e-12 |
| Total | 13 | 26 | Maximum absolute error1.0254e-16 |

The +0.10 log-odds rule increases these six existingMLvalues by0.015969–0.020029 above their market anchors,or1.5969–2.0029percentage points. It is not an additive0.10probability change. The five descriptiveMLrows retain their anchors. Two totals rows retain54/99,withPFPA gaps-8.125 and-7.3125.

All201outputstatuses exactly match their corresponding original line-input status. This establishes status inheritance consistency but does not explain oroverride the originalUnscored state. SixexistingA andfiveBdescriptiveMLlabels remain intact;totalsremainLean. Shared roleagreement is not independent corroboration.

No new outcome performance,calibration,return,portfolio/Kelly oractualcash metrics werecomputed. Prior November2diagnostic14rows/13games andpostseason8-gamecomparisons remain closed andunchanged. Their respectiveBrier results remain as documented at91d7e4;this checkpoint adds source-binding evidence only.

## New saved outcome evidence
Freshdailyroot inventory grew24→29direct entries andnowincludesDecember25/26folders. Three newrunfolders were identified. This run recovered latest20261226T063139Z_8e552d69 receipt,sourcesmanifest andespn_bowls.json,without fetching its odds/account artifacts.

Receipt SHA197e8e8e7ebd0105d4c7e1da61b2611ec533d4a321c2dc6c355bcdefb36e6ece pins sourcesSHAa24f229d7134908f597be8ce6a2381ac3105183726146fa1b98fb36098131e59 andbowlsSHA453ada717c85425caa1c7f73355bf8973ff7c946bf547d5800640b6758262660. Manifest/body pins agree. The812973-bytebody has47events/20finals,observed2026-12-26T06:31:40.852680Z;parentscore06:31:51.592794Z. These are observation clocks;scheduledstarts are kept separately.

Against the prior34-game disposition roster,two previouslypending IDs nowshowfinals withunchanged listedstarts:
| Event | Matchup | Archived final away–home | Original start UTC |
|---|---|---|---|
|401874415|Wyoming–Tulane|34–26|Dec24 19:30|
|401874416|SanDiegoState–UNLV|25–47|Dec25 00:00|

These are candidates for the next frozen-forecast/participant/contract join andincremental evaluation. No newperformance wascomputed orfullcohortreplayed. Untiladmission,existingcheckpoint remains8admitted/25pending/1quarantined. ExactDriveIDs,pins andcandidate records are innew_source_probe.json. ArizonaState–Washington quarantine remains unchanged.

## Tests and limitations
python3 -m unittest test_n26_fixed_rule_audit -v passes6tests,0skips. Tests cover strictSRS10boundary,log-odds transformation,missing/nonfinite inputs,invalidprices,literal-onlygateparsing andduplicateassignments. An initialsyntheticexactDecimal equalityassertion differed by2e-50becauseofrounding order;thetest wascorrected to1e-45tolerance andall6reranclean. Theaudit rule/model/source data were not changed. Coverage/status/rulecount assertionspass;sourcepin andnewreceipt-chain assertionspass.

This is6newnighttestmethods;previousnight52arebaselineandnotrerun. No fullsuite/frozen-regression/CIpassclaim. Safeauditcode/tests/evidence/docs published,Gitreadback andavailablecheckresults inspectedafterpublication. No originalscorer/fitter/fetcher executed.

Independentfeature/training/quote/forecastpossession,originalmanualwriter,P6runtime/fullorderedtuples,Activefitidentity,fourNovember2derivedmanifestvariants,Week11producer/finalizedbundle,Texas–Wakecrosswalk andpregamestart-change evidence remainunresolved. Arithmeticagreement doesnotclearthoseblockers. No modeldataimportclaim.

## Plan status and exact next task
N26-1complete. N26-2statusinheritance check complete;producer/chronologyresearch remains open. N26-3neworiginalsourcechain andtwocandidates recovered;incrementalvalidationpending. N26-4openingplan/checkpoint published,December27 06:00closepending. Previouscompletedanalyses stayclosed. BroadB1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending.

NEXT N26-3a verify original frozenforecast/participant/quote joins for401874415and401874416against the newreceipt-pinnedbody. Evaluateonly newlyadmitted rows,retain originalprobabilities/quotes/pushconventions andquarantine,andupdatecombinedsummariesonlyfromstoredpriorresultsplusnewrows withoutrepeatingold8-gameanalysis. Keep recorded-lock versus independently certifiedprospective evidence distinct. ContinueN26-2originalreceiptrecoveryfromnewleads independently. No userdecisionneeded.
