# December21 night,23:00 — context integrity and timing coverage

Parent d3027fd45abfc1887a988ae85342f157b23f6263 on research/ncaafb-plan-b-20261129. Analysis completed23:01 Central. Same [December21 night plan](NIGHT_20261221.md);no scope change. Required evaluator,latest plan(final N21-2b),probability contract andstanding reporting instructions read first. PR26 remains closed/unmerged,historical context only.

## Objective,hypothesis and baseline

N21-2b tests whether newly surfaced saved context artifacts supply authenticated source bodies,explicit pregame observation clocks andexact links to the locked34 P7 IDs. Baseline:prior context bundle unreviewed;original P7 inputs,probabilities andauthority unchanged. Source coverage andrecorded timing do not establish player participation,feature possession atcutoff orpredictive benefit.

No new source/model execution,refit,covariate application,performance rerun,outcome grading,probability filling orlive line retrieval. Reported older study performance,market-gap figures,test transcripts andscheduler claims were excluded from this analysis.

## Sources and inclusion

Recovered20 original files from saved postseason_context_20261220:4 review files(report.json,team_context.csv,market_gaps.csv,audit.md),8 source-observation JSON files and8 HTML bodies. Root Drive1fkRbS_iiG4v5-rYyBVn2TustDQlC6mH4;review14glKSK2Iq7FOuqmBKwU6Sv0che0J5wJ0;sources1q-o0a-m5vXGcOWu-m0tFZURqrbzK3TEF. [All file IDs/retrieved hashes](evidence/20261221_context/source_manifest.json). Original payloads stay outside Git.

Pinned report SHA:c478b2d98ee58435b32b770fff0b53416c80bf5932d9cd3ac03692cd1711d2a8. Report references exact original P7 lockc469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b. Both derived CSV hashes match report. All8 source JSONs equal their corresponding report entries.

Use all62 team-context rows and31 exact ESPN event IDs. Compare stored kickoff instants with original P7 forward.csv(4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9). Exclude3 absent locked IDs from context coverage;do not fill their context. CSV lacks explicit participant IDs,so event/kickoff matching is not independent team-ID authentication. Individual team-name/role/participation claims are not newly validated.

## New integrity findings

|Check|Result|
|---|---:|
|Recovered files|20|
|Derived CSV hashes matching report|2/2|
|Source JSONs matching report|8/8|
|HTML bodies matching source pins|6/8|
|Full source-bundle digest matching|No|
|Context events matching locked IDs/kickoffs|31/34|
|Rows restricted toPOST_FREEZE_CONTEXT_ONLY|62/62|

Two mismatched bodies:
|Source|Original Drive HTML ID|Expected SHA256|
|---|---|---|
|UTSA school bowl announcement|1V4rsTMmliwuq9fLe_f0fXnSSs4hfn63y|2f48f1a79aac97f2c91906e818f1c8301c55848ecfa6889f61a2d083ed436cbb|
|Western Michigan coach page|1yl9RNFk76GCz4jZKByMhd4Gcr_4b7N8g|e70509ed05def3719239ef1433ad770d4dca21dd4c6a96b412ca77edf2566f2e|

Retrieved hashes are preserved in result.json/manifest. No cause is inferred andno body is overwritten,normalized toforce a match orreplaced with a current live page. Their content claims remain unverified.

Expected full bundle:ca8dd3ebddb4ea6404129527f9d53299deb46cacd5c2b5c2e26ee9de0101d6c5.
Retrieved full bundle:09d7ac58c3e46b5fe14ea697e31bcea61db17b46fcc6c5aba319382a9d8dfbea.

The original script at immutable development ref0ab0d1379918043e2a09c2a6caa2b7e2a8afc45f/scripts/research/ncaafb_postseason_context.py defines the aggregate asSHA256 ofconcatenated individual digests for all16 source files sorted byfilename. That definition was read as text andimplemented in the isolated audit;the source module was not executed. The prose audit's informal description was not treated as the exact algorithm. Individual body hashes independently expose the2 mismatches.

Matching bodies:tracker,Baylor,Louisiana Tech,New Mexico andthe2 Yahoo syndicated previews. The packet has5 first-party school pages and3 secondary/tracker pages;only3/5 school bodies match as retrieved. A matching body hash verifies artifact identity,not every factual claim on the page. The2 mismatches prevent full-bundle authentication.

## Coverage and annotations

