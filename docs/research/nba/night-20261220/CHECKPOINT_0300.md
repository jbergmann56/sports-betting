# 03:00 checkpoint — night beginning December 20, 2026

Night ID20261220 persists across midnight. This checkpoint began at02:56Central on December21 and completed after03:00; it resumes verified02:00head a81efd08652332d17608dd4075f97ded138c6c17. Existing PLAN.md unchanged. N20-04 official-final coverage protocol recorded before queries at8e5453424e1754e60eb9ef246dad7f00557b9b13. A labelled extension atcc3780712e7bf33d9284c85babb3aa54acdf377a added original raw-receipt reconciliation after initial date-level metadata showed17officialrows and2captures. DraftresearchPR60;no merge.

## Objective and hypothesis

Test whether the fixed17Novembergames have unique official final results with retained ESPN evidence before evaluating model errors. Exact-name join is predeclared: sportNBA,date,away_team,home_team. No alias normalization, recapture, outcome-driven selection or model scoring. Required final status, nonnegative integer unequal scores, provider event/team IDs, timezone-aware observation time and source linkage. Preserve all17in the denominator.

The all17exact-name hypothesis is not supported:16pass,onefails solely because the forecast and provider use different Clippers labels. This is a localized join-identity blocker, not missing original result data or a numerical scoring failure.

## Sources, population and provenance

- Private December14 modeldata snapshot, SHA25615c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d. OpenedSQLite mode=ro with query_only=ON; queries restricted to official_game_results and espn_result_captures forNovember22–23. Before/after hashes unchanged.
- Original NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7version1, SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65.
- Fixed NOVEMBER_COHORT_0000.json SHA256ee76fffe3d58fb9e5f259fe77a26e869c2cc2803361cdb1dd96c45daf6332846. Read selected originalPREDICTIONS.csv only for fixed game identities;both selected prediction-file hashes match.
- Original ESPN response forNovember22: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261122 ;167194bytes,SHA256dd1bf61f10c5e44756bbd00bb449f7e22cdd70070e3d9d49c3b3d1ccd2812b9e.
- Original ESPN response forNovember23: https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261123 ;239077bytes,SHA2563843296837ecb602a85d15032647ef609d39d13fbe2aca6d1c4e7a5349f3e7e1.
- Both collected by gambling.results.espn/1 on2026-11-28 at04:34:34.096724+00:00 and04:34:34.332768+00:00. Their406271combinedbytes are original retained responses, not new webfetches. Rawresponsehashes/lengths verified. Capture IDs,sourceURLs andtiming stored in NOVEMBER_OUTCOME_0300.json;raw bodies,scores andDB remain outsideGit.

Population unchanged:7gamesNovember22 and10November23,selectedfrom36game-captureobservations after19repeatsremoved. Originalpairedinventory443predictionrows,11nonBroadrows excluded,216Broadcontractpairs,no unpairedBroadrows. Earliest timezone-aware receipt/scoredtime/batchselection without outcomes/prices. No new exclusions. Prior current-season teamgames14–18,notzero-day/first10coverage.

FrozenNBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 preserved;Broad/V3mappedprobabilities not evaluated. Histories endNovember21/22 before selectedslates;receipts2026-11-22T19:48:30.740079+00:00 to2026-11-23T13:45:37.169475+00:00. Recorded pregame order is local evidence,notindependentclockauthentication. Result observations onNovember28 are appropriate retrospective evidence,notprospectiveforecastproof.

## Methods and new numerical findings

| Outcome gate | Result |
| --- | ---: |
| Fixed candidates |17|
| Official result rows for the two dates |17|
| Exact date/away/home joins passing final/provenance checks |16|
| Exact-name missing joins |1|
| Ambiguous/nonfinal/invalid-score/provenance failures among exact joins |0|
| Exact joins reconciled to unique retained ESPN event |16/16|
| Raw receipts verified |2/2|
| Raw reconciliation issues among joined games |0|
| New error/calibration/return evaluations |0|
| New certified OOS admissions |0|

For the16exactjoins, independently reconcile ESPN eventID,providerteamIDs,home/awayorientation,displaynames,scores,completedFinalstatus,Centralcalendarstartdate,observed/retrievedtime equality and official source_file linkage to the capture. Source bytes verified before parse; retain every candidate in safe opaque manifest.

### Exact identity exception and next action

Date2026-11-23,prediction Los Angeles Clippers at Houston Rockets. Official record uses LA Clippers at Houston Rockets. A bounded diagnostic metadata query finds exactly one same-date/same-opponent event: ESPN401910043,awayproviderID12,homeproviderID10. Retained rawresponse independently agrees with these providerIDs,names andorientation. Original Bovada eventID33780610 is a different provider namespace and must not be treated as an ESPNID.

This diagnosis was added after the strict join failed and is explicitly not an admission. No scores from this exception were used for model metrics and the primary outcome gate remains passed=false,16eligiblejoins. Do not silently replace names or reduce cohort to16for performance.

