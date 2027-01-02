# Tonight’s analysis plan — midnight January1, night20261231
January1,2027 00:00America/Chicago;night remains20261231 aftermidnight. Same N31-01–05openingplan da5aaa05bf35d9089d1789f5a17c7772b2a9b908, no amendment. Resume verified11PMcheckpointd13afbb47afedb89d259dc927ab21d96bb6783a6/PLAN_B0edc726a42f026d4121e05cf0b6d779552083ef9. [Bounded plan recorded before analysis](https://github.com/jbergmann56/sports-betting/blob/8fdc075277dd51bf0d6131be66ea085d28968ac5/docs/research/nba/night-20261231/PLAN_0000.md).
1.N31-01refreshapprovedmetadata/newDec31qualification.
2.N31-02highestunfinishedsafegate:selectedrun's recorded execution/source-release metadata.
3.N31-03original/source/provider/historyfeaturesavailability/fullcaptureearliestordering/currentreports/independentcommonmetadata/binding/PRIVATEeligiblepre-outcomelock BEFOREuniquefinals.
4.N31-04oneboundednewprovenancecheck;no completedrow/static/cohort/suite replay.
5.N31-05substantivereport/PR/Pagecheckpoints;6AMclosepending.
Objective/hypothesis: does recorded run metadata supply exact source identities linking archived execution to frozen releases? Scientifichypothesis unchanged frozenR3lowerchronologicalpairedOOSlossvsR4withcalibration/stabilityseparate. Baseline at11PMactualrowarithmetic48/48 and48rawflagagreement complete, actualexecutionbindingunverified. R3NBA_AUTHORITATIVE_R3_20261029/R4NBA_PREVIOUS_PRODUCTION_R4_20261030/V3NBA_V3_FULL_MARKET_20261122/PlanA unchanged.
Expecteddeliverables: pinnedmetadata/source-reference summary, reproduciblechecker/controls, report/decision/PR/Page. Completedrecordedcommitlinkage below;remaining actualexecutedlocalbytes,originalfitselectionnested,historicalavailability/fulladmission.

## Eligible sources, coverage and method
Threecompleteapprovedrootlistings/nocursors completedby00:02:57Central unchanged15backups/latestdb_backup_20261231T130504Z;26NBAdatefolders/latest2026-12-31;135captures132dated/latest20261231T130424Z_647b19. NewDec31model/filecontents remainunqualified;noexcludednonmodel/nondatebodies/globalabsence/capturefailureclaim. Old57LIVE/zerotargetcoverageCARRIEDNOTrescanned.
Cache existence checked FIRST absent. Restoredexactoldmodelbackup72986524bytes/SHA b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810 ->541032448snapshotbytes/SHA ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c. Freshpinsmatched; recoverynotnewscience. Futurecache/pincheckfirst,nosurvivalassumption.
Selectedrun NBA_LIVE_20261229T130617Z_2026-12-29. SQL SELECTinput_cutoff_utc,created_utc,environment_json,scorer_json FROMmd_model_runs WHERErun_id=?ANDsport=NBA ANDrun_kind=LIVE. One row;immutable/query_only/before-afterSHA. Rawenvironment/pipelinevalueskeptprivate;publicsafe keynames/commithash/checkflags only.
[Exactresearchchecker](https://github.com/jbergmann56/sports-betting/blob/cf3e4152ffa2f21a6c863a3c3ac56abf88cb1c82/scripts/research/nba_recorded_execution_linkage.py);[saferesult](https://github.com/jbergmann56/sports-betting/blob/3df39b49fd21906ab7ea4666e5db723099987dfb/docs/research/nba/night-20261231/RESULT_0000.json).
Sourcebody/queryscope isselectedmodelmetadata only: no sourceBLOB/history/outcome/score/final/account/context tables, no modelscoring/fitting. Actualrow/staticconventiontestsCARRIEDNOTreplayed.

## New findings and controls
| Evidence | New finding |
|---|---|
|SelectedNBA LIVE metadata rows|1|
|Environment keys|python,platform,numpy,scipy,pandas (5)|
|Scorer keys|pipeline,code_commit,source_kind,production_authority (4)|
|Recorded code_commit|a49a4a255f3df1a775e8b55cc466081980d8decd|
|GitHub resolution|Exactcommit exists inauthoritativerepository|
|Scorer files at recordedcommit matchingfrozenpins|2/2|
|Direct64hexscorerfiledigest leaves inselectedscorerJSON|0|
|Dirty/worktree/diff-named fields inselectedscorerJSON|0|
|Recordedproduction_authority|false;metadataflagonly,notpolicychange|
|Negativecontrols rejected|3/3|
|Admissions/grades/untouched|0/0/0|

The metadata's [exact recordedcommit](https://github.com/jbergmann56/sports-betting/commit/a49a4a255f3df1a775e8b55cc466081980d8decd) resolves;GitHubcommittertimestamp2026-12-29T04:23:11Z precedesrecordedinputcutoff13:05:23Z. This isrecorded chronology,notindependentarchivaltime/newtrustedtimerule.
Atthatrecordedcommit:
- R3scoring_core.pySHA d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e.
- R4scoring_core.pySHA 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864.
Bothmatchpreviouslyverifiedreleasepins. Theseare sourcefilelinks underthisactualrecordedcommit, notnew executions ofscorers/releaseaudit.
A targetednba_runtime.pyread atthesameref findsanR4adapterquote-helperimport; complete scoringrouting/localexecution notverified. Do not treatquote-helperimportasproofofR3/R4execution.
PrivateprojectionSHA **b0d093fce714edd70ea3841e44ab32892e79349e2558914251395575e454fa59**. Threecontrolsrejectdifferentrecordedcommit,changedscorerbytes,andwrongactualsnapshotfingerprint. SnapshotguardexercisedbeforeDBread;no databasewrites. Definitivechecks countonce.
**Decision:** one recordedcommit-to-repositorysource linkage verified. SelectedJSONdoesnotcontain directscorerfiledigests/dirty-tree fields underthescannedkeys;thisisnotsystemwideabsence. code_commit can identifyrepositoryrevisionwithoutattestingcleanworkingtree, importedlocalbytes, functionexecution, originalfitting or historicalfeatureavailability. Full executionauthentication remainsopen.

## Carried actual-data chronology and populations
FirstDec29run8pairedidentities,feature8rows/model36columns28features;48signedrowchecks/48pairedrawflagsverified11PM. Two3-in-4differencesbothhome1away0/R3−1/R4+1 nowexplained bydeclaredandactualrowconventions. Norerun/correction/commonmetadataPASS.
History10706rows2018-10-16–Dec28carried,notqueried. Recordedquote/inputcutoffDec29T13:05:23UTC;requested13:06:15.630986/received13:06:15.856084/modelstart13:06:17.043796;R4freeze13:06:24.088633/R3freeze13:06:30.339230;forecastsregistered13:06:41.039451/index13:06:41.076169/runinsertion13:06:41.077172. Registration/recordedclocksnotuntouchedorindependenttimeproof.

## Earlier model evidence — carried, unchanged and unpooled

| Separate prior population | N | R3 margin MAE | R4 margin MAE | R3−R4 |
|---|---:|---:|---:|---:|
|2024/25 historical reconstruction|1319|11.066108|11.315867|−0.249760|
|2025/26 historical reconstruction|1313|11.409894|11.562710|−0.152816|
|Dec15–27 retrospective snapshot|89|11.36755|11.42438|−0.05683|
|Dec28 feed supplement|4|6.316422|7.332196|−1.015774|

These numbers are carried from the verified4AMreport, not recomputed. Historical original execution/timing limits remain; none certified untouched. N89recorded week interval[−0.535,+0.487]includes zero. N4one date/week has no reliable clustered interval/winner. N89R3/R4 Brier0.233087/0.233746; logloss0.655734/0.656434; ECE10.74/8.69percentage points; totalMAE13.45257both. N4Brier0.135244/0.167641; logloss0.441989/0.516976; ECE34.23/16.22pp; totalMAE16.527105/RMSE18.031392both. Lower R3margin errors do not establish superior calibration, profitability or promotion.

**2,632historical pairs remain separate;158retrospective unique captures=65+89+4 in three UNPOOLED cohorts;0certified untouched. Change this run:0new admissions,0grades,0final queries,0new model metrics/formal completions.** Original Dec28snapshot still89grades/fourfinals absent; supplement four already counted once; originalESPNfinalbodies/eventIDs unavailable. New MAE/calibration/error intervals/ROI/Kelly/actual cash P&L unavailable. Prior paper three portfolio views are one shared contract/one game, hypothetical100risk/95.24return each, not cash and never summed.









## Full status, blockers and next task
N31-01rootrefreshcomplete/newDec31qualificationpending. N31-02recordedsourcecommitlinkagesubstepverified;actualexecutedbytes/originalfitselectionnested/historicaltimingopen. N31-03partialsourceprep/noadmission;N31-04boundedprovenanceiterationcomplete;N31-05report/PR/Pageupkeepcomplete/6AMpending.
All39formalstatusesunchanged0complete/1inprogress/7partial/31pending:MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09/FEAT-02–11/EXT-01–10/SIZE-01–09pending.REC-01technicalcompletenotMOD-06completion.
Nextinspectregisteredpipeline/archivedexecutionprovenanceforactualexecutedfileidentities/workingtree or executionreceipts. IndependentlyqualifynewDec31metadata/earliestcandidateinputswithoutoutcomes. Commonfixedmetadata/historyfeatureavailability/fullcaptureearliestordering/currentfullflowidentitiesincludingchangednormalizer/sourceproviderregistrationreports/binding/PRIVATEfullyeligiblepre-outcomelock BEFORE uniqueadmittedfinals remainrequired.
PreserveClippers@Pacersblockedidentity/earlyDec30missingcaptureandhistory,nolaterfallback/overwritingearliestfailures/backdate/newtrustedtimerule/permanentlockfortechnicalmissing. Fourregisteredruns14identityearliestscopeisnotfullcaptureuniverse. LastG15signedoutcarried/no newauthprobe/unreadNBA Model/NBA Data Clean notabsence. No newuserinputrequiredfornextboundedsourcecheck.
No newmodelmetrics/cash/grades/admissions/untouched;2632historicalseparate158retrospective65+89+4UNPOOLED unchanged. Frozenreleases/PlanA/no-refit/no-promotion/registry/runtime/capture/tier/sizing/thresholdrestrictionspreserved;writesonlydocs/research/scripts/researchonresearch/nba-oos-metadata-20261208,draftPR60unmerged/rawprivateoutsideGit/standingfullsubstantivereportingpreserved.
Opening/11PM/midnightresearchcheckpoints countonceeach;futureN31slots/6AMpending. SamePageupdated/readbackbothheadings/latestJan1midnightnight20261231/all39rows/165protectedblocks/useredits/manualnotes/lastcompletednight20261230nineofnine/older2AMgap preserved. Manualworkfillsnoslots.
