# Original Dec15 actual-phase schedule lineage

December19,2026,22:00 Central opening checkpoint, night beginning December19. [Night plan](NIGHT_20261219.md) recorded at commit ec1553c53fff51c39872204395bd75b07e3aabcd before analysis. N19-1 recovery and N19-2a phase/source parity. Initial parent afc1ceea9b09843b940e8106b2349817e7528770. Read evaluator integration, live PLAN_B, probability contract and reporting instructions first.

## Objective, hypothesis and data

Can the original actual-phase schedule be recovered exactly and reconciled to its research compatibility input without modifying identity, targets or prior result values? Baseline is SHA256456f8dfae41886df54a564dcc1119ef291bd20af220daf17e7f0f8c1393ea580, declared in the original Dec15 v4 receipt.

Recovery found [postseason_research_inputs](https://drive.google.com/drive/folders/1MAmgDoD0AiRBwAEdYxSH48_uxk_RO2iE), whose schedule_research_week16_v2.csv matches the exact baseline hash. Recover original v4 receipt, features and model_compatibility_schedule.csv from [the original output folder](https://drive.google.com/drive/folders/1mR3A8sJsg-mzgFDFbTOf1G9qxcH6Ssii). The saved-file search produced no exact matching schedule receipt, but connected Drive supplied the originals. Earlier scratch files were absent in this workspace. No current source refresh or replacement reconstruction used.

[Recovery manifest](evidence/20261219_actual_phase/manifest.json) pins43 downloaded files, original IDs, byte counts and hashes, totaling13,559,981 bytes. Only the exact v2 schedule, source_receipts.json,35 listed raw source bodies and the original v4 receipt/compatibility input enter this audit. The adjacent v1 and four-school sensitivity schedules are preserved separately and excluded.

The exact schedule is819 distinct2026 game IDs, with48 nominal-week16 targets. Retain all phases and rows independent of forecast quality or eligibility. The35 receipt-listed responses comprise11 date scoreboards and24 event summaries, covering76 distinct prior games (65 week13,10 week14,1 week15). This is source-to-input lineage validation on existing results, without repeating primary finals verification.

## Transform and source findings

| Layer | Count |
|---|---:|
| Exact actual-phase schedule |819 games |
| Original regular phase |761 |
| Championship phase |10 |
| Postseason phase |48 |
| Season-type fields changed for compatibility |58 |
| Preserved target rows, scores blank |48 |
| Original source responses /distinct prior events |35 /76 |
| Matching source-to-input score fields |152/152 |

The compatibility input hash ba61e2e376501a95657176250b0b93d4dea3e5c46d0ad6f9aabb9f0288fc556b matches the original receipt. All819 IDs and every original field remain exactly equal except58 season_type cells changed to regular. Added actual_season_phase equals the original phase on every row. No identity, start, final, feature team key or target score changed. All48 targets remain incomplete with blank home/away scores.

This is the original documented research-only legacy-input transform. Its successful reproduction grants no new model or operational domain authority. Legacy Champion V2/Continuous v1/Shadow v3/shared ML/OU identities are preserved, with exact model-only archive identity already recovered in the prior night. No scoring, model fit or import runs in this checkpoint.

Every listed raw source body matches its receipt digest. Source_receipts.json SHA25693235136dbd8957bc7cb6697cae4e2cbc4385be0a02254f92d0faecd4f828adf is pinned for replay. All76 source events are final, with exact provider away/home IDs and152 saved score fields matching the derivative schedule. There are no duplicate source IDs.

## Chronology and source clocks

| Clock | Original value, Dec15 UTC |
|---|---|
| Declared feature cutoff |22:18:26 |
| First raw source receipt |22:34:12.144036 |
| Last raw source receipt |22:34:12.604583 |
| Feature receipt source_observed/generated |22:45:02.786839 |

The raw receipts are15m46.144–15m46.605 after the declared cutoff. The feature receipt remains retrospective=true. Receipt bytes establish their stored source lineage, not independently authenticated possession at the earlier cutoff. All76 retained/source event starts precede the cutoff, but starts do not prove actual completion or when the system knew the result.

| Source/retained event start | Games |
|---|---:|
| Agrees, non-TBD |32 |
| Differs, retained TBD |41 |
| Differs, retained non-TBD |3 |
| Total |76 |

All44 differences occur in week13. Three non-TBD cases are401858536 (17:00 vs17:08UTC Nov27),401864546 (Nov28 vsNov27 at21:30UTC),401866475 (17:00 vs20:30UTC Nov28). Preserve both values. The eight-minute difference may reflect different event-time semantics; no silent correction or assumption of actual kickoff. The older date/time discrepancies remain in the original input lineage even though the new source times are recovered.

All alternate source starts still precede the cutoff. This narrows the particular cutoff-order concern but does not certify complete as-of features or historical training chronology. No new independently qualified prospective/performance admission.

## Validation, limits and status

Five focused tests pass: exact explicit phase conversion, rejection of altered nonphase fields, duplicate IDs, original source-chain coverage and corrupted raw response. Full result replay is byte-identical. [Audit](evidence/20261219_actual_phase/actual_phase_audit.py), [tests](evidence/20261219_actual_phase/test_actual_phase_audit.py), [complete results](evidence/20261219_actual_phase/result.json). Standard library only. Recover manifest-listed inputs/ and origin/ files, then run python3 actual_phase_audit.py inputs origin and python3 -m unittest -v test_actual_phase_audit. No full application suite or frozen scoring runtime executed.

The exact actual-phase schedule and35 raw-body recovery blockers are cleared. No new model loss, calibration, return, sizing or cash metrics ran. Prior night's119 historical holdout results,130 regular-season finals and111 paired regular-season games remain closed prior evidence. Probability estimation remains separate from betting eligibility under the contract. No model promotion, tiers, sizing, operational betsheet changes, wagers or modeldata import.

N19-1 complete. N19-2a exact source/phase reconciliation complete. N19-2b next is an independent read-only reproduction of the48 archived Dec15 target features from the recovered compatibility input and exact original R13 engine. This is a different input bundle from the completed historical393-row feature study. Confirm raw slopes/PFPA/Z and original feature receipt coverage without refitting. N19-3 new pregame packet screening remains open. N19-4 opening plan/evidence synchronization underway, final GitHub results in run report.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. Independent earlier-cutoff timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/input/run receipt remain unresolved. No new authority is required for N19-2b.
