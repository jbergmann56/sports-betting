# Shadow V3 Week 12 outcome comparison — 2026-12-04

## Decision

The recovered 61-game cohort can now be evaluated against two concordant archived result tables. Shadow V3 scores slightly better than the paired-price key-aware market baseline across those 61 games, but game-bootstrap intervals include zero improvement. Only two finals were independently checked against primary school box scores in this run. The full cohort remains exploratory. There is no basis for a model promotion or change in sizing.

## Objective and hypothesis

Test whether frozen Shadow V3's slope adjustment improves spread probability scoring over its identical-quote market anchor, and compare the original supported Champion/Challenger estimates on the same games.

Release: `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`. Champion: `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028`. Challenger: `FROZEN-CONTINUOUS-v1-20261023`. No distinct Challenger 2 is available.

## Sources and coverage

The [artifact recovery report](SHADOW_V3_ARTIFACT_RECOVERY_20261204.md) records the frozen input, parameter, historical feature and prediction hashes. The new result sources are:

| Source | Persistent artifact ID | SHA-256 |
|---|---|---|
| NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv | libfile_2775bf7a81e081918775e0d196715b4f | 68125d68018c4453e6beded3b5321297912e3e491b2c7f3072699e7e84348816 |
| NCAAFB_WEEK12_20261125_FINALS_ID_MATCH_AUDIT.csv | libfile_ed861ffcbdd08191ab500822f7bd8fbd | e27e40838c94c1721361fbb0d6b02917425b70d75dcfbfdd0b89645c62fade54 |

The first table contains 61 finals sourced to Sunday Board; the second contains 66 candidate finals sourced to CFB Apex. All 61 frozen game IDs occur in both, with 0 duplicate IDs and 0 score conflicts. Explicit aliases and removal of ranking annotations reconcile team labels; both home/away orientation and bookmaker/official ID mapping are checked. Five rows outside the 61-game freeze are excluded.

Agreement between these two derivative tables does not prove independent sourcing or direct official verification. Their original raw score-provider responses and observation receipts are not present in these CSVs. They are preserved as secondary evidence.

Primary sources independently read this run:

- Iowa State at UCF, Nov. 20: Iowa State 17, UCF 48 — [official Iowa State box score](https://cyclones.com/sports/football/stats/2026/ucf/boxscore/18602), official game ID 401856869.
- LSU at Tennessee, Nov. 21: LSU 13, Tennessee 27 — [official Tennessee box score](https://utsports.com/sports/football/stats/2026/lsu/boxscore/29985), official game ID 401856754.

The official pages verify matchup/date/final; official IDs are joined through the preserved frozen mapping, not claimed as fields displayed on school pages. The remaining **59 finals are not independently primary-verified**. ESPN's Nov. 19–21 scoreboard pages and the Nov. 21 API request were inaccessible through the current web reader; no absence of games was inferred.

## Chronology and analysis method

The source freezes 61 games on Nov. 19 at 14:49:08.979391 UTC before every kickoff, using quotes captured Nov. 17 at 13:44:23.846721 UTC. Features declare completion through Nov. 15. Historical training feature/quote chronology remains unverified; a textual cutoff and replay parity do not resolve it.

Use one observation per physical game. Grade the frozen away spread as away cover, push, or home cover. Reconstruct the full-precision baseline from the hash-verified original key-aware cover function and saved market center. Shadow probabilities are read unchanged from the frozen predictions. Recomputed per-game log losses match the saved settlement table within 1e-7.

Three-category Brier is the **sum** of squared errors across win/push/loss classes; log loss uses the realized class. It must not be compared numerically to binary Brier scores. Pushes remain an outcome. For the two original qualifying contracts, all models use the same selected side and probabilities conditional on decisive settlement. Both games were decisive.

For paired uncertainty, resample 61 game rows with replacement, 20,000 replicates, NumPy RNG seed 20261204. Report percentile 95% intervals for mean market loss minus Shadow loss. These are descriptive single-week intervals with independent-game resampling; dependence across games and training uncertainty are not modeled.

## Full 61-game exploratory comparison

The cohort has 26 away covers, 31 home covers and 4 pushes.

| Model | Independent games | Three-category Brier | Three-category log loss |
|---|---:|---:|---:|
| Key-aware market anchor | 61 | 0.557520 | 0.876835 |
| Frozen Shadow V3 | 61 | 0.550139 | 0.869344 |

| Paired improvement, market minus Shadow | Mean | Game-bootstrap 95% interval |
|---|---:|---|
| Brier | 0.007381 | [-0.000811, 0.015151] |
| Log loss | 0.007491 | [-0.000786, 0.015329] |

Both intervals include zero. This one-week comparison therefore does not establish a stable predictive improvement. The 10 frozen positive-EV Shadow sides went 7 wins and 3 losses, with no pushes; this is a selected research subset whose scores retain stale-price/no-authorization status. No stake assumption or monetary P&L is reported.

## Same-side comparison on the two primary-verified games

Iowa State +2.5 lost; Tennessee +1 won. All rows below use these same two selected-side decisive outcomes.

| Estimate | Games | Conditional binary Brier | Conditional binary log loss |
|---|---:|---:|---:|
| Market anchor | 2 | 0.244642 | 0.682429 |
| Shadow V3 | 2 | 0.245186 | 0.683456 |
| Original Challenger | 2 | 0.248915 | 0.690946 |
| Stored Champion probability | 2 | 0.250001 | 0.693150 |

The market anchor has the lowest scores on this pair. Sample size two cannot establish a reliable ordering. The two stored Champion probabilities exist despite both Champion tiers being Pass. Champion wager-eligible coverage is **zero**, and those stored probabilities must not be relabeled as authorized Champion selections.

This completes the narrow requested same-game Shadow addition to the prior two-game check. It does not supply full-population Champion/Challenger estimates or complete B8 priority 8.

## Validation and reproduction

The external source files remain outside public Git. In a checkout with original recovered files in SRC and the two result files in RESULTS:

```sh
python3 scripts/research/ncaafb_shadow_v3_outcomes.py --source-dir SRC --settlements RESULTS/NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv --audit RESULTS/NCAAFB_WEEK12_20261125_FINALS_ID_MATCH_AUDIT.csv
python3 scripts/research/check_ncaafb_shadow_v3_outcomes.py --source-dir SRC --settlements RESULTS/NCAAFB_WEEK12_FORWARD_SETTLED_61_20261124.csv --audit RESULTS/NCAAFB_WEEK12_20261125_FINALS_ID_MATCH_AUDIT.csv
```

Local result: **5/5 checks passed**: golden cohort/metrics and rejection of duplicate ID, score conflict, identity conflict and missing game. Exact Challenger binary results reproduce the earlier report. The [aggregate receipt](evidence/20261204_shadow_outcomes/summary.json) preserves full precision, sample sizes and provenance limits.

## Next research task

Recover raw official final-score captures or school box-score evidence for the remaining 59 games; retain individual verification states and score conflicts. Then repeat the same fixed-cohort metrics without changing quotes, predictions or eligibility. Historical chronology, multiweek calibration/stability, broader common-model coverage and model promotion remain open. Shared modeldata import was not performed; no account transactions or cash settlements were inferred.
