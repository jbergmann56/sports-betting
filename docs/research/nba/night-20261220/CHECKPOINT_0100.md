# 01:00 checkpoint — night beginning December 20, 2026
December21,01:07Central;nightID20261220 persists across midnight. Resume midnighthead024304a66559a004145683c0c90adff6654909ba,unchangedPLAN.md. N20-04frozen-parameter arithmetic replay predeclared at e65083020d5a8ecedb14accdaf46ed9b60d14f90 before calculation. Existingresearchbranch research/nba-oos-metadata-20261208,draftPR60;no merge.

## Objective, hypothesis and population
Hypothesis: independent standardized linear/logistic arithmetic on original saved model-specific features reproduces102structuralforecasts for the17Novembergames selected at midnight. Baseline is original archived margin,total andstructural home win probability, not Broad/V3mappedp_win and not outcomes. Success thresholds margin/total absoluteerror1e-9points,ML1e-12probability. No fitting,parameterchange,thresholdselection or outcomejoin.

Use exactly17candidates fixed in NOVEMBER_COHORT_0000.json:November22seven,November23ten. Original five captures have443rows,11nonBroadexcluded,216Broadcontractpairs,36game-captureobservations reduced to17games by earliesttimezone-awarequote_received,scoredtime,batchID;19repeatedcapturesremoved,0unpairedBroadrows. No newselection or exclusions in this replay. Teamcounts14–18priorcurrentseasongames for34appearances,noneinfirst10. Do not count17asnewlydiscoveredgames or102as102independentgames.

## Exact sources, release identities and chronology
Original private NBA_V414_CONSOLIDATED_OFFLINE.zip,Librarylibfile_1419ee17373481919b416e7261e861d7version1,SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
Selected manifestSHA256ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846,verifiedagainstGitHubmidnighthead.
Frozen archive paths platform/live_platform/frozen_r3/data/v27_coefficients.json and frozen_r4/data/v27_coefficients.json bothSHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771.
For selected batches0507e090db46448dbee606da ande50793d0f367aaaebc88a28c,readonly runs/<batch>/PREDICTIONS.csv for gameidentity and frozen_r3/NBA_V27_OCT29_FEATURES.csv,frozen_r4equivalent for model-specificfeaturesandtargets. Eight source paths checked against expected fingerprints includingtwoidenticalcoefficientcopies;do not interpret8pathsas8differentcoefficientsets. Individualpins inNOVEMBER_PARAMETER_0100.json.
Protected releasesNBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. NativeBroadsavedrowsdeclareNBA_MODEL_AUTHORITY_V3_FULL_MARKET; arithmetic deliberatelyusesonlyfrozenstructuralparameters/outputs. NoV3calibration,productionsegmentprobabilities,tierorKellycalculation.

Selected receiptwindow2026-11-22T19:48:30.740079+00:00 to2026-11-23T13:45:37.169475+00:00. HistorypinsendNov21andNov22,respectively,withallhistorydatespriortoslate. Recordedquote<=score<start passedmidnightaudit;not independentlyauthenticatedclockorprovidercreationevidence. Thisiterationreusesfixedhistoryselectionanddoesnotreconstructfeaturesfromhistory.

## Methods and new numerical evidence
Pure Pythonstandard-libraryfunction independently calculates intercept+sum(standardizedcoefficient*(feature-scalermean)/scalerscale),withstablelogisticforML. Ordered11margin,11MLand18totalinputs usefrozenmediansonlyifmissing. Rejectmissingcolumns,nonfinitevaluesorinvalidscale. Noarchivedcode,imports,CLI,scoreroroutputwriterexecuted.
| Structural output | R3 passed | R3 max absolute residual | R4 passed | R4 max absolute residual |
| --- | ---: | ---: | ---: | ---: |
| Margin |17/17|1.7763568394002505e-15|17/17|1.7763568394002505e-15|
| Total |17/17|2.842170943040401e-14|17/17|2.842170943040401e-14|
| Home win probability |17/17|5.551115123125783e-17|17/17|1.1102230246251565e-16|

102/102checks pass,34model-gamepairs,zeroimputedfeatureuses. New evidence advances from midnight's savedfileidentity comparison to independentfrozenparameterarithmetic. Residuals are consistent with floating-pointoperationorder; no savedpredictionchanged.
Combined with earlier168Decemberarithmeticchecks,270distinctsavedstructuralvalues across45games now have parameterarithmetic evidence. This is a correctness coverage count, not270observations or45certifiedOOSgames. Current102checks are countedonce,notaddedagainbecauseofdeterministicrepeat.

