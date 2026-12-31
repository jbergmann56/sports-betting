# 04:00 checkpoint December31 — night beginning December30,2026
ResumedHEAD 040a0511d5dccde9919e6ef451ad9cfd02403bfd,research/ncaafb-plan-b-20261129. SameopeningplanNIGHT_20261230.md recordedbeforeanalysisate06969d87725b658ef3148afef978fccc30aebf2;allnineLOOscenariospredeclaredinWEEK_PROVENANCE_COVERAGE_20261231_0300.mdat040a0511d5dccde9919e6ef451ad9cfd02403bfd. Openingpresent;nightidentityunchangedacrossmidnight. PR26closed/unmerged,historicalonly.
## Objective,hypothesis and plan
Assesssensitivityofthe2024fixed-probabilitymodel-marketdifferencewithinEACHprovenancegroupwhenanyONEstoredweekisomitted. Hypothesis: nearzerooriginal-sourceestimatecanbesensitivetoweekcomposition;allomissionsmustbereportedwithoutfavorableselection. Thistestswithin-groupstability,notsourcecausalityandnottheunsupportedmatched-weekcontrast.
1.N30-1originaltraining/executionreceiptsPartial. NewboundedGamblingNCAAFBModel/NCAAFBDataClean exacttitle/Sept11betting_2023(.csv/.gz)/cfb_schedule_2023.csv.gz queryreturnedmetadataforbetting_2023.csvcreated/modifiedSep11 06:14:55UTCandlaterreconstructedgame-market-layerclaim. Noexactexecution/import/calibrator/fit-rowreceipt. Newdatedleadsbelowareunverifiedclaims,notnewtrainingcertification.
2.N30-2cpredeclaredall-ninewithin-groupLOOcomplete. Matched-weeksourcecontraststaysblockedby0sharedweeklabels;notcomputed,relabelledorextrapolated.
3.N30-3Decemberincrementscomplete/notrepeated. Freshroot38entries/no continuation,latestDec30reviewunchanged;no neweligiblepointeridentifiedinboundedlisting. P6/P7coverage15/18/1andActive15/15/1unchanged.
4.N30-4five newtests pass,35uniquetonight;earlier30notrerun/priornight39excluded. Checkpoints/GitHub/Pageongoing;06:00Dec31closepending.
## Exact sources,population,inclusion and baseline
RequiredVERIFICATION_LEDGER_EVALUATOR.md/latestPLAN_B(finalpending)/PROBABILITY_OUTPUT_CONTRACT.md/MODEL_ANALYSIS_REPORTING.mdreadfirst.
OriginalfrozenCSV docs/research/ncaafb/evidence/single_state_frozen_20261230_0300.csv SHA256a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8 verifiedbeforecalculation;frozenat30cf1ee105ac911f37cf1b9d547888acc6953c01beforeperformance. ArchivedAugustlate-spreadprobabilities,originalmanualtwo-sideprices,declaredoutcomeprovenance;nooriginalfitexecutioncertificateornewrelease.
Whole1075decisiverecords/963keysfrom2021/2022/2024;1123distinct−30ambiguousinput−15pushes−2ambiguousprices−1Memphisdateconflict. Nochange. Thisrun2024only386records/358keys;stored_original_scores159/149onweeks10/11/12,other227/209on13/14/15/90/91/92. Alloriginaltiers/keys/probabilities/prices/outcomesretained;omissionsareexplicitcounterfactualdiagnostics,notpermanentexclusions. No new source-derivedprobabilities/outcome repairs.
BaselineJSON evidence/year_provenance_20261231_0200.json frome8485662cebf42363acb7a9f80079f530cea5193;2024originalBrierdelta−.000200742625/logloss−.000387773872;other−.005423348435/−.010861225898. Groupcountsandpointvaluesreconcilewithin1e-12beforeLOO. CoverageJSONweek_provenance_coverage_20261231_0300.jsonhas0commonstrata,so nosource-matched comparison.
## Method and assumptions
ForEACHgroup,omitEACHstoredweekexactlyonce:3original+6other=9scenarios. Removeallrecordsofeachoriginalkeytogether;forecastvariantsstaytogether. Scorefixedarchiveddecisiveprobabilitiesversusmatchingoriginalmanualtwo-side no-vigmarket. AverageBrier/loglosswithinkey,thenkeys equally. Retaineddenominatorchangesexplicitlyreported. No favorableomissionselected,norefitting/calibration/gatechange,nobootstrapwithonly3/6weekgroups. All90/91/92labelsretainedwithoutcalendarcertification.
Rangesareninescenariopoint-estimates,NOTconfidenceintervalsorprobabilitiesofsuperiority. Manyoverlappingretainedsamples;scenarioresultsnotindependentvalidationreplicates. Unmeasuredweek/line/source/seasonselectionandoriginaltrainingoverlapremain.
## Allnine newresults
Positive model−marketdifferencefavorsmarket;negativefavorsarchivedmodel.
|Group /omittedstoredweek|Droppedrecords/keys|Retainedrecords/keys|Brierdelta|Loglossdelta|
|---|---:|---:|---:|---:|
|Original /10|61/52|98/97|−.001814573|−.003645634|
|Original /11|47/47|112/102|+.000229248|+.000513212|
|Original /12|51/50|108/99|+.000937464|+.001875983|
|Other /13|37/36|190/173|−.004745343|−.009491786|
|Other /14|65/60|162/149|−.005289177|−.010572990|
|Other /15|77/65|150/144|−.006223031|−.012508647|
|Other /90|9/9|218/200|−.004742451|−.009492937|
|Other /91|5/5|222/204|−.005600356|−.011216059|
|Other /92|34/34|193/175|−.006121647|−.012254960|

