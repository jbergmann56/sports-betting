# NBA Plan B checkpoint • December 27, 2026, 2 AM Central

Night 20261226. Opening [PLAN.md](PLAN.md) unchanged. Resume df5bad3b5248950686501b1933071aa61f007796. Both prior workflow checks pass. Repository contracts needed attempt 2 after the initial exchange-redaction test failure, documented in PR comment 8114499586 with no intervening code change. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-03 objective, hypothesis and baseline

Test whether R3's lower retrospective margin and structural moneyline losses survive removal of any one game from the fixed November 6 cohort. R4 is the baseline. [Sensitivity protocol](SENSITIVITY_PROTOCOL_0200.md), 3af5d55594635df2539aea608b09f193e69e2d5f, was recorded before calculation.

The full nine-game comparison has margin MAE 11.880177156/13.195627491, margin RMSE 16.837697697/17.916613865, Brier 0.111675976/0.144720890 and natural-log loss 0.398529641/0.473441168 for R3/R4. Both models have identical totals. Reproduce the pinned full aggregate exactly before sensitivity.

## Sources, population and chronology

All nine fixed November 6 candidates with official IDs 401909287–401909295 remain included. Remove exactly one original game at a time, preserving eight paired games in every subset. No error/EV/tier/probability filter, refit, threshold adjustment or new source fetch.

Source forecast archive SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef; original model pins and labels remain verified NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. Fixed identity manifest SHA-256 2bc207c26ac260fef593899bfe33407239e63626b1c6548cc6ed4a9f5bc763a4. Official ESPN body SHA-256 a4e5d91aeb6f82606a57d6003c2a20887b15c447861892c982cfda4110ea6232, 216,315 bytes, retrospectively retrieved December 27 with request start 06:00:14.448755 UTC. Source body and transport receipt remain private Library version 0 as recorded at midnight.

Baseline COMPARISON_0100.json SHA-256 141cafa51afc5a3ebab55bac941c27cbe99fe1535ae42cfc7ca732c39bddb6aa. Evaluator script SHA-256 ac2e51fc8bce54599306acd29c2f5dd38c48c4ad76a738ebd74a9e342ee44b75, checked against authoritative GitHub bytes before use.

Processed histories end November 5 and describe 7–9 prior current-season games per team. Recorded November 6 quote captures span 21:57:05.950647–22:04:41.160960 UTC; R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Quote-source fields remain USER_BOVADA_UNTIMESTAMPED. Original input availability, process identity and fit/selection history remain uncertified.

## Methods and quantitative findings

Compute R3-minus-R4 loss differences for the full n=9 sample and each of nine n=8 deletions. Negative differences favor R3. Exact equality defines a tie. Sign reversals are counted relative to the full-sample sign. Signed bias is not ranked as lower-is-better.

| Metric | Full n=9 R3 minus R4 | Minimum deletion difference | Maximum deletion difference | R3 lower / R4 lower / tied | Reversals |
|---|---:|---:|---:|---:|---:|
| Margin MAE, points | -1.315450335 | -1.536479455 | -0.942690390 | 9 / 0 / 0 | 0 |
| Margin RMSE, points | -1.078916168 | -1.556086656 | -0.418733032 | 9 / 0 / 0 | 0 |
| Structural home-win Brier | -0.033044914 | -0.036070883 | -0.025013433 | 9 / 0 / 0 | 0 |
| Structural home-win log loss | -0.074911527 | -0.081596943 | -0.059433168 | 9 / 0 / 0 | 0 |

All four full-sample rankings survive all nine deletions. Total MAE and RMSE differences remain exactly zero in every subset because model total forecasts are identical. The public aggregate contains deletion diagnostics keyed by opaque omitted-game hashes, with no raw scores, probabilities or account data.

## Interpretation and evidence limits

No single-game deletion reverses R3's lower margin or moneyline losses within this cohort. This is limited influence robustness on overlapping observations. Nine subsets are not nine new independent tests or confidence intervals. All games share one date, so date/regime stability and representative early-season performance remain untested.

The small selected sample, processed-reference reconstruction, later official-final retrieval and unresolved original model/input provenance limit inference. No significance, calibration certification, expected wagering profitability or promotion follows from this diagnostic.

New evaluation games are zero. Total evaluated identities remain 65 in separate 9/17/28/11-game cohorts, with no pooled metrics. Reproduced forecast values remain 390 and independently checked feature values remain 3,640. Certified untouched OOS remains zero. No prospective, ROI/return, Kelly, portfolio or actual cash-P&L estimate is produced.

## Tests and reproducibility

Function scripts/research/nba_nov06_sensitivity.py, SHA-256 7f9c2a20f0f15040477bcda76eafe0dd94ce66f86f09430eb657738e2c9f6437.
Aggregate SENSITIVITY_0200.json, SHA-256 96acc0e93eb55e1a219e0881de6245e4601004e430c414b32639b2cbabdc3e2f.

Call validate(November6_archive, official_body, identity_manifest, baseline_aggregate); serialize sorted keys, indent 2 and a final newline. Exact source/evaluator/baseline pins, full-sample replay, deterministic repeat, three positive fixtures and three invalid-input rejections pass. Positive fixtures cover a known sign reversal, exact ties and identical totals. Invalid inputs cover insufficient sample, duplicate game identities and nonfinite predictions. Seventy-two independent NumPy deletion/model/metric calculations agree within 1e-12. Synthetic cases add no real-game evidence. No failed research test. Safe publication readbacks passed. Final path review and CI checked after publication.

## Full plan status and next exact task

N26-01 frozen replay complete for scope. N26-02 independent processed-reference feature parity complete for scope. N26-03 official-source gate, nine-game retrospective comparison and deletion sensitivity complete for scope; original availability/untouched-OOS certification remains blocked.

N26-04 next. Preregister a final-fit/selection provenance audit of the already recovered frozen package's coefficient metadata and release/hash manifests. Seek an explicit training cutoff and selection/fitting record tied to the exact coefficient/core hashes. Do not infer training chronology from a release date or modify/refit the models. Record missing fields and the exact evidence needed if no such record exists. This advances the named unresolved gate without repeating closed filename searches.

N26-05 pending 6 AM December 27 close. The original nightly plan remains unchanged across midnight.

Formal Plan B remains MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Of 39 tasks, zero complete, one in progress, one partial, 37 pending. Original input/provider receipts, final-fit/selection records, clock/quote authentication, zero-day/transition-boundary validation, 33 exact bridge-key gaps and original receipts for 47 bridge inputs remain blockers. No immediate user input required for the metadata audit.

Frozen NBA_R3_20261029, NBA_R4_V27_20261030, NBA_V3_FULL_MARKET_20261122, Plan A scoring, roles, tiers and sizing preserved. No promotion, merge, runtime, account or database change. Only docs/research and scripts/research changes. Raw/private/account evidence remains outside Git. Reporting instructions persist in docs/engineering-policy.md.
