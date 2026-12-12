# Fixed61 paired margin errors — 2026-12-12

## Objective and hypothesis

Compare the original SP+, frozen market reference and Shadow V3 margin forecasts on exactly the same 61 verified games. Hypothesis: the frozen Shadow slope adjustment reduces margin error relative to its market anchor and the external SP+ baseline. This is a **retrospective fixed-cohort diagnostic**, not a new prospective or certified out-of-sample validation.

Read VERIFICATION_LEDGER_EVALUATOR.md and PLAN_B.md first at branch head `bb063330930775d6d4a9598654f26f118227a139`. The prior [SP+ source audit](SPPLUS_SOURCE_SUPPORT_20261212.md) establishes field units, source-row mapping and the known clock conflict. Finals verification, ledger integration, earlier calibration fits and segment calculations were not repeated.

## Exact data, coverage and identity

Include all61 original Week12 frozen physical games, November19–21,2026 America/Chicago, independently of tier, direction, result or forecast error. All61 belong to the original workbook's FBS reference. There is one row per game and no missing forecast exclusion; candidate/side rows do not increase n. A prespecified sensitivity excludes only the already identified Texas A&M–Oklahoma kickoff-conflict game, yielding60; this is not a second independent sample.

| Source | SHA-256 / role |
|---|---|
| Original NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv | fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a; SP+ home margin, original identities/quote times |
| Original NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv | d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c; retained market and Shadow away margins |
| Existing all61_primary_verification.json | 73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078; previously reviewed primary finals |
| Original SP+ workbook | 3b055a2030034ae179829753df2a1003e47bdd89a06971c2ddd5c001b1c13fe3; source mapping established in prior checkpoint, not replaced |

Original source IDs and exact archive members are in the linked source audit. The saved artifacts were read directly; no source was declared unavailable from Git-only searching. The existing [primary ledger](evidence/20261204_shadow_outcomes/all61_primary_verification.json) is the score authority for this calculation. Its existing shared validator checks structure, membership, identity/date and primary status. The score mapping passed to it is derived from the same hash-pinned ledger; this is **not** independent re-verification or fresh confirmation against a settlement file. No final website was re-fetched.

Model identities:
- SP+: `NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117`, external published benchmark.
- Shadow: `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`, original coefficient0.3930206998877582 unchanged.
- Market: saved `market_expected_away_margin`, the key-aware quote-implied location used by Shadow; this is not a newly fitted model, closing line, or simply the negative handicap.
- Champion V2 and Continuous challenger have no full61 comparable stored margin vector here and are not invented, extrapolated or relabeled.

## Method and chronology

Actual margin = reviewed away score minus home score. SP+ publishes home-minus-away points, so negate it once. Market and Shadow retain their saved away-minus-home convention. Error = prediction minus actual; negative bias means lower predicted away margin. MAE = mean absolute error; RMSE = square root of mean squared error.

Compute paired percentile bootstrap intervals with20000 physical-game resamples, seed20261212, identical resampled game indices across all three forecasts. For each resample recompute both MAE and RMSE, then take their paired differences and linearly interpolated2.5/97.5percentiles. Negative differences favor the first model. No refit, residual SD selection, line/price conversion, outcome filtering or probability conversion occurs.

Original quote: November17,13:44:23.846721UTC. Recorded SP+ observation: November18,03:21:35.780155UTC, **13.6199815hours later**. Shadow freeze: November19,14:49:08.979391UTC,9.6808–60.6808hours before fixed kickoffs. Feature declaration: completed2026Week11 onNov15. Historical feature observation/execution and training chronology remain unverified. SP+ publication/training cutoff is unavailable; its importer derives capture from file mtime, not independent native evidence. The workbook's Texas A&M–Oklahoma start is17:00UTC versus frozen20:45UTC onNov21; both clocks remain preserved.

These clock differences preclude a same-time official paired quote or prospective claim, even though the declared forecast/freeze clocks precede the fixed starts. No closing-line comparison is supported.

## New numerical findings

All values are points; lower MAE/RMSE is better.

| Fixed61 forecast | n | Mean error | MAE | RMSE |
|---|---:|---:|---:|---:|
| SP+ | 61 | -0.257377 | 11.798361 | 14.596502 |
| Market reference | 61 | -0.154364 | 11.245746 | 13.933530 |
| Shadow V3 | 61 | -0.137714 | 11.090305 | 13.846393 |

| First minus second | MAE difference | Paired percentile95% interval | RMSE difference | Paired percentile95% interval |
|---|---:|---|---:|---|
| SP+ minus market | +0.552615 | [-0.413188,+1.529067] | +0.662972 | [-0.453687,+1.957226] |
| Shadow minus market | -0.155441 | [-0.323460,+0.014977] | -0.087137 | [-0.282451,+0.113423] |
| Shadow minus SP+ | -0.708056 | [-1.731392,+0.295557] | -0.750109 | [-2.102554,+0.425088] |

