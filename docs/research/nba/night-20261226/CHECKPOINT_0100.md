# NBA Plan B checkpoint • December 27, 2026, 1 AM Central

Night 20261226. Opening [PLAN.md](PLAN.md) unchanged. Resume ffe20926d8e7977811a1bebe6ee8461b32b501c4 with both CI checks passed. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-03 objective, hypothesis and baseline

Compare structural prediction errors for frozen R3 and R4 on all nine November 6 first-ten-game candidates, using identical official finals. R4 is the baseline. The hypothesis is that paired error and probability losses differ within this fixed cohort. This is a retrospective diagnostic on processed-reference reconstruction. It is not certified untouched out-of-sample or prospective evidence.

[Comparison protocol](COMPARISON_PROTOCOL_0100.md), 7826a52b0ad4f759505480edc6c04486b9a311e6, fixed sample, methods and metric definitions before computation. No refit or post-error selection. All nine candidates are included, zero excluded.

## Sources, coverage and chronology

November 6 quote/forecast archive SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef. R3 forecast hash 402f6b0e9a31f5299e575544b25f6b5c8adab32177b6ea219e52c327047a61c2; R4 hash 15d31a2975eaf524f63788ad5202b435af6d6735942ab6e54145257a027e5529. Recorded model labels NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030 must match.

Identity/source manifest SHA-256 2bc207c26ac260fef593899bfe33407239e63626b1c6548cc6ed4a9f5bc763a4 fixes exact names, dates, official game IDs 401909287–401909295 and provider team IDs. The official ESPN body, 216,315 bytes, SHA-256 a4e5d91aeb6f82606a57d6003c2a20887b15c447861892c982cfda4110ea6232, was newly retrieved December 27, request start 06:00:14.448755 UTC. Private Library body libfile_e740c0592acc819192a2642a051501fb and receipt libfile_5523459cfd648191a7baa865cfc63b05 preserve raw evidence outside public Git.

Each local game date is November 6 Central. Both lanes have one forecast for each of Moneyline, Spread and Total per matchup; three repeated market rows must agree on structural targets. Require one exact official event/competition, away/home identities and provider IDs, final/completed state, valid integer scores and no ties. No aliases, probability, EV, tier, result or price filter. Neither prices nor account fields are used.

Earlier processed-history and feature work established 7–9 prior current-season games for all teams, 54 reproduced structural forecasts and 504 independently reproduced feature values. Histories end November 5, but original November 6 input-byte identity remains unverified. Recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC; R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Forecast source fields retain USER_BOVADA_UNTIMESTAMPED.

## Preregistered methods and new numerical results

Actual margin is home minus away final points; actual total is their sum. Signed error is prediction minus actual. MAE and RMSE are equal-weight per-game averages. Brier uses structural home-win probability against the observed binary home win; log loss uses natural logarithms and requires 0<p<1 without clipping.

| Metric, n=9 | R3 | R4 baseline | R3 minus R4 |
|---|---:|---:|---:|
| Margin MAE, points | 11.880177156 | 13.195627491 | -1.315450335 |
| Margin RMSE, points | 16.837697697 | 17.916613865 | -1.078916168 |
| Margin signed bias, points | 4.955397820 | 5.665179253 | -0.709781433 |
| Total MAE, points | 12.803358189 | 12.803358189 | 0 |
| Total RMSE, points | 18.650835193 | 18.650835193 | 0 |
| Total signed bias, points | -1.340359358 | -1.340359358 | 0 |
| Structural home-win Brier | 0.111675976 | 0.144720890 | -0.033044914 |
| Structural home-win log loss | 0.398529641 | 0.473441168 | -0.074911527 |

Lower is better for MAE, RMSE, Brier and log loss. Bias closeness to zero is relevant; a more negative bias is not inherently better. R3 has lower individual absolute margin error in seven games, R4 in two and no ties. Positive margin bias indicates both models overpredicted home margin on average. Identical total forecasts yield identical total losses.

Zero-home-margin control has MAE 17.111111111 and RMSE 20.396078054, with signed bias 6.222222222. A 50% home-win control has Brier 0.25 and log loss 0.693147181. Both models beat these neutral controls in this cohort. They are simple structural controls, not bookmaker or external-projection baselines. No total control was introduced.

## Interpretation, uncertainty and changes

Within this fixed nine-game sample, R3 has lower margin and moneyline losses than R4. The effect is descriptive and retrospective, with no significance or general superiority claim. Small selected samples, concentrated dates, processed-history reconstruction and late official-final retrieval limit inference. These probability losses do not certify calibrated wagering probabilities.

This run adds nine distinct retrospectively evaluated games. Total evaluated identities increase from 56 to 65, across separate 9 November 6, 17 November 22–23, 28 December 8–13 and 11 December 14 game cohorts. Metrics are not pooled. Reproduced forecast values remain 390 and independently checked feature values remain 3,640; this comparison does not add them again.

Certified untouched OOS remains zero. Original model final-fit/selection history and contemporaneous feature/quote availability remain unresolved. No confidence intervals, calibration fitting, prospective validation, ROI/returns, Kelly, portfolio or actual cash-P&L estimate was computed. No wagering or promotion decision is supported.

Earlier December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561 and Brier 0.19660/0.22421. These earlier results remain separate from the new November 6 metrics.

## Tests and reproducibility

Function scripts/research/nba_nov06_retrospective.py, commit 4beaa1192864072fee3f936ec587e6218b409fb6, SHA-256 ac2e51fc8bce54599306acd29c2f5dd38c48c4ad76a738ebd74a9e342ee44b75.
Aggregate COMPARISON_0100.json, commit 57049f7037309192834de0a6360a90ffe7059caf, SHA-256 141cafa51afc5a3ebab55bac941c27cbe99fe1535ae42cfc7ca732c39bddb6aa.

Call validate(November6_archive, official_body, pinned_identity_manifest), serialize sorted keys, indent 2 and final newline. Deterministic replay, eight analytical metric checks, identical-model zero-delta test and seven invalid prediction/score rejections pass. An independent NumPy vector calculation checked all sixteen model metrics within 1e-12. No clipping or tolerance-based exclusions. Source hashes, exact identities and repeated market targets are validated on each replay. Public readbacks passed; final branch-path review and CI checked after publication.

## Full plan and exact next task

N26-01 frozen replay complete for scope. N26-02 independent processed-reference feature parity complete for scope. N26-03 official final-source gate and first paired retrospective comparison complete for this cohort; original availability/OOS gate remains blocked. Next bounded analysis is preregistered leave-one-game-out sensitivity on the same nine-game cohort. Compare eight-game deletions to the full-sample R3-minus-R4 rankings without treating deletion subsets as independent evaluation games. Report sign reversals and ranges; do not infer statistical significance or confidence intervals.

N26-04 independent evidence recovery remains conditional on new sources and unresolved provenance. N26-05 close pending December 27 at 6 AM. Original nightly plan remains unchanged.

Formal Plan B remains MOD-01 in progress and FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 formal tasks complete, one in progress, one partial and 37 pending. Blockers remain original input/provider receipts, final-fit/selection provenance, authenticated historical clocks, representative zero-day/transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

No immediate user input needed for the sensitivity step. Frozen R3, R4, V3, Plan A operational scoring, roles, tiers and sizing preserved. No promotion, merge, runtime, account or database change. Only research paths changed. Raw/private/account evidence remains outside public Git. Standing detailed reporting persists in docs/engineering-policy.md.
