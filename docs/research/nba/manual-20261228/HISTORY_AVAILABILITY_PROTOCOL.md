# N28-04 — History availability source-adapter protocol

Recorded December29,2026 after02:10:10Central,night20261228,manual continuation. Latest verified scheduled slot1AM. Resume REGISTRATION_REVIEW.md ataf3eba8eb863e761b4749965c9f541ed2c121971;same plan/no operational changes. Read current Page/no Agent Instructions and latest branch. No new source inventory here;last refresh after02:02:32 unchanged.

## Objective and scope

Hypothesis: same/later slate history,stale/duplicate records,altered raw score bytes,late capture retrieval,foreign identities or score mismatches cannot produce history_availability PASS. Inspect only verified schemas/code and one saved CSV header before implementation. Sources at8ae7c05c9fbd21e9a0281a84dd5cea55ab5fe8c0:gambling/results/espn.py,0007_espn_results.sql,prior nba_dec17_receipts.py. The eleven-column history header matches NBA_HISTORY_COLUMNS. No actual history rows or old cohorts re-audited.

First implement the ESPN_SCOREBOARD adapter. Require every input row's original source to be supported before full report generation;non-ESPN base rows produce explicit UnsupportedHistory,not PASS,not silently skipped and not a rejection of an actual candidate without separate review. Do not claim mixed-source full-history verification from a recent subset.

Validate complete history pin/schema,unique game keys/physical date-matchup and ESPN IDs,strict prior slate dates,maxdate matching candidate history_last andage1..7,finite nonnegative integer scores and exact builder identifiers/flags/season. Use original Eastern date convention from collector;compare prior date to target Central slate as existing protocol requires.

Open snapshot immutable/read-only/query_only,verify before/after hashes and selected NBA LIVE run/history input pin. Query only original capture metadata by source prefix/NBA. Reject ambiguity,nonprior requested date,wrong NBA scoreboard URL and retrieval after scoring start BEFORE querying source body. No stricter quote-input-cutoff or external time-signature rule added. Source body must match length/SHA and captureID=sha256(body+retrieval). Match exact final event/competition,identity,date,scores to history and unique parsed observation. Inspect only conflict metadata for the prior source game;conflict recorded before scoring start prevents PASS,later conflict is not used to rewrite original eligibility. Never query official target finals.

ESPN-only complete supported histories may emit a typed history_availability report/private proof after checks. Independent archive/clock authenticity and other source categories remain external. Test one fictional future candidate with prior synthetic finals,mocked readonly queries and opaque.bin,no SQLite fixtures/writes. Test unsupported source explicitly,all provenance/date/timing/hash/identity/score/conflict guards,immutability/determinism and binding.

## Deliverables and acceptance

Save producer/tests/safe results and full review,exact saved-source repeat and required CI. Update PR60,PLAN_B,existing Page/readback and hourly handoff. Count only synthetic adapter substep as complete;full historical base provenance remains open. Preserve39task statuses,2,632historical/154retrospective/fourpending/zerountouched separately,frozenR3/R4/V3 andPlanA. Next feature_parity then unresolved base provenance/source checks where evidence permits;target admission locks before outcomes.
