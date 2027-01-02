# 06:00 close — night beginning December 20, 2026

Closed December21 after06:00 America/Chicago, keeping nightID20261220 across midnight. Opening baseline e1e26cad03e97bcccf0f3d0c9d67dc2290df9314; verified05:00head97bb7b22a570ca951aba67dafae0cadd9c90ce69. PLAN.md was first committed at0d7399dc5d674cf7b0034c55abe696cc158a8994,22:07:35Central, before opening analysis. Its introductory22:10 transcription error was explicitly corrected in CHECKPOINT_2200.md; GitHub commit time governs.

## Final bounded verification

Re-read all33pre-close changed files from the verified GitHub head:8hourlycheckpoints,8aggregateJSONfiles,theplan/protocols and8researchscripts. A pure research reconciliation passed70checks covering allscript/aggregatehashlinks,unchangedcohortidentities,datasetpins,originalfailedgates,explicitresultmapping,weighteddateaggregateMAE/Brier/loglossandpooledRMSE,scopeandnondoublecounting. Repeatability,alteredaggregate andmissingcheckpointnegativechecks passed. This close adds verification, not new model observations or performance.

New script scripts/research/nba_night_reconciliation_20261220.py at7d6a9e556bcd9e8a7ac427e81866afae238a441f,SHA2561e186122c5925113eda64442d3a5e432636f2e4f5cb57cec5c9b9fbca3e1b963.
CLOSE_AUDIT_0600.json at3a95e18ffe0c63df5f1ae857e544ff9572097f8c,SHA256718aef00fec16f5204b844d9d8b79f46af9626b331bd9e35fb8ed0b1228688e2.
Reproduce by fetching33files at97bb7b22 plus GitHub compare metadata from openingbaseline tothathead,passing contents{path:UTF8text} and compare{files,commits,total_commits} to validate(),then serializingindent2/sort_keys withnewline. No private evidence read by this final test.
Research-only decision recorded atd1ec0fcfff20205f839c3bb1617b1104d4efbd8c in docs/research/decisions/2026-12-21-nba-november-retrospective-research-only.md.

Pre-close scope:33commits/33files,all underdocs/research orscripts/research,zero operational/frozenpathchanges. Final series adds reconciliation script,aggregate,decision andthisclose. PR60 remains open,draft,labelresearch;no merge.
05:00headCIpassed Researchpathguard https://github.com/jbergmann56/sports-betting/actions/runs/50785936059 and Verifyrepositorycontracts https://github.com/jbergmann56/sports-betting/actions/runs/50785936105 . ClosingheadCIseparate,pendingpublication;do not call pendingchecks passed.

## Overnight summary

Most important finding: the newly evaluated November slice has no consistent R3/R4 winner across error criteria. R3's lower margin MAE coexists with R4's lower margin RMSE and ML losses. Rankings survive all single-game deletions but margin rankings differ between the two dates. Evidence supports further research, not promotion.

### Opening plan reconciled item by item

| Priority | Verified work this night | Closing status |
| --- | --- | --- |
| N20-01 chronology provenance | Inspected full361-line original buildengine and606-lineconfig; checked30metricrows/5foldsummaries,6276reportedgames. Classified builder versus fit/export evidence. | Selected source lead exhausted; originalfit/selection evidence and33bridgecorroborations unresolved. |
| N20-02 early-season boundary | 432syntheticfeaturecomparisons pass; date-alone season-reset hypothesis rejected in11values; tested0,1,5,10,20,25currentgames andcold/resetcases. | Bounded synthetic check complete; real0-day/first10validation pending. |
| N20-03 real cohort expansion | Original5batchNovemberarchive pinned;36game-captures ->17games after19repeats removed;7November22/10November23. | Deterministic selection/coverage complete; untouchedOOS certification pending. |
| N20-04 eligible analysis | 102forecastarithmeticchecks,952independentfeaturechecks,17officialresultjoins,pairedretrospectivecomparison andallgame/dateinfluencechecks. | Bounded November research complete; originalhistory/clock/fitcertification and profitability/calibration research remain open. |
| N20-05 closing reconciliation | 70cross-artifactchecks;8priorhourlycheckpoints verified plus this06:00close;decision andcarry-forward recorded. | Complete for this night;fullPlanB remains active. |

