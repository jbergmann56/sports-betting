# 1 AM checkpoint — night beginning December 29, 2026

Scheduled 01:00 America/Chicago, December 30. Work began at approximately 00:55 and retains the 01:00 checkpoint. Resumed verified HEAD 78e4c5fa41253f0466d0237bcd2fc999c0287e86. Required evaluator, latest PLAN_B final pending item, probability contract, reporting instructions and Page were read first. The opening plan remains unchanged across midnight. Preanalysis is recorded in evidence/preanalysis_20261230_0100.md.

## Objective and current numbered plan

1. N29-1 original membership and producer records. N29-1c extends stored-input accounting to every distinct original late forecast. Hypothesis: many repeated source observations may represent one stored predictor state; multiple states must remain ambiguous. Deliver a candidate-index table, year coverage and focused tests.
2. N29-2 independent feature/training/manual-quote/forecast chronology. Seek original execution and calibration receipts. Never infer observation time from scheduled starts.
3. N29-3 new-only December validation. Follow receipt-bound sources and admit only supported evidence against frozen forecasts and matching manual quotes.
4. N29-4 hourly records, GitHub checks, Page readback and 06:00 close. Count verified work and distinct tests once.

## Exact sources, inclusion and method

Original saved Gambling FINAL_LATE_PROSPECTIVE_AUDIT.csv, SHA256 0485f509778105cc37b0652505a98bac91ea77abf8d2eb35cef8b8c0bdbf9f12, contains 1,687 rows. Remove only exact complete-row duplicates, retaining the first original zero-based CSV data-row index, to obtain 1,123 distinct forecasts. Population is archived 2021/2022/2024 late-season research, not newly certified prospective observations. The 564 removed rows are exact repeated forecast records, not 564 independent games.

Original NCAAFB_DB_CLEAN.csv has 4,572 rows, SHA256 271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23. Use only public football identity and stored predictor fields. Match original year/week/team key, side-adjusted line, SRS difference and Spread Diff at tolerance 1e-9, requiring finite stored slopes. No odds are fetched, source values changed, features generated or probabilities filled.

A stored state is the numeric tuple (Away SRS, Home SRS, Away Slope, Home Slope) within the matched identity/line/difference constraints. Individual SRS values are preserved because sentinel handling can matter even when the difference matches. Distinguish source-row uniqueness from predictor-state uniqueness. Do not infer execution, fit membership or original model identity from a unique candidate.

Eligible archived probabilities must be finite and within [0,1], with valid side and consistent test-year/game-key identity. Actual data had zero invalid forecasts and zero unmatched forecasts. Missing or conflicting inputs would remain explicit rather than be filled. Use no outcomes in this join.

## New results

| Coverage class | Distinct forecasts |
|---|---:|
| One matching source row and one stored state | 534 |
| Multiple source rows, one stored state | 559 |
| Multiple stored states | 30 |
| Missing source matches | 0 |
| Invalid forecasts excluded | 0 |
| Total | 1,123 |

Thus 1,093/1,123 (97.33%) have one candidate stored state. This is candidate coverage, not certification that an archived executable used those values. None gains an original fit/calibration receipt from this analysis.

| Test year | One stored state | Multiple states | Total |
|---|---:|---:|---:|
| 2021 | 333 | 0 | 333 |
| 2022 | 365 | 6 | 371 |
| 2024 | 395 | 24 | 419 |
| Total | 1,093 | 30 | 1,123 |

Thirty ambiguous forecasts span 17 original season/week/team keys. One is in 2022 week 9, five forecasts in 2022 week 13 and 24 in 2024 week 13. All have two candidate stored states. This extends the midnight audit beyond its ten selected probability-variant groups; seven additional original keys are now explicitly input-ambiguous. It does not mean seven new probability-conflict groups.

The previous visible-input grouping used exact numeric keys, whereas source matching uses tolerance 1e-9. Numeric representation differences can therefore join source candidates without having formed an exact prior group. The new table must not be interpreted as a direct replacement for the prior ten-group count.

Every published candidate row retains forecast index, original key/side/line, archived p, classification and safe source-row indexes. State uniqueness is restricted to the available matching source and declared stored fields. Unknown hidden features, fit/calibrator identity and historical timing still limit interpretation. No statistical interval is attached to deterministic counts.

## Original historical records and access limits

Prioritize Gambling chats NCAAFB Model and NCAAFB Data Clean and the original attachments. This run searched both exact titles, original archive/source names, predictor membership and producer/index/calibration receipt details. Reused verified August 30 02:33:50 UTC data-dictionary context and 05:16:22 UTC late-build declaration rather than counting them as new findings.

New retrieval returned August 30 06:04:24 UTC source-upload context and 06:10:12 UTC grouped chronological moneyline-test discussion. Those concern another model stage and do not supply this spread archive’s producer or row indexes. No exact originating football chat title or original executable/calibration membership receipt was recovered. A query mentioned week 14 prematurely; direct data inspection establishes the ambiguous 2022 rows are weeks 9 and 13, as reported above. Later reconstructed source summaries remain separate and were not adopted as original fit evidence.

No new original file recovery was required this hour; verified local originals were reused. Runtime and training/calibration membership remain unresolved for all 1,123 forecasts, including the 1,093 single-state candidates. No independent pregame clock is certified.

## Baseline, uncertainty and decision

Midnight baseline was ten groups/20 probability rows with two stored slope alternatives and zero unique probability-to-source bindings. This run adds complete candidate coverage accounting, not a new model or performance test. Opening October 66-selected/41-primary membership audit remains completed; no repetition.

