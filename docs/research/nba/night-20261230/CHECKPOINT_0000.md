# Midnight checkpoint — night20261230
**December31,2026,00:00America/Chicago; night identified by December30 10PM start.** SameN30-01–05openingplanb6e2f04bbfe30fcada7610a33282df6023fd46e1. Resume11PMsuccesse80064087f675af896bfe9cebda1211a7143f30e. [Bounded plan recorded before restore](https://github.com/jbergmann56/sports-betting/blob/7e364645d1401b78f40a6a71d324bfa2342e20a2/docs/research/nba/night-20261230/PLAN_0000.md). No plan/scope/criteria change.

Objective: authenticate the newlyavailable model snapshot and determine whether target-date source registration records exist,without outcomes. Hypothesis: the new snapshot contains retrievableDec29–30 NBA LIVE model/source metadata beyond the old carried zero-target horizon. This is data preparation for the R3/R4chronological comparison,notmodelvalidation. R3NBA_AUTHORITATIVE_R3_20261029 vsbaselineR4NBA_PREVIOUS_PRODUCTION_R4_20261030;separateV3NBA_V3_FULL_MARKET_20261122;frozenreleases/PlanAunchanged.

## New source acquisition and validation
Freshthreeapprovedrootlistingsat**00:03:01Central**,complete/no cursors:15backupfolders/25NBA datefolders/129capturefolders(126date-named),latestdb_backup_20261230T215327Z/2026-12-30/20261230T215202Z_583790. No newer names versus11PM.2nonmodelrootfiles/3nondatecapturefoldersnotopenedthisslot;no accountDB/contextbodyread.

DownloadedONLYgambling.sqlite.xz fromnewDec30backup. Compressed**72,986,524bytes/SHA256b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810** matchedfreshproviderchecksumandbackupmanifest. Restoredsnapshot**541,032,448bytes/SHA256ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c** matchedbackupmanifest. Actualhashcomputedlocally,notjustproviderassertion. Immutablemode=ro&immutable=1/query_only;hashbefore/aftermetadataquerymatched. Backupmanifestintegrity_check=okisproducerdeclaration;localfullSQLiteintegritycheckNOTrepeated/claimed. Mixedbackupmanifestincludedaccountfilemetadata;noaccountfiledownload,bodyorfieldsused/published.

Originalprivatecache /tmp/nba_n30_snapshot/gambling.sqlite outsideGit;existence/pinmustbereverifiedbeforelaterreuse. No survivalassumption. ExactGitHubsource[query inspector](https://github.com/jbergmann56/sports-betting/blob/27fc054059579f8b3e30896056cdec43bb9e79dc/scripts/research/nba_scoped_registration_inventory.py)selectsrun_id/input_cutoff/createdforNBA LIVE IDs beginningNBA_LIVE_20261229 orNBA_LIVE_20261230. Joins onlyfixedmodelpaths plusinputs/nba_history_through_*.csv to md_run_inputs/md_source_files,aggregateschunkcount/indexbounds/lengths inmd_source_file_chunks. No predictions/sourceBLOBs materialized orfinal/game/account/placementtables queried. Wrong-snapshotpinnegativecontrol rejectedbeforeDBopen.

## New quantitative source findings
Populationis**fourrecordedruns,notfourgames**;datesDec29–30only.

| NBA LIVE run suffix | Input cutoffUTC | InsertedUTC | Required source records | Chunk metadata consistent | Reused first provenance |
|---|---|---|---:|---:|---:|
|20261229T130617Z_2026-12-29|Dec29 13:05:23|13:06:41.077172|8/8|8/8|0|
|20261229T223010Z_2026-12-29|Dec29 22:30:09|22:30:35.421778|8/8|8/8|3|
|20261230T062741Z_2026-12-30|Dec30 06:27:15|06:28:17.359158|7/8|7/7present|1|
|20261230T215232Z_2026-12-30|Dec30 21:51:50|21:53:01.735619|8/8|8/8|0|

**31source references;31consistentmetadatarecords;27selected-firstprovenance/4reusedreferences.** Consistencymeansdeclaredchunkcount,0-basedindexboundsandaggregatelengthmatch;sourceSHAbytesNOTreconstructed/independentlyauthenticated. Theseareactualexecutedmetadataqueries,notcheckedflags/countconstants.
LatestDec30run'ssixopeningmanifest/forecast/feature/quoteSHApinsmatchDBregisteredsourcepins**6/6**;nooriginalCSVstructurecohortreplay. Bothlatestforecastsregistered**Dec30T21:53:01.701622UTC**;indexregistered**21:53:01.735619UTC**. OpeningR4freeze21:52:40.447813/R3freeze21:52:48.060838;inputcutoffnowrecovered21:51:50UTC. Clockorderisrecordedonly;noindependentarchivaltimeorpergametip/admissioncheck.
LatestdeclaredhistorythroughDec29SHA23edb47678ffb04dc35507877119d90b0681f75e545e1d0f8b74b8ae998ab59a,registration21:53:01.725854;content/fullhistory/featuresnotchecked.

**Exactfollow-ups:**earlyDec30run hasno md_run_inputs registrationatrequiredinputs/capture_quotes.csvpath. Italso labelshistorythroughDec29withsameSHA70ed43094aa6ef2cf5303a8d14832d11ac663a9070bf8920b26304423fbee84f asDec29throughDec28history. Thisdoesnotproveallquotesabsent orhistoryinvalid;resolveoriginalsourcecontent/path/provenancewithoutsubstitutinglaterrecordsorpermanenttechnicalfailurelock.
Old57LIVE/zero-targetbodycoverageisNOTafreshallruninventory;new4targetrunmetadatarecordsreplacezero-targetabsenceinferencewithinthissnapshotonly. Actualtargetsourcebodies/outcomecoveragenotqueried;no globalabsence/capturefailureclaim.

## Carried actual bundle context and earlier model metrics
Openinglatestbundle6pairedDec30games/18forecastrowspermodel/6featurerowspermodel/28features/42quoterows7events remainsunadmitted. Quoteasof21:51:50UTC/historydeclaredthroughDec29. R3manifestSCORED_UNCERTIFIED/wrapperUNVALIDATED. No gameidentities/earliestmembership/frozenmath/featurehistoricalavailabilitycertified. ExactPENDINGrepair36new+57regressiongroupsisprior11PMengineering,NOTrepeated/creditedagain.

| Separate prior cohort | N | R3marginMAE | R4marginMAE | R3-R4 |
|---|---:|---:|---:|---:|
|2024/25historicalreconstruction|1319|11.066108|11.315867|−0.249760|
|2025/26historicalreconstruction|1313|11.409894|11.562710|−0.152816|
|Dec15–27retrospectivesnapshot|89|11.36755|11.42438|−0.05683|
|Dec28feed supplement|4|6.316422|7.332196|−1.015774|

Historicalexecution/timingunresolved;notcertifieduntouched.N89recordedweekinterval[−0.535,+0.487]includeszero;N4onedate/week,no meaningfulinterval/winner.
N89R3/R4Brier.233087/.233746,logloss.655734/.656434,ECE10.74/8.69pp,totalMAE13.45257both.
N4Brier.135244/.167641,logloss.441989/.516976,ECE34.23/16.22pp,totalMAE16.527105/RMSE18.031392both.ECEworseR3;no calibrationwinner/promotion.
Counts**2632historicalseparate/158retrospective65+89+4UNPOOLED/0untouched**unchanged. OriginalDec28snapshot89grades/fourfinalsabsentunchanged,foursupplementgamesalreadycountedonce;originalESPNfinalbodies/eventIDsunavailable.
**NewMAE/Brier/logloss/calibration/return/ROI/Kelly/cashmetricsunavailable.**0newadmissions/grades/outcomequeries;noactualcashanalysis. Priorpaper3viewsonecontract/onegame/hypothetical100risk95.24eachnotcash/neversum.

## Decision and full plan status
N30-01freshavailabilitycomplete;N30-02originalexecutedfit/selection/nested/historicalavailabilityopen;N30-03snapshotrestoreandscopedregistrationmetadataadvanced/fullauthenticationopen;N30-04newinputmetadataiterationcomplete;N30-05midnightreport/sync/6AMclosepending.
All39formalstatusesunchanged**0complete/1inprogress/7partial/31pending**:MOD01inprogress;MOD02–05/MOD07–08/FEAT01partial;MOD06/MOD09/FEAT02–11/EXT01–10/SIZE01–09pending.REC01technicalrecoverynotMOD06completion.
Decision:snapshot/sourceavailabilityadvanced,notfullsourcePASS,untouchedcertificationormodelvalidation. No newpermanentlock/failedsourceoverwrite/blockedcountresetfrompreparation.

Nextboundedtask:reuseprivatecacheonlyafterfreshSHAcheck;reconstruct/hashsourcechunksandverifyoriginalcopies/index/provider/receipt/registration/history/featuresandearliestgamecandidateorderingwithoutoutcomes. Resolveearlymissingcapturepath/historycoveragebeforeadmission;nonewlatestsourcefallback. Derivecurrentversion-boundverifiersafter11PMnormalizerchange;normalizefixedstagefatigue/bindreports/PRIVATEfullyeligiblepre-outcomelockbeforeadmitteduniquefinals. Neverbackdate/newtrustedtimerule. LastG15signedout/no freshbrowserauthprobe;unreadchatsnotabsence.

[Safe results](https://github.com/jbergmann56/sports-betting/blob/8fbb724437ab1536c38b42d211d3b72c4c24c6b3/docs/research/nba/night-20261230/RESULT_0000.json). SamePagebothheadings/all39rows/useredits/manualnotes/Lastcompletednight20261229(9/9)mustbesaved/readback. Older2AMgappersists;currentopening/11PM/midnightcountonceeach,nocloseyet. Writesresearchpathsonly,draftPR60unmerged;frozenR3/R4/V3/PlanA/no-refit/no-promotion/registry/runtime/capture/tier/sizing/thresholdrestrictionsunchanged. Raw/privateDB/account/conversation/credentialdataoutsidepublicGit. Standingfullsubstantivereportrequirementpreserved.
