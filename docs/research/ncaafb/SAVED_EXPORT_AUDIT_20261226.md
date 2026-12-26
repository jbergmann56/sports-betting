# December25 night — N25-2c saved-export checkpoint
Parent85bfc50335a83bc1f1bc4c546466bedd218ab10a. Required evaluator,latest PLAN_B,probability contract andMODEL_ANALYSIS_REPORTING read first. SameDecember25openingplan acrossmidnight;PR26closed/unmergedhistoricalonly.

## Objective and hypothesis
Test whether savedviews/completeexports contain an original pregame observation explaining401874411ArizonaState–Washington01:30→01:40UTC. Hypothesis: archived exports might supply missing timing orsource identity. Baseline:8admittedfinals,25pending,1quarantine;four savedESPNsnapshots,no conflicting finals. Original change windowDecember22 13:00:04.442546–December23 13:00:03.989391UTC spanskickoff. No priorperformance analysis repeated.

## Sources, method and coverage
Saved originals recovered directly fromDrive,notGit-onlysearch. December22run13Rke7R2xRCs-H-NSBH5qlv4CoG2Bxau8 andDecember23run1bshNNk9Vm-Y2awaGA6Honyzn8_E_unOy each have top-levelcomplete_export.json andseparateoriginal_r13 copies. IDs andhashes in source_manifest.json/result.json. Top-levelcopies do NOTmatch parentreceiptoriginal_r13/complete_export.json pins. Nestedoriginals DOmatch exactly:
- Dec22original1RKHHbS1jtBU46PQ6nbbZzbZIsJvQFPZp,1293112bytes,SHA2563e92f9d8300e74ce0556e4d9c97bd882685c51d45b79b1a8080f4bc824975cc4.
- Dec23original18kE2KRfCZei1VSbzpban124wU4byR3za,1242580bytes,SHA256fe51eab792ec8952553175564503b66a5133a2e4b90d5062bce7899acafe3efb.
Top-levelcopies3366707/3187765bytes arepresentationvariants,notoriginalsnapshotreplacements. Do notinfercorruptionfromdifferentpurposealone.
ThederivedDec21view12yYtL5jou5CDJALIgYgZ_NiCOmRjMtpj is70398bytes,66rows,3targetrows;no separatebodyreceipt recovered,not source-admitted.

Compare20fields perrow: event/participant-linked IDs,start,model identity,market/side/selection,line/odds,quoteID,quote/receipt/scoreclocks,p_win/p_push/p_loss,conditionalprobability/EV,status,production. Use multisets topreserve duplicatecounts. Document representation-only normalization:empty/missing→null,numeric-string probabilities/conditionalEV→finitefloat. Neverfillmissingprobabilities ornormalizeotheridentityfields. Account/cashfields excluded fromcomparison/output.

| Export date | Original rows/events | Presentation rows | Original20-field projections preserved | Additional presentation rows |
|---|---:|---:|---:|---:|
|Dec22|330/33|792|330/330|462|
|Dec23|300/30|720|300/300|420|

Additionalrowsarenotnewgames,validatedforecastsoroperationalreleases. No addedmodelperformanceadopted. This is bounded field-preservation evidence,notfullfileparity. Originalunsupportedmissingstatesarepreserved asmissing,not0.5.

## Timing finding
Dec22originalcontains10targetrows,allespn_start2026-12-23T01:30Z,scoreclock2026-12-22T13:00:15.071719Z. Top-levelcontains24targetrows,still01:30Z. Dec23bothoriginal/presentationcontain0targetrows;finishedgameomitted,notanobservationofitschangedstart. Earlierderivedviewcontains3targetrows at01:30Z,scoreclockDecember22 05:18:37.895072Z,earlierthanalreadyverifiedlastoldobservation.
Thus no recoveredexportnarrowschange window orcertifiespregamechange. Quarantineretained;0newadmittedgames. Latestdirectdailyrootstill24entries,datedfoldersthroughDec24only,paginationcomplete. Thisisnotglobalabsence,currentgamestatusorindependenthistoricalpossessionproof.

