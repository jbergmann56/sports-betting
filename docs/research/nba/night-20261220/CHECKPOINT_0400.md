# 04:00 checkpoint — night beginning December 20, 2026

NightID20261220; began December21 03:57Central, preserving PLAN.md across midnight. Resumed verified03:00head3557116c7cbb41c71ecc15fd1ac2ada0810cc30a. Explicit result-identity contract and conditional retrospective evaluation were preregistered before calculation at a61883502fe89dd4117b0c8a2ae7f51a5a5bcf07. Existing research branch research/nba-oos-metadata-20261208, draftPR60; no merge.

## Objective, hypothesis and decision criteria

Resolve the one November outcome-label exception using an exact, event-bound result-only mapping, then compare original saved R3/R4 structural forecasts on all17fixedgames if every outcome passes. Baseline: paired forecasts on identical official final outcomes; neutral0margin and0.5ML controls. No directional superiority assumption or tuning. Primary metrics margin/totalMAE,RMSE,bias(predicted-actual),MLBrier and natural-logloss; report overall and both dates. Do not evaluate a reduced16gamecohort.

The outcome mapping passes;17/17officialjoins now verified. Predictive findings are mixed and retrospective, not newly certified OOS or grounds for promotion.

## Exact sources and chronology

- Original archive NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7version1;SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
- Fixed NOVEMBER_COHORT_0000.json;SHA256ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846.
- Private December14 modeldata snapshot;SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. Read-only/query_only, only official_game_results and espn_result_captures accessed; unchanged before/after.
- For selected batches0507e090db46448dbee606da ande50793d0f367aaaebc88a28c, readPREDICTIONS.csv for gameidentity and model-specific frozen_r3/NBA_V27_OCT29_FEATURES.csv/frozen_r4equivalent for original saved structural outputs. Six source-file paths match midnight fingerprints.
- Both original ESPN responses retained,406271bytes total,November22SHA256dd1bf61f10c5e44756bbd00bb449f7e22cdd70070e3d9d49c3b3d1ccd2812b9e andNovember23SHA2563843296837ecb602a85d15032647ef609d39d13fbe2aca6d1c4e7a5349f3e7e1. Provider endpoints https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261122 and dates=20261123. Collected2026-11-28T04:34:34.096724+00:00 and04:34:34.332768+00:00,notnewwebfetches.

Cohort unchanged:17games,7November22/10November23;36game-captureobservations reduced by19repeats,earliest timezone-aware receipt/scoredtime/batchID without outcomes/prices. Originalpairedinventory443predictionrows,11nonBroadexcluded,216Broadcontractpairs. No newoutcome-basedexclusions:17included,0excluded. This is first verified evaluation of this fixed slice in this night, not proof it was never previously examined.

Histories endNovember21/22 before slates;selectedreceiptwindow2026-11-22T19:48:30.740079+00:00 through2026-11-23T13:45:37.169475+00:00. Teamappearances have14–18priorcurrentseasongames;no0-day/first10coverage. Local pregame ordering supported;independentclock/providercreationandoriginalfit/selectionprovenance unresolved.
Protected releasesNBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Structural margin,total,homewinprobability only;Broad/V3mappedp_win,tierprobabilities andKelly excluded. Earlier102forecastarithmetic and952featurechecks support source fidelity; no rescoring/refit.

## Explicit result-only identity decision

Strict prior gate remains16exact-namejoins. One preregistered exception links candidate771a434e26fcb2d0967e8765bf626cdc3ca3c612b7367c2d709e89f465fd47e6 onNovember23,forecastLos Angeles Clippers atHouston Rockets,toESPN401910043,providerawayLA Clippers/ID12,homeHouston Rockets/ID10. Require exact date,orientation,providerIDs,uniquerow/rawevent,completedFinalstatus,validscores matchingrawresponse,sourcecapturelinkandobservedtime. All pass under the originalNovember23bodySHA above.
This is not a generalaliasmap:bothlabelsretained,featurehistory_changed=false. No feature-history merge, frozenClippers splitrepair, model probability or archivedname rewritten. OriginalBovadaevent33780610 remains a different provider namespace.

## New retrospective numerical findings — 17 games

| Metric | R3 | R4 | R3 minus R4 |
| --- | ---: | ---: | ---: |
| Margin MAE |7.843268|8.328054|-0.484786|
| Margin RMSE |11.076992|10.419073|+0.657919|
| Margin bias | -3.378756 | -3.237458 | -0.141298 |
| Total MAE |17.147402|17.147402|0|
| Total RMSE |23.735556|23.735556|0|
| Total bias | -2.513304 | -2.513304 |0|
| ML Brier |0.231197|0.214647|+0.016550|
| ML log loss |0.644948|0.609856|+0.035092|

R3 has lower absolute margin error in11games,R4in6,no ties. R3'sloweraverageabsoluteerrorcoexistswithhigherRMSE,suggestinglargersquarederrorcontributions;game-levelinfluenceanalysisnotyetperformed. R4haslowerMLBrier/logloss;totalsidentical. Negativebiasmeansunderpredictionofhomemarginandtotalinthisslice.

Neutral0margincontrolMAE10.352941,RMSE12.314506;bothmodels lower onoverallmarginmetrics. Neutral50/50MLBrier0.25,logloss0.693147;bothmodels lower onoverallMLlosses. Homewins10/17. No externalDunks/Hoopscomparisonavailable here.

