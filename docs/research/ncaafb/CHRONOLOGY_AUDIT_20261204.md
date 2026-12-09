# Historical feature chronology and timing audit — 2026-12-04

## Objective and hypothesis

Determine whether the recovered Shadow V3 dependencies establish point-in-time historical features, chronological training separation and independent timing evidence sufficient for supported multiweek validation. Hypothesis: the archived training rows and pregame Week 12 features can be traced to original sources without re-fitting or changing a release.

**Finding:** historical value lineage is recovered for 904/904 retained training/holdout rows. Historical feature and quote timing remain unverified. Week 12 source receipts substantially strengthen pregame feature-build provenance, but do not certify end-to-end feature construction, historical leakage absence or price availability. Week 11 is not a prospective Shadow V3 test.

## Exact sources and population

Read PR #26 and branch head `5a272070b7d28f0f2f4160c9c3e31823a143c58b`, including VERIFICATION_LEDGER_EVALUATOR.md, PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md first. Completed finals review and evaluator integration were not repeated.

Recovered original saved artifacts, rather than searching Git alone:

| Artifact | Persistent source ID | Use |
|---|---|---|
| NCAAFB_DB_CLEAN(3).csv | libfile_ae54803039bc8191b49037375503455a | 4,572 source rows, 45 columns |
| NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.py | libfile_d36e7e6874cc8191b5a9ede18ec2d023 | Original historical filtering and forward-source join |
| NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv | libfile_eed8b4ea59f48191a2cbb102a61d7b71 | 762 training, 142 holdout, 67 Week 11 rows |
| GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip | libfile_5d1408a5ee8081919992fa996312cf98 | Feature tables, build script, source manifest, raw ESPN responses and metadata |
| NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv | libfile_940e7fc113308191ab28389072680782 | Frozen identities, features and quote/score times |
| NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE.py | libfile_fb6032f5cbec8191943be047e8d14f5a | Training membership and original MLE procedure |
| NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json | libfile_f285bba8d3d881919ab7ddaf9296caf4 | Freeze time, model identity, hashes |
| NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv | libfile_c02ee03063a081919bb5056b9659cd27 | Saved release output |

Full-file SHA-256 values and exact archive member paths are in [chronology.json](evidence/20261204_chronology/chronology.json). Raw project artifacts remain outside Git. Source searches also recovered duplicate copies; the canonical unsuffixed artifacts above were used.

Original historical selection: seasons 2018, 2020, 2021, 2022 and 2024; numeric away/home slope, spread and scores; week 1–17; |away spread| <= 70; each score 0–100. Normalize team names to lower-case alphanumeric, group by season/week/away/home. Collapse identical line/margin/slope-difference rows; exclude an entire key if any rounded-to-five-decimals tuple conflicts. No result-based winner selection.

| Population | Games | Actual included weeks | Feature timestamp rows | Quote timestamp rows |
|---|---:|---|---:|---:|
| Train 2018 | 133 | 10–12 | 0 | 0 |
| Train 2020 | 48 | 10–12 | 0 | 0 |
| Train 2021 | 297 | 9–14 | 0 | 0 |
| Train 2022 | 284 | 9–13 | 0 | 0 |
| Holdout 2024 | 142 | 10–12 | 0 | 0 |
| Archived Week 11, 2026 | 67 | 11 | 0 explicit feature times | 67 |
| Frozen Week 12, 2026 | 61 | 12 | 61 matched to one build manifest | 61 |

The 2021 week-14 rows are not newly classified as conference championships. Missing seasons and early weeks are not silently included. These are selected complete-feature populations, not all college football games.

## Model, chronology and comparison method

Release: `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`. Family: market-anchored discrete-normal margin distribution with key-3/key-7 multipliers and a slope shift. Frozen sigma 15.803, multipliers 3.091/2.853; V3 MLE beta 0.3930206998877582.

The original V0 audit fits a different OLS beta (0.38714842260619253). Its reported Week 11/holdout metrics must not be relabeled V3 metrics. V3 selects only TRAIN_2018_2022 rows and optimizes exact-margin likelihood using fair-50/50 historical centers. It then applies paired-price no-vig centers to Week 12. Historical paired prices are not supplied by the validation-row artifact.

Baseline for this audit is the original source ledger and archived feature table, not a newly fitted probability model. Reconstruct historical keys/values using the original filter, compare every retained line/margin/slope difference, join frozen Week 12 rows by GameID, and compare SlopeDiff and Z. Verify source-response hashes against the manifest and separate server response dates, local observation/build times and ZIP packing timestamps.

## Quantitative results

| Check | Result |
|---|---:|
| Historical candidate keys | 915 |
| Conflicting historical keys excluded | 11 |
| Retained historical rows / exact matches | 904 / 904 |
| Training rows used by V3 | 762 |
| Holdout rows excluded from V3 beta fit | 142 |
| Week 11 rows excluded from V3 beta fit | 67 |
| Historical source feature/quote capture fields | 0 / 0 |
| Week 11 original quote and original score before kickoff | 67/67 |
| Week 11 archived slope and Z matches | 67/67 each |
| Week 11 starts before V3 freeze | 67/67 |
| Prospective V3 Week 11 games | 0 |
| Week 12 feature-table rows / frozen matches | 66 / 61 |
| Maximum frozen-vs-feature SlopeDiff error | 4.44e-16 |
| Maximum frozen-vs-feature Z error | 2.22e-16 |
| Raw ESPN source response hashes matching manifest | 8/8 |
| Feature-build as-of before frozen game kickoff | 61/61 |

