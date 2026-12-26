# 23:00 checkpoint — night beginning December 21, 2026

Recorded December21 at23:02 America/Chicago; nightID20261221 continues across midnight. Resumed verified opening55031fc1ecd6648a95e6008ea9d8100f40750301. Existing PLAN.md unchanged. N21-02 parameter protocol committed before calculation atbea57ad36be2c12ce5a2c1f01df9a05eeb419a48. Existing draft PR60, research/nba-oos-metadata-20261208; no merge.

## Objective, hypothesis and baseline

Test whether independent frozen-parameter arithmetic on the saved December14 model-specific features reproduces all66 structural forecast values for the fixed11games. Baseline is original forecasts.csv/forecasts_r3.csv, not outcomes or Broad/V3 mapped probabilities. Use unchanged intercepts, standardized coefficients, scaler means/scales and median rules; stable logistic for structural home win probability. Predeclared absolute tolerance1e-9points for margin/total and1e-12probability forML.

The source population, capture choice and exclusions remain unchanged. Do not count three repeated market rows or feature-file forecast targets as additional games. Independent history-to-feature construction remains the next step.

## Exact sources and provenance

- DEC14_SOURCE_2200.json at openinghead, SHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95, fixes11candidate hashes and all original source pins.
- Original December14 run manifest SHA256355aaf03b6cbff599c7044fbbe8a179307338d8d4e782db9f54fe08d699e39a6; run20261214T130253Z,slate2026-12-14, producing commit32fcbd0a2783e46eb5bcb0baad3761b6e6581e00.
- Original Drive model files under Gambling/run_archive/daily/NBA/runs/2026-12-14/20261214T130253Z/slates/2026-12-14. R4forecastSHA753e84e3dc691c172debfbe668344f69300ebf90ed0e8640a63803f62f1307cd;R3forecast5a641ad60a404c3f9a51a1b18cdf929b11c5fb323def7e59e105b3d4c7b3a032;R3featuresc3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941;R4features2ca7d30b014232819aa6c8525f3597360e1b075d52240aa0b31bc711c5667b55.
- Original NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7version1,SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65. Read only platform/live_platform/frozen_r3/data/v27_coefficients.json and frozen_r4 equivalent; both SHA256df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771.
- Reused independently written research predict() from scripts/research/nba_november_parameter_replay.py at openinghead; SHA2565152760dc134be8d4b1c2e20c515270ae6d018fcede87fa9bf07f05fe6a1adf2. No archived scorer or fitting code executed.

Protected releases NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Only structural margin,total,home-win probability evaluated for correctness. V3 broad p_win, tier probabilities, EV and Kelly excluded.

## Population, cutoffs and methods

Exactly11pairedDecember14games,33original forecast market rows per model and11feature rows per model. Every candidate must match exactDate/Away/Home and the opening opaque-game manifest. For each model/game, all three saved market rows must contain one identical structural field value; corresponding feature-file forecast targets must agree. Then remove only the f_ column prefix and apply frozen arithmetic to11margin,11ML,18totalinputs,without editing values. Each feature row has28distinct inputs. Reject missing/nonfinite inputs, invalid scales and probabilities outside(0,1).

No new exclusions or capture reselection. The original72capture rows contain66offeredDecember14contracts andsixout-of-slateDecember18eventrows excluded atopening. Accepted sourceattempt20261214T130250Z_e18352:0002,rawbodySHA2560c24c7cde682c7474420fc86c2fc7bf8b8903aa7cc2098c22189cb4512d66227,CDNAge12. Snapshot2026-12-14T13:02:37+00:00;received13:02:51.162801+00:00;runstarted13:02:53.764276+00:00;R4Frozen_UTC13:02:58.077092+00:00,R3Frozen_UTC13:03:02.249628+00:00. All were locally recorded before eventstarts.
History10594rows,2018-10-16 through2026-12-13,priorcurrentseasonteamcounts23–26. Originalfinished_utc equalsstarted_utc and precedesFrozen_UTC; not independently authenticated completion. Hashes andlocaltimeorderingdo not proveoriginalfit/selectionorhistoricalavailability.

## New numerical findings

| Structural output | R3 passed | R3 max absolute residual | R4 passed | R4 max absolute residual |
| --- | ---: | ---: | ---: | ---: |
| Margin |11/11|1.7763568394002505e-15|11/11|1.3322676295501878e-15|
| Total |11/11|0|11/11|0|
| Structural home win probability |11/11|5.551115123125783e-17|11/11|1.1102230246251565e-16|

