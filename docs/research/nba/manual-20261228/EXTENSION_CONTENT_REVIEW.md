# NBA Plan B — manual extension receipt/content review

**December 29, 2026, after the scheduled 3 AM run; night 20261228.** Final local verification timestamp 03:25:51 Central. This continuation is manual, not scheduled 4 AM or a retroactive 2 AM pass. Same nightly plan; N28-04 / MOD-01 remains priority. Plan recorded before analysis in [EXTENSION_CONTENT_PLAN.md](EXTENSION_CONTENT_PLAN.md) at **a06f203bb37bdd9361fb12a247f5797b953dc144**. Resumed [3 AM checkpoint](../night-20261228/CHECKPOINT_0300.md) at9f9d14e4dbce7deeebff63f7ad78a83ae2f346be; PR60/Page read first, no Page Agent Instructions present.

## Objective, hypothesis and baseline

Verify whether the 24 original receipt references behind 99 October30–November11 extension records resolve to archived provider bytes and agree with the scores in the current model history. Baseline:99identities covered (94exact+5documentedClippers aliases),zero score comparisons andzero authenticated receipt bodies. This is historical input-content research,not a new forecast/outcome evaluation.

R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline;R3 **NBA_AUTHORITATIVE_R3_20261029** challenger;V3 **NBA_V3_FULL_MARKET_20261122** separate. No scoring,quote refresh,fit/refit,promotion,registry,runtime,capture,tier,sizing orPlanAchange.

## Exact sources, population and chronology

Current input **inputs/nba_history_through_2026-12-16.csv**,SHA256 **6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61**,1,718,655bytes,10,620rows,2018-10-16–2026-12-16. Select only99non-ESPN extension keys absent from datedR4base. Exclude10,295already reviewed base rows and226ESPN_SCOREBOARD rows from new validation. The base is used only to select this previously unverified scope,not re-audited.

Original **NBA_V414_CONSOLIDATED_OFFLINE.zip**,Library **libfile_1419ee17373481919b416e7261e861d7**,version1,27,164,314bytes,SHA256 **52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65**. Exact member **platform/live_platform/runs/0507e090db46448dbee606da/HISTORY_ASOF.csv**,3,124,753bytes,SHA256 **0c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e**,10,466rows,2018-10-16–2026-11-21. The99selected records all say **ESPN_COMPLETED_API** in provenance,with empty source/source_sha256 fields.

Followed those99records'24distinct receipt hashes to exact ESPN_TEAM_2027_* metadata/raw files under **platform/live_platform/receipts/**. All24bodies are ESPN team-schedule API responses from **site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id}/schedule?season=2027&seasontype=2**,not new live queries. Complete safe24-file metadata/body digest manifest in [EXTENSION_CONTENT_RESULTS.json](EXTENSION_CONTENT_RESULTS.json) at **893c63d03b552b1c6611f738f575d9649a0c9d94**. No raw bodies or game-level scores in public Git.

