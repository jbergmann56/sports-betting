# N28-04 — History availability: ESPN source adapter

Manual continuation December29,2026 after **02:10:10 Central**,night **20261228**. Latest verified scheduled checkpoint remains1AM;no completed2AM scheduled slot claimed. Resume [recorded registration](REGISTRATION_REVIEW.md) ataf3eba8eb863e761b4749965c9f541ed2c121971. Read live Page and latest GitHub branch first;no Agent Instructions. [Protocol](HISTORY_AVAILABILITY_PROTOCOL.md) at5117a62d0c9a7b0e21158d516ce90255104291db recorded before implementation. Same nightly plan,manual work separate.

## Objective, hypothesis and baseline

Produce history_availability only after verifying original prior-score sources and recorded pre-scoring availability. Hypothesis: same/later slate data,stale/duplicate history,altered raw score bytes,late retrieval,foreign identity/score or known prior conflict cannot produce a passing report. Unsupported historical base provenance must never be silently skipped.

Frozen R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** is baseline,R3 **NBA_AUTHORITATIVE_R3_20261029** challenger,V3 **NBA_V3_FULL_MARKET_20261122** separate/frozen. No refit,promotion,operational scoring,capture,registry,runtime,tier,sizing or PlanA changes.

## Exact sources and population

Read source code at **8ae7c05c9fbd21e9a0281a84dd5cea55ab5fe8c0**:gambling/results/espn.py, database migration0007_espn_results.sql, prior nba_dec17_receipts.py and source/history-to-feature verification. One existing saved history CSV header has exactly the same **11 columns** as NBA_HISTORY_COLUMNS. Only that header was read;**zero actual history rows,scores,forecasts,prices or target results**. No old93-row/93-pair audits,grades or attribution rerun.

The verified collector uses ESPN_SCOREBOARD source references,captureID=SHA256(body+retrieved timestamp),Eastern game dates,the documented Clippers alias,and immutable capture/observation records. These existing conventions define this adapter. No new external time-signature rule or stricter quote-input-cutoff rule is added.

All new tests use **one fictional December29 target candidate**,**three synthetic prior history rows datedDecember27–28**,**two synthetic original score captures**,mocked read-only snapshot queries and opaque.bin files. Additional controls test the seven-day boundary withDecember21–22 prior rows. No SQLite fixture/database writes.

No new metadata refresh in this iteration. The prior fresh check after02:02:32Central found16backup folders(latestDec28T160646Z),23NBA run-date folders(latestDec28),zero newer captures,no cursors. Pinned actual snapshotcc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056,505,602,048bytes remains unchanged. Prior57LIVE manifests/zeroDec29–Jan25target records are carried evidence,not rescanned here.

## Method and exact evidence boundary

Require pinned full history bytes,exact header/row widths,nonempty unique game keys,unique canonical date/away/home identities and ESPN IDs,correct builder keys/season/flags,finite nonnegative integer scores. Every history date must precede target slate;maximum must equal candidate history_last and be1–7days old. The existing Eastern source-date convention is retained;the target slate remains Central.

**Every supplied row must have supported ESPN_SCOREBOARD provenance for a full report.** Non-ESPN/mixed base sources produce explicit unsupported-source failure rather than a partial PASS. This is a real coverage limitation of the adapter,not proof that original base evidence is absent globally.

Open the snapshot with immutable/read-only URI and query_only;verify full fingerprint before/after. Match selected NBA LIVE run metadata and its unique exact history source pin. Read only original source-capture metadata by NBA/source prefix,requiring unique match,prior requested date,original NBA scoreboard URL/date and retrieved time no later than recorded scoring start. These checks occur before querying that raw score body.

Verify original body length/SHA and captureID from exact body+retrieval bytes. Match a unique completed/post ESPN event and competition,one away/one home,prior Eastern date,game start no later than retrieval,documented team identity and exact scores to both history and unique parsed observation. Raw JSON duplicate keys,duplicate event IDs and identity ambiguity cannot pass.

Only conflict metadata for those prior source games is read. A conflict recorded by scoring start prevents PASS;later conflict metadata does not alter the original recorded eligibility or proof. Tests verify future-conflict output invariance. No official target-final queries.

