# NBA Plan B — manual mixed-history source partition review

**December29,2026 after3AM;night20261228.** Local verification timestamp **03:36:30Central**. Manual continuation,not a4AM run andnot a retroactive2AM pass. Latest scheduled3AM;2AMunverified. Resume [extension content](EXTENSION_CONTENT_REVIEW.md) at **026e9dd1be69be36e62a4399edd20038d0eca8a0**. Read live Page/no Agent Instructions andPR60first. Plan [MIXED_HISTORY_PLAN.md](MIXED_HISTORY_PLAN.md) at **a7068030f95a68a4d13813fdcadbed57db34bc3c** recorded before contract analysis;[contract finding](MIXED_HISTORY_CONTRACT.md) at **5d751df1c4552ec97dbfc586ab1a613581fed37f** recorded before implementation.

## Objective, hypothesis and comparison baseline

Can supported history source classes be mapped completely and unambiguously without mistaking a frozen reference or recorded-clock claim for an authenticated source report? Baseline is the existing all-ESPN history producer,which explicitly blocks mixed sources. Preserve the five existing history assertions,especially raw_score_source_match andno_later_information.

R4 **NBA_PREVIOUS_PRODUCTION_R4_20261030** remains baseline;R3 **NBA_AUTHORITATIVE_R3_20261029** challenger;V3 **NBA_V3_FULL_MARKET_20261122** separate. This is research-only parser/contract work. No model scores,features,quotes,fit/refit,promotion,registry,runtime,capture,tier,sizing orPlanAchanges.

## Exact sources, coverage and new population

Code/schema reads at plan successor **a7068030f95a68a4d13813fdcadbed57db34bc3c**:
- scripts/research/nba_history_availability_report.py
- scripts/research/nba_audit_report_binding.py
- scripts/research/nba_source_seal_reports.py
- scripts/research/nba_verified_admission_flow.py
- existing HISTORY_AVAILABILITY_PROTOCOL.md andsafe BASE_LINEAGE_REVIEW/RESULTS.

One guessed binder filename was unavailable;the actual imported nba_audit_report_binding.py was read. No missing-code result was used as evidence. No actual CSV rows,provider bodies,new source inventory,forecasts or target finals were read in this iteration. Reused only the unchanged identity helper code and synthetic builders.

New tests use **three fictional prior rows**,December27–28,for a fictionalDecember29target:one frozen-reference row,one extension-reference row andone ESPN capture-required row. Base/extension availability records andcandidate-context digest are fictional. Boundary controls use the same synthetic data with changed dates,labels,keys,pins orclocks. No database fixture/writes.

Carried actual evidence,not recomputed here:one10,620-row input (2018-10-16–2026-12-16) partitions conceptually into10,295frozen-base-reference rows,99extension rows and226ESPN_SCOREBOARD rows. Prior original-reference SHA256s remain **a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607** (R4base),**6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61** (current/extension reference),andarchived history **0c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e**. The earlier99score/24body checks remain complete andwere not repeated.

## Contract finding

The existing producer accepts only ESPN_SCOREBOARD references andESPN IDs,requires False/False builder flags,verifies rawcaptured finals plusparsed observations andpre-start conflict metadata,andmatches the selected immutable snapshot/run/history pin. The binder's five assertions are prior_slate_history,max_seven_days_age,unique_history_game_keys,raw_score_source_match,no_later_information. Combined flow blocks unsupported scope without a permanent rejection lock.

Frozen-base rows can preserve their original True/False flags anddocumented numeric serialization transform;those are not the ESPN builder's flags. They must be routed explicitly rather than silently skipped orcoerced. The existing base review allows a source adapter only for verified membership/serialization;it does not certify original official score truth orfitting membership.

## New method and numerical verification

Added a **partition-only helper**,not a replacement history producer:
1. Verify exact eleven-column history/base/extension byte pins,canonical dates/keys/seasons/flags,unique physical identities andfinite nonnegative integral scores.
2. Require every supplied history date before slate andmaximum equal history_last withage1–7days.
3. Verify reference records are bound to expected artifacts andrecorded no later than scoring start;bind output to candidate-context digest,allpins,cutoff andreference records. These are consistency checks,not authentication of caller-supplied records.
4. Classify each row exactly once as FROZEN_REFERENCE_CONTENT,EXTENSION_REFERENCE_CONTENT orESPN_CAPTURE_REQUIRED. Require normalized reference content/claims,only the documented Clippers alias,andunique scoreboard IDs/Falseflags. Reject overlap,unknown sources,unsupported extension labels,missing matches orreference drift.
5. Return a private partition proof andsafe counts with **PARTITION_MAPPED_NOT_AUTHENTICATED**,**full_history_report_eligible=False**. No checks=True audit body,history report,binder change oradmission.

