# N28-04 — Provider-contract report producer checkpoint

Manual continuation December29,2026 after1AM Central, night **20261228**. Resume [audit binding](AUDIT_BINDING_REVIEW.md) atcc02c200e76ade24d6c056ec31047669eca42c52. Same nightly plan and latest1AM scheduled slot; this adds a separate manual entry. Read live Page; no Agent Instructions present. [Protocol](PROVIDER_REPORT_PROTOCOL.md) recorded before implementation.

## Objective, hypothesis and baseline

Produce the provider_contracts audit body only after checking supplied provider bytes,original receipt metadata,captured quotes and a projected receipt row. Hypothesis: the first report can be generated from executed source-content comparisons, rather than filling PASS assertions merely to satisfy the existing binder.

R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline,R3 NBA_AUTHORITATIVE_R3_20261029 challenger,V3 NBA_V3_FULL_MARKET_20261122 separate/frozen. No forecast scoring,refit,live fetch,OddsAPI,database write,registry,runtime,capture,tier,sizing or PlanA change.

The prior binder validated report linkage, not raw content. This producer advances **one of six** typed report categories; it does not fabricate the other five or certify a real game.

## Sources and population

Use the previously inspected nba_all_capture_receipts.py source conditions and existing protocol. The completed93-game December15–28 source audit was not rerun. Only one previously audited capture CSV **header** was inspected and its bytes rehashed, without reading its data rows: inputs/capture_quotes.csv,21 columns,SHA256 `2d6b3f8f0e5b69750ce4bf09e559037aabd4d93c0a03d1ee0b66041c7d656278`. [Safe schema/result reference](PROVIDER_REPORT_RESULTS.json) contains the header.

All new runtime inputs are **synthetic**, reusing one fictional normalized December29 matchup with six full-game market/side contracts and simulated pregame clocks. Provider JSON,receipt metadata,capture CSV and projected snapshot receipt row are fabricated test evidence,not observed bookmaker data. The integration supplies five other explicitly fictional reports. There are no real report bodies or actual source verifications from this iteration.

Latest actual source inventory is still the1AM check:16 backup folders,latest Dec28T160646Z;23 NBA date folders ending Dec28;zero newer capture folders. Prior snapshot57 LIVE manifests and zero target-window records are carried forward. No new metadata refresh,game results,private accounts or reviewed forecasts were queried.

## Executed content checks

The producer validates three raw byte sources against the candidate pins: provider response,receipt metadata andcapture CSV. It checks the response length/hash against metadata,then compares all ten existing receipt fields to the supplied projection anchored to the candidate's snapshot digest. HTTP status must be200 and the recorded URL must be HTTPS on the original Bovada domain. No URL is fetched.

**Limit:** the projected row's declared snapshot hash and field equality do not prove that it was actually extracted from that snapshot. Snapshot/source extraction provenance must be verified by the separate source-byte audit. Original archived existence and clock authenticity are not established by this function.

Selected candidate checks include:
- Exact provider event ID,matchup,nonlive state and scheduled start.
- Six unique Moneyline Away/Home,Spread Away/Home,Total Over/Under contracts; exact captured source attempt,event,market,outcome andprice IDs.
- Full-game period and open market/outcome states.
- Exact side,line,American anddecimal-price matching. EVEN normalizes only to+100. Moneyline has no handicap.
- Quote snapshot equals receipt snapshot,received no later than scoring start,request no later than receipt,and scheduled start equals the candidate tip. Candidate's existing frozen/registration/history rules remain unchanged.

Only after all comparisons pass does the function produce the five named provider assertions,typed report bytes and a private proof digest. It produces no other audit bodies.

## Labeled plan adjustment — distinct source and model runs

Existing verified code matches provider metadata to the original fetch row and captured source attempt. It does not equate the provider capture-run identity to the model scoring-run identity. The provisional same-run restriction was removed in the recorded protocol before implementation.

