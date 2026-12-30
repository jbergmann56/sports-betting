# Tonight’s analysis plan
Night beginning **December 29, 2026**, scheduled **22:00 America/Chicago** opening. Run evidence checked at **22:06:29 CST** (December30 04:06:29 UTC); analysis began in the opening invocation. Resumed verified branch HEAD **9c23909c9c27944532c5fa4d7f1d61ff6f5e2d39**. The required evaluator, PLAN_B final pending item, probability contract and reporting instructions were read first. PR26 is closed/unmerged and historical only.
The plan was committed and read back **before analysis** in [71e77f9](https://github.com/jbergmann56/sports-betting/commit/71e77f91669845bfed62de5a94a756d82716397f). No missed opening was inferred. Keep this night’s plan across midnight.

## Full opening priorities
1. **N29-1 / B2/B3/B5.** Recover original football training/calibration row membership and producer receipts, prioritizing Gambling’s NCAAFB Model and NCAAFB Data Clean source investigation. Inspect original saved archives and bind indexes to hashes. Deliver bounded membership/provenance evidence.
2. **N29-2 / B5/B8.** Trace independent feature, training, manual quote and forecast chronology. Compare identities/cutoffs without fitting or scoring. Deliver a supported/unresolved chronology table.
3. **N29-3 / B1–B5/B8.** Follow fresh receipt-bound December sources and evaluate only newly eligible games against frozen forecasts and matching manual quotes. Deliver new-only coverage/results or exact source blockers.
4. **N29-4.** Maintain hourly dated checkpoints, focused tests, GitHub checks, the existing Page and the6AM December30 close. Reconcile unique work and tests once.

**Objective/hypothesis.** Original archives may resolve calibration membership, but aggregate reports and declared split rules cannot establish original executed training or independent pregame possession. Baseline is the last verified close. Decision criterion requires archived rows, consistent code/source identity and original execution evidence for stronger claims. Static selectors support bounded provenance findings only.

**Eligible evidence/method.** Read immutable original files, hash all archive members against manifests, inspect producer code statically, join preserved Year/game_id keys, bind zero-based CSV data-row indexes, distinguish calibration/sensitivity/test membership and reject duplicated or changed identities. Audit existing FoldP arithmetic without filling or generating any probability. Do not execute original fit, feature-generation, optimization or scoring code. Expected deliverables are this report, two evidence JSONs, research-only auditor/tests, updated night log/PLAN_B and Page readback.

## New result — exact October membership
Original saved archives recovered:
- **NCAAFB_CALIBRATION_CLOSURE_20261023.zip**,980993bytes,SHA256 **87ba4bed5ed5aa90e11d073fe12d01972914f743d2dd07a1ce8d5ecd80433ea2**. Saved creation October23 **22:11:38.462951UTC**; delivered-message context October23 **22:11:51UTC**.
- **NCAAFB_VALIDATION_SUPPORT.zip**,992968bytes,SHA256 **69a56985605ffe36b04ca3a71c7d301c32e2aecd65561172b5b46991a5374b5a**. Saved creation October23 **22:22:20.433798UTC**; delivered-message context **22:22:28UTC**.
The support archive’s embedded closure is byte-identical to the recovered closure. All **173/173** closure manifest entries match. This is an internal archive-integrity result; external input timestamps/execution are not independently certified.

| Membership layer | Rows / unique Year-game keys | Inclusion and exclusion |
|---|---:|---|
| Archived late-season feature universe |1857/1857|2021–2025, regular-season FBS-vs-FBS, weeks8–13/14, no December dates|
| High absolute archived z threshold |155/155|Archived abs(z)>=1.243; exact key match between feature and market audit|
| Lower-z feature rows |1702|Outside high-z market audit|
| Final selected calibration/sensitivity ledger |66/66|Archived selected underdog rule|
| High-z nonselections |89|Not in selected ledger|
| Primary calibration |41/41|2023–2025 explicit-close stage,25W/16L|
| Older sensitivity only |25/25|2021–2022, excludes from primary calibration|
| Primary chronological evaluation |26/26|2024–2025,14W/12L, retrospective replay|

The1857 feature rows split352/347/363/395/400 across2021/22/23/24/25. These are archived football event keys, not the August observation-level population. Every selected row has a source feature row; every primary identity matches the selected ledger, including selection, line, odds and grade. No duplicate Year/game keys were found in these three tables.

### Distinct fold scopes must remain separate
| Test season | Primary-only training membership | Primary test membership | Archived primary FoldP | Older all-season fold training n / archived p |
|---|---|---|---:|---|
|2024|15games from2023,11W/4L|16games,9W/7L|0.5538461538461539|40 /0.5555555555555556|
|2025|31games from2023–24,20W/11L|10games,5W/5L|0.5555555555555556|56 /0.5566037735849056|

Support analyze.py explicitly uses primary=Year>=2023 and train=primary.Year<testYear. Its41 historical_primary.csv rows and original FoldP values agree with that rule. The closure audit/final_folds.csv includes the additional25 older sensitivity games. Its numbers are internally consistent with that different population and must not be substituted for primary-only probabilities.

Within either primary fold, training/test Year-game overlap is **zero**. The16 games tested in2024 are reused as earlier-season training in2025. That is the archived expanding-season design, not a new untouched holdout. Threshold1.243 and historical repairs were selected outside a nested evaluation. Independent original fit/feature execution remains unverified.

**New versus prior evidence.** The25–16 and26-test headline counts were already reported in October. Tonight adds verified per-game membership/index bindings, internal hash coverage, producer selector trace, explicit reconciliation of the two fold scopes and corruption checks. It does not count these41 games as new forecasts or settlements.

## August original-build leads
Queried both exact football chat titles, October archive names/dates and distinctive August nested-model artifacts. Retrieved prior assistant build messages at **August30 04:31:09UTC** and **04:33:10UTC**. The latter states chronological nested training and duplicate-group preservation. Exact originating chat titles were not independently returned, so no claim of direct transcript access is made.
Recovered four original saved Gambling exports created August30 **04:33:32–04:33:34UTC**:

| Original export | Contents inspected | Membership limitation |
|---|---|---|
|SPREAD_MODEL_EARLY_NESTED.csv|2aggregate test rows:2022,2024|184/129 and320/182 observation/key counts; no row identifiers|
|SPREAD_MODEL_WEEK8_NESTED.csv|3aggregate test rows:2021,2022,2024|167/153,103/55,19/10 observation/key counts; no row identifiers|
|SPREAD_MODEL_EARLY_CALIBRATION.csv|6EV-band aggregate rows|No game IDs or original train/calibration indexes|
|SPREAD_MODEL_WEEK8_CALIBRATION.csv|6EV-band aggregate rows|No game IDs or original train/calibration indexes|

Full SHA256 hashes and columns are in **evidence/original_august_leads_20261229_2200.json**. Original nested/calibration performance figures were read as historical reported claims and were not adopted as validated performance. These aggregate exports do not resolve August fit rows, duplicate grouping execution, thresholds’ exact tuning population, or the missing415 ordered P7 training tuples. October’s later repaired branch is separate.

## Independent chronology and new evidence screen
Fresh read-only search of the authorized December daily-source root returned **27 entries**, no continuation token, latest dated child **December27**. This bounded listing does not establish global absence. Searches of Dec27 **original_r13**, **daily_betsheet** and **postseason_w8_review_20261227T140423080769Z** each returned zero accessible children and no continuation token. No new snapshot/receipt bytes were recovered from these routes. No new finals or probabilities were admitted. Source IDs are retained in the safe retrieval record, with private/account content excluded.
Feature code was read statically. Archived declared recipe uses venue-adjusted SRS, four completed weekly checkpoints,threshold1.243 and an expanding slate normalization. Those selection rules and archive delivery dates cannot independently certify what was possessed before historical kickoffs. Schedule starts were not used as observation times. Five captured schedule files exist for2021/22/24/25/26; the referenced original2023 schedule is external to this closure archive. No feature fitting or historical replay was executed.

## Baselines and changes
| Measure | Prior verified baseline | This opening change |
|---|---:|---:|
|Pre-2025 forecast records with some retrospective score evidence|1938/1939 across unequal tiers|0|
|Supported fixed-p diagnostic|1895decisive forecasts/1736 original keys|0|
|December frozen roster|34games/204contracts|0|
|December admitted/pending/quarantined|10/23/1|0/0/0|
|New original-member index bindings|Not yet enumerated for this archive|66selected,including41primary|
|Distinct unit methods tonight|0|5passed|

Prior fixed-p label-sensitivity equal-key Brier remains0.251604602678→0.251292793718,delta−0.00031180896,descriptive95%[−0.00120377973,+0.00058003830]. Equal-forecast remains0.251168182230→0.250882434293,delta−0.00028574794,interval[−0.00121517669,+0.00063926662]. Both include zero. These are prior-night results, not recomputed tonight.

For the separate October branch, archived26-test Brier remains **0.248829323938 model versus0.247280793021 market**,difference+0.001548530917. These are preserved archived descriptive metrics, not a new experiment. No new interval, calibration estimate or superiority test was calculated. The model did not beat that archived comparator. Original capture timing and untouched holdout status remain unavailable.

December model versions stay P6 **NCAAFB_JOINT_ANALOG_P6_20261219_V1**,P7 **NCAAFB_P7_JOINT_TILT_20261219_V1**,Active **NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220**. Population December21 2026–January3 2027. Declared feature cutoff December15 **22:18:26UTC**,manual quote December20 **03:41:49UTC**,P7score/seal **04:48:28.347240/04:48:29.002828UTC**. Active uses separate **13:45:26UTC** quote and **17:56:59.454892UTC** freeze. Independent chronology remains unverified.
Prior n10 decisive Brier,unchanged:
|Market|P6|P7|Same-quote market|
|---|---:|---:|---:|
|Moneyline|.240552|.241449|.180895|
|Spread|.338015|.342881|.246815|
|Totals|.225356|.231722|.248936|
P7-minus-market spread remains+.096066,nominal95%[+.006843,+.195727];all P7-minus-P6 intervals include zero. No promotion.

## Evidence classes, uncertainty and decision
Tonight’s October membership audit and August files are **retrospective source evidence**. Synthetic unit fixtures test auditor failure handling only. No newly certified held-out or prospective observation, actual cash P&L or modeldata import receipt exists. Archived probabilities are not converted into unsupported three-way vectors; no missing probability is filled.
Internal hash consistency does not authenticate historical source capture. Independent runtime receipts, full initial-build membership, temporal availability, cleaning execution and calibration validity remain unresolved. No statistical uncertainty is assigned to deterministic row counts; performance uncertainty is not re-estimated.
Decision supported: reuse exact October member indexes for further source-lineage research, keep primary and older sensitivity scopes separate, and reject aggregate August summaries as proof of executed row-level splits. Preserve Champion/Challenger/Shadow,tiers,eligibility,sizing and operational betsheet authority. No model changes,fits,promotion,wagers,private account disclosure or inferred cash P&L.

## Tests and exact attempted steps
1. Read fresh branch HEAD,four required instructions,current Page and full last-close evidence.
2. Commit/read back the opening plan before source analysis.
3. Search both exact football chat titles plus two dated archive names; recover/download originals using the Library transfer route.
4. Verify archive hashes,nested byte identity,173manifest members and all listed row-level membership joins.
5. Inspect producer code statically; distinguish primary-only and all-season folds.
6. Search original August filenames from dated build messages; download/read four aggregate exports and record hashes/column coverage.
7. Refresh December root and three source children. All child queries returned empty,so new-evidence validation remains source-blocked.
8. Run research-only auditor on real originals and five focused unit methods. All pass,zero skips. Repeated execution after the final code edit is counted once. Prior37nightly and6interactive methods are excluded.
Tests cover duplicate inflation,exact indexes and expanding membership,missing/changed source rows,older-sensitivity contamination of primary FoldP,and all-season count-scope mismatch. No original fitting/optimization code was run.
Reproduce with python scripts/research/ncaafb_original_membership.py n29_originals docs/research/ncaafb/evidence/original_membership_20261229_2200.json,then python -m unittest discover -s tests -p test_ncaafb_original_membership.py -v. Original archives are required; they are not copied into Git. Publication/HEAD/readback/workflow/status results are checked separately and reported in chat.

## Plan status, blockers and next task
|Plan|Status after opening|Next task|
|---|---|---|
|N29-1|Advanced,bounded October membership complete;August fits unresolved|Trace original August per-game outer-test exports and producer code/index receipts using newly bound build messages|
|N29-2|Partial|Recover original input/execution receipts,independent clocks and415P7tuples|
|N29-3|Blocked at source bytes|Follow new receipt-bound Dec27/later source pointers;new-only validation when eligible|
|N29-4|Opening analysis and tests complete; publication/Page checked separately|23:00 continuation,retain same night and close at06:00|

|Full area|Status|Remaining work|
|---|---|---|
|B1 Segmentation|Partial|Season stage,neutral/FBS/FCS and crosswalks|
|B2 Spread|Partial|Original fit membership,eligible tiers/early shortfall|
|B3 Moneyline|Partial|Original membership,price ranges/consistency/tiers|
|B4 Totals|Partial|Side/line ranges and calibration|
|B5 Validation|Partial|Exact initial build and independent chronology;new October indexes reusable|
|B6 Portfolio/sizing|Pending|Adequate validated evidence and authorized research boundaries|
|B7 Promotion/release|Pending|Validation and explicit approval|
|B8 Probability/eligibility|Partial|Supported coverage with missing values explicit|

Carry forward original quote writer/digest,threeP6runtime identities,415ordered2023P7tuples,Activefit,independent clocks,missingParquet/originalrepairreceipt,Dec27snapshot/receipt,fourNov2variants,Week11bundle,Texas–Wake/BYUcrosswalks and ArizonaState–Washington kickoff quarantine. P6support is recovered and is not a missing task. Memphis’s original date meaning remains unresolved and its exclusion retained. No user input is required now. No plan scope change was made.

## Last completed night remains visible
[December28–29 verified close](https://github.com/jbergmann56/sports-betting/blob/9c23909c9c27944532c5fa4d7f1d61ff6f5e2d39/docs/research/ncaafb/OVERNIGHT_CLOSE_20261229.md):262forecast records advanced to1938/1939some-evidence coverage;1895decisive fixed-p rows/123changedlabels;small Brier changes under both weights with intervals spanning zero;37distinct unit methods;all9slots completed with no missing/failed/unverified report slot identified. Frozen December cohort unchanged. This prior summary is preserved at opening.

[Current plan and progress Page](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade) is updated and read back separately before final reply.
