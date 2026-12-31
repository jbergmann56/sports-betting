# 01:00 checkpoint December31 — night beginning December30,2026
ResumedHEAD 7d3205faa37661c4b069992db1cfe106f974c47e,branch research/ncaafb-plan-b-20261129. SameopeningplanNIGHT_20261230.md,recordedbeforeanalysisate06969d87725b658ef3148afef978fccc30aebf2. Openingpresent;noresetacrossmidnight. PR26closed/unmerged,historicalonly.
## Objective,hypothesis,plan and criteria
N30-3c validates Active's own original receipt/forward/quotes,then evaluates only the same five newly admittedfinals. Hypothesis: supported own-price incremental evidence permits a comparable15-game Active diagnostic without altering forecasts or importing P6/P7prices. Require exactpins,event/start/participantcrosswalk,originalsnapshot/received/frozen/sealorder,marketprobabilityandmarginanchors. Onlythese5newforecasts scored;10storedoldrecordsreused.
1.N30-1originalfootballtraining/executionreceiptsPartial. FreshGamblingNCAAFBModel/NCAAFBDataClean exacttitle/calibrationquery,August30 05:59:39UTCandSPREAD_MODEL_WEEK8_NESTED.csv/SPREAD_UNIFIED_CAL_WEEK8.csv,returned04:33:10/04:47:07exportreferencesandPlatt/isotonicdiscussion,noexecutedfit/calibrationindexes/runtime/time receipt. Irrelevantbasketballfileexcluded. Laterauthoritysummariesnotoriginalrecords.
2.N30-2openingoutcome-tierdiagnosticcomplete/notrerun;within-seasonrefinementpredeclaredbelowfornextaction.
3.N30-3cincrementcomplete:Active15evaluatedof31forwardgames,15pending/1quarantined;P6/P7roster34has15admitted/18pending/1quarantined. Theseareoverlappingphysicalgames,notsummed.
4.N30-4five newfocusedmethods pass;20uniquetonight,previous15notrerun,priornight39excluded. Publication/Page/hourlycheckpointsongoing;close06:00Dec31.
## Exact sources,versions and clocks
Required evaluator,PLAN_B(finalpending),probabilitycontract,reportinginstructionsreadfirst. OriginalActivefolder:
https://drive.google.com/drive/folders/1TmTQJQ4a5koIRIGVw0L1Fma6u3uxWHjr
|Originalfile|DriveID|Bytes|SHA256|
|---|---|---:|---|
|receipt.json|1WWyczS5B5fSz2VporPqi_wzWvNdZ-MwE|1988|9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17|
|forward.csv|1pTlGfFHNkY6ZrSLNwyNmaDd6E7iDkHFI|12065|2a216c8bf30b1c92e436cbcb9a0c4ad5d95c92064223dc68ace20db9739973d1|
|quote_evidence.csv|1Gp_ZD5YfCY0UIzcprlGWOTEfQalKYFBT|104127|a26361ace687ca6923b3a00f0d12def2b6019dfa0c9c6f082c94f35100cd9d8e|

