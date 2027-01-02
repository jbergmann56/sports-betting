# All eight V3 historical moneyline paths reproduced

December 28, 2026, 11:41–11:49 p.m. Central. PR #80 base d8026ebea6c7eeb8098a88c227bb1a6b60336193. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 44,768 probabilities matched at 1e−8 tolerance.** The largest absolute error was 4.99997 × 10⁻¹¹. These are eight values for each of 5,596 physical games. Both newly identified boosted paths passed across all four prediction seasons. No new market observation or issued forecast qualified for the frozen replay.

## What changed

The [October 7 V3 designation in the Gambling cleanup conversation](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94) identifies the moneyline benchmark and challengers. The [original training sources](2026-12-29-nhl-original-training-sources.md) distinguish that master from the October 6 segment package. The [previous reconstruction](2026-12-29-nhl-v3-offset-replay.md) reproduced six paths but had no exact match for the two boosted models. The complete executable with manifest digest 2d396f5a777f740980db94e64db5205f0fad53c21a9932800a1b4bc5beabc6b4 is still missing.

The follow-up used the saved 2021–22 forecasts to identify the numerical specification. The comparison target was the archived prediction, with no search for favorable sporting outcomes. Examined equal-output game pairs, minimum leaf size, tree depth, learning rate, iteration count and regularization. With 125 games per leaf as the minimum, expanding the regularization search to include 7 gave an exact match for **both** discovery-season paths. Held the resulting specification constant through the remaining three seasons. This is evidence of equivalent historical outputs, with no claim of a unique implementation or recovery of the original source.

Fit histogram gradient boosting with 100 iterations, learning rate 0.04, at most seven leaves, minimum 125 observations per leaf, L2 regularization 7, no early stopping and seed 712. Use the same 11 full-precision features as [OffsetLinear](../reproduction/nhl-2026-12-04/v3_offset_replay.py). GradientResidual regresses the home outcome minus the normalized home market probability, clips its correction to ±0.12 and bounds the resulting probability to [0.01, 0.99]. MarketStructuralGBM estimates the home-win probability by classification. Settings that never bind in these data cannot be identified from these results alone.

## Chronological verification

Rebuilt the structural inputs from the pinned schedule, master and reviewed feature code, including the 1,200-game 2019–20 warmup. Market models use earlier paired prices only. Every season's training ends in the preceding season. The last test season supplies no fitting labels. Of 6,551 master games, six lacked eligible ML pairs and 949 served only as the initial paired history. The review checked every prediction from 2021–22 to 2024–25 and reran the six previous model checks against the same inputs.

| Season and original role | Paired training | Games | Eight-path failures | Rounded GradientResidual failures | Rounded MarketStructuralGBM failures |
|---|---:|---:|---:|---:|---:|
| 2021–22 discovery | 949 | 1,401 | 0 | 9 | 4 |
| 2022–23 selection | 2,350 | 1,399 | 0 | 1,327 | 1,399 |
| 2023–24 validation | 3,749 | 1,398 | 0 | 1,344 | 1,398 |
| 2024–25 historical test | 5,147 | 1,398 | 0 | 1,390 | 1,398 |

The precision control replaced only the 11 predictor columns available from the exported forecast CSV, retaining the full-precision 2020–21 seed, market anchor for residual labels and final addition, and all original training windows. Across the two tree paths, **8,269 of 11,192** comparisons then failed at 1e−8. The largest error reached 0.050888, about 5.09 probability points. Future reproductions should rebuild the inputs before fitting. See the [32 season and model comparisons](../reproduction/nhl-2026-12-04/v3_full_replay.csv).

These are numerical comparisons. They add no independent performance sample or new significance tests. The [2023–24 forward-season evaluation](2026-12-29-nhl-v3-ml-validation.md) remains the performance evidence. Against MarketAnchor, paired log-loss differences were +0.006901 for GradientResidual and +0.004522 for MarketStructuralGBM. Across 38 calendar weeks, the respective pointwise 95% intervals were [−0.000291, +0.014094] and [−0.001985, +0.011030]. Holm-adjusted p values across seven challengers were 0.357 and 0.837. No demonstrated improvement.

## Which archived prices survive the timing screen?

Reverified the 1,308 selected Bovada sides, checked all 232 recorded ML editions for 218 games and reran the league clock calculation using 105 NHL end reports. Exactly ten selected games have both V3 prices equal to the captured Bovada prices. None of the 14 alternate observations adds a match. V3 used BetMGM for seven, DraftKings for two and bet365 for one. Numerical agreement cannot establish an identical source or receipt.

Both teams had completed their preceding games for all ten. Two observations still require a later league result for the current-season strength calculation.

| Target game | Bovada capture (UTC) | Other games used by league ratings | Recorded end (UTC) |
|---|---|---|---|
| Boston at Minnesota | March 18, 2023 03:43:42 | [2022021094](https://www.nhl.com/scores/htmlreports/20222023/GS021094.HTM) | March 18, 04:34 |
| Dallas at Philadelphia | January 17, 2024 23:31:25 | [2023020689](https://www.nhl.com/scores/htmlreports/20232024/GS020689.HTM) and [2023020690](https://www.nhl.com/scores/htmlreports/20232024/GS020690.HTM) | January 18, 02:39 and 02:31 |

The [league clock check](../reproduction/nhl-2026-12-04/league_srs_clock.py) reviews regular-season games scheduled within 12 hours before capture or later on preceding league dates. It requires a full minute after the recorded end. Removing unfinished results changed the home-minus-away rating gaps by 0.000688 and −0.000270 goals respectively. This excludes those snapshots from a full-feature as-of comparison. The pure price benchmark does not use league ratings.

Of the eight that clear both screens, four are development games and four carry the original holdout label. Six occur on fully recovered dates. All ten lack independent evidence that the V3 forecast was issued at or before the Bovada capture. The [receipt ledger](../reproduction/nhl-2026-12-04/v3_exact_pair_clocks.csv) retains each event, price IDs, source hash, checks and exclusion. Preserve the original book and every original authorization.

## Reproduction and decision

Use the [private inputs and SHA-256 pins](2026-12-29-nhl-v3-offset-replay.md#archive-integrity-and-reproduction) and [directory definitions](2026-12-29-nhl-v3-ml-validation.md#reproduction-and-next-step). Run python v3_full_replay.py V3DIR DIRECT SEGMENT CACHE in the reproduction directory. The [verification script](../reproduction/nhl-2026-12-04/v3_full_replay.py) writes the model ledger to standard output and the clock ledger to standard error. Two runs produced identical LF-normalized SHA-256 values 36b8b942d399f4870f811527481fcb561ed48ab6eef062eef9d8951e810ba880 and f4f6a85bca9d940ca091dae16dfff4655a231883e21b1f9fb9a3f36bd2505094. Python unittest discovery passed 33 reproduction tests (test_*.py) and 34 scripts/research tests (test_nhl*.py). [Regression controls](../reproduction/nhl-2026-12-04/test_v3_full_replay.py)

Keep existing probability authority. No production scorer, tier, sizing, cash or daily application change. The v0.1 definition, dispatch order and dated forecast receipts are still missing. Keep its replay and dependent discovery blocked. Next independently verify the original rolling form and rating calculations from dated games, prioritizing the eight exact-price candidates that passed both clocks. Continue prospective pair checks without examining native outcomes.