Week 12 archive root: `NCAAFB_20261117_134423Z_WEEK12_RESEARCH/`. Inspect `BUILD_RESEARCH_FEATURES.py`, `research_features/source_manifest.json`, `research_features/features_weeks8_12.csv` and its `source_archive/` dependencies.

| Event | UTC |
|---|---|
| Saved Bovada quote | Nov 17, 13:44:23.846721 |
| ESPN Date headers in eight archived metadata receipts | Nov 17, 13:44:55 |
| Local feature-build as-of | Nov 17, 13:46:40.811963 |
| Original research score | Nov 17, 13:48:06.485673 |
| V3 freeze | Nov 19, 14:49:08.979391 |
| Earliest frozen kickoff | Nov 20, 00:30 |

Build as-of follows the quote by **136.965242 seconds** and precedes the original score by **85.673710 seconds**. The build script reads completed Week 11 finals, applies them to the schedule and calls compute_cfb_features(new,12). Server Date headers corroborate the raw source-response clock, not the time at which every derived feature was constructed. Raw response hashes match all eight receipts, including days containing no relevant completed games. No new Week 12 finals verification was performed.

Week 11 games started Nov 11 00:00 through Nov 15 04:00 UTC, before both the Nov 18 audit and Nov 19 V3 freeze. Original pregame Challenger quote/score timestamps do not retroactively make later V3 replay prospective. A retrospective test may remain useful with an explicit post-outcome model-development limitation.

ZIP members carry November 28 packing times; the ZIP's saved-file creation metadata predates some enclosed later additions. Neither proves member pregame existence. Saved-file metadata is not an independent historical feature timestamp.

## Uncertainty, calibration and limitations

This is a descriptive provenance audit, not an out-of-sample calibration experiment. No new Brier score, log loss, ROI, calibration slope or probability parameter was estimated. The already verified Week 12 gain and interval remain 0.007491 and [-0.000786, 0.015329]; they are not strengthened statistically by this timing audit.

Historical source Date/Time columns concern games, not feature publication or quote capture. Values matching all 904 retained rows establishes lineage, not point-in-time correctness. The recovered source script itself labels historical chronology unverified. Need the original rating generation rule and as-of snapshots/raw prior-game inputs to show each historical slope excludes that game's result and all later results. Also need key-distribution training lineage and evidence that holdout outcomes did not influence model-family/parameter selection; exclusion from a beta-fit list alone does not establish untouched holdout status.

Week 12 build timing is stronger than a textual Nov 15 cutoff claim, but the imported daily_features implementation, complete initial schedule lineage and every upstream as-of dependency have not been independently certified here. Price persistence from quote to feature build, score or V3 freeze is unverified. Keep `NOT_AUTHORIZED_STALE_NOV17_PRICE`.

## Decision impact and next task

B2/B5/B8 stay Partial. No multiweek prospective V3 conclusion or promotion is supported. Keep probability coverage separate from eligibility: the 61 saved estimates remain research outputs; historical timing is unknown, not a 0.50 probability or Pass. Champion release, Challenger gate, Shadow authority, tiers, eligibility, sizing and operational betsheet authority are unchanged. No wagers, actual cash P&L inference or modeldata import occurred; no import receipt is claimed.

Next safe gate: recover the original historical rating/slope generation implementation and timestamped upstream snapshots, plus the archived daily_features computation code for Week 12; check per-game exclusion and dependency cutoffs. Separately inventory later-week frozen-release/quote/feature timestamps to identify a genuinely supported multiweek cohort. If timing cannot be recovered, retain explicit retrospective/unsupported states and do not claim prospective validation. B6 sizing and B7 promotion remain unstarted.

## Verification and reproduction

Executed a read-only Python audit of the artifacts above, reproducing 915 candidate keys, 11 exclusions and 904 exact historical matches; validated 67 Week 11 feature matches; joined 61 Week 12 IDs and verified all eight raw hashes. Repeated the complete audit and compared the receipt byte-for-byte. Asserted the population counts, raw hashes, feature tolerances, original-score-before-kickoff controls and V3-after-Week-11 boundary. No original entry point, freeze writer or fitting routine was executed.

To reproduce with Python standard library: apply the source filter/group rules above to NCAAFB_DB_CLEAN(3).csv; compare retained tuple values to the historical validation rows; open the ZIP with zipfile, check hashlib.sha256(raw_bytes) against each source_manifest entry, and compare csv.DictReader feature rows by GameID. Datetime comparisons use timezone-aware ISO timestamps. All expected counts, paths, hashes and numeric tolerances are supplied in the receipt. Documentation and aggregate evidence only were added; no executable repository code changed.
