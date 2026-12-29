# N28-04 — Original frozen-base lineage narrowed

Manual continuation December29,2026 after **02:46:05 Central**,night **20261228**. Same nightly plan,latest verified scheduled1AM,2AMunverified. Resume [combined flow](VERIFIED_FLOW_REVIEW.md) atadc57eaa1ab1d3ef1288b285dcb0c31b6101ce85. Read Page/no Agent Instructions/latest branch first. [Protocol](BASE_LINEAGE_PROTOCOL.md) atcef859ad91fd68bc3f1224bcab3c7853c460e3e9 saved before the full comparison.

## Objective, hypothesis and baseline

Identify the original immutable source behind non-ESPN history rows and its exact coverage. Hypothesis:the model-input values of the frozen-base subset match a dated original artifact recorded before December forecasting. Do not infer full-history provenance or fitting execution from source labels alone.

Frozen R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** stays baseline,R3 **NBA_AUTHORITATIVE_R3_20261029** challenger,V3 **NBA_V3_FULL_MARKET_20261122** separate. No forecasts calculated,no fit/refit,promotion,registry,runtime,capture,tier,sizing orPlanA change.

## Sources, dates, populations and cutoff

Original base:[legacy_models/nba_r4/data/history.csv](https://github.com/jbergmann56/sports-betting/blob/39a8f89f2b7d33ab10f39145db87638083c866cd/legacy_models/nba_r4/data/history.csv),recorded commit **39a8f89f2b7d33ab10f39145db87638083c866cd**,author/committer **2026-11-12T22:07:32Z**. Path-specific commit query and complete immutable tree returned blob **cd90e3464ee8403f9eb35ffbfd9ea44decd87551**,**1,615,763bytes**. Existing permitted local bytes match its Git blob objectID and SHA256 **a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607**.

This base has **10,295unique rows**,dates **2018-10-16–2026-10-29**,eleven columns. Its source labels include8,909FROZEN_V27_MASTER and1,386other frozen extension records. This catalog does not establish statistical fitting membership.

One previously pinned input:**inputs/nba_history_through_2026-12-16.csv**,SHA256 **6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61**,**1,718,655bytes**,**10,620rows**,dates **2018-10-16–2026-12-16**,retrospective December17 slate. Exact hash/path has one NBA LIVE source reference,**NBA_LIVE_20261217T182236Z_2026-12-17**. Recorded input cutoff2026-12-17T18:22:26Z;source registration2026-12-17T18:23:03.889236Z,prior to run insertion. Recorded Git/source clocks are stated evidence,not independent wall-time attestation.

Read unchanged snapshot **cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056** in mode=ro&immutable/query_only,with before/after hashes. Query only exact input/source metadata:no chunks,forecasts,accounts,official finals or grades. Actual history contains10,394non-ESPN rows and226ESPN_SCOREBOARD rows. Exclude the226from source-value comparison;do not relabel them newly verified.

No newer-target-source inventory this iteration. Last after02:02:32Central refresh still16backups/latestDec28T160646Z,23NBA date folders/latestDec28,zero newer captures/no cursors. Prior57LIVE/zeroDec29–Jan25target records carried forward.

## Method and numerical findings

Authenticate original base bytes to the independently retrieved immutable Git descriptor. Parse exact schema/unique keys. Join non-ESPN rows by key,compare all eleven text fields,and separately compare seven model-input fields:key,date,season,away,home andtwo scores. Score values use exact Decimal equality.

This new original-base question does not repeat the93-pair source audit,December grades,historical errors/attribution or the resolved82score-source differences. Publish only safe aggregates,not raw rows or per-game source URLs.

|One retrospective history input|Rows|
|---|---:|
|Total input|10,620|
|Non-ESPN rows considered|10,394|
|Matching original base on seven model-input values|**10,295**|
|Exact eleven-field text matches|1,386|
|Equal values with score-format differences only|8,909|
|Keys outside this particular base artifact|**99**|
|ESPN rows excluded from source re-audit|226|

**99.05%** of non-ESPN rows match this original base at model-value level. Actually compared **72,065fields**(10,295×7). The72,758candidate fields include693behind missing keys;these were not compared. Among matched keys there are no numeric score differences. The8,909text differences concern both score representations,with equal numeric values and identical other fields. This is serialization lineage,not a reopened model attribution result.

The **99uncovered rows** span **October30–November11,2026**:
|Input source claim|Rows outside this base|
|---|---:|
|ESPN game URL labels|52|
|FROZEN_NOV11_SCRIPT_MANUAL_FINALS|31|
|2026-11-11_CROSS_VERIFIED_KP_SPORTS_AND_WHYNBA|10|
|ARCHIVED_ESPN_20261110_FINALS|6|
|Total|99|

Labels are claims,not newly authenticated original bodies. Missing from this artifact does not mean absent globally or wrong. Current result is **PARTIAL_OR_UNMATCHED**,not full history PASS.

## Tests, reproducibility and interruption

[Auditor](../../../../scripts/research/nba_frozen_base_lineage.py) at **2a3c2543202bfd413eb255302d0365ea0a090afb** and [tests](../../../../scripts/research/test_nba_frozen_base_lineage.py) at **f671e26d7f6801fd2a4d1751421c6b2938da0780** passed **32synthetic groups**. Seven exact modules were fetched from GitHub/staged unchanged;tests and actual lineage computation repeated with identical membership counts. Initial22controls expanded to32with scoped metadata/safe grouping checks before publication. No completed old source cohort/suite rerun.

Controls cover Git/SHA/size/schema/keys/date/scores,representation/value distinctions,missing-key comparison denominator,source grouping,strict metadata SQL,readonly/query-only URI,run/source membership,recorded chronology,snapshot mismatch,read errors/closure andsame-day cutoff.

The executor disconnected **after** the verified saved-source repeat. A later date probe failed before report persistence. It adds no failed analysis result and does not invalidate prior passes. No post-disconnect computation or source refresh claimed. Reports/Page/handoff are persisted independently through connected services;recheck executor before any subsequent local analysis.

## Decision, interpretation and limitations

New conclusion:this dated original base accounts for **10,295model-input rows** in the inspected actual history. Unsupported non-ESPN scope is narrowed from10,394rows to99not covered by this base. An adapter may use only verified membership plus the documented score-serialization transform.

This does not certify the99extension sources,the226ESPNsources,original raw official score truth,original statistical fit/selection execution or prospective validation. No new MAE/RMSE,Brier/logloss,calibration,return/ROI,Kelly orcash P&L. No target forecasts/outcomes evaluated,no real model audit report/admission produced.

Preserve **2,632historical pairs**,**154graded retrospective captures**(65prior+89Dec15–27unpooled),**fourpendingDec28 finals**,**zerocertifieduntouched** separately. No promotion or operational decision changes.

## Full status, blockers and exact next task

N28-01 discovery/N28-03 synthetic eligibility complete,N28-02 original execution open,N28-04 synthetic combined flow complete and original-base scope narrowed,but full historical-source/prospective gates open,N28-05 due6AM. Latest verified scheduled1AM,2AMunverified;manual progress adds no slot credit.

All **39tasks:0complete,1in progress,7partial,31pending**. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Next scheduled slot:refresh newer target metadata. Independently locate immutable original **October30–November11 extension artifacts** covering the99missing keys,beginning with already recorded November11/source references. Inspect key/source/date coverage first;do not redo numeric attribution or broad inventories. Recheck executor;if offline,advance connected GitHub metadata/reference lookup. Full mixed-history reporting stays blocked until all source scopes are supported;technical blocks must not create permanent prospective rejection locks.

With actual new eligible candidates,complete full source/history/feature verification,normalization/binding/private locks before admitted unique finals. No user input needed for the next artifact-reference lookup. Update/read back same Page with both headings,last completed night,manual follow-ups/all39tasks,active hourly handoff and[draftPR60](https://github.com/jbergmann56/sports-betting/pull/60). Preserve frozenR3/R4/V3 andPlanA.