### Sources, inclusion and chronology

Original NBA_V414_CONSOLIDATED_OFFLINE.zip,Librarylibfile_1419ee17373481919b416e7261e861d7version1,SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65. Fixed17gameselectionmanifestNOVEMBER_COHORT_0000.json SHA256ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846. PrivateDecember14modeldatasnapshotSHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. FrozenmodelcoefficientsbothSHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. R3correctionmasterSHA2562b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a. Individualrun/feature/history/responsepins inaggregates;raw/private/accountdataexcludedfromGit.

Frozen NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 preserved. Evaluate structural margin,total,homewinprobability;Broad/V3mappedp_win andtiercalibrations excluded.17gamecohortfixedwithoutoutcomes/prices:earliesttimezone-awarereceipt,scoredtime,batch. Original443predictionrows include11nonBroadexcluded;216contractpairs are not216independentgames.17included,zerooutcomeexclusions.

HistorycutoffsNovember21/22 beforeNovember22/23slates. Receiptwindow2026-11-22T19:48:30.740079+00:00 to2026-11-23T13:45:37.169475+00:00. Currentseasonteamcounts14–18,noneinfirst10. Localrecordedpregameorder supported,not independentlyauthenticatedclockorprovidercreationtime.
OriginalESPNresponses167194bytes/239077bytes,SHA256dd1bf61f10c5e44756bbd00bb449f7e22cdd70070e3d9d49c3b3d1ccd2812b9e and3843296837ecb602a85d15032647ef609d39d13fbe2aca6d1c4e7a5349f3e7e1,observedNovember28T04:34:34.096724+00:00 and04:34:34.332768+00:00. All17outcomesuniqueandFinal,validscoresandrawsourceprovenance.

Strict03:00rulegave16/17exactnamejoins. Preservedfailedgate;04:00preregisteredonlyNovember23Los Angeles Clippers atHouston ->ESPNLA Clippers atHouston,event401910043,providerIDs12/10. Verifiedrawscores,identity,date,timingandsource. Bothlabelsandfrozenfeaturehistoriesremainunaltered. Thisisnotgeneralaliasnormalizationorfeature-historyrepair.

### New retrospective results and comparisons

Method:originalsavedstructuralforecasts,identicalofficialfinals,pairedMAE/RMSE/biasandBrier/natural-logloss;neutral0margin/0.5MLcontrols;datebreakdowns andalldeletions. No fits,thresholdselectionoroperationalrescoring.

| November17games, newly evaluated this night | R3 | R4 | R3 minus R4 |
| --- | ---: | ---: | ---: |
| Margin MAE |7.843268|8.328054|-0.484786|
| Margin RMSE |11.076992|10.419073|+0.657919|
| Margin bias | -3.378756 | -3.237458 | -0.141298 |
| Total MAE |17.147402|17.147402|0|
| Total RMSE |23.735556|23.735556|0|
| Total bias | -2.513304 | -2.513304 |0|
| ML Brier |0.231197|0.214647|+0.016550|
| ML log loss |0.644948|0.609856|+0.035092|

R3lowerabsolute marginerror11games,R4six. Neutral0marginMAE10.352941/RMSE12.314506;0.5MLBrier0.25/logloss0.693147. Bothmodels loweroveralllossesthanthesecontrols,withoutsignificanceorwageringimplication.
November22MAE R3/R4=7.249443/8.485984;n7. November23=8.258946/8.217502;n10. R4MLlossesloweronbothdates.
All17single-gamedeletionspreserveR3MAEandR4RMSE/MLrankings. OneNovember23gamecontributes232.674139ofthe240.425421netpairedsquared-errorgap;removalstillleavesR4RMSElowerby0.024323. Largestpositivecontribution59.6225%oftotalpositivecontributions,notacausaleffect.
Date deletionflipsmarginrankings;onlytwodatesprovidesweakslatestabilityevidence. No formal confidenceintervalorpvalue.