Absent locked games:
- ESPN401874320:Iowa–Notre Dame.
- ESPN401874321:Texas–Wake Forest.
- ESPN401874342:BYU–Georgia.

These remain missing context states,not missing model probabilities. No provider-ID merge is inferred. Each covered event has2 distinct team-label rows;all31 gap-table kickoff timestamps match locked starts. The source report's claimed31 common games therefore matches event/kickoff coverage only.

All62 team rows cite the same secondary tracker.7 have an additional crosscheck URL;2 ofthose crosschecks point tothe mismatched bodies.55 rows explicitly say participation was not independently verified. The remaining notes are narrower coach/preview context,not complete participation verification.

|Tracker annotation category|Team rows with at least1 listing,out of62|
|---|---:|
|Portal|47|
|Opt-out|13|
|Injury|58|
|Suspension|2|
|Head-coach change|5|
|Assistant change|28|
|QB flag|28|
|QB portal|16|

These are overlapping stored annotations,not independently confirmed absences,player counts orcausal effects. Missing/zero annotations do not establish availability. Columns contain count-valued cells;the first validator draft's binary-only assumption was rejected andcorrected tocount team rows withpositive values. The positive-row counts match report;original cells were not changed.

## Timing,models and comparison limits

All8 source receipts record observations between December20 21:08:53.558401 and21:10:59.048989UTC. Report checked21:12:52.904002. P7 seal isDecember20 04:48:29.002828UTC. All69 nonblank row/source links have recorded observation times after that seal andbefore their linked starts;67 links refer tomatching body bytes and2 tofailed bodies. Metadata clocks onfailed sources are not authenticated content evidence.

These observations are post-freeze context. They cannot enter the existing forecast orcertify possession atdeclared feature cutoffDecember15 22:18:26UTC. Publication dates embedded inURLs andHTTP dates are not substituted as historical observation clocks. This audit doesnot independently attest the saved capture's original possession time.

P7 candidate remains NCAAFB_P7_JOINT_TILT_20261219_V1,baseNCAAFB_JOINT_ANALOG_P6_20261219_V1,production NO. Original quoteDecember20 03:41:49UTC;candidate score04:48:28.347240;seal04:48:29.002828. Locked startsDecember21,2026–January3,2027. Context report references another unreviewed study;its model performance,gap calculations andauthority are not adopted.

## Tests,uncertainty and decision

Six focused tests pass:original partial-integrity state;CSV corruption rejection;additional body corruption increases quarantined sources;metadata alteration rejection;clock boundaries;andindependent filename-order bundle oracle. Deterministic replay is byte-identical. Passing tests mean the auditor detects the mismatches;they do not mean the source bundle passes integrity.

External layout plus:
```sh
python3 -m unittest test_context_integrity -v
python3 context_integrity.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
No full application-suite/CI-pass claim. GitHub readback/workflow/status results appear in user report.

Decision:retain partial/unverified bundle status andquarantine the2 mismatched source claims. Coverage/recorded timing can be described underthese limitations. No covariates orprobabilities areadded toany model. No accuracy,Brier/log-loss,calibration benefit,return orpredictive confidence interval is available:0 new outcome games/prospective admissions/model fits. Synthetic tests are failure handling,not held-out validation. No actual cash analysis,modeldata import,live odds oroperational changes.

## Full plan andnext task

N21-1 matching manual writer/P6 runtime originals remains open after bounded search. N21-2a morning scoreboard readiness is complete(34 pending asofthat observation). N21-2b context coverage/timing/integrity inspection is complete with2 source failures;full authentication remains blocked. N21-3 supported incremental evaluation awaits eligible inputs. N21-4 tests/sync and6AM reconciliation ongoing.

BroadB1segmentation,B2spread,B3ML,B4totals,B5validation,B8probability/eligibility Partial;B6portfolio/sizing,B7promotion Pending. Existing P6 runtime/training/manual normalization/independent timing/Texas–Wake Forest crosswalk blockers persist. Frozen Champion/Challenger/Shadow,tiers,eligibility,sizing andoperational authority unchanged.

NEXT N21-2c:inspect saved original Drive versions orother archived copies ofutsa.html andwm.html andtheir matching source receipts. Accept only exact pinned bytes;preserve retrieved variants separately. Do not replace them withcurrent pages toauthenticate a past observation. Seek later authenticated scoreboard observations independently. No user input needed for read-only recovery.
