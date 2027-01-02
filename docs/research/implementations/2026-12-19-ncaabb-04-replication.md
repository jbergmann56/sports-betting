# A7/A9 | Later-season replication | 04:00 Chicago December 19, 2026

Night starting December 18. The [historical result and replication criteria](2026-12-19-ncaabb-04-margin.md) were committed at 3f44718 on draft PR 78 before this error comparison. This is the follow-up specified by the 03:00 decision screen. The opening plan remains in place. Main d9e9e5f. The standing reporting requirement is present in docs/engineering-policy.md.

## Later-season replication

Call replication(package) and compare_2026(frame) from scripts/research/ncaabb/week8_replication.py. Same pinned package and master as the four-season comparison. Use NCAABB/nov01_v4_inputs/mbb_schedule_2026.csv SHA-256 4d3a8671fe8cfd2c4d4c2faaff4d70460afc4b55880e89d3d9bb8a4797639ac6. Filter to 5,752 distinct final games with conference IDs on both sides. Use the schedule date in Chicago. As in the original fixture builder, derive the preseason prior from the 5,764 season-2025 D1 games, with zero for absent teams. During the target season update the ridge system only through the preceding local day. Never use the final 2026 rating as an input. Recheck all 365 final SRS values against the golden file only after fixing the predictions. This later season is outside the 2022–25 margin comparison and has been used for other fixture work. It is retrospective, with unverified final-score publication times.

All 763 games from December 22, 2025 through January 10, 2026 on 17 dates. Day 50 through the day before the historical Thanksgiving-based boundary, not a claim about the original source week. Compare raw away-minus-home SRS to actual away margin. No home adjustment, prices, market selection or refit of V4/V5. Paired game-weighted errors and 10,000 whole-date bootstrap draws with seed 27052025. [Results](2026-12-19-ncaabb-04-replication.csv).

| Points | Prior | Current | Current minus prior | Paired 95% interval |
|---|---:|---:|---:|---:|
| MAE | 9.986 | 9.080 | −0.906 | [−1.485, −0.462] |
| RMSE | 12.992 | 11.504 | −1.488 | [−2.122, −1.001] |

MAE fell 9.07%, RMSE 11.45%. Current closer on 415 games, prior on 348. Date omissions left MAE changes between −1.156 and −0.814 and RMSE changes between −1.737 and −1.394. Excluding six games involving an absent prior gives MAE change −0.869. Nonneutral change −0.902 on 761 games. Two neutral games on one date are insufficient for inference. Prediction minus actual averaged +2.470 prior and +2.482 current. Both forecasts still overstate away margins. Repeated teams, short calendar window, overlapping histories and only 17 dates limit inference.

Both samples pass the early-rating research screen. This supports further paired tests. No independent live chronology, totals benefit, market edge, return, sizing or role change established. The November 1 prior replay remains separate. A12 requires independently timestamped feature construction and original quote and week evidence.

Verification: 365 final SRS values matched at 1e-9. Byte-stable CSV on repeat. 16 sklearn metric checks and 12 date-omission extrema passed. NCAABB tests 38 passed and two external skips. Six path tests passed. Frozen audit integrity OK and no foreign-key errors. Script SHA-256 1a4fb4dce1b99790ae68921d093c4211367cecbfbace628fd2d56bbdab4ec2e3. CSV 4dbf0a38de9869bcb2a37ee9dcb455315f8be3ce2c523f41f07bd48a1b3363fe.

## Next A9/A11 test

On the same frozen 2,177 and 763 game cohorts separately, compare the V4 structure_total_off diagnostic in legacy_models/ncaabb_v4/ncaabb_matchup.py using prior versus earlier-only current offensive SRS. Keep twice the prior-season per-team scoring baseline fixed. Use the builder's coupled offense/allowance equations, verify historical stored offensive SRS before comparison and exclude target day. Primary MAE against actual total, secondary RMSE, paired whole-date intervals and season/date omissions as above. Report eligible matched verified pre-tip market totals separately as a benchmark if available. Require lower MAE and RMSE, upper MAE change interval below zero and consistent omission direction for follow-up. This feature diagnostic is separate from final HGB probabilities. Do not tune on these samples or change frozen routing.
