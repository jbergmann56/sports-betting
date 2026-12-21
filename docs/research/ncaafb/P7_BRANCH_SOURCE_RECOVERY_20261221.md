# P6/P7 branch source recovery and training-population audit — December21,2026

4AM checkpoint for night beginning December20;analysis completed04:00 Central. Parent9078fb9d39d1306706a5ef7c18e67d668a87f471 on research/ncaafb-plan-b-20261129. PR26 closed/unmerged,historical context only. Required evaluator,latest final pending plan item,probability contract andstanding reporting read first. Same [night plan](NIGHT_20261220.md);N20-3b6 finds a new source lead,so its integer-check fallback is deferred.

## Objective,hypothesis and baseline

Hypothesis:non-default development branches contain source/package identities missing from earlier default-branch andsaved-file searches. Verify retrieved text representations against original lock/receipts,andinspect authenticated historical input/population lineage. Baseline:exact P6 model/receipt andP7 lock/forecast/native prices verified earlier;P6/P7 code andtraining construction unresolved. No model fit,feature rebuild,paired performance rerun orsource-module execution.

## Newly located primary sources

First branch-inventory page contains100 branches andcontinuation cursor;not an exhaustive repository inventory. Three relevant source pointers:
| Branch | Pinned commit | Use |
|---|---|---|
|codex/ncaafb-phase6-20261219|7dabb0272f330e7fff002ee0e3e5b16df661a35b|P6 source/input manifest anddecision|
|codex/ncaafb-phase7-20261219|dd6a9b423d7f824dbeef861bf25457bd3dd7574e|P7 source anddecision|
|codex/ncaafb-p7-matched-20261220|fc8ba15424588acda99adb3ada11a5db78ff79df|Existing matched-review pointer only;not rerun|

Source files are under scripts/research/;decisions under docs/research/decisions/. P6 original commitf04459d7a9fbae989ac3e19ff287a7c7e6d7793c was also inspected;itsP6 core Git blob agrees with the retrieved later-branch text,butnot the runtime receipt hash. Branches were read-only;no merges orapplication changes. Existing branch-reported tests/performance/review claims are not counted as this run's verified work.

[Source manifest](evidence/20261221_source_recovery/source_manifest.json) gives exact refs,paths,Drive IDs andexternal recovery layout. Source modules remain on original branches;they are not copied into this branch's model/application paths.

Historical original folder1TOunn88yC7YV99w9NCrPUpSHz7ocUk5w:10 schedule CSVs(2015–19,2021–25),training.csv andholdout.csv. Recovered all12 files andverified every hash against the recovered P6 input manifest.8159 CSV rows across these files are overlapping source records,not8159 independent training/validation games.

Additional authenticated ledgers:
- P6 validation.csv,Drive1OQOjaSN2z2dICOugLVqKLv39Lo1727cc,SHAadbeecf23f6985f73297839985332a118da82d6531459e5c239ff4631be3b581,3918 rows.
- P7 season_tests.csv,Drive1vPgt-39PiDiCPAVv8aQn1zuGQzwXuOE5,SHA9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672,3834 rows.
Hashes bind to original verified P6 receipt andP7 lock. Only event/year/market identity andsource population fields are used;performance metrics are neither adopted nor recalculated.

## Exact source representation findings

Git sources arrive withLF line endings. Preserve those bytes andcompute a separateCRLF representation for comparison—do not label a derived representation an original download.

| File | Retrieved Git LF hash matches runtime pin? | CRLF-only representation matches? |
|---|---|---|
|ncaafb_p7.py|No|Yes|
|ncaafb_p7_forward.py|No|Yes|
|ncaafb_p7_prices.py|No|Yes|
|ncaafb_p6_inputs.json|No|Yes|
|ncaafb_p6.py|No|No|
|ncaafb_p6_check.py|No|No|
|ncaafb_p6_report.py|No|No|

All3 P7 CRLF forms exactly reproduce their original lock hashes. P6 manifest CRLF form reproduces receipt hash1fe624ac1f185258d33ece38ddd7dc628d5f5e2f58ea3089c9d31824fb2c0217. Syntax parsing succeeds for6 modules without importing or executing them.

P6 runtime hashes remain37fe1feb…a34c,79eca978…ff37 and07c4412a…020. NeitherLF,CRLF norUTF-8-BOM variants of recovered text match those3 pins. Do not substitute these candidate Git modules as byte-authenticated runtime sources oralter text to force a match. [Full representation hashes](evidence/20261221_source_recovery/result.json).

