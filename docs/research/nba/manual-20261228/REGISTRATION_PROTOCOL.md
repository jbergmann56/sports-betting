# N28-04 — Recorded first-registration producer protocol

Recorded before implementation on December29,2026 after2AM Central, night20261228. Manual goal continuation; latest verified scheduled slot remains1AM. Resume SOURCE_SEAL_REVIEW.md at6f8213acb3bb9a4edaff9f0873882a76fa0f8411. Same plan,scope and frozenR3/R4/V3;noPlanA change.

## Objective and bounded method

Hypothesis: a first_registration report cannot be generated from a supplied PASS flag,foreign registration payload,missing origin row or impossible recorded chronology. Build a read-only immutable/query-only extractor for exact NBA LIVE run metadata,eight model source mappings,first-source metadata and per-hash origin input rows. Canonical normalized source-only bytes must be pinned as registration_evidence before candidate hashing. The report producer will execute extraction again,require exact byte equality and execute the existing source/index checks,then compare recorded first registrations and origin references against candidate clocks and pins.

Require unique selected input mapping and exact source metadata,selected run among origin input rows,matching first-source provenance at selected or earlier/sibling run,registration no later than matched origin insertion,core source registration no later than index registration,forecast freeze<=registration,index<=selected insertion<tip. Preserve independent source/capture run IDs and approved feature/history/quote reuse. Reject forecast/index/manifest foreign provenance,duplicate/missing paths,foreign/duplicate/malformed evidence,snapshot mutation and outcome-contaminated candidates. Do not treat wrapper finish as independent evidence.

The PASS scope is recorded metadata equality and chronology only. It does not attest independent wall time,original archival existence,feature/history truth,statistical fit or untouched eligibility. No real candidate or target result queries authorized before admission locks. New tests use opaque.bin snapshots,mocked readonly metadata and synthetic fixtures,no SQLite fixtures/writes. Do not rerun completed cohorts/suites;reuse fixture constructors only.

## Fresh metadata evidence

At the manual continuation after02:02:32 Central,three scoped Drive searches returned16 backup folders(latestdb_backup_20261228T160646Z),23NBA run-date folders(latestDec28),zero newer capture folders;no pagination cursors. This is a new metadata refresh,not a new snapshot scan. Carry forward57verified LIVE manifests/zero target records from prior snapshot checks. No actual forecasts,prices or outcomes read. Scheduled2AM status is not claimed.

## Acceptance and deliverables

Require deterministic output under row ordering,input immutability,strict projection/hash/schema checks,negative provenance/clock/pin/read-error cases,and required report binding. Publish tested producer/tests/safe counts and detailed review under research paths,repeat exact saved GitHub source,pass required repository CI,update PR60/existing Page/job handoff. Close only this synthetic substep;formal statuses unchanged. Next history_availability then feature_parity if no new target sources.
