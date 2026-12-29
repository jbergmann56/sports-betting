# N28-04 — Recorded first-registration production

Manual continuation December29,2026 after2AM Central, night **20261228**. Latest verified scheduled checkpoint remains1AM. No2AM completed scheduled slot is claimed. Resume [source/seal](SOURCE_SEAL_REVIEW.md) at6f8213acb3bb9a4edaff9f0873882a76fa0f8411. Read live Page and current GitHub branch first; no Agent Instructions. [Protocol](REGISTRATION_PROTOCOL.md) at82997106e0bcbd4c1244e2666cb5be2768aadd1b saved before implementation; same nightly plan and scope.

## Objective, hypothesis and comparison baseline

Generate first_registration only after direct pinned-snapshot extraction and source/index checks. Hypothesis: supplied PASS flags,altered registration payloads,missing origin rows,foreign first-source provenance or impossible recorded chronology prevent report generation.

Baseline frozen R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030**; challenger R3 **NBA_AUTHORITATIVE_R3_20261029**; V3 **NBA_V3_FULL_MARKET_20261122** remains separate. Existing frozen config/core fingerprints unchanged. No fit,promotion,registry,runtime,capture,tier,sizing or PlanA changes.

## Sources, date range, coverage and inclusion rules

Three fresh scoped Drive metadata searches after **02:02:32 Central** returned **16 backup folders**,latest **db_backup_20261228T160646Z**; **23 NBA run-date folders**,latest **2026-12-28**; **0 newer capture folders**,no pagination cursors. Searches were restricted to the existing model-backup,NBA daily/runs and capture parents; captures filtered by created/modified time after2026-12-28T16:06:46Z. No current mutable data,private accounts or target finals queried. This is new metadata evidence,not a new snapshot-content audit. The prior57verified LIVE manifests/zero Dec29–Jan25 target records remain carried evidence.

Pinned actual snapshot remains **cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056**,505,602,048bytes. No actual source registrations/chunks/forecasts/prices were read this iteration. No old93-pair source audits,paper grading,attribution or completed test suites rerun. Fixture constructors and source-check functions are reused for integration.

All new verification tests use **one fictional Dec29 candidate**,opaque.bin snapshot bytes,mocked read-only catalogs,eight model source records and synthetic original copies. No SQLite fixture/database writes. Include exact NBA LIVE run,seven fixed model paths and one unique history prefix; exclude unrelated files from the projection. Origin SQL separately restricts NBA LIVE metadata. Future origin mappings after selected insertion are omitted; a selected origin row is mandatory for every source.

## Method, chronology and report boundary

The new extractor hashes snapshot bytes before/after,opens URI mode=ro&immutable=1,sets query_only and reads only selected run metadata,input/source mappings,first-registration metadata and origin input rows. It reads no source chunks or game results. Require one run,unique selected paths,one history path,source hash/schema,valid timezone timestamps,unique origin rows and selected input membership.

It returns canonical source-only bytes before candidate hashing. Callers pin those bytes as registration_evidence. The report producer executes extraction again and requires exact supplied-byte and candidate-digest equality; declared flags or foreign JSON cannot substitute.

Require candidate input cutoff/insertion clocks equal extracted clocks; every core source registration<=index registration<=run insertion<tip. Forecast freeze<=first registration matching candidate R3/R4 values. First-source provenance must match a selected or earlier/sibling origin whose insertion follows registration and is no later than selected insertion. Foreign provenance is allowed only for features,history or captured quotes,never forecasts,index or manifest. Identical hashes alone do not override missing origin membership.

The producer then executes the existing source-byte/core-index verification,including chunk/source hashes and three original-copy comparisons. These are verification dependencies,not reruns of the old53-group source/seal test suite or a real cohort. Its proof binds the direct projection and both checked-source proof digests. Wrapper finish is not an independent witness.

