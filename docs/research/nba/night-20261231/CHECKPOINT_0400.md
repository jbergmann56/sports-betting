# Tonight’s analysis plan — January1 4AM, night20261231
Scheduled2027-01-01 04:00 America/Chicago; same N31-01–05 openingplan acrossmidnight, no amendment. Resume3AMcheckpointd6c5395fc27e4b3808eb95cc57a72814070fab84/PLAN_Be51a7b3ce89ff04ef02ceae6b53bab00a1d30f83. [Plan recorded before analysis](https://github.com/jbergmann56/sports-betting/blob/ae9e263d67c23338d09d88e443ae41071534b815/docs/research/nba/night-20261231/PLAN_0400.md).
1.N31-01 complete scoped source metadata refresh.
2.N31-02 original execution gate open; no repeated completed manifest/staticpath/row work.
3.N31-03 authenticate new Dec31 model snapshot and query only scoped Dec31NBA LIVE source registration metadata.
4.N31-04 one bounded reproducible new-input iteration; immutable/query_only/beforeafterSHA/wrongpincontrol.
5.N31-05 safe result/report/code/PLAN_B/PR/Page readback;6AMclosepending.

Objective/hypothesis: the changed Dec31backup contains retrievable target source metadata beyond the previous fourDec29–30runs. Baseline3AMprovider/producer metadata agreed but local bytes and contained run population were unknown. Scientific hypothesis unchanged:frozenR3lowerchronologicalpairedOOslossvsbaselineR4,calibration/stabilityseparate. This run is source preparation, not OOS model validation.
FrozenR3NBA_AUTHORITATIVE_R3_20261029/R4NBA_PREVIOUS_PRODUCTION_R4_20261030/separateV3NBA_V3_FULL_MARKET_20261122/PlanA/no-refit/no-promotion unchanged.

## Exact source scope, inclusion and methods
Gambling/db_backups/db_backup_20261231T130504Z/gambling.sqlite.xz providerfileID1YltkYCnHEO5GW7MXSLf8HIJTTOhrrsLH. Cacheexistence checked first at/tmp/nba_n31_snapshot/gambling.sqlite and compressedadjacent:absent. DownloadedONLYmodelbackup,notaccounts. Verified actual compressed74,227,212bytes/SHA256e52b844c5087840b1417ec2c947280b8fe644f608b4fd0c1011b92efc5493b2e and restored557,715,456bytes/SHA2561af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56 against3AMprovider/manifest pins. Bothmatch. Newprivatecache/tmp/nba_n31_snapshot/gambling.sqlite mode400,folder700;futureexistence/freshpincheckbefore reuse,no survivalassumption. This authenticates snapshot bytes, not original model execution or untouched data.
SQLite mode=ro&immutable=1/query_only;before/afterlocalSHA matched. Metadata query restricted sportNBA/run_kindLIVE/runIDprefixNBA_LIVE_20261231; source paths seven core modelpaths plus inputs/nba_history_through_*.csv. md_model_runs selectedrun_id/input_cutoff_utc/created_utc;md_run_inputs/md_source_files metadata joined;md_source_file_chunks count/min/max/sum(length(data)) only. Zero sourcechunkBLOBs materialized/rehashed;no predictions/Result/historyscores/finals/account/context queries. PreviousDec29–30runs notqueried;no oldsource/cohort/suite replay.
[ExactGitHubinspector](https://github.com/jbergmann56/sports-betting/blob/a740ad54d353e414437fdf508d35726eda038d66/scripts/research/nba_dec31_registration_inventory.py) SHA256ab07ef28db8b1931ddcbbec17043e3f845b7a8dec18a609722826fb7f0844069 readback/executed. Newinput/newDec31query adapts priorread-only inventory without repeatingoldruns. Actualpositive andwrongactualsnapshotpin rejection passed. No fullSQLiteintegritycheck claimed;producerintegrityok remainsdeclaration.
Fresh3approvedrootlistings completed04:05:26Central,complete/no cursors:15backups/latestdb_backup_20261231T130504Z;26NBA datefolders/latest2026-12-31;135captures132dated/latest20261231T130424Z_647b19,unchanged. Nonmodel/nondatebodies excluded;no globalabsence/capturefailure/deletioninference. Old57LIVE/zero-targetbodycoverage carried NOTrescanned.

## New numerical results and chronology
Population **one newly queried Dec31NBA LIVE run**, not onegame:
NBA_LIVE_20261231T130427Z_2026-12-31.
Recorded input cutoff **Dec31T13:03:40UTC**, inserted **13:04:45.512740UTC**. R4forecastregistration13:04:45.477256/R3registration13:04:45.478430/index13:04:45.512740. Recordedclocks only; actual feature/quote event clocks/pregame availability/frozen modelstart/freezes not inspected in this iteration.

| Source path | Registered bytes | Chunks | Metadata consistent |
|---|---:|---:|---|
|features_r3.csv|3,433|1|yes|
|features_r4.csv|3,469|1|yes|
|forecasts.csv|12,640|1|yes|
|forecasts_r3.csv|12,220|1|yes|
|inputs/capture_quotes.csv|13,172|1|yes|
|inputs/nba_history_through_2026-12-30.csv|1,735,512|2|yes|
|manifest.json|8,988|1|yes|
|run_archive.json|7,344|1|yes|

**8/8 source records,8/8consistentchunkmetadata,8selected-firstprovenance labels,9chunks.** Each recorded provenance equals selectedrun/path; labelagreement is not originalsource authentication. Fullpins/registrations in[safe result](https://github.com/jbergmann56/sports-betting/blob/8fd3aa2c6299530042ff82f0e7f6a34f51ccb3c1/docs/research/nba/night-20261231/RESULT_0400.json).
NewmanifestSHA d38b336ef0840e052d64f6011a48f2fe1070550d5586f07ea91ff1001090b8d2; indexSHA cd3b731e7d3c97c0d13cfe625977080e721e467c52fde7d2448070b3265dee04; historySHA04c56ac8ed39ff67276edf25fdce1aac11a9648a026fca9e3d9764bf413250a8. These are DBdeclaredsourcepins, not reconstructed source hashes.
Historyfilename says throughDec30; actual dates/content/fullcoverage/feature availability UNKNOWN. No inference frompath into actualcoverage. Gamecount/uniqueidentities/pairedpredictions/earliestcapturemembership UNKNOWN until outcome-blindsourceinspection.8sources are not8games.
Comparedto3AM,new snapshot moves from metadataagreement to locallyverifiedcompressed/restoredbytes;sourcepopulation moves fromunknown to1scopedDec31run/8registeredreferences. Old fourDec29–30runs remain carried separate,no automaticnewgamecredit.
**0admissions/grades/untouched/modelmetrics/formalclosures/fullsourcePASS/binding.** Most importantfinding: authentic new snapshot supplies registered Dec31source references suitable for next byte-reconstruction step, not model validation/eligibility certification.

## Uncertainty and decision boundary
Originalfit/selection/nested execution,actualdefault-vs-callback/localexecutedbytes and historicalfeaturequoteavailability remain unverified. Currentfrozen-model conventions/row arithmetic/prior manifestvalues were not rerun. Independentcommonfixedstagefatigue/fullcaptureearliestordering/currentfullflowverifieridentitiesincludingchangedPENDINGnormalizer/reports/binding/PRIVATEfullyeligiblepre-outcomelock remain required BEFORE uniqueadmittedfinals. FixedDec29–Jan25/no-refitcriteria unchanged.
Newregistered cutoff is not independentarchivaltime/newtrustedtimerule. Do not treat sourcePASS/counts/producerlabels or sourcehash agreement alone as untouched membership or originalexecution.

## Earlier model comparisons — carried, unchanged and separate

| Prior population | N | R3 margin MAE | R4 margin MAE | R3−R4 |
|---|---:|---:|---:|---:|
|2024/25 historical reconstruction|1,319|11.066108|11.315867|−0.249760|
|2025/26 historical reconstruction|1,313|11.409894|11.562710|−0.152816|
|Dec15–27 retrospective snapshot|89|11.36755|11.42438|−0.05683|
|Dec28 feed supplement|4|6.316422|7.332196|−1.015774|

The first two sum to2,632 historical reconstructed pairs; they remain separate from158unique retrospective captures=65earlier+89snapshot+4supplement, three UNPOOLED cohorts. The65earlier cohort has no new metrics this run. **Zero certified untouched.** The originalDec28snapshot still contains89grades/fourfinals absent; the four supplementary games already counted once are not new grades here. OriginalESPNfinalbodies/eventIDs remain unavailable.

N89carried week interval for MAEdifference[−0.535,+0.487]includes zero. R3/R4 Brier0.233087/0.233746;logloss0.655734/0.656434;ECE10.74/8.69percentage points;totalMAE13.45257both. N4Brier0.135244/0.167641;logloss0.441989/0.516976;ECE34.23/16.22pp;totalMAE16.527105/RMSE18.031392both. N4one date/week supports no reliable clustered interval or winner. These are retrospective diagnostics, not newly executed OOS/prospective tests. LowerR3margin errors do not establish calibration superiority or profitability.

New MAE/RMSE/calibration/return/interval metrics are **unavailable** because no fully eligible admitted untouched outcomes were evaluated. ROI/Kelly/actual cash P&L unavailable. Prior paper endpoint has three portfolio views of ONE shared spread contract/ONEgame; each hypothetical100risk view returned95.24, not cash and never summed. This run has no outcome or actual-account evidence.




## Full status, blockers and exact next task
N31-01refreshcomplete/newbackupbytesverified;N31-02originalexecutionblocked;N31-03partialnewsource-registrationmetadata/noadmission;N31-04iterationcomplete;N31-05report/Pageupkeep/6AMpending.
All39formalstatusesunchanged0complete1inprogress7partial31pending:MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09/FEAT-02–11/EXT-01–10/SIZE-01–09pending.REC-01technicalcomplete notMOD-06completion.
Next: existence/freshSHAchecknewprivatecache;reconstruct/hashONLYeightnewDec31source references andcomparepinnedarchiveindex outcome-blind. Ifidentity/historycoverage needed,useDate/Away/Home/historydatefields only;noResult/historyscores/finals. Thenoriginalcopies/provider/receipt/registration/fullhistory/features/commonfixedmetadata/fullcaptureearliestordering/currentreports/binding/PRIVATEpreoutcomeeligibilitylock. Preserveearliestfailures/blockedClippers@Pacers/earlyDec30missingcapturehistory/olddecisions/receiptclocks/appendsemantics;no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock/blockedcountreset.
LastG15signedoutcarried/noauthprobe/unreadchatsnotabsence. No userinputneeded for nextsafe step. Overallresearchincomplete/independentworkavailable/nightlyenabled. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/no-refit/no-promotion/registry/runtime/capture/tier/sizing/thresholdrestrictions/standingninepartfullreportingpreserved.
SamePage https://chatgpt.com/space/page_ce91f1a00c408191a83dc87ab29c9f25 updated/readbackbothheadings/latestJan1 4AMnight20261231/all39rows/169protectedoriginalblocks/useredits/manualnotes/Lastcompletednight20261230nineofnine/oldernight20261228 2AMgappreserved.22/23/00/01/02/03/04 sevenverifiedresearchcheckpoints countonce;05/06pending/6AMclosepending. No manualchanges observed sinceinitialread. Repositorychecks pending finalhead;notmodelvalidation.