Shadow has lower absolute error on38/61 games versus market and32/61 versus SP+;SP+ beats market on29/61. There are no exact absolute-error ties. **Every paired MAE and RMSE interval includes zero.** The observed ranking does not establish superiority.

| Exclude preidentified clock-conflict game | n | MAE | RMSE |
|---|---:|---:|---:|
| SP+ | 60 | 11.695000 | 14.533026 |
| Market reference | 60 | 11.248086 | 13.975818 |
| Shadow V3 | 60 | 11.094965 | 13.891369 |

The same ranking remains. Shadow-minus-market MAE difference is-0.153121 (interval[-0.323142,+0.020451]);Shadow-minus-SP+ is-0.600035 ([-1.634180,+0.386785]);SP+-minus-market is+0.446914 ([-0.501269,+1.429595]). All sensitivity RMSE difference intervals also include zero; exact values are in the result JSON. The60-game sensitivity is contained in61 and is not replication.

## Uncertainty, unsupported states and decision

Intervals assume exchangeable independent games within this single selected week. They do not account for shared teams/conferences, model parameter uncertainty, retrospective model selection, timestamp validity, multiple comparisons or season-to-season variation. There is only one week cluster, so a meaningful week-cluster bootstrap cannot be estimated here. Neither forecast vintage certification nor independent multiweek validation has advanced.

No new Brier/log loss, reliability calibration, spread/total probability, EV, ROI, Kelly, drawdown or actual cash P&L is calculated. SP+ spread/total probabilities remain UNSUPPORTED_NO_VALIDATED_CONVERSION under PROBABILITY_OUTPUT_CONTRACT.md. Margin accuracy cannot supply those missing probabilities. Existing probability diagnostics remain separate earlier evidence and were not re-run.

Decision: retain research-only status. No model/release, source bytes, forecast, tier, eligibility, sizing or operational sheet changes;no wagers, promotion or modeldata import. B5 benchmark remains Partial and zero prospective games are added.

## Code, validation and reproduction

New isolated CLI `scripts/research/ncaafb_paired_margin.py` consumes only checksum-pinned source files and the existing verification module. It emits the full61 result, prespecified60-game sensitivity, exact per-game margins and timing fields. It never writes to a database or scores a new model.

```sh
python3 -m unittest discover -s tests -p test_ncaafb_paired_margin.py -v
python3 scripts/research/ncaafb_paired_margin.py --frozen SRC/NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv --shadow SRC/NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv --verification-ledger docs/research/ncaafb/evidence/20261204_shadow_outcomes/all61_primary_verification.json > margin.json
```

Executed8 focused tests successfully: hand-computed MAE/RMSE/bias, paired difference direction, identical-model intervals, seed/order replay, byte-hash rejection, malformed/duplicate cohort rejection, nonfinite rejection and percentile interpolation. Independent real-data formula/coverage/sign replay passed (including Rice actual away margin+4 versus SP+ forecast-6.7). A second full CLI run was byte-identical. Mutating each of the three original inputs separately produced3 explicit SOURCE_HASH_MISMATCH rejections. The imported shared validator exactly matches the branch version. This is focused research validation, not a claim of full repository or production regression coverage. GitHub workflows are inspected after synchronization; no CI success is presumed.

[Exact results and per-game evidence](evidence/20261212_paired_margin/results.json).

## Full plan status and next task

| Area | Status | Remaining scope |
|---|---|---|
| B1 seasonal/postseason | All6 tasks Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS coverage and source-qualified comparisons |
| B2 spread | Six Partial;tiers Pending | independent common-model comparisons,calibration/pooling/key/SRS/line segmentation and tier optimization |
| B3 moneyline | Evaluation/SRS calibration Partial;four Pending | favorite/underdog,odds ranges,ML/spread coherence,tiers |
| B4 totals | PFPA evaluation Partial;five Pending | offense/defense,over/under,total calibration,line ranges,tiers |
| B5 validation | All10 Partial | backtest,walk-forward,OOS calibration,scores,slope/intercept,uncertainty,stability,prospective,SP+,historical returns;independent breadth remains open |
| B6 portfolio/sizing | All5 Pending | adjusted Kelly,joint optimization,correlation,probability uncertainty,drawdown |
| B7 promotion/release | Pending | independent validation,frozen-Champion comparison,prospective evidence,criteria,explicit authorization |
| B8 comprehensive probabilities | All8 priorities Partial | probability/eligibility separation,Challenger1/2,Shadow,ML,totals,selective-policy preservation,common populations;Challenger2 identity unresolved |

Next unblocked benchmark task: evaluate the original fixed61 **published rounded SP+ moneyline probabilities versus same-game paired no-vig market probabilities**, first recording0/1 endpoints and probability/quote coverage. Preserve the original pre-capture quotes; use explicit numerical clipping and rounding sensitivity when scoring,with paired uncertainty and retrospective labeling. Do not turn results into Kelly or a probability refit. Historical independent feature/training clocks and Week13 native quote/feature execution receipts remain exact blockers to genuine multiweek/prospective validation. Standing per-run reporting instructions remain intact.
