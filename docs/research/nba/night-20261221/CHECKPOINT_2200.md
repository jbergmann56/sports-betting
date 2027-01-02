# 22:00 opening checkpoint — night beginning December 21, 2026

Night ID20261221; checkpoint December21 22:06 America/Chicago. Same plan will continue across midnight to06:00December22. Resumed verified prior close9c42b1fd8d08206e6c1211094c18617db7c6ad48. Both prior closing CI checks now pass. PLAN.md committed before analysis at5e0b7b349661cc3a17f3e20b4e3f0a55b983f411. Existing research/nba-oos-metadata-20261208, draftPR60. No opening gap identified.

## Objective, hypothesis and plan

N21-01: test whether the already-located December14 eleven-game addition has intact original model/input files and authentic retained raw-quote links with recorded pregame chronology. Baseline is the original saved run and previously pinned manifest, not outcomes or a newly fitted model. No challenger promotion.

Remaining priorities: N21-02 independent frozen-parameter and history-to-feature reconstruction; N21-03 conditional official-final coverage followed by preregistered retrospective diagnostics; N21-04 targeted resolution of a named chronology/early-season evidence gap; N21-05 whole-night reconciliation at06:00December22. Deliverables are safe source manifests, research functions/tests, quantitative checkpoints and decisions under research paths only.

## Exact sources and inclusion rules

Google Drive original run mirror:
Gambling/run_archive/daily/NBA/runs/2026-12-14/20261214T130253Z/slates/2026-12-14.
Selected run folder ID1E2YcfFVuXstr0TtVoJdiezZRfmxT7T6f.
Original capture:
Gambling/run_archive/captures/20261214T130250Z_e18352,folderID1_6v9-Wi3J6tbG3ZgyWwKUWO80zKR1bXl.
Discovery located duplicate run-folder mirrors; selected exact slate and verified manifest bytes against the earlier GitHub recovery pin. A sibling later-date slate was not read or substituted.

Original run manifest SHA256355aaf03b6cbff599c7044fbbe8a179307338d8d4e782db9f54fe08d699e39a6,7208bytes. It matches the December15 recovery record. Explicit whitelist12files:run_manifest.json,capture_manifest.json,two raw-response bodies and their metadata,forecasts.csv,forecasts_r3.csv,features_r3.csv,features_r4.csv,capture_quotes.csv,andpriorhistory. No betsheets,context files,account database or wager data used. Raw files remain private.

Six model/input pins verified:
- R4forecasts753e84e3dc691c172debfbe668344f69300ebf90ed0e8640a63803f62f1307cd
- R3forecasts5a641ad60a404c3f9a51a1b18cdf929b11c5fb323def7e59e105b3d4c7b3a032
- R3featuresc3ea4222a964084c17491b73d53f9fbadd472eac4104103ba4f67204483c3941
- R4features2ca7d30b014232819aa6c8525f3597360e1b075d52240aa0b31bc711c5667b55
- CaptureCSV e089f6df45a6e18b3f75b57ded75e856768a2dd1d00e59df1efb0d0e994a1f42
- History bbb146f2ac857e4772eebfe0bf496f19d873034cbd78ea0a106e204c616b2ed4

Inclusion: paired exactDate/Away/Home from original R3/R4 forecasts on December14; require one feature row per model/game, three forecast-market rows per model/game, six unique market-side quotes, original raw IDs/lines/prices/start times and strict prior-date history. Exclude capture rows whose event starts outsideDecember14 in America/Chicago. No outcome or price-based capture reselection and no model-dependent exclusions.

## Release, timing and provenance

Manifest records frozenNBA_R4_V27_20261030 andNBA_R3_20261029, producing code32fcbd0a2783e46eb5bcb0baad3761b6e6581e00. ProtectedNBA_V3_FULL_MARKET_20261122 retained separately; fullmarket/Broad probabilities are not evaluated. R3 remainsSCORED_UNCERTIFIED,wrapperUNVALIDATED_GENERALIZED_WRAPPER. This source check records release identities; it does not newly execute the full release verification or scorers.

Selected original receipt20261214T130250Z_e18352:0002,coupon_prematch_nolimit,HTTP200,recordedOK. Raw body30442bytes,SHA2560c24c7cde682c7474420fc86c2fc7bf8b8903aa7cc2098c22189cb4512d66227. Metadata1416bytes. Original endpoint:
https://www.bovada.lv/services/sports/event/coupon/events/A/description/basketball/nba?marketFilterId=def&preMatchOnly=true&lang=en
Only retained original responses fetched from the connected file mirror; no new bookmaker retrieval.

Snapshot2026-12-14T13:02:37+00:00;CDNAge12seconds;receipt received13:02:51.162801+00:00;runstarted13:02:53.764276+00:00. R4Frozen_UTC13:02:58.077092+00:00,R3Frozen_UTC13:03:02.249628+00:00. All selected events start later that dayCentral. History10594rows,lastdate2026-12-13,one day before slate;team counts23–26 prior current-season games,notfirst10.

Run finished_utc equalsstarted_utc and precedes scorerFrozen_UTC for all11games. Preserve this anomaly: finished_utc is not independently authenticated completion evidence, consistent with the previously documented fixed-clock field. Scorer timestamps are later recorded evidence, still not independently authenticated clocks.

Original first attempt0001 is STALE withCDNAge1030seconds,rawbody30442bytes,SHA256f1860372e91a0ed3bc3aca7c81c4792721416d651762bcf5e2a3ce83b21548af. It is not used as the selected price receipt. The capture manifest notes observed public-feed prices are not guaranteed executable.

