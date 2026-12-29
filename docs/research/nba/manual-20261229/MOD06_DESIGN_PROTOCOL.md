# MOD-06 — development-only threshold research design

**Status: specification/engineering substep only. Empirical MOD-06 remains Pending.** Manual follow-up after [night20261228 close](https://github.com/jbergmann56/sports-betting/blob/1f11f18b12adb00a0d2583f70d52afbdc71177f3/docs/research/nba/night-20261228/CLOSE_0600.md); no scheduled-slot or new-game credit. [Pre-analysis plan](MOD06_DESIGN_PLAN.md) preceded implementation. No optimizer is implemented or run.

## Objective and baseline

Determine whether a future threshold experiment is structurally separated from fit data, model/rule selection and independent final evaluation. Existing frozen **EV>0** is the baseline, not permission to change tiers. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030, R3 NBA_AUTHORITATIVE_R3_20261029 and V3 NBA_V3_FULL_MARKET_20261122 stay fixed/separate. A threshold discovered after inspecting returns is a selected strategy, requiring its own locked evaluation; it is not the original frozen model.

The existing fixed-rule [paper study](../manual-20261228/PAPER_RETURN_REVIEW.md) evaluated89Dec15–27games,1,096matched market rows and42positive-EVqualifiers. Its6separate portfolios had4–14contracts;all day-bootstrap intervals spanned0. BroadV3ML/totals had0qualifiers,not a zero-return empirical sample. These are prior descriptive results,not rerun. No actualfills/cash evidence.

## Evidence needed before any actual search

1. Original source-byte and release/parameter provenance, executed training and selection chronology, per-game out-of-fold/nested forecasts on development games. Full-fit calibration-ledger predictions cannot be substituted.
2. Authenticated archived pregame prices/lines/sides/as-of, normalizedphysicalgamekeys, win/push/lossprobabilitybasis, settlement rules and complete exclusionlog. Mere strings/PASSflags do not authenticate anysource.
3. Complete declared development population plus priced/unpriced coverage;gamegrouping keeps markets/sides/captures together. Originalsourcechecks remain separate from calendar/order validation.
4. A grid/objective/tie rule locked before this experiment's selection outcome access. Retrospectively known periods remain labeled selected/development;do not call a later research lock originalpregametiming.
5. Independent evaluation membership/rule lock, not used for grid/objective/threshold choice. Reserved2024/25data cannot train or select. The currentDec29–Jan25window is already fixed-ruleEV>0research and cannotbe repurposed bythisdesignfor selection ornewthreshold evaluation.

The original V3 ledger covers2,498of6,276developmentgames (39.80%) and356of1,321reservedgames (26.95%),with no2023/24pricedgames. Candidate nestedcountconsistency1,523spread/1,502under isnot originalpredictionrecovery. These [prior coverage findings](../manual-20261228/NESTED_POPULATION_REVIEW.md) are carriedforward,not rechecked. Uneven coverage limits anymarketprofitability generalization.

No new trusted-time rule or arbitrary minimumgamecount is introduced. Missing proof staysmissing;structuralvaliditycannot overcome it.

## Prospective design of a future eligible experiment

Declare separate fit/development-selection/final-evaluation memberships keyed by canonical date/away/home and grouped by physicalgame. Theirdateboundaries strictlyincrease. Require disjointgamekeys,document train-overlap checks against originalexecutedfits,andattach source/authentication reports beforeanyempiricalsearch. A declaredpopulationlabel is notverifiedmembership.

Freeze a finite nonnegative EV thresholdgridincluding0. The syntheticfixture's [0,.01,.02] values are illustrative,test-only;not an actual approvedsearchgrid orrecommendation. Strict EV>threshold preserves the zero-thresholdbaseline. Fixedresearchobjective is developmentOOFpaperROI at hypothetical$100risk perselectedcontract;pushesrefundrisk/net0but remaininriskdenominator. Separate release/probabilitybasis/market portfolios;do notnet opposing oroverlappingportfolios asindependenttrials.

Apply a deterministiclowest-thresholdtie break;no-selected-contract cases have unavailableROI,never0ROI orwinner. No thresholdresult is producedbythecurrentvalidator. A later optimizer must preserve the zero-rule comparison andallcandidate results,selectedsamplecounts,date/seasoncoverage,dependence andselectioneffects. Nested/outer evaluation must isolate thresholdselection;bootstrap onlyafterfrozen selection doesnot retrospectively correct data snooping.

Independent evaluation uses only its prelockedrule,alloriginalinclusions/exclusions andunchangedsettlement. Reportpaired comparisons whereeligible,candidate-specificcoverage,calibration/probabilitybasis,whole-game-date/week uncertaintyandseason/market stability. BroadV3conditionaldecisiveprobabilities require properpushhandling separately from structuralhome-winprobabilities. No currentdata-driventhresholdfit,calibrationrefit,stakeoptimization orpromotion.

## What the implementation checks — and what it does not

[scripts/research/nba_threshold_design_contract.py](../../../../scripts/research/nba_threshold_design_contract.py) validates a strict JSONdesignschema,exactfrozenreleaseidentities,finiteuniqueorderedgridwithzero,canonicaluniquekeys,disjointchronological phases,development-onlyfit/selection,protectedwindow exclusion,immutable objective/tie/push/portfolio policy andnonemptyevidencereferences. Extraoutcomes,callerPASSoractualeligibility fields are rejected.

Required fields: schema,releases,threshold_grid,policy,games,phases,evidence_references. Evidence roles:original_execution,oof_predictions,quote_provenance,selection_lock. The references are **unresolved strings** inthisvalidator. Actualfitting/selection/lock clocks,bytes,quotes,fold-levelOOFdisjointness andupstreamauthentication **are not checked**. This verifier cannotreplaceexistingadmission/sourceproducers or certify anexperiment.

Evena passingdesign emits **DESIGN_STRUCTURALLY_VALID_NOT_AUTHENTICATED**,actual_threshold_search_eligible=False,source_authentication_performed=False,original_execution_verified=False,thresholds_selected=0. No policy override/PASSflag canturnthisinto anactual search/admission result.

## Tests and reproduction

Finalchangedsource passed **33synthetic controlgroups**,includingonevaliddesignthat remainsunauthenticated and32rejectioncases. Threefictionalgamekeys occupy onefit/one-selection/one-evaluation phase;theyare notNBAobservations. Negativecasescoverrelease/grid/numeric/schema failures,phase overlaps,heldout/prospectiveuse,chronology,duplicates,metric/tier policychanges,pushdenominator,pooling,full-fit substitution,forgedPASS/eligibility andoutcomes. No oldsuite ran.

Retrieve code at faf3b9248613ed3e7bae455ec0a9887be9ae230d and run:

    python scripts/research/nba_threshold_design_contract.py --controls

The exactGitHub-savedsource repeat matched the completeparsed33-group result. SHA256 54adeedc4836592a9917057f4b53dad64762e221eef34e0f0de451cd7a7c270a. Repeat isreproducibility,not another33newgroups. [Results](MOD06_DESIGN_RESULTS.json) at 1734ba08c07bddf5c406310a44a2558f5b00d759.

## Decision, limitations and next task

Designcontract substepcomplete. **MOD-06remains Pending** because no authenticateddevelopmentOOF/pricedcohort hasbeenadmitted,andno empiricalthreshold comparisonwasrun. Other39formalstatuses unchanged. Currentactualevidence stays158unique retrospectivecaptures(65+89+4unpooled),2,632historicalpairs separate,0certifieduntouched. Newaccuracy/calibration/error/return/ROI/cashmetrics **unavailable** inthisiteration;no thresholdsselected orrealgames added.

Next meaningfulMOD-06step is anadapter onlyafter verifiedoriginalOOFschema/bytes andpregamequotecohort are recovered. Bind originals/proofs andselectionlockbefore anyoptimizer;untilthen recordthisblocker,do not repeatedlytestunchangedfixtures oroptimize reviewedcohorts. MOD-01 remainsfirstpriorityfororiginalexecution andgenuine prospectiveadmission. PreservefrozenR3/R4/V3,PlanAandoperations;no refit,promotion,registry/runtime/capture/tier/sizingchanges.
