# Moneyline comparisons when dates share Bovada responses

**Accounting for shared responses reduced Anchor's 2024–25 early-start advantage by 18.4%.** The Brier gap moved from −0.03458 to −0.02822. All three models still performed better relative to Bovada at the first start in 2024–25. In 2023–24 the average favored later games, and removing May 17 reversed the Brier comparison for all three. These results do not support changing model authority.

## Cohort and method

Followed the [prespecified comparison](2027-01-01-nhl-ml-capture-timing.md#next-comparison), SHA-256 608b03944612603bdba6ad65d16f2415ac7ad1f10bb29598ac5a2fb313d21a1a. Within each date, subtract the normalized Bovada score from the model score separately for the earliest games and later games. Subtract the later difference from the first. Negative gaps favor the first group relative to Bovada. Neither a negative gap nor a lower error measures cash returns.

All 133 moneylines on the 19 matched dates remain. The original comparison weighted dates equally. The new one gives each set of linked dates the same weight, averaging dates equally inside each set. A link requires the same archived response SHA-256. Dates with multiple responses remain intact, including December 2, 2023 and December 27, 2024.

- The 58 games on eight 2023–24 dates form eight groups. The two weightings agree.
- The 75 games on 11 dates in 2024–25 form nine groups. October 9–10 share one response across 11 games and May 7–8 share another across four games. Each of these four dates now contributes 1/18 of the season average, down from 1/11. Each other date contributes 1/9.

## Results

| Season | Model | Brier by date | Brier by group | Log loss by date | Log loss by group |
|---|---|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.00728 | +0.00728 | +0.01798 | +0.01798 |
| | Prior | +0.01145 | +0.01145 | +0.02523 | +0.02523 |
| | Update | +0.00626 | +0.00626 | +0.01585 | +0.01585 |
| 2024–25 | Anchor | −0.03458 | −0.02822 | −0.07079 | −0.05819 |
| | Prior | −0.04013 | −0.03031 | −0.08200 | −0.06227 |
| | Update | −0.04672 | −0.03386 | −0.09515 | −0.06918 |

In 2024–25 the grouped Anchor Brier error was 0.02767 below Bovada for first starts and 0.00055 above for later games. Weighting alone never reversed either score's direction, including each omission.

## Removing one linked group at a time

| Season | Model | Grouped Brier gap range | Grouped log-loss gap range |
|---|---|---:|---:|
| 2023–24 | Anchor | −0.00494 to +0.01432 | −0.00613 to +0.03239 |
| | Prior | −0.00021 to +0.01950 | +0.00211 to +0.04133 |
| | Update | −0.00610 to +0.01288 | −0.00854 to +0.02952 |
| 2024–25 | Anchor | −0.03287 to −0.01482 | −0.06758 to −0.03148 |
| | Prior | −0.03488 to −0.01377 | −0.07079 to −0.02920 |
| | Update | −0.03874 to −0.01270 | −0.07922 to −0.02668 |

In 2023–24 each omission retained seven dates and 45–56 games. Removing May 17 also reversed Anchor and Update on log loss. Removing December 7 reversed Update on Brier alone. In 2024–25 each omission retained nine or ten dates and 61–72 games. The smallest Anchor Brier advantage came after excluding May 7–8 together. No model changed direction across those nine omissions.

These overlapping checks measure sensitivity. Grouping shared responses leaves other dependence, including scheduling and recurring teams. The ranges have no confidence level. No significance tests, tuning, model selection or timing inference.

## Sources and verification

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The NHL-ML-DIRECT-V3-2026-10-07 master supplies identities, schedules, historical outcomes and roles. Replayed [archived responses](2027-01-01-nhl-ml-capture-timing.md) and [same-date scores](2027-01-01-nhl-ml-matched-starts.md). Of 202 scheduled games, 39 had no verified Bovada moneyline and 30 were on dates lacking a comparison group. Four quotes captured after their slate began remain eligible under individual deadlines. Original forecast issue times remain unverified.

Anchor_probability used fits through 2023 for development and 2024 for the previously inspected 2024–25 test. [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are subsequent recalibrations. Update uses 100 games of prior-season weight and current results at least seven days old. No native holdout outcomes, price replacements, changes to sizing, authorizations or the daily app.

The prior daily scores, summaries and timing ledger reproduced byte for byte with LF. A separate pass normalized both prices, checked capture deadlines, matched response hashes pairwise, and applied inverse date and group sizes directly to game-level differences of squares and log probability ratios. All 228 contrasts across six summaries and 51 omissions agreed within 1e−12.

## Artifacts

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-shared-moneyline-responses). SHA-256 uses LF for repository text.

- [Timing ledger](../reproduction/nhl-2026-12-04/ml_capture_timing_games.csv) 7b8df4725f3df1d9b4cb770beb5c93e533d2703343c191657dc24e37da150c86
- [Matched dates](../reproduction/nhl-2026-12-04/ml_matched_starts_days.csv) 4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83
- [Calculation](../reproduction/nhl-2026-12-04/ml_shared_responses.py) ed22cac475c8b0f5c35c3c4c8e65baa8401de062b906ccfbd4cd03c78bd39edf
- [Fixtures](../reproduction/nhl-2026-12-04/test_ml_shared_responses.py) 5d1dec7727c79834a02e137d500507995d3a3245648dade752be0a5a639145b0
- [Summary](../reproduction/nhl-2026-12-04/ml_shared_responses.csv) a41c39d97b78a78ed733a9b3df2a4aea1d06b8af82c5b791837400244fc2ac24
- [Linked dates and hashes](../reproduction/nhl-2026-12-04/ml_shared_responses_groups.csv) 773b7b5da1b5a616e8209fadddfa74b30459244b2f64687aa09417caa78a74ef
- [Omission results](../reproduction/nhl-2026-12-04/ml_shared_responses_cuts.csv) 7dcd1cba1698a633d82f9ddd6b1dd2b51b36d965b202eb39032280fabbaf5eca

## Next comparison

Advance Adjusted Kelly dependence research without calculating stakes. On these same 133 matched home moneylines compare Anchor and normalized Bovada forecast errors across distinct physical games on the same date and in the same response. For each date average the product of the two observed-minus-forecast errors across eligible unordered pairs. Report pairs, dates, games without eligible partners and season means with equal weights for dates and linked groups. Separate mean error from dependence by repeating after subtracting the season's mean game error on eligible games, as a descriptive sensitivity only. Omit one linked group at a time, recomputing the centering mean. Never treat overlapping pairs as independent. No fitting, selection, posterior claims, sizing or prospective outcomes.