**PASS scope is recorded metadata equality and recorded chronology. Independent original archival existence and wall-time authenticity remain EXTERNAL_REQUIRED.** No model eligibility or untouched certification is established by this report alone. Feature/history truth remain separate checks.

## Results and validation

[Producer](../../../../scripts/research/nba_recorded_registration_report.py) at **050a2cf7369d30c80ba617ab5b6258837433724a** and [tests](../../../../scripts/research/test_nba_recorded_registration_report.py) at **17e01dcc00fefbc6ff0a4d6becf28c3fa62de57a** passed **53 new registration-specific synthetic groups**. Fourteen exact source modules were read back from GitHub,staged unchanged and the new suite repeated with identical result. The prior source/seal suite also has53 groups;these are distinct suites,not repeated or combined model samples.

| New result | Verified |
|---|---:|
|Fictional base candidate games|1|
|Source registration records|8|
|New report categories|1|
|Source/seal checks executed as dependencies|2|
|Synthetic producer categories now covered|4 of6|
|Real reports/admissions/evaluations|0|
|Target game results queried|0|
|Certified untouched pairs|0|

Tests cover deterministic origin/input order,input immutability,future-origin omission,valid reused input,missing/duplicate/foreign selected origins,provenance without origin,registration after origin,late origin,foreign forecast/index/manifest first source,source after index,index after insertion,forecast registration/freeze mismatch,missing timezone/provenance,run/path/metadata ambiguity,source/hash/run/clock/payload tampering,altered original copies and chunks,outcome contamination,verifier pin,read errors/connection closure,snapshot mutation and required binder compatibility.

One generated registration report binds alongside **five explicitly fictional** other reports. This checks the new interface;it does not claim all six reports are real. Earlier producer paths for provider/source/seal are separately tested,not invoked as a fully real six-report pipeline. Safe aggregate [results](REGISTRATION_RESULTS.json) preserve zero-real-data classification.

## Quantitative interpretation and limitations

Producer-category synthetic coverage advances **3/6 to4/6**,not a new game sample. New real MAE,RMSE,Brier,log loss,calibration,return/ROI,Kelly and cash P&L are **unavailable**. No numerical model comparison was recomputed.

Earlier evidence remains separate: **2,632 historical pairs**,**154 graded retrospective captures**(65prior plus89Dec15–27,unpooled),**4pendingDec28 finals**,**0certified untouched pairs**. The prospective Dec29–Jan25 window and fixed earliest capture selection precede outcomes;authenticate/normalize/bind/lock before any admitted unique finals. No target outcomes read here.

Remaining substantive gates: original fit/selection execution,nested fold forecasts,historical feature/quote availability,independent archive/clock authentication,and actual disjoint post-freeze prospective data. No newer connected source identified in this refresh. This is a source coverage limitation,not evidence of failed operational capture or a zero-event slate.

## Decision, full plan status and exact next task

Close only the synthetic recorded-registration producer substep. MOD-01 prospective comparison remains in progress;no promotion. N28-01 discovery/N28-03 synthetic eligibility complete,N28-02 original execution open,N28-04 now4/6 producer categories tested but real admission/evaluation open,N28-05 due6AM.

Formal **39tasks:0complete,1in progress,7partial,31pending**. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending. Existing descriptive decisions remain unchanged.

Exact next: refresh scoped newer target-source metadata at next scheduled run. With new candidates,verify original/source/index/receipt/recorded-registration plus independent provenance and history/features,derive normalized metadata,bind reports and lock private admission before admitted game results. If still absent,preregister and test **history_availability** report production using verified source schemas/synthetic records,then feature_parity. Never count flags or fictional fixtures as prospective validation. Preserve frozenR3/R4/V3 andPlanA.

Update/read back existing Page with current/manual evidence,last completed night and all39 tasks;retain manual/scheduled distinction. Existing hourly job stays active and resumes this successor. [PR60](https://github.com/jbergmann56/sports-betting/pull/60) remains draft/unmerged.