Archive/member hashes were recorded in [NOVEMBER_COHORT_0000.json](https://github.com/jbergmann56/sports-betting/blob/8ceb700acdf2add2c035c233ca45ed2bebc58752/docs/research/nba/night-20261220/NOVEMBER_COHORT_0000.json),commit8ceb700acdf2add2c035c233ca45ed2bebc58752,recorded2026-12-21T06:05:11Z. This dated pin precedes the future December29–January25window;it does not independently attest the original claimed November22receipt times or pre-December17availability.

All99row observed clocks equal their receipt received clocks: **2026-11-22T19:41:48.160574Z–19:42:04.076835Z**,before associated recorded run quote **19:48:30.740079Z**. Each receipt's request precedes receipt and associated run. Each selected event start matches the original member start and precedes the source request. Eastern calendar date/season match all99. Original metadata has **0/24 HTTP Date values** and **0/24 provider quote creation times**. Recorded clocks remain recorded evidence;no new trusted-time requirement is introduced.

## Methods and new numerical findings

Authenticate full archive/member bytes before selecting original records. Resolve receipt metadata filenames only from24referenced hash prefixes;bind full SHA256,exact source URL,raw filename,recorded clock andmetadata schema. Verify each raw body digest before JSON interpretation. Match unique provider event ID,one competition,completed final,season,participating team/home-away roles andstart/date. Require finite nonnegative integral scores andprovider numeric/display equality. Compare each provider score with both pinned history andcurrent input,using only established LosAngelesClippers↔LAClippers aliases. Duplicate identities/events,ambiguous references,tampered bytes,unsupported schema andlate recorded clocks fail without a result;runtime interruptions propagate.

|Measure|Before this continuation|Verified now|
|---|---:|---:|
|Identity matches|99/99|Unchanged;not new game credit|
|Original raw receipt bodies bound to recorded SHA256|0/24|**24/24**|
|Authenticated raw receipt bytes|0|**22,270,360**|
|Current/original/provider game score pairs matched|0/99|**99/99**|
|Individual score fields verified|0/198|**198/198**|
|Score differences|Unavailable|**0**|
|Exact keys / documented aliases|94/5|94/5|
|Other completed finals / overtime finals|Unavailable|95/4|
|New model evaluations/admissions|0/0|**0/0**|

|Current input source claim|Verified score pairs|
|---|---:|
|ESPN game URLs|52|
|FROZEN_NOV11_SCRIPT_MANUAL_FINALS|31|
|Nov11cross-verifiedKP/WHYNBA|10|
|ARCHIVED_ESPN_20261110_FINALS|6|
|Total|**99**|

These31manual-label rows andthe othergroups have independently byte-checked archived ESPN response support within this source package. This resolves their extension score-content uncertainty;it does not rewrite original labels,certify fitting membership or certify independent original timing.

## Tests, failures and reproducibility

New [checker](../../../../scripts/research/nba_extension_receipt_content.py) at **1e74d839b5eee5c72de22e32de06e276f14ecd91**,new [controls](../../../../scripts/research/test_nba_extension_receipt_content.py) at **9a399d92576815dcbe8197fa0e54073e0bfb15ce**. **56new synthetic control groups passed**,followed by an exact **three-module GitHub-source repeat** (new checker/tests plus unchanged identity dependency) that reproduced allactual aggregates and24pins exactly. Old completed standalone suites/cohort audits/grades/attribution were not rerun.

Controls include source/body pin tampering,source URL/query/schema/path/clock bindings,missing/duplicate identities/events,wrong teams/seasons,unfinished finals,score conflicts/nonfinite/fractional/bool values,documented aliases,shared-receipt deduplication,late-metadata stopping before body access,outer archive pins,andpropagated runtime interruption. Fictional fixtures addzero model validation.

A discovery-only JSON print initially failed to serialize tuple counter keys;the output format was corrected. The first actual checker attempt stopped before receipt reads because its filename regex omitted hyphens in the verified original date format. Corrected the format andadded a filename-clock regression guard. The final56-group/source repeat andactual result above are the verified result;no interrupted/prototype attempt is counted as a pass. No source data changed.

## Decision, uncertainty and performance implications

Close this bounded **99-pair extension score-content /24-body digest integrity substep**. Status **CONTENT_MATCHED_RECORDED_CLOCKS_ONLY**. Do not issue a full historical-availability PASS or prospective admission. Outer archive/source integrity and recorded chronology are nowexplicit;independent original receipt existence/timing and actualfit/selection/nested execution remain distinct unresolved matters. The source pin before the prospectivewindow may be used within its supported scope without pretending it proves originalNovember timing.

No target-window finals or new forecast scores observed. No new MAE/RMSE,Brier/logloss,calibration,error intervals,return/ROI,Kelly oractualcash P&L;unavailable for a new eligible cohort. This is source-data verification,not retrospective model comparison,prospective validation orcash evidence.

Preserve **2,632historical pairs**,**154graded retrospective captures**(65earlier+89Dec15–27,unpooled),**fourpendingDec28finals**,**zerocertifieduntouched**. Counts unchanged.

## Full plan status and exact next task

Same night20261228. N28-01discovery andN28-03synthetic eligibility complete;N28-02original execution open;N28-04source/prospective gate in progress with identity andextensioncontent substeps nowcomplete;N28-05due6AM. Latest verified scheduled3AM;2AMunverified. No new source-metadata refresh here;last actualrefresh is3AM (16backups/latestDec28T160646Z,23NBAdatefolders/latestDec28,zero newer captures). Prior57LIVE/zero targetrecords remains carried evidence.

Formal39tasks: **0complete,1in progress,7partial,31pending**. MOD-01in progress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09,FEAT-02–11,EXT-01–10,SIZE-01–09pending. No promotion.

**Next:** read the existing history producer/report contract and map supported mixed-source verification:dated frozenR4base reference plus the newly verified99extension/24receipt evidence,keeping source content,recorded availability andindependent archival limits separate. Implement/test a research-only adapter only against the verified contract/schema;do not silently pass unreviewed source rows or replay old cohorts. At nextscheduledslot refresh newtargetmetadata;with actualcandidates verify originals/source/index/receipts/registration/history/features,normalize/bind/private-lock before admitted unique finals. No user action needed for the next schema check.

Refresh/read back same Page,current status/manual note/both headings/lastcompletednight/all39tasks. Save exact handoff inPLAN_B/PR60/activejob. All frozenreleases andPlanAunchanged.
