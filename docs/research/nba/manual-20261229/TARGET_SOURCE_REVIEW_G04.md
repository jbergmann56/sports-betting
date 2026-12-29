# Manual target-source checkpoint G04 — December 29, 2026

**Observed 12/29/2026, 07:06:32 America/Chicago; latest model metadata checked07:07:44Central.** Manual follow-up after night20261228's6AMclose and [verified exact-byte recovery](https://github.com/jbergmann56/sports-betting/blob/1b5425df67469fb6600b05f3ddb0ebd2d83cbb7b/docs/research/nba/manual-20261229/EXACT_BYTE_RECOVERY_REVIEW.md). Not a scheduled7AMrun. [Plan](TARGET_SOURCE_PLAN_G04.md) at 9c9b5b03542e4a8485a1bf0370d80bc8b178bf7c preceded the source queries.

## Objective, hypothesis and baseline

MOD-01: identify new original paired source candidates for the fixed **December29–January25** prospective window, before reading outcomes. Hypothesis: a new daily archive/capture may have appeared since the actual06:03:47Centralboundary. Baseline16backupfolders/latestDec28T160646Z,23NBAdatefolders/latestDec28,120capturefolders/117date-named/latest20261228T130344Z_d2f4a2;zero newer/no cursors. FrozenR4NBA_PREVIOUS_PRODUCTION_R4_20261030baseline,R3NBA_AUTHORITATIVE_R3_20261029challenger,V3NBA_V3_FULL_MARKET_20261122separate.

## Sources, coverage and executed method

Scoped connected metadata only:
- Gambling/db_backups:list one complete page with page_size1000;count folders independently of nonfolder entries.
- Gambling/run_archive/daily/NBA/runs:same complete list.
- Gambling/run_archive/captures:metadata-only folder search constrained to verified parent,topn200.
- Latest known model backup:metadata only for id/name/size/modifiedTime/sha256Checksum/parents.

All returned listings had **no continuation token**. Include model backup folders, NBA run-date folders and date-named capture folders; identify target dates by Central slate date,notUTCcalendarguess. Exclude non-model staged entries. **Two such root entries were not opened;their names,IDs andcontents are not published or used as NBA evidence.** No archive contents,source payloads,database rows,account bodies,newquotes oroutcomes were read.

| Boundary | 6AMbaseline | G04 |
|---|---:|---:|
|Model backup folders|16|16|
|Latest model backup folder|Dec28T160646Z|unchanged|
|NBAdatefolders|23,throughDec28|unchanged|
|Capturefolders/date-named|120/117|120/117|
|Latestdate-namedcapture|20261228T130344Z_d2f4a2|unchanged|
|Newertargetdatefolders/captures|0/0|0/0|
|Continuationtokens|0|0|

The backup root returned **18entries=16folders+2excluded non-model files**. Eighteen entries must not be reported as eighteen model backups.

A separate model-file metadata check confirms **70,823,064bytes**, modified **December28T16:07:09.451UTC**, SHA256 **e116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f**—all unchanged from6AM. This catches the possibility of changed bytes under an old folder name;no such change was seen.

[Safe results](TARGET_SOURCE_RESULTS_G04.json) at 5929c3707710514040e2471fa7e6b4c767454cce records scope,counts,clocks,hash and exclusions without private staged-file identities. Prior57LIVE/zero target-window contentrecords are **carried from the previously inspected snapshot,not freshly rescanned**.

## Findings, unavailable metrics and interpretation

**No new eligible model source was identified in these inspected locations.** This is not globalabsence,norproof an operational capture failed. No candidate payload was available to authenticate/normalize/bind;**zero admission decisions or private locks** were created. No targetfinals queried.

| Evidence | Priorverified | Addedthisrun | Current |
|---|---:|---:|---:|
|Unique retrospectivecaptures|65+89+4unpooled|0|158|
|HistoricalR3/R4pairs,separate|2,632|0|2,632|
|Certifieduntouchedpairs|0|0|0|
|Newmodel evaluations|0|0|0|
|Newfinalqueries|0|0|0|

There is no new candidate dataset/date range analyzed beyond metadata names,so new MAE/RMSE,Brier,logloss,calibration,return/ROI,confidenceintervals,Kellyoractualcashmetrics are **unavailable**. Prior four-game/paper findings remain unchanged andunpooled. No old65/89cohort,93sourceaudit,structuralmetric,33designcontrol orcompletedrecoveryrepeat was run. No synthetic fixture was substituted for missing data.

## Decision and exact blocker

The nextactual prospective step is blocked by **absence of newer model/candidate inputs in the scoped connected archive**,not by the executor:executor andbyte-exactverification are now recovered. Original executedfit/selection/nestedforecasts andhistoricalfeature/quoteavailability remainindependentlyopen. Trainingdata/reconstructedrecords exist;inaccessiblechats donotproveabsence.

Preservefixedwindow/criteria,earliestsource/exclusionhistory andupstreamauthenticationrequirements. SourcePASS alone isnottraining/untouchedcertification. Newcandidatesmusthaveoriginal/source/index/provider/receipt/registration/fullhistory/features,normalization/binding andprivateeligibledecisionlock **before admitted unique finals**. Missingtechnicalscope blockswithoutpermanentlock;no newtrusted-timerule orclock reinterpretation.

Currentgoal remainsactive atthis first turn limited by missing eligible inputssince verifiedrecovery. Do not treatfreshmetadata documentation as newmodel progress orblindlypollunchangedinputs. Next follow genuinely changedtargetmodelsource oroneconcrete neworiginalexecutionreference. Do not open excludedstagedarchives tofillthemodel-data gap. AtnextscheduledopeningDec29 22:00Central,night20261229,readthischeckpoint/livePage andrecordplanbeforeanalysis.

Full39statusesunchanged:0complete/1inprogress/7partial/31pending.MOD-01inprogress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09,FEAT-02–11,EXT-01–10,SIZE-01–09pending. REC-01technicalcomplete;N28-01/03/05complete,N28-02open,N28-04partial. Lastclosednight8/9with2AMunverified;manualsourcecheckaddsnoslot.

No refit,promotion,thresholdsearch,registry/runtime/capture/tier/sizingorPlanAchange. FrozenR3/R4/V3andprivate-datarestrictions preserved. SamePage currentsectionmustshowthisfreshsourcehorizon without replacingclosednight/manualnotes/all39tasks;readback. Nightlyjobunchanged/active.