This corrects the earlier bounded-search absence with newly located evidence:three P7 source texts andthe manifest now have an explicit newline-only correspondence;P6 runtime-byte recovery remains incomplete.

## Training chronology and population findings

P6 ledger3918rows=1306event IDs×3markets. P7 ledger3834rows=1278event IDs×3markets. Exact per-year event populations:

| Year | P6 ledger unique events | P7 ledger unique events | Same IDs where both exist? |
|---|---:|---:|---|
|2023|415|Not a P7 test year|Not applicable|
|2024|443|443|Yes|
|2025|448|448|Yes|
|2026|Not a P6 validation year|387|Not applicable|

No duplicate event/market keys andall events retain all3 market entries. Overlap is891 games in2024–25;these are not new oradditive outcome samples.

P7 stored calibration metadata reconciles to authenticated earlier-year populations:
| Target year | Declared training years | Declared games | Earlier-year event count reproduced |
|---|---|---:|---:|
|2024|2023|415|415|
|2025|2023–24|858|858|
|2026|2023–25|1306|1306|

This verifies population arithmetic andthe declared year relationship,not actual training-event membership orcomplete training tuples:ordered strength/points/margin/total tuple hashes remain unreproduced. P6 validation export lacks those full feature tuples. Source-code inspection showsP7 fits reject target/future-year training andduplicates;walk selects earlier years. Do not execute fit. The same historical years were previously evaluated,so design is not certified blind.

Source construction uses prior weeks andat least24hours from a prior kickoff to the earliest target-week kickoff;that is a computational eligibility rule,not evidence of historical observation/availability. It does not resolve the original timing problem.

## Versions,cutoffs and evidence limits

P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1 retains2851 archived support rows from2015–19/2021–22. P7 NCAAFB_P7_JOINT_TILT_20261219_V1 remains production NO. Source presence does not promote either.

Forward packet remains204 contracts/34 IDs,feature cutoffDec15 22:18:26UTC,quoteDec20 03:41:49,receipt03:43:08.110644,candidate score04:48:28.347240,seal04:48:29.002828. StartsDec21,2026–Jan3,2027. These clocks are retained,not independently attested possession. Historical sources were recovered later;no metadata-as-pregame certification.

No new model accuracy,Brier/log-loss,calibration,return orconfidence-interval result is available.0 new outcome games/prospective admissions. Population/hash audits are retrospective integrity evidence;synthetic tests are failure checks. Actual cash data not analyzed. No modeldata import oroperational line refresh;manual-line policy andfrozen roles/tiers/eligibility/sizing remain intact.

## Tests and reproducibility

Six focused tests pass:newline correspondence explicit,non-newline alterations rejected,complete/unique market populations,original source/fold/input bindings,changed historical input rejection andchanged P7 text rejection. AST syntax checks parse6 modules only. Deterministic JSON replay byte-identical. No original source model imported orfitted. Both initial andfinal verifier checks passed;count6 methods once.

Use source_manifest.json external layout,then:
```sh
python3 -m unittest test_p7_source_recovery -v
python3 p7_source_recovery.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
Prior external lock/calibration/P6 receipt remain required. No full application-suite/CI-pass claim. Postpublication readback/workflow/status results appear in user-facing report.

## Full plan and next action

Completed:N20-1a original formats,N20-2a raw-feature lineage,N20-3a archive screen,N20-3b1 model/native bindings,N20-3b3 saved-report inspection,N20-3b4 displacement,N20-3b5 nesting,N20-3c daily native audit. N20-3b6 branch discovery/P7 representation,input recovery andpopulation mapping complete this run. N20-3b2 now Partial:exact P6 runtime bytes andordered training-tuple digests unresolved. N20-1b/N20-2b manual writer/normalizer receipt unresolved. N20-4 checkpoint/sync/6AM reconciliation ongoing.

BroadB1 segmentation,B2spread,B3ML,B4totals,B5validation,B8probability/coherence Partial;B6portfolio/sizing,B7promotion Pending. Independent temporal evidence andTexas–Wake Forest provider crosswalk remain open. Existing finals/ledger/paired outcome analyses stay closed.

NEXT N20-3b7:advance already approved integer-lattice/push-support structural checks on the fixed34-game P7 vectors,including half-point zero-push andinteger-score identities. Preserve no-tie ML andopposite-side settlement conventions. Continue P6 runtime-byte recovery only from new original working-tree/archive leads;do not rewrite source to match pins orfit replacement models. No user input needed for independent diagnostic work;runtime replay specifically remains blocked pending matching bytes.