## New numerical findings

| Source/coverage measure | Result |
| --- | ---: |
| Paired December14 games |11|
| Forecast market rows per model |33|
| Saved feature rows per model |11|
| Feature columns per row |28|
| History rows / last date |10594 / December13|
| Total capture rows |72|
| Offered December14 quotes verified against raw response |66/66|
| Out-of-slate quote rows excluded |6|
| Original accepted raw events |11|
| Paired game identities present in both model/feature sets |11/11|
| Recorded pregame ordering checks |11/11games,bothmodels|
| Current-season team-game counts |23–26|
| New error/return evaluation games |0|
| New certified untouched OOS games |0|

The excluded six rows belong to one December18 event starting2026-12-19T01:00:00+00:00 and are NOT_OFFERED. They are outside the December14cohort, not six missing model games. All66included quotes point to attempt0002 and match event/market/outcome/priceID,handicap,Americanodds andstart time in the raw response. EVEN maps to+100 explicitly; blankmoneyline handicap remainsNone. No price substitution or stale response promotion.

This advances the prior recovery's six-file hash check to raw receipt-to-quote linkage and explicit slate exclusion. The11games were already known in the56-candidate inventory; do not count them as newly discovered or already evaluated. Parameter arithmetic for66distinctstructuraloutputs and independent616featurevalues remains next, not claimed complete from saved row presence.

## Earlier quantitative evidence, unchanged

November17games,7November22/10November23,previously validated and evaluated:
| Earlier retrospective metric | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |7.843268|8.328054|
| Margin RMSE |11.076992|10.419073|
| Total MAE |17.147402|17.147402|
| ML Brier |0.231197|0.214647|
| ML log loss |0.644948|0.609856|

R3MAEadvantage0.484786points;R4RMSElower0.657919andMLlosseslower. All single-game deletions preserve rankings; margin rankings differ between dates. Small correlated17game/twodate sample limits inference. Neutral0marginMAE10.352941/RMSE12.314506 and0.5MLBrier0.25/logloss0.693147 remain descriptive controls.
EarlierDecember8–13cohort28games remains separate: R3/R4marginMAE13.583007/13.631843,RMSE16.898746/16.891659,totalMAE14.621056both,Brier0.272226/0.272618,logloss0.755830/0.754517. No pooled45or56gamemetric.
No outcomes joined or accuracy metrics calculated for December14thisrun. Calibration,error,ROI,Kelly,prospective andactualcashmetrics unavailable here. Originalfit/selection andhistoricalavailabilityprovenance unresolved; rawhash/localtimestampconsistency is not OOS certification.

## Tests, reproducibility and GitHub

scripts/research/nba_dec14_source_audit.py at09979f2dd5c7efe20cd7f3975133a94f563197fa.
DEC14_SOURCE_2200.json atc93e01910784e11f74d73c99c9d2c63dcf4ca22e.
ScriptSHA2563283c04b15e96d903e5358eae908633526b4a0c2b0010643e6050e5bd4a0a687;
aggregateSHA25670b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95.
Reproduce by importing modulea, supplying exactlya.REQUIRED filenames with originalbytes, r=a.validate(files),thenjson.dumps(r,indent=2,sort_keys=True)+'\n'. Privatehistoryfilename is exposed only through the explicit research alias history.csv; its hash matches originalinputs/nba_history_through_2026-12-13.csv. Rawbodies/meta similarly retain originalidentities inrecordedattempt metadata.

Tests passedrepeatability,fournegative rejections(alteredacceptedbody,alteredforecasts,alteredhistory,naivetime),twoanalyticprice/linecases,manifestandinputhashes,rawbodylength/hash,CDN/snapshotmath,exactquotecontractmatching,game/featurecoverageandprior-date/pregameguards. No full repository parity suite, originalscorer, fitting or DBwrite ran.

PreviouscloseCIbothsuccess verified fresh;currentheadCIseparate/pendingpublication. Publicwritesonlydocs/research andscripts/research,rawfilesoutsideGit. Canonicalall-sportreportinginstructionalreadyexistsin docs/engineering-policy.md and was verifiedunchanged. No new external messages or wagers.

## Decision, blockers and full status

Decisionresearchonly. N21-01bounded source/receipt/localchronologycheckcomplete;fullOOSadmissionpending. N21-02next:preservefixed11gamepopulation and independently reproduce66structuralforecastvaluesfromfrozencoefficients,then616featuresfromselectedhistorywithoriginalR3overlay. No priorresultrecapture or changedPlanA.
N21-03officialoutcomes/diagnosticsconditionalpending;N21-04namedremainingevidenceconditionpending;N21-05closingpending06:00December22. Sameplanacrossmidnight.

Exactremainingblockers:originalfinalfit/selectionrecord tiedtofrozencoefficients,33of47November6–11bridgecorroborations,inputavailability/clockauthentication andrepresentativerealzero-day/first10data. Presentrun'sfinishedtimefieldcannot independentlycertifycompletion;fullrelease/featureconstructionisnotnewlycertifiedbysourcepins. No userfile-locationactionrequired; knownsourcesrecoveredautonomously.

Full39formalPlanBtasks remainMOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. FrozenR3,R4,V3,PlanAoperationalscoring,roles,tiers,sizingandauthorizationunchanged. PRremainsdraft;no promotion ormerge.