OriginalBrierrange−.001814573to+.000937464versusbaseline−.000200743;logloss−.003645634to+.001875983versus−.000387774. Omitting11or12reversessignforbothmetrics(2of3perturbations,notapvalueorprobability).
OtherBrierrange−.006223031to−.004742451versusbaseline−.005423348;logloss−.012508647to−.009491786versus−.010861226.0of6signreversals. Thisestablishessignstabilityonlyunderthesesingle-weekomissions,notsuperiorityorrobustgeneralization. Prior2024otherkeybootstrap95%[-.010892041,+.000046282]stillincludes0;notrerun.
Priororiginalkeybootstrap95%[-.007403403,+.007182433]includes0. NewLOOresultsreinforcetheoriginalnearzeroestimate'sweek-compositionsensitivity. Theycannotseparatesourceprovenancefromtime;groupsoccupydisjointweeks.
Allninecountsconserveoriginalgrouprows/keysandretainedgroupsremainnonempty. Fullcohortpaired/key/weekbootstrapswerenotrepeated;0fits/0bootstrapdraws. NewCIandcausalsourceeffectmetricsunavailablebydesign.
## Historical originalsource leads and gaps
Personal-contextsearchreturned:
- originalbetting_2023.csvmetadata,created/modified2026-09-11T06:14:55Z,headerindex/game_id/season/week/spread/total/odds_source;notanexecutionreceipt.
- Sep11 17:43:32priorassistantclaim6888-rowmaster/9102023rows/911game-IDmatchesandNCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csv. Unverifiedclaim,newlead;notadoptedasauthoritativecleanororiginalfeaturemembership.
- Sep11 03:46:09manufactured-controlsummarydescribes552uniquegamesandconvention90conferencechampionship/91CFP/92non-CFPbowls. Thisislatercontrol-workflowtext,notbyteverifiedAugustoriginallegacyweekdictionary. Do notsilentlyupgradecalendarsemantics.
OriginalAug30runtime/calibrator/fitindexesandindependentclocksnotrecovered. Reconstructedmarketpricesandlaterauthoritysummariesarenotoriginalobservedmanualquotesorexecutedtrainingproof. IrrelevantNFL/privatewageringresultsexcluded.
## Decemberbaselineandtemporalboundaries
P6NCAAFB_JOINT_ANALOG_P6_20261219_V1/P7NCAAFB_P7_JOINT_TILT_20261219_V1frozen34games/204sidesDec21,2026–Jan3,2027:15admitted/18pending/1quarantine. DeclaredfeatureDec15 22:18:26UTC/manualquotesDec20 03:41:49UTC/P7score04:48:28.347240/seal04:48:29.002828UTC.
ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220forward31games:15evaluated/15pending/1quarantine,ownDec20 13:45:26UTCquote/freeze17:56:59.454892/seal17:56:59.870634UTC. Samephysicalgames,notadditive. ArchivedfinalobservationDec28 13:30:04.819344UTC;scheduledstartsnotobservations. Independentfeature/training/quote/forecastpossessionunverified.
PriorP7n15BrierML.232783/spread.315068/total.263379versusmarket.193370/.246898/.249296;allpairedP7−market/P6intervalsspan0. ActiveBrier.226526vsownmarket.192701,delta+.033825[-.021633,+.085822]. NoDecemberanalysisrerun/newadmissionhere.
## Tests,artifacts and evidenceclasses
5newmethods pass:allnineomissionsretained,drop/retaincountconservation,baselineconflictrejection,single-weekemptyretentionguard,andindependentkey-lossoracle/signchanges. Earlier30notrerun;35uniquetonight. Hashandbaselinepointchecksalsopass,notadditionalmethods.
Code scripts/research/ncaafb_provenance_week_stability.py ;tests tests/test_ncaafb_provenance_week_stability.py ;JSON evidence/provenance_week_stability_20261231_0400.json. ReproducewithfrozenCSVandpreviousyearprovenanceJSON;researchhelpergroups/meansarenotmodeltrainingcode.
Retrospectivediagnosticandsyntheticguardrailchecksremainseparate. Untouchedheldout/prospectiveadvantage,newreturn/cashP&Lunavailable. Nomodeldataimportclaim,noprobabilityfilling,modelchanges,promotion,wagers,privateaccountpublication,tiers/eligibility/sizing/betsheet-authoritychanges.Manual linesonly.
## Full B1–B8 and exact nexttask
| Area | Status | Remaining work |
| --- | --- | --- |
| B1 · Segmentation | Partial | Compare season stages, neutral sites and FBS/FCS. Resolve Texas–Wake and BYU–Georgia IDs. |
| B2 · Spread | Partial | Frozen paired comparison and original-week sensitivity complete; full-cohort descriptive intervals include zero. New outcome-tier sensitivity shows differing source/season composition; further validation remains open. Within-year provenance check complete; stored-week overlap is zero, so matched-week contrast is unavailable. Independent within-group stability, original fit/calibrator receipts, chronology and tiers remain open. |
| B3 · Moneyline | Partial | Check price ranges, consistency and tiers. Keep Active at its own prices. |
| B4 · Totals | Partial | Check over/under, projected totals, line ranges, tiers and calibration. |
| B5 · Validation | Partial | Historical score evidence covers 1,938 forecasts across distinct tiers. October primary/sensitivity membership is bound; August fit indexes and independent timing remain open. Memphis date conflict remains. |
| B6 · Portfolio and sizing | Pending | Evaluate portfolio risk and sizing once evidence supports it. |
| B7 · Promotion and release | Pending | Keep frozen models in place pending validation and approval. |
| B8 · Probability and eligibility | Partial | Expand coverage from supported sources. Keep eligibility separate and leave unknown probabilities blank. |
N30-2boundedsubtaskscomplete,originalbroaderresearchstillPartial. ExistingoriginalAugproducer/calibrator/indexes/runtime,415P7year2023tuples,manualwriter,3P6runtimeidentities,Activefit/independentclocks,Parquet/repairreceipt,Nov2variants,Week11bundle/provider-IDcrosswalksremain. No userinputneeded.
NEXTN30-1c:followthenewSept11footballfileleadsbetting_2023.csvandNCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csvthroughsavedoriginals/connectedLibrary;verifyfilebytes/version/date,rawversusderivedfieldsandanyexecution/importreceiptbeforemembershipclaims. Inspectmanufactured-controlweekconventionasaseparatelaterdefinition,notoriginallegacydictionary. Do notrefit,import,overwriteauthoritativehistoricaldataoradoptreconstructedpricesasobservedmanualquotes. Independentlynew-onlyDecemberpointercheckandprepareonce-counted06:00close;donotreplaycompletedexperiments.
LastcompletedDec29summary9slots/39testsandpreviouscloselinkretainedon[Current plan and progress](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade);update/readbackafterpublication.

