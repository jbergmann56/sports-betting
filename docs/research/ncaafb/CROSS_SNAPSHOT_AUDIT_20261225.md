# December25 night,23:00 checkpoint — N25-2b cross-snapshot audit

Parent d6c6f52929c3c037550ca225fee4844463eed551. The December25 opening plan remains unchanged across midnight. Required evaluator,latest PLAN_B,probability contract and MODEL_ANALYSIS_REPORTING were read first. PR26 remains closed/unmerged historical context.

## Objective, hypothesis and method

Test whether later original saved observations conflict with the8newly admitted finals and whether an original pregame observation explains ArizonaState–Washington401874411 changing01:30→01:40UTC. Baseline is the immutable opening eight-game diagnostic, SHA256 358fab9c7995cc1c471b9402a493d2139e138e05f0678ec94fb35baa76825cf6. Exact local content equals the committed outcome artifact. No previous probability analysis is rerun.

Recover original receipt/source/body triples for December22early,December22morning andDecember23morning; retain the already-authenticatedDecember24body. Require exact source-manifest hash inparentreceipt andbodyhash inboth receipts,explicit observation clocks before parent score,unique events,34frozen event IDs,away/home participant IDs,event/competition time agreement,unambiguousfinalstatus,integer nonnegative nontied scores andpoststart final observation. Sort byactualobserved clock,notfoldername orscheduledkickoff. Repeatedfinalscoresmustmatch;final→pending regressions fail. Bound schedule changes bylastold/firstnewobservations without assigning anexactchange time.

## Sources and population

Original P7 lock c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b andforward4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9 restored fromtheexact688377byte package inventoried atopening. No missing scratch-source conclusion based onGit alone. Drive IDs/bytes/fullSHA256 appear in source_manifest.json. Newbodies: late100zVBXj4_xyAv2_xkbF3amv2SpZBe3-5,December22morning1840Tv-mP8qfnPko9VcAf8J0g6SBSlrBD,December23morning1LHRWBXeD-ZvYB9FpdxW1YobDFFOwLic0. ExistingDecember24body1jEiW4tKxEZUmrMRUGupry5rOAVdcwUqd. Alluse original saved ESPN2026 postseasonweek1scoreboard endpoint,notindependentproviders.

| Explicit observed UTC | Locked finals incl.quarantine | Locked pending | Original body SHA256 |
|---|---:|---:|---|
|2026-12-22T05:18:20.974351+00:00|2|32|968a09e6e196f7214ec304feb7b07841acb4dabac3d8f4fdddafadf2fda7d8b9|
|2026-12-22T13:00:04.442546+00:00|2|32|a736e47ff821e8630de9e8fc2805a6ac42ceb3c080de3b7ea21af664519277b0|
|2026-12-23T13:00:03.989391+00:00|5|29|8a13407a11bdad666f777f9b0ca3644ca14c97be3f15d5adc2120388618372dc|
|2026-12-24T13:30:04.056071+00:00|9|25|cbd0e5cab38ba14747de9ca2f3d54c22688b8878cbbc4095def9cc72255f2f04|

All4bodies have47source events;only34locked IDs enter thisaudit. Nine outside-roster finals inlatestbody remain excluded. Four×34=136game/snapshotrecords,not136independent games.18finalobservations reconcile to9unique finalstategames includingquarantine,9repeatedfinalobservations. The8admittedgames have16consistentfinalobservations;8repeats add0games.0scoreconflicts,0final-state regressions,0participantconflicts. Fouradmittedgames haveonlyonerecoveredfinalobservation;agreement acrosssameprovider observations isnotindependentcorroboration.

## Start-change chronology and disposition

401874411 ArizonaState–Washington retains theoriginalparticipants and23–41finalintwopostgameobservations. Both eventdate andcompetitiondate change together. Lastoriginalstart01:30UTC isobservedDecember22at13:00:04.442546UTC whilepending. Firstchangedstart01:40UTC isobservedDecember23at13:00:03.989391UTC whilefinal. Change window86399.546845seconds(23h59m59.546845s)spansbothoriginalandrevisedkickoff. No recoveredpregameclockcertifieswhenthechangeoccurred,whyitoccurred,actualkickofforbookcontractdisposition. Quarantine retained. Thisnarrows theevidencegap butdoesnotresolveitthroughhindsight.0newadmittedgames.

## Models, cutoffs, earlier comparison and decision

Unchanged P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1/P7 NCAAFB_P7_JOINT_TILT_20261219_V1 share declaredfeaturecutoff2026-12-15T22:18:26Z andoriginalquote2026-12-20T03:41:49Z. P7score04:48:28.347240Z,sealed04:48:29.002828Z. Separate NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 hasown13:45:26Zquotes,receipt13:50:38.607544Z andseal17:56:59.870634Z. Its8scoredgames overlapP7andarenotadditionalindependentobservations. Allprobabilities,PPgates,tiers,eligibility,sizing,operationalbetsheet authorityandproductionNOstateunchanged.

