# Fixed61 market-favorite price-band diagnostics — 2026-12-12

## Objective and hypothesis

Evaluate whether the previously recorded market-favorite price bands reveal descriptive reliability differences between published SP+ and paired no-vig market forecasts. Hypothesis: any apparent probability-loss difference may vary by price range,but cannot justify optimized cutoffs without independent evidence. **SP+ has lower observed losses in one band;market in three;all eight paired Brier/log-loss intervals include zero.**

Read VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first at branch head `efc2a60aaee0987b58d140385feae68f7b6fe040`. The four bands and9/22/23/7 memberships were specified in [the prior source inventory](ML_ROLE_ODDS_SUPPORT_20261212.md) before this subgroup scoring. This is a retrospective analysis specification,not a pregame preregistration. No outcome-based threshold selection,fitting or band merging occurs. Completed finals verification,ledger integration,earlier whole-cohort scores and calibration fits were not repeated.

## Exact data,population and model identity

Include all61 original Week12 games,November19–21,2026 America/Chicago,one market-favorite observation per physical game. Keep56 original Pass and5 A existing labels independently of probability scoring;no price,direction,result or endpoint exclusions. Original source CSV is saved artifact `libfile_940e7fc113308191ab28389072680782`,read directly while present.

| Input | SHA-256 |
|---|---|
| NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv | fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a |
| Existing all61_primary_verification.json | 73a17b125ab5847d07eba7c8f0c993cb2d9b93164fcd2ce3ebcc871e06e19078 |

Original SP+ workbook mapping/hash is retained in [SPPLUS_SOURCE_SUPPORT_20261212.md](SPPLUS_SOURCE_SUPPORT_20261212.md). The existing reviewed ledger supplies final scores;no website or new settlement source is queried. Reusing its validator authenticates structure/identity/date/primary membership against a checksum-pinned review artifact. The supplied score map derives from that same ledger,not an independent verification of its scores.

SP+ model `NCAAFB-SPPLUS-PUBLISHED-BASELINE-V1-20261117`;market baseline `NCAAFB-PAIRED-NOVIG-ML-BASELINE-V1-20261118`. Shared odds arithmetic and the existing frozen ML research loader/scorer are reused unchanged. Champion/Challenger/Shadow probabilities are not extrapolated or replaced.

Market favorite is the side with higher paired no-vig probability. Both-negative price pairs therefore still have one favorite. Balanced prices would fail into an explicit separate-cohort state rather than arbitrary assignment;none exist in this fixed source. For an away favorite,complement both home probabilities and the home-win outcome. Published evidence uses favorite-oriented field names;122 complementary side rows are never treated as122 independent trials.

## Methods and uncertainty

Compute binary Brier=(p-y)^2 and log loss with numerical clip1e-12,retaining published probabilities without calibration. Existing raw/alternate-clip/rounding sensitivity fields remain available per band. For each band separately,use20000 paired physical-game bootstrap resamples,seed20261212+band_index;the same resampled games are used for SP+ and market. Differences are SP+-minus-market;negative favors SP+.

Reliability table reports observed favorite-win fraction,mean forecast and observed-minus-mean gap. Observed fractions receive nominal95% Wilson intervals using z=1.95996398454. These are descriptive common-rate independent-Bernoulli working intervals,not exact Poisson-binomial intervals for heterogeneous game probabilities,cluster-robust uncertainty or proof of calibration. Mean forecasts are not fitted probabilities. Eight paired intervals are unadjusted for multiplicity and are not simultaneous coverage statements.

| Favorite American price a | Favorite W/n | Observed win rate | Nominal Wilson95% | Mean SP+ p | Mean market p |
|---|---:|---:|---|---:|---:|
| a <= -1000 | 8/9 | 88.89% | [56.50%,98.01%] | 94.11% | 90.66% |
| -1000 < a <= -300 | 18/22 | 81.82% | [61.48%,92.69%] | 83.23% | 79.69% |
| -300 < a <= -150 | 16/23 | 69.57% | [49.13%,84.40%] | 67.43% | 63.96% |
| -150 < a <= -100 | 4/7 | 57.14% | [25.05%,84.18%] | 53.43% | 52.72% |

SP+ observed-minus-mean gaps by band are-5.2222,-1.4091,+2.1304,+3.7143 percentage points;market gaps are-1.7688,+2.1305,+5.6025,+4.4207. Both mean forecasts lie inside every broad Wilson interval. That does not establish calibration.

## New proper-loss results

| Price band | n | SP+ Brier | Market Brier | SP+ log loss | Market log loss |
|---|---:|---:|---:|---:|---:|
| a <= -1000 | 9 | 0.105367 | 0.102180 | 0.388956 | 0.369331 |
| -1000 < a <= -300 | 22 | 0.141323 | 0.148799 | 0.450112 | 0.474594 |
| -300 < a <= -150 | 23 | 0.226439 | 0.201267 | 0.649978 | 0.591607 |
| -150 < a <= -100 | 7 | 0.253743 | 0.244174 | 0.700970 | 0.681529 |

| SP+ minus market,by band | Brier difference | Paired percentile95% | Log-loss difference | Paired percentile95% |
|---|---:|---|---:|---|
| a <= -1000 | +0.003187 | [-0.006466,+0.017490] | +0.019625 | [-0.056257,+0.140799] |
| -1000 < a <= -300 | -0.007476 | [-0.019194,+0.006321] | -0.024482 | [-0.069016,+0.034228] |
| -300 < a <= -150 | +0.025172 | [-0.006742,+0.060358] | +0.058372 | [-0.014392,+0.139344] |
| -150 < a <= -100 | +0.009569 | [-0.022903,+0.044717] | +0.019442 | [-0.045781,+0.090193] |

