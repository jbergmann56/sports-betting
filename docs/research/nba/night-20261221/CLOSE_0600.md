# 06:00 close — night beginning December21, 2026

Recorded December22 at05:59 America/Chicago for the06:00 closing slot. NightID20261221; opening PLAN unchanged across midnight. Resume verifiedc8f80c74dcf077f8ff728ae8e178fcd2c583c46e. Closing protocol21a38d340289ec1084e7531a837de58efd1ee9bc committed before reconciliation. Existing research/nba-oos-metadata-20261208,draftPR60; no merge.

## Closing objective, method and validation

N21-05 reconciles the opening priorities against exact GitHub checkpoints/JSON, source/selection hashes, chronology caveats, metric comparisons and unique-game accounting. No new data cohort or model fit.109cross-artifact consistency checks passed, deterministic repeat passed,3negative evidence-drift checks passed. All8prior checkpoint heads have2completed successfulCIchecks each,16/16total. Their exact heads andcheckrecords are in RECONCILIATION_0600.json. Eight preceding slots plus this verified closing artifact give9slot records. No failed,missing or unverified prior slot identified from repository evidence. This verifies recorded work, not unrecorded background activity.

The pre-close night diff9c42b1fd8d08206e6c1211094c18617db7c6ad48..c8f80c74dcf077f8ff728ae8e178fcd2c583c46e has32commits/32changedfiles,allonlydocs/research orscripts/research. Final diff andclosing-headCIare checked after publication, with live status reported separately. Prior pendingCIstates have resolvedsuccessfully. Canonicalall-run reporting policy blob730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40 verifiedunchanged.

Closing function scripts/research/nba_night_20261221_reconcile.py SHA256890017d14ecf6dfd19fea1e3e2dab3cc07b4073b787d9984afe218a008d90216, commitbd4b162262a7f740708d072d577f5d974b07bb86.
RECONCILIATION_0600.json SHA256f897802e3b5500852953b0cd8bba2f4406f90b33eb91c8db60e2c4ed129e4b71, commitbdbc3354495f1d6d5fde32cfafdfb6627ccb7657.
Research-only decision docs/research/decisions/2026-12-22-nba-dec14-retrospective-research-only.md, commit0f6eb1c7ef858e89d80569deb3d56c70e168bfe0.

Reproduction calls validate(inputs) from closing function. inputs contains exact rawUTF8eightJSONartifacts named in PINS, eightcheckpointtexts keyed2200,2300,0000,0100,0200,0300,0400,0500, originalPLANtext,canonicalpolicyblob andeightCIhead/checkobjects. Output preserves artifact/plan/checkpointSHA256 andCIevidence. Rebuild inputs from immutable preclosehead; serialize output sort_keys=True,indent=2,finalnewline. The function reads public evidence only and performs no runtime/account/DBoperation.

## Sources, population and chronology

December14 cohort was fixed before outcomes:11unique games,22model-gamepairs,33forecastrowspermodel,66structuralforecastvalues,616distinctfeatures. No outcomeexclusions oraliasexceptions. Originalrun20261214T130253Z/slates/2026-12-14,Drivefolder1E2YcfFVuXstr0TtVoJdiezZRfmxT7T6f. Sourcefingerprints andIDs retained inDEC14_SOURCE_2200.json SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95.

Originalhistory10594games2018-10-16–2026-12-13,teams23–26current-seasonpriorgames. Quote snapshot2026-12-14T13:02:37Z,rawreceived13:02:51.162801Z,runstart13:02:53.764276Z,R4frozen13:02:58.077092Z,R3frozen13:03:02.249628Z,beforeall11starts. All66selectedquotes linked. Staleattempt0001excluded; selectedattempt0002CDNAge12seconds. Sixout-of-slateDecember18quoterows excluded without outcomes. Runfinish=start remains a clock-authentication limitation.

ProtectedNBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122;V3not evaluated. Shared coefficientSHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. OriginalR3correctionmasterSHA2562b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a matched8909historykeys andchanged82rows in memory, originalsemantics only. R3recordedSCORED_UNCERTIFIED,wrapperUNVALIDATED_GENERALIZED_WRAPPER.

OriginalDecember15private modelsnapshotSHA2560e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f,DrivecompressedID1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP. RetainedESPNresponseSHA2565c5ba953bcf67df83c39ccd58d854844c045a874b6b39325a946963b794e65f5,261318bytes,retrieved2026-12-15T13:00:02.989573Z,requestedDecember14. All11finals exactnames/IDs/scores/startdate/source reconciled. No accountfileopened.

## Numerical model comparison

Equal-weight paired retrospective scoring. PrimarymarginMAE;secondaryRMSE,bias,totals andstructuralMLBrier/logloss,natural logswithoutclipping. Bias=predictionminusactual. No fittedadjustment.

| Metric,n11 | R3 | R4 | R3minusR4 |
|---|---|---|---|
|MarginMAE|10.745265535|10.856089238|-0.110823703|
|MarginRMSE|13.748373590|13.871781465|-0.123407875|
|Marginbias|-5.723024679|-5.400989162|-0.322035517|
|TotalMAE|14.779929744|14.779929744|0|
|TotalRMSE|19.248681713|19.248681713|0|
|Totalbias|-7.904803202|-7.904803202|0|
|MLBrier|0.196603472|0.224207528|-0.027604057|
|MLlogloss|0.577353494|0.634897834|-0.057544340|