Receiptanchoragreeswithpriororiginalstudy;bothpayloadhashesmatchreceipt. Filesdownloadedasraworiginalbytes;no scorer/fitterexecuted. Reproductionlayouta1raw/{receipt.json,forward.csv,quote_evidence.csv}. Forward31uniquegames;quoteevidence210rows,not210games. Fornew5,10MLand10spreadquotesidesvalidateoriginalmarket/lineanchors,not20independentobservations.
VersionNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220,productionNO;featurecutoffDec15 22:18:26UTC;ownquotesDec20 13:45:26UTC/received13:50:38.607544UTC;frozen17:56:59.454892UTC/sealed17:56:59.870634UTC. Quote-beforefreeze-beforeseal-beforestartorderpasses. Independent historicalfeature/training/quote/forecastpossessionunverified;scheduledstartsneverobservations.
OriginalP6/P7separate03:41:49UTCmanualquotesandP7score04:48:28.347240/seal04:48:29.002828remainunchanged. Activepriceswerenotsubstitutedforthose.
Prior10Active scoreartifactdocs/research/ncaafb/evidence/20261226_increment/result.json,SHA25661fd9eb724a3de72350ecd5221b1363570ac833d8729230bab8e093a9db94738,localm_prior10.json. Currentadmission evidencefive_final_increment_20261231_0000.jsonfrom7d3205f. ReusepreviouslyauthenticatedDec28ESPNbodyb63b0d33d0241c92fc86c19d4556963080b127dcbff59722ed96835407f075be,observationDec28 13:30:04.819344UTC. This isarchivedobservation,not currentstate.
NewfiveIDs401874417/418/419/420/422:Virginia–Northwestern14–20,JamesMadison–Pittsburgh31–17,Illinois–NorthCarolina35–14,Marshall–CentralMichigan41–24,Minnesota–CentralFlorida3–24. OriginalstartsDec26 17:00/19:00/20:30/22:30andDec27 00:30UTC. AllfiveActiveeventID/ESPNID/away/homeID/startmatchoriginalP7roster. ASU01:30→01:40startquarantineretained;threeP7-onlypendingeventsarenotmissingActiveprobabilities.
## Method and eligible population
All31originalActiveforwardgamesretainedascoverageuniverse;15eligiblefinalscompared,15pendingand1quarantinedexcludedfromperformance. Same15physicalgamesastheP6/P7diagnostic;differentquotesandmodeldomainremainseparate.
ComputeawaybinaryBrier/loglossforarchivedr1,strength,activeandbookprobabilities,actualawaywinfromadmittedscore. Computeabsolutemarginerrorusingaway−homemargin. TwooriginalMLpricesnormalizedtodecisiveno-vigprobabilitymustequalbook_winwithin1e-12;negativeAwaylineandoppositeHomelinecheckbook_margin. Invalid/nonfiniteprobabilitiesormarginsrejected. No probabilityfills,no currentquotes,no refitting.
Only5newscorerecordscreated;10oldActiverecordsremainexactlyunchanged. Aggregate15savedrecords. ForpairedActive−reference differences,resamplestoredgameerrors,10000drawsseed20261231,pointwise95%percentileintervals. No correctionformultiplelooks/multiplicity,year/parameteruncertaintyordependence. Smallinterimsample;no superiority/equivalenceorcalibrationcertification.
## New and combined results
|New5games|Brier|Logloss|MarginMAE|
|---|---:|---:|---:|
|R1|.219044|.630026|14.616691|
|Strength|.219817|.631606|14.422799|
|Active|.207453|.606877|14.350036|
|Own-pricemarket|.218318|.632014|14.200000|

NewActive−marketBrier−.010864881,95%[-.102996364,+.059319061];Active−R1−.011590332[-.030563540,+.010216745]. Everynewpairedintervalspans0.
|Combined15games|Brier|Logloss|MarginMAE|
|---|---:|---:|---:|
|R1|.232259|.657200|17.561663|
|Strength|.232412|.657529|17.481078|
|Active|.226526|.643946|17.476859|
|Own-pricemarket|.192701|.569667|15.633333|

|Active−reference,n15|Brierdifference95%|Loglossdifference95%|MAEdifference95%|
|---|---|---|---|
|R1|−.005733079[-.015682060,+.004150759]|−.013253909[-.034429432,+.007719938]|−.084803348[-.439450881,+.220687707]|
|Strength|−.005885497[-.016473286,+.004527192]|−.013583624[-.036101126,+.008461716]|−.004218422[-.088242219,+.080520147]|
|Market|+.033825385[-.021633167,+.085821858]|+.074278487[-.042215630,+.184393483]|+1.843526164[-.389531953,+4.205078574]|