All eight intervals include zero. In the23-game band,SP+'s mean forecast is closer to the observed win fraction than the market mean,yet both SP+ proper losses are worse. Matching a group average therefore does not establish accurate individual probabilities or better loss. No favorable subgroup is selected as a new rule.

The five A existing game labels occur in the22-game band,alongside17 Pass labels. This does not identify the original selected side,prove tier performance or authorize wagers. The100% SP+ endpoint remains in the9-game band;one correctly predicted endpoint cannot validate certainty. The known225-minute kickoff-conflict game remains in the23-game band,explicitly flagged rather than repaired or selectively removed.

The underdog view uses complementary p/outcomes and reproduces the same per-game binary losses. It is dependent representation,not replication. Weighted band scores reconcile to the prior whole61 score receipt within1e-12. This is an accounting cross-check,not another whole-cohort bootstrap experiment.

## Chronology,limitations and unsupported states

Original quote:2026-11-17 13:44:23.846721UTC;recorded SP+ observation:2026-11-18 03:21:35.780155UTC,13.6199815hours later. Capture derives from file mtime;publication/internal training cutoff remains unavailable. Project feature declaration is completed2026Week11 onNov15;independent historical feature/training/execution chronology remains unresolved. All original PREGAME_NOT_SAME_TIME_QUOTE states remain in the source;zero new prospective or independently timed games.

This one fixed week has only7–23 games per band,shared contextual risks and retrospective model/source selection. Game bootstrap assumes exchangeability/independence and does not include feature/quote vintage,parameter uncertainty or season variability. One week cannot support week-cluster variance. Neither broad Wilson intervals nor intervals spanning zero validate calibration or equivalence. Counts/scores are not historical actual wagers.

No calibration slope/intercept fit,probability update,optimized odds threshold,ROI,EV,Kelly,portfolio return,drawdown or actual cash P&L is estimated. These remain unavailable/not estimated here. SP+ spread/total probabilities and absent internal-model ML vectors remain unsupported under PROBABILITY_OUTPUT_CONTRACT.md;they are not filled by margin conversion,p=.5 or SP+ substitution.

Decision:retain descriptive research only. B3 favorite/underdog remains Partial;odds-range optimization stays Pending. Frozen source bytes,models,probabilities,tiers,eligibility,sizing,betsheet and operational authority are unchanged. No wager,promotion or modeldata import.

## Implementation,verification and reproduction

New isolated CLI `scripts/research/ncaafb_ml_price_bands.py` reuses existing hash-pinned ML loader,loss/bootstrap utilities and shared odds functions. It emits band statistics,correctly named canonical favorite fields,exact IDs and weighted reconciliation. It does not write to a database,refit probabilities or alter operational code.

```sh
python3 -m unittest discover -s tests -p test_ncaafb_ml_price_bands.py -v
python3 scripts/research/ncaafb_ml_price_bands.py --frozen SRC/NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv --verification-ledger docs/research/ncaafb/evidence/20261204_shadow_outcomes/all61_primary_verification.json > band_results.json
```

Eight focused tests pass:exact band edges,invalid price-domain rejection,away-side canonicalization/loss invariance,both-negative role handling,explicit balanced state,Wilson special/symmetric/invalid counts,reliability naming/empty-band state,and deterministic ordering/duplicate rejection. Existing ML scorer bytes match the branch. Independent real-data replay uses reciprocal decimal odds,direct ledger scores and separate membership/frequency/mean-probability/loss formulas;all match. A second full run is byte-identical. Altering either pinned input separately triggers2 hash rejections. These are focused research checks,not full production regression or historical-availability certification. GitHub workflow checks are inspected after synchronization;no success is presumed.

[Exact results and per-game evidence](evidence/20261212_ml_price_bands/results.json),SHA-256 `4fd344b1b5582fe7b195bbf4c625918d5f32e79a6d17f0279b5c3e1ebf52fe82`.

## Full Plan B status and exact next task

| Area | Status | Remaining scope |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons |
| B2 | Six Partial;tiers Pending | independent comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Evaluation,SRS calibration,favorite/underdog Partial;three Pending | independent subgroup validation;odds optimization,ML/spread coherence,tiers Pending |
| B4 | PFPA evaluation Partial;five Pending | offense/defense,over/under,total calibration,line ranges,tiers |
| B5 | All10 Partial | historical/walk-forward/OOS calibration,scores,coefficients,uncertainty,stability,prospective,SP+,historical returns need independent breadth |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,explicit approval |
| B8 | All8 Partial | probability/eligibility separation,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

Next safe source task:recover and inventory the saved newer-week artifacts `week14_updated_betsheet(1).xlsx` and `NCAAFB_20261209_postseason_research(1).json` for exact model/release/vector coverage,input hashes,and native quote/feature/build timing receipts before any multiweek/postseason admission. Their contents and current availability were not assessed this run;no admission or availability claim is made. Preserve original/frozen authorities and distinguish later retrospective outputs from pregame evidence. Historical independent observation/execution receipts and Week13 native quote/feature chronology remain blockers until evidenced. Standing detailed-reporting instructions remain intact.