Emit one typed report and private evidence proof with source-capture pins,prior game matches,full supported history coverage and the cutoff basis RECORDED_SCORING_START. Independent archival existence/clock authenticity remain EXTERNAL_REQUIRED. Raw feature reconstruction and other audit categories are separate.

## Numerical verification results

[Producer](../../../../scripts/research/nba_history_availability_report.py) at **8b49d551e753de823c92840b665a739dfec57681** and [tests](../../../../scripts/research/test_nba_history_availability_report.py) at **1a910bb8c6fd63c9857f4a761c2f5cba29a02c80** passed **81 history-specific synthetic groups**. Thirteen exact modules were read back from GitHub,staged unchanged and repeated with the identical result. The earlier provider suite also has81 groups;these are distinct test suites,not new model observations. An initial77-group development pass was expanded by four boundary/representation tests before publication;81 is the final count.

| New evidence | Verified |
|---|---:|
|Fictional target candidate games|1|
|Synthetic prior history rows|3|
|Synthetic original captures|2|
|Raw and parsed score matches|3|
|New producer categories tested|1|
|Synthetic producer paths now covered|5 of6|
|Real reports/admissions/evaluations added|0|
|Actual history rows read|0|
|Target game results queried|0|
|Certified untouched pairs|0|

Tests cover hashes/schemas/widths/date/recency,duplicate keys/canonical aliases/ESPN IDs,unsupported sources,season/flags/score domains,run/input mapping and clocks,capture metadata/body/provenance,late-body-read prevention,raw identities/finality/dates/scores,parsed observation mismatches,known/future conflicts,read failures/closure,source mutation,immutability/determinism,seven-day boundary,TEXT bodies,wrapped raw scores and required binder compatibility.

One generated history report binds with **five explicitly fictional** other categories. Five of six categories have tested producer paths,but the history path is ESPN-only;this is not five completed real audits or full mixed-history coverage. [Safe results](HISTORY_AVAILABILITY_RESULTS.json) preserve this distinction. Existing completed suites were not rerun;only fixture constructors/dependencies reused.

## Interpretation, uncertainty and missing evidence

The synthetic history adapter substep advances. **Full actual historical-base availability remains open**:supported ESPN rows cannot stand in for non-ESPN base rows. A base-source adapter needs its own original bytes,source lineage and recorded availability evidence. No real history corpus was evaluated here,and no actual admission decision is made from this unsupported condition.

No new MAE/RMSE,Brier/log loss,calibration,paper returns/ROI,Kelly or actual cash P&L. Those metrics are unavailable for a new eligible cohort. Preserve **2,632historical pairs**,**154graded retrospective captures**(65prior+89Dec15–27,unpooled),**fourpendingDec28 finals**,**zerocertifieduntouched pairs** separately.

Original fitting/selection execution,nested fold forecasts,historical feature/quote availability,independent source/archive/clock authentication and new disjoint post-freeze data remain unresolved. No promotion or operational decision changes. No input from user required for the next synthetic feature-parity step.

## Full status and next task

N28-01 discovery/N28-03 synthetic eligibility complete,N28-02 original execution open,N28-04 now five typed producer paths tested with history restricted to ESPN and actual mixed-history/prospective gates open,N28-05 due6AM. Latest verified scheduled slot1AM;manual source metadata after02:02:32carried forward.

All **39tasks:0complete,1in progress,7partial,31pending**. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Next scheduled run:check newer target-source metadata. With candidates,authenticate source/index/receipt/registration and complete actual history/feature evidence,normalize/bind/lock private decisions before admitted unique finals. Without new targets,preregister/test **feature_parity** production against frozen code/parameters and independently rebuilt features;then resolve historical-base provenance/source adapters where evidence permits. Unsupported base sources must remain explicit,never PASS from flags or recent subset coverage. Do not rerun reviewed cohorts or completed suites without changed inputs/new failure.

Update/read back same Page retaining both headings,last completed night,all39tasks and manual follow-ups. Update existing active hourly handoff and [draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Preserve frozenR3/R4/V3 andPlanA.
