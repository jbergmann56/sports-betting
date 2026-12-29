# December 28 night · 23:00 Chicago checkpoint

Run work began December 28 at 22:56 Chicago. The nearest upcoming hourly slot, 23:00, is used for this checkpoint. Opening verified at 9fa976f; resume current HEAD a27a2c3d6ed8fc924e7714c63986a79637e456d3. PR26 remains closed and unmerged. Required evaluator, latest PLAN_B including its final pending item, probability contract and reporting instructions read first. Original opening plan retained. Preanalysis fallback recorded before analysis in evidence/multiseason_preanalysis_20261228_2300.md.

## Objective and priorities

1. N28-3a recover the Dec27 original receipt and ESPN snapshot for run 20261227T133004Z_aaff41b1. Accept exact receipt/source binding before any new final admission.
2. N28-2 independently examine original training/validation evidence when source recovery is blocked. Hypothesis for this run is that the 2025 spread label problem may extend to earlier archived test seasons.
3. N28-4 test new research code, publish safe evidence and refresh the existing Page. Close reconciliation remains due at 06:00.

No change to the opening hypothesis, baseline, fixed sample or decision rules. The bounded fallback is new retrospective label work within N28-2. Deliverables are aggregate audit, code, tests and this checkpoint. Earlier finals verification, ledger integration, P6 support recovery and paired model studies were not repeated.

## Source retrieval attempts and chronology

Exact Drive run-name search returned only the run folder. Parent query returned original_r13 and daily_betsheet. Both child queries returned empty results without pagination. Direct original_r13 folder fetch also returned files=[] and is_empty=true. Full-text aaff41b1 search returned only the run folder. Root query returned 27 entries, no next token, including postseason_w8_review_20261227T140423080769Z; its child query returned empty results. This listing count differs from the opening's 33 and cannot establish deletions or complete source absence. A separate Dec27 nonfolder-name search returned one HTML file 20261227T133107Z.html with no established NCAAFB receipt binding. It was excluded without treating its name as provenance.

Exact run folder is 1tlXl84ibBrsDT6gVTzekxU8xBvlp8Qqw, original_r13 child 1m_iQ6aZ34v7_VvEgHl2ACb2BhjZV8nle, daily child 1avjb9zo2-3G48Rj1WdMoJ4f-ZcRSt10x. No receipt or source bytes recovered. Retrieval is partially blocked. No new final inferred from the calendar.

## Original sources and method

Reused saved original Gambling attachments from the preceding user-directed historical source recovery. Files remain locally available and hashes match the authoritative original audit. No attachment download or original search was repeated. Original conversation search had returned dated NCAAFB build/cleaning material, but originating thread titles could not be independently confirmed. Keep that attribution limit.

| Exact filename | SHA-256 |
|---|---|
| NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv | f8d3060975575df614ceeb918b86f3aed5fff2888ce6ca8a19f29508128e4224 |
| FINAL_EARLY_PROSPECTIVE_AUDIT.csv | c8905134b2e0f281f56b3682b0ff5ea6bae12175f4aa61ec89d021ee0a4c760b |
| FINAL_LATE_PROSPECTIVE_AUDIT.csv | 0485f509778105cc37b0652505a98bac91ea77abf8d2eb35cef8b8c0bdbf9f12 |

The Aug30 2026 exports describe early inputs as away line, spread difference, previous-season SRS difference and sentinel/missing flags. Late adds current SRS and slope. Expanding chronological folds are declared, while fitted membership, exact preprocessing and independent historical feature availability remain unverified. These are original August research candidates, distinct from December P6/P7 releases.

Population is early test seasons 2022 and 2024, late test seasons 2021, 2022 and 2024, 3,001 raw rows. Previously audited early2025 is excluded from all new counts. Late retains archived postseason week90–92 rows. Exact season/week/away/home key and archived away line join. Require finite scores and identical score pair across all matching source rows. Missing/conflicting scores are excluded. Collapse repeated identical key/side/line/probability/return records. Retain distinct quotes or probabilities within one game key as distinct forecast records, never independent games.

Selected-side margin equals (away score − home score + away line), reversed for home selections. Zero is PUSH. Compare the sign to the archived return sign only. No return magnitude, cash calculation or probability regeneration. Baseline is the archived grade itself, with stored source scores as an arithmetic consistency check. This does not independently verify the underlying finals.

## New results

| Archived cell | Raw rows | Exact repeats removed | Distinct forecasts | Covered forecasts / game keys | Missing / conflicting score records | Changed records / keys |
|---|---:|---:|---:|---:|---:|---:|
| Early2022 | 741 | 255 | 486 | 485 / 470 | 0 / 1 | 9 / 9 |
| Early2024 | 573 | 241 | 332 | 328 / 303 | 0 / 4 | 6 / 6 |
| Late2021 | 371 | 38 | 333 | 331 / 331 | 2 / 0 | 6 / 6 |
| Late2022 | 562 | 192 | 370 | 370 / 285 | 0 / 0 | 3 / 2 |
| Late2024 | 754 | 336 | 418 | 162 / 152 | 256 / 0 | 2 / 2 |
| Total | 3,001 | 1,062 | 1,939 | 1,676 / 1,541 | 258 / 5 | 26 / 25 |

