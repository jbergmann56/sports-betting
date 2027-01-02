# NBA Plan B — manual complete mixed-history producer review

**December 29, 2026, verified at 04:29:44 Central · night 20261228.** Manual continuation after scheduled 4 AM; this is not a 5 AM run. Latest verified scheduled slot remains 4 AM, and 2 AM remains unverified.

Resume [4 AM checkpoint](../night-20261228/CHECKPOINT_0400.md), commit 5f03afb7eee63206699cc29a0c48d3e76bab6bb9, and PLAN_B 0d04d9a356b62deba4cf6d951f4e5dce261b38e8. The live Page, its Agent Instructions (none present), and PR #60 were read first. [Implementation plan](MIXED_PRODUCER_PLAN.md), commit **2fe1d3e577d2079a68f56cbb183be374ca3aa38d**, was recorded before work.

## Objective, hypothesis and fixed baseline

Produce the existing history audit only after every supplied row executes its approved source checks. The hypothesis was that frozen-reference, archived-extension and scoreboard verification could be composed over the original whole-history artifact with reference-policy/context/version binding, without caller PASS flags or partial coverage.

Model baseline: **NBA_PREVIOUS_PRODUCTION_R4_20261030**. Challenger: **NBA_AUTHORITATIVE_R3_20261029**. Separate release: **NBA_V3_FULL_MARKET_20261122**. No fitting, refitting, operational scoring, promotion, registry, runtime, capture, tier, sizing or Plan A change.

Software baseline was the 4 AM whole-history-bound helper, with 24 boundary controls, one public byte-equality check and relevant 81-history/47-flow regression evidence. The complete mixed producer was not yet implemented.

## Sources, coverage and chronology

All new source validation uses **synthetic raw inputs** and mocked immutable/read-only/query-only snapshots:
- Producer fixture: three prior rows dated December 27–28, one row per source route, for a fictional December 29 target. One original extension receipt and one scoreboard capture.
- Full-flow fixture: **21 fictional prior rows dated December 1–28**, comprising one frozen-reference row, one extension row and 19 scoreboard rows, for one fictional December 29 target.
- Corrected positive fixture availability records are December 29 at 08:00 UTC, source receipts at or after 09:00 UTC, archive/run reference at 10:00 UTC, and the existing recorded scoring-start cutoff at 12:00 UTC. All referenced score dates precede their availability records. Earlier impossible positive routing dates are not reused as eligibility evidence.

The test harness substitutes synthetic policy/pins with explicit module patching. **The production API accepts no policy-override argument or asserted audit results.** No actual history cohort, 99-game extension set, 24 real receipts, old paper grades or historical attribution was rerun. No target finals or account data were queried.

Production support is restricted to the reviewed reference authority:
- Frozen base SHA-256 **a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607**, immutable Git commit **39a8f89f2b7d33ab10f39145db87638083c866cd**, recorded November 12 at 22:07:32 UTC.
- Current/extension selection reference SHA-256 **6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61**, recorded source registration December 17 at 18:23:03.889236 UTC.
- Original NBA_V414 archive SHA-256 **52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65**, exact history member SHA-256 **0c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e**, source-pin commit **8ceb700acdf2add2c035c233ca45ed2bebc58752**, recorded December 21 at 06:05:11 UTC.
- Approved production policy digest **1ebc704c6cf83ad257d3f8e505759d4b69173caaed414b221fa7c2fa9e9ffbdf**.

These are fixed source-content/recorded-availability authorities, not independent proof of original wall time or original fitting membership. No new trusted-time requirement or stricter quote-input cutoff was added.

No new target-source inventory occurred in this manual continuation. Last actual check remains scheduled 4 AM: 16 backup folders/latest Dec28T160646Z, 23 NBA run-date folders/latest December 28, zero newer date-named captures. Prior snapshot 57 LIVE/zero target records is carried evidence.

## Implementation and methods