66/66parameter checks pass;0median imputations. Secondary saved-feature-target to originalforecast links pass66/66 with0difference. These are two checks on the same66outputs, not132independent forecasts or22realgames. No saved forecast changed.

Correctness coverage across the previously selected17November,28December8–13andcurrent11December14games is now336structuralvalues,56uniquegameidentities. This is not56evaluatedorcertifiedOOSgames: only the earlier17/28groups have verified performance results;December14outcomesremainunjoined in this iteration. No pooledmetric.

## Earlier predictive evidence, unchanged

| November17games, prior retrospective result | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |7.843268|8.328054|
| Margin RMSE |11.076992|10.419073|
| Total MAE |17.147402|17.147402|
| ML Brier |0.231197|0.214647|
| ML log loss |0.644948|0.609856|

R3MAElower0.484786,R4RMSElower0.657919andMLlosseslower. Allsingle-gamedeletionspreserverankings,butmarginrankingsvaryacrosstwodates. Neutral0marginMAE10.352941/RMSE12.314506;0.5MLBrier0.25/logloss0.693147. These are descriptive comparisons, not proof of calibration or superiority.

Earlier separateDecember28games remain unchanged: R3/R4marginMAE13.583007/13.631843,RMSE16.898746/16.891659,totalMAE14.621056both,Brier0.272226/0.272618,logloss0.755830/0.754517. Their59captures were reduced by31repeats, sixselectedruns,December8=2,December10=12,December11=1,December12=8,December13=5;28officialfinaljoins,0outcomeexclusions. Exactpins ../night-20261219/CANDIDATE_ADMISSION_0000.json;privateDBSHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d.

No December14MAE/RMSE/Brier/calibration/returnmetrics calculated. No new error/returnevaluationgames,certifieduntouchedOOS0. No interval/significance estimate,calibrationfit,EV/ROI,Kellyvalidation,prospectiveoractualcashP&L. Correctparameterarithmeticcannotcertifyhistory-to-featureconstruction,clocksoruntouchedholdoutstatus.

## Tests and reproduction

scripts/research/nba_dec14_parameter_replay.py ata0ab8e584a525688eef27bdab6f076fdc83c1175;
DEC14_PARAMETER_2300.json at3457d28801ebf101536d15137bde4b509edf6213.
ScriptSHA256955617cb016ae063ba8458b09351296d1b43c4e1807fad12ab949e190647a290;
aggregateSHA256ffc0b005ea4afbbb3bce5df9add7a9f459167e64135fe5f86e1113adbf458fdb.

From a checkout with the pinned researchhelper, import asmodulea;files{required_filename:originalbytes} contains exactlya.FILES; r=a.validate(files,exact_opening_source_manifest_bytes,original_coefficient_archive_bytes);serialize json.dumps(r,indent=2,sort_keys=True)+'\n'. Publiccode exposes no CLI/runner. No DB/account/outcome/network or originalscorer access in the researchfunction.

Tests passedfullrepeat,threeanalyticalfixtures(linear,median,logistic),nine negative rejections(alteredfeaturefile,alteredsourceaudit,alteredarchive,missingfeature,zeroscale,nonfinitefeature,probability0,1,NaN). All source pins and model-specific coveragecheckedbeforearithmetic. No full operationalparitysuite claimed.
OpeningheadCIResearchpathguardandVerifyrepositorycontractsbothpassed,freshverified. CurrentheadCIseparate/pendingpublication. All publicchangesresearchdocs/scripts;raw/private/accountdataoutsideGit. Existingcanonicaldetailedreportingpolicy preserved.

## Decision, blockers and full plan

Researchonly. N21-02 parameter-to-forecast substep complete for the fixed11games. Next: independently reconstruct616distinctfeatures(11games*2models*28)fromtheoriginalDecember13history,usingfrozenR3scoreoverlayandmodel-specificseason/EWMA/Elorest/fatigueconventions. Do notinferfeaturecorrectnessfromparameterparity.
N21-01boundedsource/receiptcheckcomplete;N21-02historyreconstructionnext;N21-03officialoutcomes/conditionaldiagnosticspending;N21-04namedprovenance/earlyseasonconditionpending;N21-05closepending06:00December22. Sameplanacrossmidnight;openingand23:00checkpointsrecorded.

Exactblockersremainoriginalfinalfit/selectionrecordtiedtofrozencoefficients,33of47November6–11bridgecorroborations,inputavailability/clockauthentication,representativerealzero-day/first10coverage. Savedcompletionfieldlimitationremains. No userfile-locationactionrequired.
Full39formalPlanBtasks:MOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. Frozenreleases,PlanAoperationalscoring,roles,tiers,sizingandauthorizationunchanged. No promotion ormerge.