## Earlier accuracy evidence and limitations
December14private modeldata snapshotSHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d,originalsourcepinsin../night-20261219/CANDIDATE_ADMISSION_0000.json. December59captures reduced to28uniquegames,31repeatsremoved,6selectedruns;datesDec8=2,Dec10=12,Dec11=1,Dec12=8,Dec13=5. All28officialESPNfinaljoins,0outcomeexclusions;prior-datehistories,26directpregamechecksplus2externalDecember8receiptreferences. Sameearliesttime/runselectionwithoutoutcomes/prices;fixed-clockfinishedfieldlimitationremains.
| Earlier retrospective metric, not rerun here | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| Structural ML Brier |0.272226|0.272618|
| Structural ML log loss |0.755830|0.754517|
Mixedrankings,smallcorrelated28game/fivedatesampleandearlierMLdate-sensitivitylimitclaims. BothMLlossesexceedfixed50/50Brier.25/logloss.693147. NoNovemberoutcomesjoined,soNovemberMAE,RMSE,Brier,calibration,ROIanduncertaintyintervalsareunavailable. Newerror/returnevaluationgames0,certifieduntouchedOOSgames0. No prospectiveforecasts,actualcashP&LorKellyvalidation. Earlierhistoricalfoldsummaryandsyntheticboundarychecksremainseparateevidence.

IndependentconstructionofNovember's28featurevaluespermodel-gamepairremainsunverified. Correctarithmeticcannotestablishcorrecthistoricalfeatures,availability,fit/selectionchronologyoruntouchedholdoutstatus. Currentcohorthasno0-day/first10gamecoverage. Neitherthischecknoritsnumericalprecisionestablishesmodelpredictivesuperiorityorwageringeligibility.

## Tests, reproducibility and GitHub
Newfunction scripts/research/nba_november_parameter_replay.py at7589d3ce34b8c8fb9c094d417a846eccf0c428c3;aggregateNOVEMBER_PARAMETER_0100.json atf5cd2aa56eb21f8f2f9909887020ec13138c5bb8.
ScriptSHA2565152760dc134be8d4b1c2e20c515270ae6d018fcede87fa9bf07f05fe6a1adf2;
aggregateSHA256912bde56bc5cbff94d2960c31d046410db7f46053c82f58a9773b7b479eb0601.
Reproduce: importresearchscriptasmodulea;raw=originalarchivebytes,manifest=exactmidnightJSONbytes;r=a.validate(raw,manifest);json.dumps(r,indent=2,sort_keys=True)+'\n' reproducestheaggregate.
Passed102real-savedforecastarithmeticchecks,fullresultrepeat,3independentpositivechecks(handlinear7,median4,logistic(7)),5negativerejections(alteredarchive,alteredmanifest,missingfeature,zeroscale,nonfinitefeature). Sourceintegritycheckedbeforecalculation. Nooperationalparitysuite,DB/accountreads,historyrebuild,fit,networkoddsororiginalscorerrunclaimed.
MidnightheadCIResearchpathguardandVerifyrepositorycontractsbothsuccess,verifiedfresh. NewheadCIseparate/pendingatpublication. Allpublicchangesunderresearchdocs/scripts;raw/private/accountdataremainoutsideGit. Canonicalall-sportdetailedreportinginstructionalreadyexistsandispreserved.

## Decision, blockers and exact next task
Decisionresearchonly;N20-04frozenparameter-to-forecastlinkcompleteforthis17gameslice. Do notmarkformalMOD-01orFEAT-01complete.
Nextboundedtask:independentlyreconstructNovemberfeaturesfromselectedHISTORY_ASOFsnapshots,withmodel-specificseasonreset,rolling/EWMA/fatigueconventionsandoriginalR3correctionoverlay;compareall28featuresbeforejoiningoutcomes. RespectrawR4featurehashrepresentationasaseparateprovenancequestion,notpermissiontochangeoutputs.
N20-01chronologygateblockedonoriginalfit/selectionrecordtiedtofrozencoefficients,33of47Nov6–11bridgecorroborations,andrecordedclock/inputavailabilitylimits. Selectedsourceinspectioncompletedat23:00;donotrepeattheclosedlead.
N20-02boundedsyntheticboundarycomplete,realearlyseasonpending.
N20-03Novemberselection/coveragecomplete,fulladmissionpending.
N20-04arithmeticcomplete,independentfeaturehistorychecknext.
N20-05closingpending06:00December21.Sameplanacrossmidnight;opening,23:00,00:00andthis01:00checkpointexist;laterslotsnotyetdue.
Full39formalPlanBtasks:MOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Nouserfile-locationactionneeded;independenteligibleworkremains. FrozenR3,R4,V3,PlanAoperationalscoring,roles,tiers,sizingandauthorizationunchanged.Nopromotionormerge.