Added [nba_mixed_history_availability.py](https://github.com/jbergmann56/sports-betting/blob/440f5672c953d5ee63a9e5153a8151260d661003/scripts/research/nba_mixed_history_availability.py), commit **440f5672c953d5ee63a9e5153a8151260d661003**.

The producer:
1. Requires the internally derived reference-policy context marker and approved raw reference payload.
2. Verifies full-history bytes/schema/prior dates/recency, fixed base descriptor and raw reference hashes, recorded source cutoffs and impossible reference-date chronology.
3. Partitions every row and invokes the whole-history-bound scoreboard helper against the selected snapshot/run/input.
4. Executes frozen-reference model-input/serialization matching, original archive/receipt/event/score verification, and scoreboard raw-body/parsed-observation/conflict checks for their respective rows.
5. Checks snapshot/archive immutability and proves the checked row union equals the complete input exactly.
6. Emits the existing typed history_availability report, five assertions and history_last witness only after those checks.

Frozen rows retain the evidence class **approved frozen-reference content, not provider or fit authentication**. Extension and scoreboard body checks retain their recorded-clock/independent-authenticity limits. No recent subset or caller flags can stand in for full coverage.

Updated the research [checked admission flow](https://github.com/jbergmann56/sports-betting/blob/2fd80386f7695e25208ac2a82b720dfa57aa3574/scripts/research/nba_verified_admission_flow.py), commit **2fd80386f7695e25208ac2a82b720dfa57aa3574**, with an optional typed raw history-reference payload. It derives policy context before normalization/report binding and forbids caller-supplied policy markers. The version manifest now contains **19 executed code modules plus one reference-policy digest**. The default all-ESPN path is preserved.

Missing/unsupported reference scope blocks without admission locks. Runtime interruptions propagate. Genuine earliest-source failures remain rejected; later passing evidence and append cannot rewrite old rejection decisions or receipt clocks.

## Quantitative validation

| Verification | Result |
|---|---:|
| New mixed-producer unit control groups | **34 passed** |
| New mixed-flow integration control groups | **16 passed** |
| Registered synthetic acceptance IDs evidenced | **MC-01–MC-28: 28** |
| Relevant changed-flow regression groups | **47 passed** |
| Supported public baseline report/proof byte check | **1 passed** |
| Exact GitHub-source repeat | **30 modules + one immutable baseline reference** |
| Full integration history rows checked | **21 / 21** |
| Source routes represented | **3** |
| Generated reports / shared contexts | **6 / 1** |
| Snapshot connections / reconstructed core source artifacts | **5 / 8** |
| Fictional admitted pending / graded | **1 / 0** |
| New actual admissions / evaluations / certified untouched pairs | **0 / 0 / 0** |

The 28 acceptance IDs overlap unit, integration, compatibility and scope checks. They are not 28 independent datasets or actual games. [Acceptance manifest](MIXED_COMPOSITION_ACCEPTANCE.json), commit **11e84705e3b4e7171bcf33666c23d7f69866c3a6**, traces each ID to its synthetic evidence. [Safe results](MIXED_PRODUCER_RESULTS.json), commit **2e8061458b5cc9641be19b02c3693ccbf93d8f56**, preserve new-versus-carried results.

All new/changed sources were fetched from GitHub and staged exactly. The saved-source repeat reproduced control outcomes and counts, and all four frozen reference hashes stayed unchanged. The baseline byte check uses the previous history source SHA-256 5fa1b98a34d194add48433ec0d68fd4bf1bde374348d9d09119100890b4db9f7. Python version: 3.12.16.

New controls include caller-policy rejection, wrong authority/pins, missing references, full-row coverage, unsupported extension membership, documented Clippers alias, a newly hash-bound but numerically wrong provider body, selected snapshot/run/source pins, policy-context borrowing, transitive-code version changes, impossible source chronology, known/future conflicts, runtime interruption and immutable rejected-lock append.

One development run stopped because a negative test expected a different error string; the underlying hash mismatch was correctly rejected. The expectation was corrected. An early development aggregate also included the carried 81-history/24-subset suites with no new credit. Final source-repeat execution focused on the new producer/flow controls, changed-flow regression and public compatibility check.

Both required checks passed on implementation head **eb18681993a968f38403a1bfb492706213dafb1d**:
- Research path guard: https://github.com/jbergmann56/sports-betting/actions/runs/52500808165
- Repository contracts: https://github.com/jbergmann56/sports-betting/actions/runs/52500808194

Final documentation-head checks are verified separately before the run report. Standard CI is not substituted for direct research-suite execution.

## Decision, uncertainty and model implications

Close the **synthetic mixed-history producer/composition substep** for the fixed approved source scope. The old blanket technical block is removed only when a complete approved raw reference payload is supplied and its checks pass. Default or unsupported mixed input still blocks. No actual candidate was admitted or evaluated.

This does not close original fitting/selection execution, nested fold forecasts, independent original archival timing, actual full-history source review for a new candidate, or prospective certification. Source report PASS is not untouched-model certification.

No new actual MAE/RMSE, Brier/log loss, calibration, error interval, return/ROI, Kelly or cash P&L is available. The numerical results above are software/source-verifier controls on fictional data. No accuracy, profitability or operational promotion decision changed.

Preserve **2,632 historical pairs**, **154 graded retrospective captures** (65 earlier plus 89 December 15–27, unpooled), **four pending December 28 finals**, and **zero certified untouched pairs**. Earlier 10,295 base matches, 99 extension score pairs and 24 digest-bound bodies remain separate verified source evidence, counted once.

## Full plan status and exact next task

Same night20261228. N28-01 discovery/N28-03 synthetic eligibility are complete substeps; N28-02 original fitting/selection execution is open; N28-04 now has tested source composition for the approved scope, with actual-source/prospective gates open; N28-05 reconciliation is due at 6 AM. Latest scheduled slot remains 4 AM; 2 AM unverified; this is a manual continuation.

Formal tracker: **39 tasks — 0 complete, 1 in progress, 7 partial, 31 pending**.
- MOD-01: in progress.
- MOD-02–05, MOD-07–08 and FEAT-01: partial.
- MOD-06, MOD-09, FEAT-02–11, EXT-01–10 and SIZE-01–09: pending.

**Next:** at the next scheduled slot refresh scoped target-source metadata. For genuinely new candidates, reconstruct approved original/reference payloads, execute all six source/history/feature reports, normalize/bind and privately lock source admission decisions before querying admitted unique finals. Keep original fit/selection and untouched-certification requirements explicit.

If no target records exist, advance a bounded original fit/selection or nested-fold execution-record reference check using already identified evidence; do not repeat package/workbook inventories, reviewed cohorts or completed source suites without new evidence. No immediate user input is required.

Update PR #60, PLAN_B and the active handoff. Refresh/read back the same Page with this dated manual result, both headings, previous completed night and all 39 tasks. Preserve R3/R4/V3 and Plan A; no operational changes.