### Earlier evidence kept separate

December28gamecohortremainsunchanged:59capturesminus31repeats,sixselectedruns;December8=2,December10=12,December11=1,December12=8,December13=5,28officialfinals,zerooutcomeexclusions. Exactpins../night-20261219/CANDIDATE_ADMISSION_0000.json. Prior-datehistories,26directpregamechecksplustwoexternalDecember8receipt references;fixed-clockfinished-fieldcaveat.
| Earlier December28games | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| ML Brier |0.272226|0.272618|
| ML log loss |0.755830|0.754517|

No pooled45gamemetricorcomparisonoftimeperiodsasatreatment. Exactly17additionalretrospectivelyevaluatedgameidentities thisnight;45selectedidentities acrossdisjointNovember/Decembercohorts. Correctnesscoverage102newforecastvalues+168earlier=270,952newfeaturevalues+1568earlier=2520. Thesevalues,deletions,216contractsand6276historicalreportedfoldgamesarenotadditionalindependentnewgames.

### Other findings and tests

Opening syntheticcheckfoundthefrozencoreonlyresetsonanewseasonlabelinhistory,notforecastdatealone. PostresetR3priorEWMAseedcarry decaysas0.9^n:34.8678%after10,12.1577%after20,7.1790%after25games. No20/25hard switch established. Syntheticchecksarenotearly-seasonpredictivevalidation.
R3originaloverlaychanges82historicalscorerowsineachoverlappingsnapshot;omittingitcreates17Elofailures,max0.0009555258980071812. Primary952/952featuresmatchzeroresidual;nooriginalscoreorhistorychanged.
Sourceauditverified30reportedmetricrowsandweighted6276gameaggregatearithmetic,notoriginalfoldmodelsorfitdates. Final-coefficientreconstructioncannotreplacefold-specificforecasts.
Testsacrossnight:input/release/sourcehashes,timezoneandhistoryguards,analyticalfeature/forecast/loss/influencecases,negativeinputs/identitycontracts,read-onlyDBunchanged,fullrepeatabilityandclosing70checks. Test-harnessvariable-reuseerroratopeningwascaughtandcorrected;initialresetassumptionand03:00namegatefailuresremainreported. No unresolved failed run or missing priorcheckpointidentified. Eightpriorverifiedslotsplusclosing=9;closingCIpendingdoesnotimplyunverifiedanalysis.

### Limits, decision and carry forward

Evidence classesremainexplicit:historicalreportedsummarychecks,syntheticfunctionaltests,retainedretrospectiveforecastdiagnostics. CertifieduntouchedOOS0. Noprospectiveforecast,newcalibrationfit/slope/intercept,EV/ROI,quoteprofitability,KellyvalidationorreconciledactualcashP&L. SmallcorrelatedsamplesandtwodateNovembercoveragecannotcertifypredictivesuperiority.
Decisionresearchonly. No promotion,PlanAoperationalscoring,parameter,role,tier,sizingorauthorizationchange. Formal39PlanBtasksremainMOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Canonicalall-sportdetailedreportinginstructionsfreshverifiedin docs/engineering-policy.md,unchanged.

Exactblockers:originalfinalfit/selectionrecordtiedtofrozencoefficients;remaining33of47November6–11bridgecorroborations;historicalinputavailability/clockauthentication;representativereal0-day/first10population. Thesearenotproof of leakage. Nouserinputorfile-locationactionrequirednow.
NexteligibleboundedMOD-01task:December14eleven-gameaddition,usingknown recoverymapGambling/run_archive/daily/NBA/runs/2026-12-14/20261214T130253Z/slates/2026-12-14 andcapture20261214T130250Z_e18352. Firstverifyrawreceipts,release/feature/historyidentityandchronology;thenpreregisterevaluationonlywhereevidencepermits. Preserveexisting17/28cohorts;do notrepeatclosedsourceleadsorrequestalreadylocatedfiles. Fullworkstreamisnotcompleteandindependenteligibleworkremains.