Candidate provider_run_id andprovider_attempt_id now match metadata,projection andquotes explicitly; they may differ from candidate.run_id. Both identities enter context binding. Full reused-input provenance remains the separate registration audit. No original approved reuse rule was changed.

This first producer supports one response/attempt for the six selected contracts. Multiple attempts return an explicit unsupported/deferred error; their distinct clocks are not merged or declared failed source evidence. No real game was excluded by this limitation.

## Results and verification

[Read-only producer](../../../../scripts/research/nba_provider_contract_report.py) at **0a0926450fdf4754be0978821b810922f9ee7ea2** and [tests](../../../../scripts/research/test_nba_provider_contract_report.py) at **f26616828e9c53267af53d6e2c27d6dfc3675c25** passed **81 check groups**. Exact full GitHub-source repeat matched the pre-publication result.

| Verified synthetic quantity | Result |
|---|---:|
|Fictional base games|1|
|Matched full-game contracts|6|
|Receipt fields compared|10|
|Pinned byte sources checked|3|
|Generated typed report categories|1 of6|
|New controls passed|81|
|Actual reports/admissions/evaluations|0|
|Target game results read|0|
|Certified untouched pairs added|0|

Controls cover changed pins,body hash/length,projected receipt fields,snapshot anchor,source URL,clock ordering,source/provider identities,missing/ambiguous events/markets/outcomes,live/closed/partial-game states,side/price ID/American/decimal/line mismatches,missing/duplicate contracts,wrong source attempt,multiple-attempt deferral,capture schema/row widths,EVEN handling,input order/immutability and typed binder integration.

The producer-generated report integrates with the context binder after its byte hash is recorded. The other five report bodies in that test remain fabricated fixtures; successful integration is not evidence that all six real audits ran. No older47/57/60/61/reference/citation/calendar suites or real cohorts were rerun; their fixture helpers were reused only to construct test inputs.

## Decision and limitations

Close only the synthetic **provider-content report production** substep. Real original source/clock authentication,projected snapshot-row origin,first-registration/reuse trace and the other five typed audit producers remain open.

No real MAE/RMSE,Brier,log loss,calibration,returns,ROI,Kelly or cash-P&L metric was computed. The synthetic contract comparisons are functional verification,not model accuracy/profitability evidence. Preserve2,632 historical replay pairs,154 graded retrospective captures(65+89 unpooled),four pending Dec28 finals and zero certified untouched pairs separately.

Required future sequence remains actual original-source checks,normalization/report binding,private selection lock,then admitted unique game results. A self-consistent report or declared verifier code hash alone is insufficient; independently authenticate the original source and recorded clock provenance.

## Full status and next task

N28-01 scoped discovery andN28-03 eligibility complete. N28-02 original fit/selection execution open. N28-04 now has one typed report producer tested; source-byte/seal,feature parity,registration/history producers and real candidate authentication/admission/evaluation remain open. N28-05 remains the6AM close; this manual continuation creates no additional slot.

Formal39-task status unchanged:0 complete,1 in progress,7 partial,31 pending. MOD-01 in progress;MOD-02–05,MOD-07–08,FEAT-01 partial;MOD-06/MOD-09,EXT-01–10,FEAT-02–11,SIZE-01–09 pending.

Exact next priority: at the next scheduled slot inspect genuinely newer target sources. If present, authenticate actual source provenance and run the real content checks before private reports/locks/results. If absent, advance the source-byte/sealed-index producer contract and tests, including immutable receipt-row extraction origin and reused-input provenance using the existing audit rules and synthetic evidence. Do not substitute the93-game aggregate for new per-candidate reports or repeat completed81/60/57/61/11/13/25 controls or reviewed cohorts without changed inputs/new failure.

Keep frozenR3/R4/V3 and PlanA unchanged,no promotion. Update/read back the same Page and active handoff while preserving latest1AM scheduled date,previous completed night,manual chronology and all39 tasks.