ActivepointestimateslowerthanR1/strength,higherthanownmarket.Everycombinedpairedintervalspans0. Resultsindependentlyreproducepriorreview's15gamemetricsafteroriginalreceipt/forecast/quotevalidation;reviewclaimswerenotusedascomputationalinputs.
Comparedwithprior10:ActiveBrier.236062791→.226526336(delta−.009536455);logloss.662479928→.643945695(−.018534232);MAE19.040271360→17.476859497(−1.563411863). MarketBrier.179892272→.192700951(+.012808678). Theseareoutcome-additionchanges,notmodelimprovement.
PriorP6/P7n15BrierML.232949/.232783/market.193370;spread.312510/.315068/.246898;totals.260285/.263379/.249296unchanged/norrerun. Activebinaryawaywinownpricecannotbecombinedwiththesemarketrecordsasadditionalgames.
## Tests and evidence boundaries
5newmethods pass:ownanchor/orientation;laterquoterejection;inconsistentmarketanchor;invalidprobability;old10immutability/fivenewrecordsandDecimalaggregationoraclewithin1e-14. Prior15testmethodsnotrerun,counttonight20. Hash/pair/time/coveragechecksalsopass;notextraunitmethods.
Retrospectiverecorded-lockdiagnosticonly;syntheticunitfixturesareguardrailchecks,notperformanceevidence. Originalhistoricaltrainingmembership andindependenttimingunresolved;untouchedheldout/prospectiveadvantageunavailable. No inferredactualcashP&L,modeldataimportclaim,wager,modelchange,promotion,tiers/eligibility/sizing/operationalbetsheetchange.Manual linesonly.
## Full B1–B8 and next tasks
| Area | Status | Remaining work |
| --- | --- | --- |
| B1 · Segmentation | Partial | Compare season stages, neutral sites and FBS/FCS. Resolve Texas–Wake and BYU–Georgia IDs. |
| B2 · Spread | Partial | Frozen paired comparison and original-week sensitivity complete; full-cohort descriptive intervals include zero. New outcome-tier sensitivity shows differing source/season composition; further validation remains open. Original fit/calibrator receipts, source chronology and tiers remain open. |
| B3 · Moneyline | Partial | Check price ranges, consistency and tiers. Keep Active at its own prices. |
| B4 · Totals | Partial | Check over/under, projected totals, line ranges, tiers and calibration. |
| B5 · Validation | Partial | Historical score evidence covers 1,938 forecasts across distinct tiers. October primary/sensitivity membership is bound; August fit indexes and independent timing remain open. Memphis date conflict remains. |
| B6 · Portfolio and sizing | Pending | Evaluate portfolio risk and sizing once evidence supports it. |
| B7 · Promotion and release | Pending | Keep frozen models in place pending validation and approval. |
| B8 · Probability and eligibility | Partial | Expand coverage from supported sources. Keep eligibility separate and leave unknown probabilities blank. |
RemainingoriginalAugustproducer/calibrationindexes/runtime/independentclocks,415P7year2023tuples,manualwriter,3P6runtimeidentities,Activefit,Parquet/repairreceipt,Nov2variants,Week11bundle/providerbetting-IDcrosswalksremain. P6supportalreadyrecovered.No userinputneeded.
**PredeclarednextN30-2a,recordedbeforeanalysis:** ontheunchangedhistorical1075record/963keycohort,reportstored_original_scoresversusotheroutcometierswithinEACHyear2021/2022/2024. Allcellsretained;2022othergroupemptyexplicit,2021othergroup2recordsCIunavailable(<30keys);nochoosingfavorableseason. EqualoriginalkeypairedBrier/loglossandyearcomposition;5000keybootstrapdrawsseed20261231,smallcellintervalsuppression,samehashcheck. Thesearedisjointprovenancegroups,notcausallyexchangeable. Reportwhethermixexplainsapparentsignseparationwithoutcausalclaim;do notrerunfullcohortbootstraporfit.
N30-1sourcepursuitandnew-onlysourcecheckscontinueindependently;N30-4close06:00Dec31. LastcompletedDec29night9slots/39testsretainedon[Current plan and progress](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade),updated/readbackafterpublication.

