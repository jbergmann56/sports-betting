# Week 8 puck-line and totals comparison

Research base 5af0924d15bf2983076444b75cc75100eb1ba177. The prior paired moneyline study established the archived Week 8 identity. This extension checks both sides of the delivered PL and OU contracts against native Legacy SegmentChampion (research) and scores each physical game once per market against the Day-0 release for that market.

| Market and dates | Games | Week 8 / Day-0 Brier | Week 8 / Day-0 log loss |
|---|---:|---|---|
| Home PL, Dec 3–5 | 28 | .577027 / .587841 | .773457 / .784626 |
| Home PL, Dec 15–16 | 15 | .364334 / .369353 | .552163 / .557743 |
| Home PL, pooled | 43 | .502831 / .511624 | .696261 / .705481 |
| Over, Dec 3–5 | 28 | .557385 / .561594 | .852274 / .856722 |
| Over, Dec 15–16 | 15 | .500936 / .494988 | .763710 / .729504 |
| Over, pooled | 43 | .537693 / .538359 | .821380 / .812343 |

Scores use the full win/loss/push vector. The Brier score sums the three squared errors. Lower is better. Of 43 home puck lines, 19 covered and 24 lost. Totals yielded 21 Overs, 20 Unders and two pushes. Week 8 improved on Day-0 for PL in both sampled weeks, although both pooled PL Brier scores exceed the symmetric .500000 baseline. For OU the pooled model preference changes with the scoring rule. Leaving one calendar week out gives Week 8 minus Day-0 Brier differences from −.010814 to −.005019 on PL and −.004209 to +.005948 on OU. Two blocks cannot support a reliable week-cluster confidence interval.

Use the [paired driver](../reproduction/nhl-2026-12-04/week8_december_paired_ml.py) with the private Gambling outputs directory. Its pinned manifests, native model package hash and December 18 outcome snapshot through December 17 are documented in the [identity audit](2026-12-19-nhl-week8-paired-ml.md). The new checks match market, side, signed handicap or total, archived release identity, and delivered win/push probabilities for 172 side records. Opposing sides must reverse win/loss probabilities and agree on push probability. Half-goal lines must have zero push probability. Retain one home PL or Over vector per game and compare with NHL-PL-DAY0-V1-2026-10-25 or NHL-OU-DAY0-V1-2026-10-25 at the identical line.

The five slates were previously examined. Pregame completion and quote observation times remain unverified. No fitting, fresh holdout, multiplicity test, profitability or tier selection entered this pass. Retain Week 8 challenger status. Next prioritize a chronologically separate cohort with timestamped native forecasts before drawing a release conclusion. Frozen v0.1 identity remains necessary for historical segment replay.

The saved driver reproduced the prior moneyline figures and the independently recorded Day-0 PL/OU scores. All 24 NHL research tests passed, including new fixtures for a pushed total and a mismatched delivered line. Previously reported broader-suite exceptions remain open.
