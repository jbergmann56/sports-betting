# Tonight’s analysis plan — January1 1AM, night20261231

January1,2027 01:00 America/Chicago. Same N31-01–05 openingplan da5aaa05bf35d9089d1789f5a17c7772b2a9b908 acrossmidnight; no amendment. Resume verifiedmidnightd83efc2244a7bb0d130f952168325c5c43c7fd9e/PLAN_Bdafe2772e20ba447ed6b5927b92a874cca9c2bab. [Plan recorded before analysis](https://github.com/jbergmann56/sports-betting/blob/6ee261a782da767271fcc0c95ac067fc32cf3e98/docs/research/nba/night-20261231/PLAN_0100.md).

1.N31-01 scoped root refresh/newDec31qualification.
2.N31-02 highest unfinished safe gate: declared producer/adapter execution and provenance path at the actual recorded commit.
3.N31-03 original/source/historyfeaturesavailability/full earliest ordering/current reports/independentcommonmetadata/binding/PRIVATEfullyeligiblepre-outcomelock BEFOREuniqueadmittedfinals.
4.N31-04 one bounded static-path check, no completed source/row/metadata/cohort/suite replay.
5.N31-05 substantive report/GitHub/PR/Page upkeep;6AMclose pending.

Objective/hypothesis: determine what execution identity checks and provenance the recorded producer declares, and where actual archived evidence is still required. Scientific hypothesis remains frozenR3lower chronologicalpairedOOSlossvsR4with separatecalibration/stabilitygates. Baseline midnightrecordedcommit exists andtwo scorer files matchfrozenpins, butactualexecution notauthenticated.
R3NBA_AUTHORITATIVE_R3_20261029/R4NBA_PREVIOUS_PRODUCTION_R4_20261030/separateV3NBA_V3_FULL_MARKET_20261122/PlanA unchanged. Deliverables completed: pinned six-file source manifest/staticpath checker, two controls, safe findings/blockers/checkpoint; remaining actualmanifest/receipt/sourcebinding and full scientific gates.

## Exact sources and methods

Fresh three complete approved direct-root listings/no cursors completedby01:03:23Central unchanged15backupfolders/latestdb_backup_20261231T130504Z;26NBAdatefolders/latest2026-12-31;135captures132dated/latest20261231T130424Z_647b19. NewDec31filemetadata/contents unqualified. Excluded nonmodel/nondate bodies unopened; no globalabsence/capturefailure/deletion claim. Old57LIVE/zero targetbodycoverage notrescanned.
No DB/snapshot download, cache restore or query needed thisrun. Priorpins and source chronology carried, notrehash/replayed. No source outcome/history/final/account/context data read.

Six exact GitHub source files at recordedcommit **a49a4a255f3df1a775e8b55cc466081980d8decd**:
gambling/pipeline/nba.py;gambling/models/nba/r3_legacy.py;r4_legacy.py;fullmarket.py;gambling/pipeline/common.py;legacy_models/nba_r4/nba.py. [Safe source manifest/result](https://github.com/jbergmann56/sports-betting/blob/d2bdbe2a16ead80bf677ea2b20d1f820b4fbdfd7/docs/research/nba/night-20261231/RESULT_0100.json) records blobIDs/SHA256.
[Reproducible static checker](https://github.com/jbergmann56/sports-betting/blob/b2c9f6984424f4dacb7c46efbca1595800331f71/scripts/research/nba_execution_path_audit.py) parses source AST/text only. It imports/executes none of these modules and invokes no model/scoring/history reconstruction. A tool-cell regex parse error occurred before any command/write, corrected once; no model interruption/duplicatecredit.

## New source findings

| Source evidence | Result and meaning |
|---|---|
|[nba.py pipeline lines314/329](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/pipeline/nba.py#L314)|R4/R3 default routes call their frozen adapters; optional scorer callbacks exist for tests|
|[R3 adapter line31](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/models/nba/r3_legacy.py#L29),[R4 adapter line136](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/models/nba/r4_legacy.py#L129)|Both default adapters route to shared fullmarket.run_frozen|
|[Shared verifier lines62–71](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/models/nba/fullmarket.py#L62)|Checks pinned release-manifest hash then every listed release file|
|[Shared launcher lines78/83](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/models/nba/fullmarket.py#L74)|Verifies release before copy/subprocess; failures raise; output release label checked|
|[Pipeline manifest lines475–476](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/pipeline/nba.py#L473)|Writes code_commit AND code_uncommitted_changes=git_dirty() to fullmanifest|
|[git_dirty lines39–48](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/pipeline/common.py#L39)|Tracks changedfiles under gambling/ andlegacy_models/; explicitly excludes untracked files;unknown/errorreturnsNone|
|[Feature snapshots lines103–124](https://github.com/jbergmann56/sports-betting/blob/a49a4a255f3df1a775e8b55cc466081980d8decd/gambling/pipeline/nba.py#L103)|Separate feature replay, compared on3predictionfields; snapshot errors are recorded without stopping sheet|

**Quantitative source evidence:**6files reviewed,2default adapter routes to1shared launcher,2optional scorer callback points,1fullmanifest dirty-file field identified,3predictionfields used forfeature-snapshot comparison. Two controls rejected removing the manifestdirtyfield and replacingthe launcher's verificationcall. No actual scorer execution/admission/grade/modeltest.

The compact DB scorerJSON inspectedatmidnight lackedworkingtreefields; this broaderproducerpath **does declare a workingtree-related field in thefullrunmanifest**. Do not extrapolatecompactsummaryabsence toallarchivedartifacts. Actualfirst-run fieldvalue remainsunread.
An emptydirtylist,iflaterobserved, would covertrackedchanges onlyinthesetworoots, not allfiles/untrackedcontent or immutableexecutiontime. A declaredverificationfunction isnot an actualreceiptthatitran. Optional callbacks mean default-path use must be evidenced, not assumed. No claimcallbacks wereused inthisrun.
Feature snapshots are separate replay artifacts; MATCHES_SCORER compares Model_Home_Margin,Predicted_Total,Structural_Home_Win_P, not everyfeature or truehistoricalavailability. Existing rowagreement plusmatchingpredictions cannot aloneauthenticateoriginal featureexecution.

Decision: declared default verification and fullmanifest provenance route identified; no actualexecution/sourcebinding or admission certification. Nextread the pinned actualmanifest's whitelist/code_uncommitted_changes and relevant execution receipts; do notclosegateonstaticlabels/flags.

## Carried data identity and chronology

FirstDec29runNBA_LIVE_20261229T130617Z_2026-12-29:8pairedidentities;48signedchecks/48rawflagmatchesverified11PM, notrerun. Boththree4differenceshome1away0/R3−1/R4+1 explainedwithoutchangingartifacts.
History10706rows2018-10-16–Dec28carried,notqueried. RecordedDec29quote/inputcutoff13:05:23UTC;requested13:06:15.630986/received13:06:15.856084/modelstart13:06:17.043796;R4freeze13:06:24.088633/R3freeze13:06:30.339230;forecastregistration13:06:41.039451/index13:06:41.076169/insertion13:06:41.077172. Recordedclocksnotindependentarchivaltime/training-exclusion/untouchedproof.

## Earlier model evidence — carried, unchanged and unpooled

| Separate prior population | N | R3 margin MAE | R4 margin MAE | R3−R4 |
|---|---:|---:|---:|---:|
|2024/25 historical reconstruction|1319|11.066108|11.315867|−0.249760|
|2025/26 historical reconstruction|1313|11.409894|11.562710|−0.152816|
|Dec15–27 retrospective snapshot|89|11.36755|11.42438|−0.05683|
|Dec28 feed supplement|4|6.316422|7.332196|−1.015774|

These numbers are carried from the verified4AMreport, not recomputed. Historical original execution/timing limits remain; none certified untouched. N89recorded week interval[−0.535,+0.487]includes zero. N4one date/week has no reliable clustered interval/winner. N89R3/R4 Brier0.233087/0.233746; logloss0.655734/0.656434; ECE10.74/8.69percentage points; totalMAE13.45257both. N4Brier0.135244/0.167641; logloss0.441989/0.516976; ECE34.23/16.22pp; totalMAE16.527105/RMSE18.031392both. Lower R3margin errors do not establish superior calibration, profitability or promotion.

**2,632historical pairs remain separate;158retrospective unique captures=65+89+4 in three UNPOOLED cohorts;0certified untouched. Change this run:0new admissions,0grades,0final queries,0new model metrics/formal completions.** Original Dec28snapshot still89grades/fourfinals absent; supplement four already counted once; originalESPNfinalbodies/eventIDs unavailable. New MAE/calibration/error intervals/ROI/Kelly/actual cash P&L unavailable. Prior paper three portfolio views are one shared contract/one game, hypothetical100risk/95.24return each, not cash and never summed.



## Full status, exact blockers and next task

N31-01refreshcomplete/newDec31qualificationpending;N31-02declared default execution/provenance route identified,actualmanifestvalues/executionbindingopen;N31-03partialsourceprep/noadmission;N31-04boundedstaticpathiterationcomplete;N31-05report/PR/Pageupkeepcomplete/6AMpending.
All39formalstatusesunchanged0complete/1inprogress/7partial/31pending:MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09/FEAT-02–11/EXT-01–10/SIZE-01–09pending.REC-01technicalcompletenotMOD-06completion.

Exactnexttask: read firstDec29pinnedmanifest SHA2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089d via whitelist code_commit/code_uncommitted_changes/r3_evidence/model_inputs/run_validation;inspectonlyconcretereferencedexecutionreceipts/local-fileidentities. Keepmixedaccountsummarysectionsprivate/unaccessedforresearchoutputs. Compareactualvalues/defaultlauncher evidence beforeauthenticatingcodeexecution. IndependentlyqualifynewDec31modelmetadata/earliestcandidateinputswithoutoutcomes.
Originalfitselectionnested/historicalfeatureavailability/independentcommonmetadata/fullcaptureearliestordering/currentflowidentitiesincludingchangednormalizer/reports/binding/PRIVATEfullyeligiblepre-outcomelockBEFOREuniqueadmittedfinals remain open.
PreserveblockedClippers@Pacers/earlyDec30missingcaptureandhistory/earliestfailures;no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock. Fourregisteredruns14identitiesnotfullcaptureuniverse. LastG15signedoutcarried/no newauthprobe/unreadGamblingNBA Model/NBA Data Clean notabsence. No newuserinputrequiredfornextsafecheck.
2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/0newadmissions/grades/modelmetrics/cashunchanged. Researchpathsonly/draftPR60unmerged/rawprivateoutsideGit/frozenR3R4V3PlanA/no-refit/no-promotion/operationalregistry/runtime/capture/tier/sizing/thresholdrestrictions/fullsubstantivereportingpreserved.
SamePageupdated/readbackbothheadings/latestJan1 1AMnight20261231/all39rows/166protectedblocks/useredits/manualnotes/lastcompletednight20261230nineofnine/older2AMgappreserved.22/23/00/01researchcheckpoints countonce;futureN31slots/6AMpending,manualworkfillsnoslots.