Historical score evidence remains 1,938/1,939 across unequal tiers. Prior fixed-p diagnostic remains 1,895 decisive forecasts/1,736 original keys. Equal-key Brier delta is −0.000311809, descriptive 95% [−0.001203780,+0.000580038]; equal-forecast delta −0.000285748, interval [−0.001215177,+0.000639267]. These prior results were not rerun. No new Brier, log loss, ROI, calibration estimate or interval is available.

December population remains 34 games/204 contracts, December 21, 2026–January 3, 2027, with 10 admitted/23 pending/1 quarantined. Fresh bounded daily-source-root search returned 27 entries, no continuation token, latest dated child December 27. No new pointer in that listing, no global absence claim. Earlier source-child byte failures remain unresolved; zero new admissions or probabilities.

Frozen versions: P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1; P7 NCAAFB_P7_JOINT_TILT_20261219_V1; Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220. Declared feature cutoff December 15 22:18:26 UTC, manual quotes December 20 03:41:49 UTC, P7 score/seal 04:48:28.347240/04:48:29.002828 UTC. Active uses separate quote 13:45:26 UTC and freeze 17:56:59.454892 UTC. Independent chronology remains unverified.

| Prior n=10 decisive Brier | P6 | P7 | Same-quote market |
|---|---:|---:|---:|
| ML | .240552 | .241449 | .180895 |
| Spread | .338015 | .342881 | .246815 |
| Totals | .225356 | .231722 | .248936 |

P7-minus-market spread difference +.096066, nominal95% [+.006843,+.195727]; all P7-minus-P6 intervals include zero. No promotion decision.

Decision supported: keep exact duplicated observations separate from distinct predictor states; retain all 30 ambiguous forecasts and use the candidate ledger for further lineage research. Single-state coverage permits bounded source checks, not a claim of replicated original scoring or untouched validation. Retrospective provenance, synthetic tests, held-out certification, prospective evidence and actual cash remain distinct. New certified held-out/prospective results, cash P&L and modeldata import receipts unavailable. Preserve all frozen model/tier/eligibility/sizing/operational authority.

## Tests, reproducibility and publication

Five new unit methods pass, zero skips: duplicate observations do not create extra forecasts/states, distinct slopes remain ambiguous, missing source is not filled, individual SRS offsets remain distinct even with equal difference, and year conflicts fail identity validation. Final real-data audit passed. A final summary-field addition caused a repeat run of these five methods; count them once. Tonight total 19 distinct methods: 5 opening +4 at23:00 +5 midnight +5 at01:00. Prior-night37 and separate interactive6 excluded.

Run PYTHONPATH=. python scripts/research/ncaafb_late_input_coverage.py recovered/Gambling/FINAL_LATE_PROSPECTIVE_AUDIT.csv n29_clean/Gambling/NCAAFB_DB_CLEAN.csv docs/research/ncaafb/evidence/late_input_coverage_20261230_0100.json docs/research/ncaafb/evidence/late_input_candidates_20261230_0100.csv
Then python -m unittest discover -s tests -p test_ncaafb_late_input_coverage.py -v

Research-only code and safe evidence are published with exact GitHub readback/HEAD and workflow/status checks; Page update/readback follows before final reply. No account columns or private data are included. PR26 is closed/unmerged, historical only. No model fit, feature generation, rescoring, wagers, policy change or modeldata import occurred.

## Full plan and next task

| Area | Status | Remaining |
|---|---|---|
| B1 Segmentation | Partial | Season stages, neutral/FBS/FCS and identity crosswalks |
| B2 Spread | Partial | Original executed fit/calibrator and ambiguous inputs; tiers/early shortfall |
| B3 Moneyline | Partial | Original membership, price ranges/consistency/tiers |
| B4 Totals | Partial | Side/line ranges and calibration |
| B5 Validation | Partial | Original row indexes/runtime, independent chronology |
| B6 Portfolio/sizing | Pending | Adequate validated evidence and authorized boundaries |
| B7 Promotion/release | Pending | Validation and explicit approval |
| B8 Probability/eligibility | Partial | Supported coverage; unknown probabilities explicit |

N29-1c complete for candidate accounting; original fit/execution still blocked. N29-2 partial, N29-3 source-blocked, N29-4 hourly checkpoint complete. No opening-plan scope change.
NEXT N29-1d inspect the 30 ambiguous forecasts/17 original keys for original input-version/date/quote distinctions and producer/calibration receipt leads. Independently use the single-state candidate population for supported provenance validation without refitting or certifying timing. Preserve variants if no decisive source binding exists.
Other blockers carry:415 ordered P7 tuples, manual quote writer/digest, three P6 runtime identities, Active fit, independent clocks, missing Parquet/repair receipt, Dec27 bytes, Nov2 variants, Week11 bundle, Texas–Wake/BYU crosswalks, Memphis date exclusion and ArizonaState–Washington quarantine. P6 support already recovered. No user input needed now.

Last completed night remains December28–29:262records advanced,37distincttests,all9slots accounted for,zero newDecemberadmissions. Preserve that Page summary until the next verified close. [Previous close](https://github.com/jbergmann56/sports-betting/blob/9c23909c9c27944532c5fa4d7f1d61ff6f5e2d39/docs/research/ncaafb/OVERNIGHT_CLOSE_20261229.md).
[Current plan and progress Page](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade).