| Date | n | R3 margin MAE | R4 margin MAE | R3 ML Brier | R4 ML Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| November22 |7|7.249443|8.485984|0.228491|0.219885|
| November23 |10|8.258946|8.217502|0.233091|0.210980|

R3marginMAEadvantageisconcentratedonNovember22;R4slightlybetterNovember23. R4MLlossesloweronbothdates. November22totalMAE22.204248/RMSE31.555771,November23totalMAE13.607609/RMSE16.146317,bothmodels. Datebreakdowns are descriptive,notindependentreplicationsorastabilitycertification.

## Earlier December comparison, unchanged and separate

Exactsourcepins../night-20261219/CANDIDATE_ADMISSION_0000.json,privateDBhashabove.28uniquegamesfrom59captures after31repeatcapturesremoved,sixselectedruns. DatecountsDecember8=2,December10=12,December11=1,December12=8,December13=5;all28officialfinaljoins,0outcomeexclusions. Prior-datehistories,26directpregamechecksplustwoexternalDecember8receipt references;fixed-clockcompletionfieldlimitation.

| Earlier retrospective metric, not rerun | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| ML Brier |0.272226|0.272618|
| ML log loss |0.755830|0.754517|

Do not compare raw November-versusDecemberlosslevelsasatreatmenteffect:games,regimesandoutcomesdiffer. No45gamepooledmetriccalculated. Bothselectedslicesarenowdescriptivelyevaluated;neitherbecomesuntouchedOOS. Novemberadds17evaluatedgameidentitiestothisworkstream'sverifiedresults,not17newlydiscoveredgames.

## Uncertainty, limitations and decision

Only17games/twodates,sharedhistoriesandcorrelatedgames. Noiidconfidenceinterval,pvalue,calibrationfit,slopeorinterceptestimated. Properprobabilitylossdoesnotalonecertifycalibration. Originalcoefficientfinal-fit/selectionandinputavailabilityprovenance remainunresolved;certifieduntouchedOOSgames0. Recordedlocaltimeintegritydoesnotauthenticateproviderclocks.
NoEV/ROI,quoteprofitability,portfolio/Kellyvalidation,prospectiveforecasts orreconciledactualcashP&L. Raw/private/accountdata outsideGit. Research-onlydecision:preservemixedresults;donotpromoteorrelabelmodels. Outcomeidentityblockerisclearedforthisexplicitcandidateonly.

## Tests, reproduction and publication

scripts/research/nba_november_retrospective.py at57a998a322cf38d8fa6c586ed02f222f17ca3931;NOVEMBER_RETROSPECTIVE_0400.json atde3be21248a6020c45a66fbc8ba5d6a0f0bbf573.
ScriptSHA256e4870a5fab31dec9fdf582cd93683acc6eee178dcb72575f99ccb9261eb90b8c;
aggregateSHA25625d25d55ad12f2cac531e4828e908c1020bc2288ff9040890330e5191d40202b.
Depends on scripts/research/nba_november_outcome_coverage.py from03:00,unchangedSHA256b1d77db81366c88fa0ec1fe2a2bffe4564777079132fdc58ba5616635bffa13c.
Reproduceimportmodulea;r=a.validate(private_snapshot_path,original_archive_bytes,exact_midnight_manifest_bytes);json.dumps(r,indent=2,sort_keys=True)+'\n'. NoCLI,DBwrite,originalscoreroraccountreads.
Tests passfullrepeat,7negativeidentitycases(wrongcandidate,date,event,team,score,status,receipt),4analyticallosschecks,3invalidprobabilityrejectionsandunchangedDBhash.16strictresultsretainrawreconciliation;explicit17thfullyverifiedbeforemetrics. Originalinputhashguardsandmodel-specificsourcefingerprintschecked.
Previous03:00headResearchpathguardandVerifyrepositorycontractsbothsuccess,freshverified. New-headCIseparate/pendingpublication. Allpublicchangesresearchdocs/scripts;safesummaryandidentitymetadataonly,neverrawscores/bodiesoraccountdata.

## Full plan and next priority

N20-01: selectedbuild/exportleadclosed;chronologicaladmissionstillblockedonoriginalfit/selectionrecordtiedtofrozencoefficients,33of47November6–11bridgecorroborations,andclock/inputavailabilitylimitations.
N20-02: syntheticboundarycomplete;real0-day/first10validationpending.
N20-03: Novemberselection/coveragecomplete;fullOOSadmissionpending.
N20-04: parameter/feature/outcomegatescompleteforthisretrospectiveslice;paired17gameevaluationcomplete. Nextboundedtask:preregisterpairedgame/dateinfluencediagnosticsaroundtheMAE-versusRMSEandMLcomparisons,withoutrefitting,reselectingcapturesormakingpromotionclaims.
N20-05: closingreconciliationpending06:00December21. Sameplan;openingthrough04:00checkpointsaccountedfor;05:00and06:00notyetdue.
Full39formaltasksremainMOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Nouserinputrequirednow;independenteligibleworkremains. Canonicaldetailedreportingpolicyalreadyexistsandpreserved. Frozenreleases,PlanAoperational scoring,roles,tiers,sizingandauthorizationunchanged. No promotion ormerge.
