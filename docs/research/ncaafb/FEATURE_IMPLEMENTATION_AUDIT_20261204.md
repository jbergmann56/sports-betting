# Recovered 2026 feature implementation audit — 2026-12-04

## Objective and hypothesis

Resume the next open gate after [the chronology audit](CHRONOLOGY_AUDIT_20261204.md), without repeating finals verification or ledger integration. Hypothesis: the recovered 2026 feature implementation reproduces its archived features and excludes current/future result values from each week's features.

**Result:** recovered implementation replays 241 Week 8–11 golden rows and 307 Week 8–12 rows, including 66 Week 12 games, within 1e-8. Five current/future result perturbations leave earlier features unchanged; a prior-result positive control changes later features. This supports the implementation's week-based result-exclusion behavior. It does not establish the provenance or pregame timing of the older 762 training/142 holdout feature rows.

## Exact data sources, population and coverage

Authoritative research starting head: `4ce27f3d71ac3e40afdf116658367b28c3c96a85`, draft PR #26. Read current PLAN_B.md and VERIFICATION_LEDGER_EVALUATOR.md first. Follow PROBABILITY_OUTPUT_CONTRACT.md; no score or eligibility output is changed.

Newly recovered saved source bundles:

| Artifact | Persistent ID | SHA-256 |
|---|---|---|
| GAMBLING_DAILY_FEATURE_AUDIT_V6_20261117.zip | libfile_6df254e3a16c81918060ca1004f34867 | 9964339ac83eb3d285faae393b017a640c5d53c86c6adb8799ae3757fb2b08b1 |
| GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip | libfile_9f19703d4d988191ab1d661129f15713 | 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a |

Also use the already recovered GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip (libfile_5d1408a5ee8081919992fa996312cf98); the verifier pins its full checksum. Raw bundles remain outside Git.

Exact source members:
- V6: `daily_features/other_sports.py`, `daily_features/source.py`, `daily_features/data/ncaafb_2026_fbs_schedule_frozen_week10.csv`, `daily_features/data/ncaafb_week11_golden.csv`.
- Rolling archive: `NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/` members `schedule_with_archived_finals.csv`, `features_weeks8_12.csv`, `weekly_ratings.csv`.
- Source-repro bundle: under `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112/NCAAFB/`, `nov08_week11_rollforward/results/schedule_through_week10.csv` and `nov02_production_feature_rebuild/inputs/evidence/replay.py`.

The frozen baseline contains 761 scheduled FBS-v-FBS regular-season games, with Week 1–10 marked complete and Week 11+ incomplete. The tested feature population is every archived week 8–12 row: 56, 56, 62, 67 and 66 games respectively, totaling 307 unique game IDs. No arbitrary positive-EV, tier or outcome filter is applied. The 66 Week 12 feature rows include the 61-game frozen V3 evaluation cohort plus five games outside that later freeze; no additional V3 forecast/outcome claim is made for those five.

Source member hashes, row counts and all comparisons are in [feature_implementation_audit.json](evidence/20261204_feature_implementation/feature_implementation_audit.json).

## Model family, release and cutoffs

This is a feature-engine audit, not a probability model fit. Preserve Shadow identity `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`, Champion `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028` and provisional Challenger-1 mapping `FROZEN-CONTINUOUS-v1-20261023`. No distinct Challenger 2 release is recovered.

The recovered computation:
1. For rating week w, least-squares SRS uses completed games with schedule week <= w, an away/home design matrix, zero-sum constraint and +2.5 home-field adjustment unless neutral.
2. Target week k uses four ratings for weeks k-4 through k-1, slope weights [-1.5,-0.5,0.5,1.5]/5.
3. PFPA_Total uses completed games with week < k.
4. Z divides SlopeDiff by the sample standard deviation across feature rows from week 8 through k. Current-week scheduled matchups enter normalization; current-week result values do not.

Week 12 build as-of remains Nov 17 13:46:40.811963 UTC, after the saved quote at 13:44:23.846721 and before the original score at 13:48:06.485673. V3 freeze remains Nov 19 14:49:08.979391 UTC, before the 61 frozen games. The earlier 137-second quote/build gap, stale-price restriction and historical feature timing gaps are unchanged.

## Method and comparison baseline

The new research-only [acceptance verifier](../../../scripts/research/ncaafb_feature_implementation_audit.py) checks all three source bundle hashes before reading selected members. It compiles only the AST function definition of compute_cfb_features with NumPy/pandas bindings; it does not import the recovered module or execute its CLI, network code, scorers, original writer or model fitting routines.

Compare SlopeDiff, PFPA_Total and Z by unique exact game ID against the archived golden/features tables, requiring identical coverage. Check the frozen 761-row base against the original Week 11 schedule on identities, weeks, teams, neutral flags, scores, completion and scheduled time. Their full file hashes also match.

For each k=8,9,10,11,12, replace every result at week >= k in an in-memory copy with away 97, home 3 and completed=True. Recompute and compare all feature rows through k. This deliberately severe perturbation tests whether current/future results influence earlier features. Preserve game identities, schedule and neutral-site fields. Positive control: add ten away points to the first Week 11 result and confirm Week 12 features respond. No source file is rewritten.