|New synthetic verification|Result|
|---|---:|
|New control groups|**46passed**|
|Exact GitHub-source repeat modules|**3**|
|Fictional history rows / distinct routes|**3 /3**|
|Rows per route in the main fixture|**1 /1 /1**|
|Raw provider bodies read|**0**|
|Actual source rows rechecked|**0**|
|Actual history reports / admissions / model evaluations|**0 /0 /0**|
|Certified untouched pairs added|**0**|

[Partition helper](../../../../scripts/research/nba_history_source_partition.py) at **944af871627fcf4e3b306262a398460ebe70493f**;[controls](../../../../scripts/research/test_nba_history_source_partition.py) at **d64309d38fa2ed2cc9929437ab4fbbd206307ae0**;[safe results](MIXED_HISTORY_RESULTS.json) at **7e0b82c62e9a076f34e9329a065d48d9e583d887**. Exact newcode/tests plusunchanged identity dependency were fetched fromGitHub,staged unchanged andpassed46again. Existing81history/47flow/56receipt/23identity standalone suites were not rerun because their implementation did not change.

Controls cover wrong source collections/pins/schema,caller PASS flags rejected as schema drift,late reference clocks,missing timezones/contextdigests,duplicate/unmapped/overlapping identities,false sourceclaims/flags,seasons/recency/seven-day boundary,nonfinite/fractional/negative scores,documented aliases,self-matchup throughalias,determinism/nonmutation,andcontext/cutoff/reference-record changes altering the proof. Mapping an ESPN row leaves its raw-source check explicitly pending.

## Decision, limits and model interpretation

Close only **source-partition contract/helper** preparation. Keep the existing all-ESPN history producer andmixed-history block intact. No actualsource-report proof is accepted merely because the partition is complete. This avoids weakening raw_score_source_match orusing caller digest/clock records as authentication. Source availability remains based on the existing recorded scoring-start criterion;no new trusted-time requirement.

The next composed producer must execute each route's appropriate original-source comparison/checks,plusselected-snapshot/run/history-pin checks andapplicable raw capture/observation/conflict checks,before producing the five history assertions. Keep frozen-reference content distinct fromprovider truth andindependent archival timing. Original fit/selection execution,nested forecasts andactual prospective eligibility remain unresolved.

No new MAE/RMSE,Brier/logloss,calibration,return/ROI,Kelly oractualcash P&L. Unavailable for a new eligiblecohort. No accuracy orprofitability decision changed. Keep2,632historical pairs,154graded retrospective captures(65+89unpooled),fourpendingDec28finals,zerocertifieduntouched separate.

## Full plan status and exact next task

Same night20261228:N28-01discovery/N28-03synthetic eligibility complete;N28-02original execution open;N28-04source/prospective gate in progress with extensioncontent andpartitionhelper substeps complete;N28-05due6AM. Latest verified scheduled3AM;2AMunverified. Lastactual sourceinventory remains3AM (16backups/latestDec28T160646Z,23NBAdatefolders/latestDec28,zero newer captures),prior57LIVE/zero targetrecords carried evidence.

Formal39tasks: **0complete,1in progress,7partial,31pending**. MOD-01in progress;MOD-02–05/MOD-07–08/FEAT-01partial;MOD-06/MOD-09,FEAT-02–11,EXT-01–10,SIZE-01–09pending.

**Next exact step:** compose the mixed-history producer around the unchanged source/run/snapshot contract andexplicit per-route verification. Use the partition map only to select checks:dated frozen-base byte/content lineage withits explicit evidence class;verified extension archive/receipt checks;ESPNsnapshot raw/parsed/conflict checks. No report until every supplied row's applicable checks execute. Test this new composition on synthetic raw inputs before any actual target candidate. Preserve existing UnsupportedHistory technical block until integration is verified;do not rewrite original decisions orre-audit old cohorts.

Next scheduledslot refresh scoped newer target metadata. Withactual eligiblecandidates complete originals/source/index/receipt/registration/history/features,normalize/bind/private-lock beforeadmitted unique finals. No user action needed for this implementation step. Refresh/read back samePage,both headings,lastcompletednight,manual follow-ups/all39tasks;updatePR60/PLAN_B/activehandoff. All frozenreleases andPlanAunchanged.