All 26 disagreements become pushes, consisting of 16 archived wins and 10 losses. No win/loss reversals among the covered records. Archived grade signs agree with the stored binary source flags on all 1,676 covered records. The source flag has no push category. Arithmetic agreement does not verify model training. The changed record share is 26/1676 = 1.55%; this is a finite-file diagnostic, without a sampling confidence interval or generalization claim.

| Covered cell | Archived W–L–P records | Score-consistent W–L–P records |
|---|---:|---:|
| Early2022 | 235–250–0 | 233–243–9 |
| Early2024 | 173–155–0 | 167–155–6 |
| Late2021 | 154–177–0 | 151–174–6 |
| Late2022 | 196–174–0 | 193–174–3 |
| Late2024 | 83–79–0 | 81–79–2 |

These record counts include distinct forecasts for repeated game keys. They are not game-level performance estimates. Overall coverage is 86.44% of distinct forecast records. Late2024 coverage is 38.76%, so its covered subset cannot certify the whole season. No Brier/log-loss change is computed because full outcome coverage, exact training membership and original handling of pushes remain unresolved.

## Prior versus new evidence and decision

The prior 2025 result (166 rows /83 keys,42 reversals plus2pushes) remains carried evidence, excluded from this run's counts and tests. New result narrows the earlier-period defect to lost pushes on covered records. Continue excluding the original August2025 result from reliable baselines and require explicit push handling before reusing other archived spread metrics. No evidence supports model promotion or operational changes.

Fixed December cohort stays 34games/204contracts, Dec21 2026–Jan3 2027, 10admitted/23pending/1quarantined. P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1, P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Declared feature cutoff Dec15 22:18:26 UTC, manual quote Dec20 03:41:49 UTC, P7 scoring04:48:28.347240/seal04:48:29.002828. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 uses separate quote13:45:26/freeze17:56:59.454892. Independent feature/training/quote/forecast chronology remains unverified.

Prior n10 decisive Brier ML P6/P7/market0.240552/0.241449/0.180895, spread0.338015/0.342881/0.246815, total0.225356/0.231722/0.248936, all changes0. Prior P7−market spread +0.096066 nominal95% interval[+0.006843,+0.195727]; all P7−P6 intervals include0. No new held-out or prospective certifications. Actual cash P&L and import receipts unavailable. Synthetic tests are separate from physical games.

## Tests, checkpoint and remaining plan

Five focused tests passed, zero skips, covering push/deduplication, conflicting scores, missing scores, wrong line and home-side orientation. Separate matrix recomputation agrees in all five phase-season cells. Previous four opening tests and six interactive-follow-up tests were not rerun. Nightly distinct unit-test count is now9; the six interactive tests remain separate.

Reproduce with python scripts/research/ncaafb_multiseason_labels.py PRIVATE_INPUT_DIRECTORY. Aggregate output is evidence/multiseason_labels_20261228_2300.json. Run python -m unittest discover -s tests -p test_ncaafb_multiseason_labels.py -v. Source code reads only the three exact filenames above.

| Plan | Status |
|---|---|
| N28-1 | Original audit inspected, BYU board alias unresolved |
| N28-2 | New multi-season label consistency audit complete within bounded scope; original training/code/timing evidence open |
| N28-3a | Source retrieval attempted through multiple routes, receipt/source bytes unavailable |
| N28-3 | New-only outcomes/validation pending eligible originals |
| N28-4 | This checkpoint recorded; final overnight close pending |
| B1 segmentation | Partial, crosswalk and season-stage work open |
| B2 spread | Partial, original label problem quantified, tier validation open |
| B3 moneyline | Partial, price/coherence/tier work open |
| B4 totals | Partial, sides/line ranges/calibration open |
| B5 validation | Partial, original membership and independent timing open |
| B6 portfolio/sizing | Pending |
| B7 promotion/release | Pending, no promotion authorized |
| B8 probability/eligibility | Partial, supported-source coverage open |

Exact blockers are the Dec27 receipt/snapshot, original manual writer/digest, three P6 runtime identities, ordered415 P7 training tuples, Active fit, independent chronology, four Nov2 manifest variants, Week11 producer/final bundle, Texas–Wake/BYU crosswalks, quarantined Arizona State–Washington01:30/01:40UTC start and later eligible finals. No user input required. Next N28-2b trace the five conflicting-score forecast records and258 missing-score records against already recovered later repaired masters, preserving exact keys/lines and reporting ambiguous repairs explicitly. N28-3a remains open for new source bytes. No fitting, forecast generation, model change, wager, tier/sizing/eligibility change or modeldata import.