Separately inspect prior-week latest scheduled start against target-week earliest start for all five weeks. This is a schedule-order check, not independent evidence of final-result availability.

## Quantitative results

| Check | Coverage | Maximum absolute difference |
|---|---:|---:|
| Week 8–11 golden replay | 241 games | SlopeDiff 1.78e-15; PFPA 7.11e-15; Z 4.44e-16 |
| Full Week 8–12 replay | 307 games | SlopeDiff 7.07e-14; PFPA 7.11e-15; Z 2.56e-14 |
| Week 12 replay alone | 66 games | SlopeDiff 4.55e-14; PFPA 7.11e-15; Z 1.74e-14 |
| Original Week 11 baseline identity | 761 rows, nine compared fields | All equal; full file SHA-256 equal |
| Baseline completed-result state | Week <=10 complete; >=11 incomplete | Passed |
| Prior scheduled starts before target starts | Five target weeks | 5/5 passed |

| Perturbed results from week | Result rows changed in memory | Earlier/target feature rows checked | Largest feature difference |
|---:|---:|---:|---:|
| 8 | 373 | 56 | 0 |
| 9 | 317 | 112 | 0 |
| 10 | 261 | 174 | 0 |
| 11 | 199 | 241 | 0 |
| 12 | 132 | 307 | 0 |

These overlapping scenarios are not 990 independent games. The maximum unique feature population is 307.

The prior-Week-11-result positive control changed Week 12 SlopeDiff by up to 0.346478, PFPA_Total by 0.555556 and Z by 0.132831. Thus the invariance check is not passing merely because the implementation ignores all outcomes.

## Source-loader and timing evidence

Read-only inspection of the recovered source loader shows:
- source selection uses latest observed snapshot at or before the requested as-of;
- raw checksum, source URL/date/sport identity, observation interval, event counts and league are checked;
- completed_games requires explicit STATUS_FINAL and integer scores;
- _apply_cfb_finals checks numeric home/away IDs, rejects overwrites of frozen pre-Week-11 results and completed rows;
- feature calculation itself filters by schedule week, not publication timestamp.

The supplied Nov 17 BUILD_RESEARCH_FEATURES.py imports these function names, and this recovered implementation reproduces its outputs. However, that build manifest does not pin a module-code hash. Numerical parity and matching baseline bytes support a compatible recovered implementation, not proof of the exact deployed module bytes at that historical instant. Original base-result observation times remain distinct from week filters.

## Uncertainty, calibration and limitations

This is descriptive reproducibility and sensitivity evidence. No new out-of-sample probability accuracy, calibration slope/intercept, Brier score, log loss, ROI or cash P&L is calculated. No statistical confidence interval is appropriate for exact deterministic parity; numerical tolerance is 1e-8, and invariance tolerance is 1e-10.

The recovered historical replay script constructs schedule-based features for 2023/2025/2026. It is not the generator for the original 2018/2020/2021/2022 training slopes or 2024 holdout slopes. Do not transfer its result-exclusion guarantee to those older source columns. Their timestamps and actual feature construction remain unresolved.

Week ordering does not independently authenticate when each final was first available. The current audit does not test mutations of schedule/team population, neutral flags or normalization policy. Z has schedule-composition dependence. The test does not establish point-in-time 2026 source completeness before every historical kickoff, untouched holdout model selection, or the lineage of sigma/key-number parameter training.

Week 11 remains retrospective for V3 because V3 froze after all 67 kickoffs. The 61-game Week 12 log-loss gain and interval are unchanged, and still include zero. These feature results cannot turn a stale quote into an executable price or expand any frozen model's support domain.

## Decision impact, remaining blocker and next task

The 2026 implementation recovery and result-exclusion replay subgate advances to complete for these exact artifacts. B2/B5/B8 remain Partial overall. Probability output and policy eligibility stay separate; no output probability is fabricated for an unsupported model/market, and research evidence does not change Pass/Lean/tier/authorization.

Next safe task: inventory exact later-week quote, feature and release snapshots—begin with the saved Week 13 V3 replay and certification artifacts—to determine whether any additional supported common cohort has defensible timestamps. In parallel, recover the actual generator/as-of snapshots for the 904 historical rows; current code does not close that historical blocker. Keep prospective, retrospective and unsupported populations explicit. No new authority or scope expansion is required for that read-only inventory.

No operational scorer, model, tier, eligibility, sizing or betsheet authority changed. No wagers, actual cash P&L inference or modeldata import occurred; no import receipt is claimed.

## Reproduction and verification

With the three named ZIPs in SRC and NumPy/pandas installed:

```sh
OPENBLAS_NUM_THREADS=1 python3 scripts/research/ncaafb_feature_implementation_audit.py --source-dir SRC --out new_receipt.json
```

The output path must not exist; the verifier refuses overwrite. Local NumPy 2.3.5 and pandas 2.2.3. Two complete runs produced byte-identical receipts. Three separate corrupted-bundle checks (one for each ZIP) failed with SOURCE_HASH_MISMATCH before the feature computation. Original private inputs were unchanged. The verifier contains parity, coverage, five invariance, positive-control and original-baseline checks. GitHub contract/regression/frozen-history results are inspected separately for the new commit.