Earlier opening metrics below are preserved evidence,notnewcalculations. CanonicalawayML/spread andovertotals useonecontractpergame;conditionalBrier usesp_win/(1-p_push),market two-sided no-vig archivedprices. Noobservedpushesinthese24contracts.

| Earlier eight-game result | P6 Brier | P7 Brier | Own frozen market Brier | P7−market95%nominal interval |
|---|---:|---:|---:|---|
|Moneyline|0.241289|0.242665|0.175416|[-0.022216,+0.154543]|
|Spread|0.352870|0.359249|0.246558|[-0.000427,+0.229264]|
|Total|0.230153|0.229866|0.249209|[-0.060732,+0.028561]|

Earlier ActiveBrier0.233235/logloss0.656127/marginMAE20.155678points versusitsownmarket0.174162/0.523501/17.25. OpeningP7loglossML/spread/total0.680462/0.938620/0.652653 versusmarket0.526068/0.686260/0.691564. No metrics changed thishour. These areimmature recorded-lock forwardoutcomediagnostics,notindependentlycertifiedprospectivevalidation. Nominalgamebootstrapintervals(10000draws,seed20261225)omitmultiplicity,interimmonitoring,seasonandparameteruncertainty. AllthreepairedBrierintervalsspan0. No calibration slope/intercept,robustseasonuncertainty,ROIoractualcashP&L newlyestimated oravailable.

Thischeckpoint supports consistency acrosssavedESPN snapshots andkeepsunsupportedtimingexplicit. It supportsno promotion,modelchange,newforecast,calibrationfit,wageringeligibilityorsizingdecision. Synthetic corruptiontestsarenotobservations;no newheldout/prospectivecertification. Probabilityavailabilityremainsseparatefromeligibility. Noaccountfilesormodeldataimportsused.

## Tests and reproducibility

python3 -m unittest -v test_n25_snapshot_audit.py:8focusedmethodspass,0skipped. Goldenunique-count/baselinepreservation,change-windowquarantine,deliberatefinalscoreconflict,final→pendingregression,participantdrift,competitiontimeconflict,sourcebodyhashcorruptionandinputreorderingdeterminism covered. Earlier13openingmethodsnotrerun orcountedasnewtests;nightunique focusedmethodcount21. No fullapplicationsuite/frozenregressionorCI-passclaim.

ThehelperonlyreadsoriginalfilesandwritesderivedJSON. Nooriginalproducer/modelcodeexecuted. Fullcommittedbaselinehashverifiedbeforeaudit. Reproducewithprivateoriginalfileslocallynamedlate_receipt/sources/scoreboard.json,dec22_*.json,dec23_*.json,dec24_*.json:

```sh
python3 n25_snapshot_audit.py ORIGINAL_PACKAGE.zip n25_outcomes_result.json late dec22 dec23 dec24
python3 -m unittest -v test_n25_snapshot_audit.py
```

## Plan status, blockers and next task

N25-1 exact packageinspection complete;originalmanual/runtime/fitidentity recoveryunresolved. N25-2a sourceadmissionandN25-3a eight-gamefrozencomparison complete. N25-2b boundedcross-snapshot auditcomplete;start-changequarantine unresolved. N25-2 laterobservationsandN25-3 remainingcohortvalidationopen. N25-4checkpoint/test/syncongoing;December26,06:00reconciliationpending. BroadB1segmentation,B2spread,B3ML,B4totals,B5validation,B8probability/eligibilityPartial;B6portfolio/sizingandB7promotionPending.

Blockers: missingoriginalpregameschedule-change receipt for401874411;independenthistoricalfeature/training/quote/forecasttiming;originalmanualwriter/reference normalization;three distinctP7-linkedP6runtimefiles/fulltrainingtuples;originalactivefit-timeidentity;Texas–Wakeprovider-IDcrosswalk;laterauthenticatedremainingfinals. Latestdirectdaily-root screenhas24entries,datedchildrenonlythroughDecember24,noDecember25/26child,paginationcomplete. Thisboundedresultdoesnotproveglobalunavailability. Noactionrequiresnewuserauthoritycurrently.

Exactnext N25-2c: inspect saved originalviews/complete-source exports forapregame401874411schedule-changeobservation inside theboundedwindow,without substitutingpublishedstartsforcaptureclocks. Inspectnewdaily-source receiptswhenavailableandadmitonlynewuniqueeligiblefinals. Ifnoupstreamreceiptappears,preservequarantineandcontinueindependentoriginalmanual/runtime/chronologyrecoveryfromnewarchive/worktreeleads. Do notreruncompletedpairedperformance orcountrepeatedfinalobservationsassamplegrowth.