## Models, earlier results and interpretation
Unchanged P6NCAAFB_JOINT_ANALOG_P6_20261219_V1/P7NCAAFB_P7_JOINT_TILT_20261219_V1 usefeaturecutoffDec15 22:18:26UTC,Dec20 03:41:49UTCquotes,P7score04:48:28.347240/seal04:48:29.002828UTC. SeparateNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 hasownDec20 13:45:26UTCquotes/17:56:59.870634UTCseal. Originalfrozengates/roles/tiers/eligibility/sizing/betsheetauthorityunchanged. Noquoteacquisition,newprobability,fit,promotion,wagerormodeldataimport.

Earlier8-gamecanonical-awayML/spread/overtotals decisiveBrier,notrecomputed:
|Market|P6|P7|Ownfrozenmarket|
|---|---:|---:|---:|
|ML|0.241289|0.242665|0.175416|
|Spread|0.352870|0.359249|0.246558|
|Total|0.230153|0.229866|0.249209|

PairedP7−marketBrier95%nominalintervalsML[−0.022216,+0.154543],spread[−0.000427,+0.229264],total[−0.060732,+0.028561],allspan0. EarlierActiveBrier0.233235vsownmarket0.174162,onthesame8games,notadditionalindependentsamples. Noobservedpushesin24canonicalcontracts;modeldecisiveprobabilityp_win/(1−p_push),marketnormalizedtwo-sidedarchivedprices. Earlier10000drawgamebootstrapomitsmultiplicity,interimmonitoring,season/parameteruncertainty.
Recorded-lockoutcomediagnosticsremainuncertifiedprospectiveevidence;8gamesarenotgeneralcalibrationproof. Newworkissource/presentationprovenancediagnostic,synthetictestsnotnewobservations. Calibration slope/intercept,robustseasonuncertainty,ROIandactualcashP&Lunavailable/unestimated. Noindependentheldoutorsuperiorityclaim.

## Tests and current plan
5focusedtests pass,0skipped:goldenoriginalfieldpreservation,missing-not-half,numericrepresentation/nonfinite rejection,altered/deletedprobability rejection,duplicate multiplicity. Earlier21nightmethodsnotrerun;26unique methods throughthischeckpoint. No fullapplication/frozenregressionorCI-passclaim. Reproducewithprivateoriginalsusing python3 -m unittest -v test_n25_export_audit.py and python3 n25_export_audit.py. Originalfilenames/paths expectedbyhelper aredocumented in itscode;no rawexports/accountcontentcommitted.

N25-1packageinspectioncomplete,originalmanual/runtime/fitidentityrecoveryopen. N25-2a/bsourceadmission/crosssnapshotcomplete;N25-2cboundedexportsearchandprojectionauditcomplete,startchangeunresolved. N25-3a8-gamecomparisoncomplete;remainingvalidationopen. N25-4checkpoint/syncongoing,06:00closepending. BroadB1segmentation,B2spread,B3ML,B4totals,B5validation,B8probability/eligibilityPartial;B6portfolio/sizingandB7promotionPending.

Blockers:originalpregame401874411changereceipt;independenthistoricalfeature/training/quote/forecasttiming;manualwriter/normalizer;distinctP6runtime/fulltuples;originalactivefit-timeidentity;Texas–Wakeprovider-IDcrosswalk;remaininglaterfinals. Nouserdecisionrequiredcurrently.
Exactnext: N25-1b inspect savedBetsheet_Data_2026-12-19(1).zip metadata/version andcomparewithpreviouslysearchedarchivebeforecontentrecovery. Followonlyneworiginalruntime/manual/input-receiptleads,verifyhashesfirst. Independentlyscreennewscoreboardswhenavailable;retainstart-changequarantinewithoutneworiginaltimingevidence. Do notrepeatexhaustedexportsorcompletedpairedstudies.
