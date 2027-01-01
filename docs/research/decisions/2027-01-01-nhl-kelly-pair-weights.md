# How much do playoff dates and busy slates affect cross-game forecast errors?

**Four playoff dates explain about two thirds of the gap between seasons when dates count equally.** For Anchor, the difference between the 2023–24 and 2024–25 mean products fell from 0.13434 to 0.04609 without the playoffs, a 66% reduction. Normalized Bovada fell from 0.14662 to 0.05344, a 64% reduction. Both still changed sign. The amount of apparent dependence is sensitive to the sample and weights. Keep Adjusted Kelly blocked.

## Comparison fixed before this run

Followed the [prior plan](2027-01-01-nhl-kelly-cross-game.md#next-comparison), SHA-256 ec215104c173a49dfc3c54620417f5f92005593f4f7479f2cdb9618febd9ca18. Error is the home-win indicator minus forecast probability. Multiply errors for two different games on the same NHL date in the same archived Bovada response. Equal-date weights describe the average daily product. Equal-pair weights describe the average product across eligible pairs. Positive values indicate that errors in the same direction contributed more than errors in opposite directions. These are descriptive products, with no interpretation as correlation coefficients or as measures of predictive accuracy.

| Season | Games paired | Dates | Groups | Pairs | Source | Raw by date | Raw by pair | Centered by date | Centered by pair |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| 2023–24 all | 58 | 8 | 8 | 244 | Anchor | +0.06159 | +0.01693 | +0.06862 | +0.01332 |
| | | | | | Bovada | +0.07169 | +0.01813 | +0.07912 | +0.01459 |
| Regular | 54 | 6 | 6 | 242 | Anchor | +0.01609 | +0.01543 | +0.00887 | +0.01155 |
| | | | | | Bovada | +0.02453 | +0.01651 | +0.01843 | +0.01253 |
| 2024–25 all | 74 | 11 | 9 | 295 | Anchor | −0.07275 | −0.01559 | −0.07495 | −0.02009 |
| | | | | | Bovada | −0.07493 | −0.01426 | −0.07655 | −0.01976 |
| Regular | 70 | 9 | 8 | 293 | Anchor | −0.03000 | −0.01388 | −0.03249 | −0.01844 |
| | | | | | Bovada | −0.02891 | −0.01243 | −0.03255 | −0.01813 |

The two playoff dates in each season contributed one pair each. Their combined weight fell from 25% to 0.82% in 2023–24 and from 18.18% to 0.68% in 2024–25 when every pair counted equally. At the other extreme, December 7 and January 11 supplied 156/244 pairs (63.9%) in 2023–24. December 12 and January 16 supplied 169/295 (57.3%) in 2024–25. Excluding playoffs raised these shares to 64.5% and 57.7%.

The daily ledger multiplies each daily product by the change in its weight. These contributions sum to the change from date to pair weighting. For raw products only, each playoff date contributes its full-sample weight times its difference from the regular-season average. The sum recovers the change from regular to all dates for each weighting. For Anchor those changes were +0.04550 and −0.04274 by date versus +0.00150 and −0.00170 by pair.

## Sensitivity to shared responses

Removed all dates linked by a common response together, one group per calculation. Recomputed the seasonal mean across remaining eligible games for each centered version, counting each game once. The same data supply this mean and the residual products, so centering itself can introduce negative association. All raw signs persisted under both weightings in 31 omissions.

| Season | Scope | Omissions | Raw Anchor by pair | Raw Bovada by pair |
|---|---|---:|---:|---:|
| 2023–24 | All | 8 | +0.00950 to +0.02771 | +0.00796 to +0.03199 |
| | Regular | 6 | +0.00758 to +0.02563 | +0.00587 to +0.02978 |
| 2024–25 | All | 9 | −0.02087 to −0.01328 | −0.01868 to −0.01243 |
| | Regular | 8 | −0.01845 to −0.01140 | −0.01623 to −0.01061 |

Four centered estimates changed sign in 2023–24. Removing December 7 put Anchor at −0.00079 overall and −0.00837 in the regular season under pair weights, and regular-season Bovada at −0.00056. Removing December 2 put regular-season Anchor at −0.00251 under date weights. No centered estimate changed sign in 2024–25. These ranges measure sensitivity only. Pairs reuse games and both forecasts share outcomes. No confidence or significance claim, model selection, optimization or assumption of independent games.

## Sources and checks

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Used the NHL-ML-DIRECT-V3-2026-10-07 historical master. Anchor_probability was fit through 2023 for 2023–24 development and through 2024 for the previously inspected 2024–25 test. No later rebuild. The Bovada benchmark proportionally normalizes the two observed prices. Original forecast issuance before the prices remains unverified.

Replayed the [original coverage and pairing checks](2027-01-01-nhl-kelly-cross-game.md#sources-and-verification) and matched all three prior tables byte for byte after LF normalization. Of 202 scheduled games, 39 lacked verified prices and 30 priced games lacked both start groups on their date. Of 133 retained, Colorado at Utah on December 27 had no partner in its capture. The remaining 132 generated 539 overlapping pairs. A separate calculation checked prices and pregame cutoffs and used the squared sum of errors less the sum of squares in each date and response. It reproduced all 280 aggregate and 136 daily products to within 1e−12. No prospective outcomes, cash results, probability changes or sizing authorization.

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-cross-game-pair-weights). SHA-256 uses LF for repository text.

- [Selected contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Calculation](../reproduction/nhl-2026-12-04/kelly_pair_weights.py) 9229bb62a27109e74b71fc97da09464f374adb7f95e27354c75c4ca86b970c8b
- [Fixtures](../reproduction/nhl-2026-12-04/test_kelly_pair_weights.py) 4fcc803d10a99ce3b298d9180991cf2b37a2d91b40c391f8def8876233da51de
- [Season results](../reproduction/nhl-2026-12-04/kelly_pair_weights.csv) 1590a6de5d690517f50ed0469dffaa17e130b1efe5c2f759fc482e88ce76bcca
- [Daily contributions](../reproduction/nhl-2026-12-04/kelly_pair_weights_days.csv) 260767261d65e8f10ebf30f5e1e99cbf2ce01ab0ef3f99d187162a962a566a1f
- [Group omissions](../reproduction/nhl-2026-12-04/kelly_pair_weights_cuts.csv) 18999cde9f583b65481183d7d65b860d1039abbc30c31831cde4272930bc87c3

## Next comparison

Separate Anchor and market forecast differences from shared outcomes. Use the same 539 unordered pairs. Write each Anchor error as the market error plus market probability minus Anchor probability. Reconcile the difference in raw products to the two cross terms combined and the product of the two probability differences. Report daily, equal-date and equal-pair effects by season, all dates and regular only. Test sensitivity by omitting each linked group. No fitting, selection, sizing or native outcomes.