Neutral0margincontrolMAE12.545454545,RMSE16.056717654;0.5MLcontrolBrier0.25,logloss0.693147181. R4haslowerindividualabsolutemarginerror7games,R3four. FullR3aggregateadvantage iscomposition-sensitive.

All11leave-one-game-outsubsetsofn10:marginMAER3minusR4range-0.518726905to+0.267208364,8R3lower/3R4lower;RMSErange-0.601696352to+0.245829940,9/2. Brier-0.032628868to-0.017738436andlogloss-0.070371695to-0.034825843,R3lower11/11both. No ties. Totalsidenticalforallgames/subsets. No singledeletedgame explainsMLranking,butthisdoesnotestablishcrossdatestability.

Earlierseparatecohortsunchanged:November22–23n17R3/R4marginMAE7.843268/8.328054,RMSE11.076992/10.419073,Brier0.231197/0.214647,logloss0.644948/0.609856. December8–13n28marginMAE13.583007/13.631843,RMSE16.898746/16.891659,Brier0.272226/0.272618,logloss0.755830/0.754517. No pooledmetriccomputed.

## Overnight summary — reconcile original plan item by item

N21-01COMPLETEasboundedsourcegate.22:00verified11originalpairedcandidates,66linkedquotes,priorhistoryandrecordedpregameorder. Independentclock/finalfitconditionsstillopen.
N21-02COMPLETEfor11games.23:00reproduced66/66forecasts,0medianimputations;00:00reproduced616/616featuresexactly. OmittingoriginalR3overlayfails11Elofeatures;originaloverlayresolvesall.
N21-03COMPLETEforretrospectivediagnostics.01:00recovered11/11officialfinalswithoriginalreceipt;02:00computedpairedmetrics;03:00completed11game-deletiontests. R3MLlossadvantage survivesall11deletions;smallmarginadvantagereversesundersomeomissions. Researchonly.
N21-04BOUNDEDAUDITSCOMPLETE,CONDITIONSUNRESOLVED.04:00bridge47rowsstill14exactscore/metadataagreements,33missingkeys,0providerreceiptverified. All14matchingrowslackteamIDs;canonicalsettlementJSONsourcefilenamesare not rawproviderresponses. OneClippersnamevariantunadmitted. Targetedarchive/Drivefilenamesearchfound0matchingreceiptartifacts,limitedsearchonly.
05:00retainedarchive5runs443predictionrows36gamecaptures→17uniqueNovembergamesafter19repeats;native10gamemirroradds0. Bothteams14–18priorgames,34team-gameobservationsall11+,0realzero-day/first10candidates. No20/25transitioncoverage. Trainingreference/syntheticrowsnotcountedassavedforecasts.
N21-05COMPLETE.06:00cross-artifactreconciliationpassed109checksand3driftrejections;allprior16CIchecksnowpassed;9slotsrecordedincludingthisclose. No missingorfailedpriorrunidentified. Final-headCIstateisverifiedafterpublication,notassumed.

Countonce:nightadded11retrospectivelyevaluatedidentities,66reproducedforecasts,616distinctreproducedfeatures. Itdidnotdiscover11newcandidateidentities. Acrosspreviousdisjointcohorts56retrospectivegames,336forecasts,3136features. Bridge47historicalinputs,443market/modelrows,10mirroredcaptures,overlappinghistoriesand11deletionsubsetsarenotadditionalforecastgames. Noformaltaskcompletedsolelybythesesubgates.

Importantfinding:December14supportsR3lowerMLlosseswithsingle-game-deletionstability,butmarginrankingfragileandearliercohortsdisagree. Decisionretainresearchonly,nochallengerpromotion.

Limitations:single-date11games,selectedretainedcaptures,earliercohortdatevariation,unresolvedoriginalfinalfit/selection,clock/inputavailabilityandbasebridgeprovenance. CertifieduntouchedOOS0. RawstructuralBrier/loglossarenotcalibrationcertification. Confidenceintervals,significance,fittedcalibration,prospectivevalidation,simulatedreturns,portfolio/KellyandactualcashP&Lunavailable/notcomputed. No userinputneededcurrently.

FullformalPlanB MOD-01inprogress;FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending.39tasks,0newformalcompletions. Carryforwardexactblockers finalfit/selectionrecord,33bridgeexactkeygapsplusoriginalproviderreceiptsmissingforall47inspectedbridgeinputs,historicalinput/clockauthentication,realzero-day/first10forecasts.

Nextpriorityinspectmodel-onlysavedmodeldata run/inputmetadataforearlierforecastdatesandrecoverexactpoint-in-timehistories/releases/receiptsifpresent. Bridgefollowuprequiresindependentoriginalreceipts;nohistoryrepairorcurrentretrievalsubstitution. Independenteligibleworkremains,sothisnightcloseisnotcompletionofthewholeworkstream.

ProtectedR3/R4/V3,PlanAscoring,roles,tiers,sizingandauthorizationunchanged. No merge. Publicchangesonlydocs/researchandscripts/research,raw/private/accountdataoutsideGit.
