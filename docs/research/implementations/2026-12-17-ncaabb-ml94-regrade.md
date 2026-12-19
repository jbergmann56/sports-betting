# A11–12 corrected ML94 moneyline evaluation

December 17, 2026. Inspected main 56f331b and draft PR 78 at 48f6f1b. This separate evaluation replaces the December 14 outcome-dependent comparison for interpretation. The original projection and report remain unchanged. We tested whether the preliminary V5 advantage survives verification of archived quote sides, team identities and whole-date exclusions.

## Sources and method

Run align(root) then metrics(frame) from scripts/research/ncaabb/ml94_aligned.py. Reuse the original projection (SHA-256 115384da3d54c99988ab1ba53c2308e8b999e2fc92c5edb7767afa4ee67fd5ed) and the following pinned sources.

- data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1
- GAMBLING_ROLLING_SCORING_HISTORY.sqlite 55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577
- exports/official_game_results.csv a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c

November 8, 9 and 10 NCAABB UPDATE batches at 13:38:17, 20:37:07 and 13:26:10 UTC respectively. Included 14/16, 29/34 and 51/56 events with verified pre-tip moneylines. No outcome filter. Verified 42/116/204 model-to-quote links by batch, event, sport, market, quote ID, selection side, odds and timestamp. Require quote before scoring completion before scheduled tip before observed result. Count one game regardless of repeated scores. Orient NCAABB_V4_THROUGH2025 selected probabilities and NCAABB_V5_PROSPECTIVE_SHADOW paired sides to board Away. Normalize the two implied probabilities for the same-quote comparison. No price retrieval or model fit.

All 94 team pairs and dates matched. Both reversed games retained bookmaker roles at neutral venues. ESPN 401920887 and 401909564 each recorded a result-away victory for the board-home team. Both primary V4 selections were Away. Board-away wins fall from 17 to 15. In this paired moneyline sample there are 80 extra V4-labelled links and 188 V5 links alongside 94 primary V4 links.

## Results

Game-weighted squared error and natural log loss. No clipping. Negative differences favor V5.

| Sample | Games | V5 minus V4 Brier | V5 minus V4 log loss |
|---|---:|---:|---:|
| All |94|−0.00165537|−0.00001002|
| Omit Nov 8 |80|−0.00073562|+0.00271342|
| Omit Nov 9 |65|−0.00097561|+0.00099702|
| Omit Nov 10 |43|−0.00439407|−0.00659914|

V4, V5 and no-vig Brier were 0.118968, 0.117313 and 0.118146. Log losses were 0.353136, 0.353126 and 0.361358. All three overpredicted board-away wins (22.31%, 21.98%, 23.74% versus 15.96%). In the 50% and higher bin each recorded 6/16 wins. Full bin, day and omission metrics are in the accompanying CSV. The Brier ordering survives date exclusions, while log loss changes direction. Three previously inspected date blocks do not support a stable superiority claim, independent calibration, prospective performance, cash returns or sizing changes. Archived internal checks cannot establish native quote provenance or original feature build times.

## Checks and next work

The November 1 offline prior repeat from libfile_9f19703d4d988191ab1d661129f15713 matched both source CSV pins and the exact golden output across 365 rows and eight columns at 1e-9. This does not certify later current-season ratings. Targeted tests passed 38 with two external environment skips. Frozen audit integrity OK with zero foreign-key errors. No authorization change. Next trace the V4 totals HGB calibrator fitting population and season exclusions, verify coefficients before interpreting the near-zero slope, and keep alternative fits separate from validation.

SHA-256 for the new files

- ml94_aligned.py 3fccac94180d59c24b21c8c74fbaca7e8cc290a359fcd09762df5df96317b9b5
- 2026-12-17-ncaabb-ml94-aligned.csv 8652a3f115269d8be91f4db9ae2dd571bb5951d26d52db59eef94652c9bee78c
- 2026-12-17-ncaabb-ml94-metrics.csv e26af6b9135fa0f22f40d36fe9f338f4b9629c0395b8af66e61ad19256a907ca