Next bounded iteration must preregister the result-only exception: candidateopaquehash771a434e26fcb2d0967e8765bf626cdc3ca3c612b7367c2d709e89f465fd47e6,November23,forecastawayLos Angeles Clippers,homeHouston Rockets,provideraway12/home10,ESPNevent401910043 and verified November23receiptSHA. Require a unique result with matching orientation,date,providerIDs and rawFinal/scores/source/timing. Preserve both original labels and audit the explicit match. This would link an outcome only; never merge team feature histories,repair the frozen Clippers split or change predictions.

## Earlier evidence, unchanged

November's102savedstructuralforecasts reproduced from frozen coefficients at01:00 and952/952distinctfeatures independently reconstructed at02:00. R3'soriginal82-row scoreoverlay was required;omission caused17Elofailures max0.0009555258980071812. Those checks are correctness evidence,notpredictiveevaluation. No additional realgames discovered from this outcome audit.

Earlier December evidence remains28uniquegames from59pairedcaptures,31repeatsremoved,sixselectedruns. DatesDecember8=2,December10=12,December11=1,December12=8,December13=5;28officialfinaljoins,zerooutcomeexclusions. Sourcepins in../night-20261219/CANDIDATE_ADMISSION_0000.json. Histories precede slates;26directpregamechecks andtwoexternalDecember8receipt references,withfixed-clockcompletionfieldlimitation.

| Earlier retrospective metric, not rerun | R3 | R4 |
| --- | ---: | ---: |
| Margin MAE |13.583007|13.631843|
| Margin RMSE |16.898746|16.891659|
| Total MAE |14.621056|14.621056|
| ML Brier |0.272226|0.272618|
| ML log loss |0.755830|0.754517|

Mixedrankings,correlated28games/fivedates andMLdate-sensitivity preventsuperiorityclaims. BothMLlosses exceedfixed50/50Brier0.25/logloss0.693147. NovemberMAE,RMSE,Brier,calibration,ROI andintervals unavailable until explicitoutcomejoinprotocolpasses andevaluationispredeclared. No prospectiveforecast,return,portfolio/Kellyvalidation oractualcashP&L. Forty-five selectedgameidentities acrossNovember/December are not45certifiedOOSgames.

## Tests and reproducibility

Researchfunction scripts/research/nba_november_outcome_coverage.py atc17c61182130a091274e339cc0a367ad3fb88a78;aggregateNOVEMBER_OUTCOME_0300.json at895d4e32c59ba6ba341ba46ed43150d5f7628ef7.
ScriptSHA256b1d77db81366c88fa0ec1fe2a2bffe4564777079132fdc58ba5616635bffa13c;
aggregateSHA2567c0b49801568d0b6bbdde20086a8e63f058d99bf8d9ae6830e4cc24e59fdba45.

Reproduce by importing modulea and calling r=a.validate(private_snapshot_path,original_archive_bytes,exact_midnight_manifest_bytes); serialize json.dumps(r,indent=2,sort_keys=True)+'\n'. No CLI,scheduler,DBwrite,originalscoreroraccountaccess. Tests pass fullrepeat,onepositiveclassifier,sevenreasonclassificationcases,alteredrawreceipt rejection,twoalteredinputrejections andunchangedDBhash. The17-game primary coverage gate remains incomplete by design; passing code tests does not turn the missingjoin into a PASS.

Previous02:00head Researchpathguard andVerifyrepositorycontracts bothsuccess,verifiedfresh. New-headCIseparate/pendingpublication. Publicchangesonlyresearchdocs/scripts,safeaggregates,provideridentityexceptionmetadata andfingerprints;no rawgame-score rows,privatebodies,accounts orwagers. Detailedreportingpolicyalreadycanonical.

## Decision and full plan

Decisionresearchonly:16officialjoins verified;oneexplicit label exception awaits bounded result-only protocol. No erroranalysis on a reduced16-gamecohort. This is the exact immediate blocker; no userfile-locationaction needed.

N20-01: original fit/selection provenance,33of47November6–11bridgecorroborations,andclock/inputavailabilitylimitsstillopen. These do not prove leakage.
N20-02: syntheticboundarycomplete;real0-day/first10validationpending.
N20-03: Novemberselection/coveragecomplete;fulladmissionpending.
N20-04: parameterandfeaturecheckscomplete;16/17strictoutcomejoinsverified;next explicit result-only Clippersidentitycheck,then predeclaredpairedretrospectivediagnostics ifsupported.
N20-05: closingpending06:00December21. Sameplan;22:00,23:00,00:00,01:00,02:00andthis03:00slotaccountedfor;04:00–06:00notyetdue.

Full39formalPlanBtasks:MOD-01inprogress,FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending. FrozenR3/R4/V3,PlanAoperational scoring,roles,tiers,sizingandauthorizationunchanged. No promotion ormerge. Independenteligibleworkremains.
