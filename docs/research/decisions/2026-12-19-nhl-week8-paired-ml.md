# Week 8 Structural versus Day-0 moneyline

Base b254d30c233cc7e42b703052ac31d525f92b8a04 on PR #80. The two-week totals study left Week 8 identity and coverage open. On these five slates the delivery files designate Legacy SegmentChampion (research) as Week 8 Structural. The native Week 8 files also include GradientResidual and OffsetLinear shadows. The native SegmentChampion rows record model package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. This verifies the archived attribution and forecast values for ML. Independent binary replay remains a separate check.

| Window | Games / home wins | Week 8 / Day-0 binary Brier | Week 8 / Day-0 natural-log loss |
|---|---|---|---|
| December 3–5 | 28 / 14 | .189192 / .200216 | .568118 / .592447 |
| December 15–16 | 15 / 8 | .268487 / .259650 | .731880 / .714176 |
| Combined | 43 / 22 | .216853 / .220949 | .625244 / .634910 |

Week 8 had lower pooled losses. Omitting one whole calendar week gives Week 8 minus Day-0 Brier differences from −.011025 to +.008837. The direction reverses by week. Two calendar blocks cannot support a reliable week-level confidence interval.

Run the [paired forecast verifier](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) with the private Gambling outputs directory. It pins five delivery manifests and the December 18 results ledger through December 17. Fifteen native and delivery files matched the manifests. Each slate had six native SegmentChampion side records per game in aggregate and the same delivered row count. All 43 home ML probabilities matched the delivered versions within 1e-12 and the native feature-as-of dates preceded the game dates. Match by ordered teams, game identity and date to NHL-sourced final scores and NHL-ML-DAY0-V1-2026-10-25. Score one home probability per physical game. The early Day-0 Brier reproduces the external-baseline study. Raw quote capture times and exact pregame forecast completion remain unverified.

These are previously examined weeks. No fitting, independent holdout, tier selection, market-relative return, or multiple-testing claim follows. Retain challenger status. The saved driver reproduced all window scores and 22 NHL research tests passed. Previously reported wider-suite exceptions remain open. Next verify native-to-delivered forecast orientation and push handling for Week 8 PL and OU before evaluating those markets.
