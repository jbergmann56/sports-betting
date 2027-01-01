# How much do individual games and repeated teams affect the December moneyline comparison?

**The two St. Louis games were enough to change the conclusion for both external sources.** With all 22 games, PuckCast and MomentumNHL had lower average errors than Day-0. Without St. Louis at Washington and St. Louis at Florida, Day-0 had lower errors than both. Week 8 Structural trailed Day-0 in every omission. Retain the existing authority.

## Method and results

Followed the [previous plan](2027-01-01-nhl-side-audit.md#next-comparison) at 3a103a523cb7b6372b5e807182ed63d05b9f2166. Replayed the [88 original forecast records](../reproduction/nhl-2026-12-04/side_audit.csv) and all 16 score summaries against their pinned evidence. For each game subtract Day-0’s loss from the other method’s loss on the same recorded away win event. Average the differences with equal game weights. Negative favors the comparison method. Recalculate after omitting each game, then every game involving each team, home or away. A reversal requires a strict sign change. There were no ties.

| Method and loss | Full difference | Range without one game | Reversals / 22 | Range without one team | Reversals / 29 |
|---|---:|---:|---:|---:|---:|
| Week 8 Brier | +.010208 | +.006301 to +.012311 | 0 | +.006646 to +.013679 | 0 |
| Week 8 log | +.023741 | +.013901 to +.028116 | 0 | +.014657 to +.031169 | 0 |
| PuckCast Brier | −.002323 | −.004974 to +.000454 | 1 | −.006957 to +.001895 | 3 |
| PuckCast log | −.004619 | −.009938 to +.001351 | 1 | −.013914 to +.004160 | 3 |
| MomentumNHL Brier | −.010774 | −.014249 to −.003761 | 0 | −.014123 to +.001009 | 1 |
| MomentumNHL log | −.021739 | −.028734 to −.007139 | 0 | −.028465 to +.002796 | 1 |

- Removing St. Louis at Florida (2026020586) had the largest single-game impact for both publishers. Only PuckCast crossed zero. Its team reversals were St. Louis, Tampa Bay and Toronto. Columbus had the largest absolute effect on PuckCast, increasing its advantage.
- St. Louis was the most influential team for MomentumNHL. Removing games 2026020571 and 2026020586 left 20 games. MomentumNHL’s differences became +.001009 Brier and +.002796 log loss. PuckCast’s became +.001674 and +.003968.
- Utah at Vancouver (2026020588) and Utah’s two games had the largest effects on Week 8. Removing either reduced its deficit.

Fifteen teams appeared twice and fourteen once. The 29 team cuts leave only 24 distinct retained samples. Dallas at Winnipeg appears on two different dates with separate NHL IDs. The [306 differences](../reproduction/nhl-2026-12-04/ml_omissions.csv) and [12 summaries](../reproduction/nhl-2026-12-04/ml_omissions_summary.csv) measure sensitivity across overlapping samples. The ranges are observed extremes. Only three adjacent dates contribute, so no independent week-level interval, hypothesis test, multiple-testing selection or promotion is supported. No observations were removed from the original comparison.

## Sources and boundaries

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The original V3 master and its previously inspected historical holdout are separate from this December evidence. No training data, rebuild or sportsbook price was substituted. [Evidence and gaps](2027-01-01-nhl-side-audit.md#evidence-and-gaps) carry forward unchanged. Native labels are NHL-ML-DAY0-V1-2026-10-25 and Week 8 Structural (Legacy SegmentChampion, research). PuckCast uses game-day records and MomentumNHL the displayed nhl-poisson-v2.2 probabilities.

December 19, 20 and 21 contribute nine, eight and five previously graded games. Ottawa at Chicago lacks native evidence. December 19 has a pre-start run timestamp and reported same-date exclusion, with completion uncertified. The December 20 and 21 records were preserved before first start with 575 and 584 earlier finals respectively. Separate native home selections, original archive retrieval, exact fitting cutoffs, equivalent forecast horizons and publisher binaries remain unverified. No return, cash, sizing, tier or market calibration inference. v0.1 and dependent discovery remain blocked. All native holdout outcomes stay sealed.

## January 1 pregame captures

Saved [five pairs of external moneyline forecasts](../reproduction/nhl-2026-12-04/jan01_publishers.csv) as a separate, ungraded archive. Checked the displayed cards against the embedded forecasts and the official five-game schedule, including game IDs, both teams, date, UTC starts, pregame status and each receipt time. The first start was scheduled for 19:00 UTC. All ten forecasts were present. The two publishers favored opposite teams only for Philadelphia at San Jose. This evidence adds no native enrollment, pricing or validation result.

Private folder Gambling/outputs/NHL_JAN01_PUBLISHERS_20270101T175533Z. Receipts SHA-256 f67381685d127e5eb96048453ef314f5a74f5361c66f346e817ce66d7f2ae072.

| Source | Received January 1 UTC | SHA-256 |
|---|---|---|
| [PuckCast](https://puckcast.ai/predictions) | 17:55:34.721678 | e467f29ed3300abe4bcf03deb5a2a87008218e4c867783302bf6453254439f75 |
| [MomentumNHL](https://www.renenunez.dev/nhl/games) | 17:55:38.594737 | 42c1c224b5b4d4c1f992953115656d1be49433d31e80210935baa839746cb824 |
| [NHL](https://api-web.nhle.com/v1/score/2027-01-01?check=20270101T175533Z) | 17:55:38.862685 | bf133f799d12e4cd29fd2cd5eeddc64d18e14a04445b0b2291932d94ce240a36 |

## Verification

From docs/research/reproduction/nhl-2026-12-04 run `python ml_omissions.py OUTPUTS` and `python jan01_publishers.py OUTPUTS` with OUTPUTS pointing to Gambling/outputs. Requires full Git history and the private captures. Recomputed all 306 differences separately from the probability assigned to the observed winner, with agreement within 1e-14. [Run log](2026-12-29-nhl-prospective-watch.md#january-1-game-and-team-sensitivity) records the 1,363 scoped tests and enrollment checks.

| File | SHA-256 with LF line endings |
|---|---|
| ml_omissions.py | c285a84e1d7c34d1c5c75777acd2ac868bf6767e71885868a29d012ce4173558 |
| test_ml_omissions.py | 38e74b5d1125447cd6f54f5d0b32c9344e4318d590385256250f56eedc525f89 |
| ml_omissions.csv | d0f8a6d3260d72563a65edafd3c759831de167b152ddaf114c592f5b7e622527 |
| ml_omissions_summary.csv | f95990a5b23382effc18944dc001404655f363f01b70026b8230d73ef89d6883 |
| jan01_publishers.py | 80f92c3b7897997f8cbe2a77b2b9bfe46991566ac4671dbbb4e9a7e28de470ef |
| test_jan01_publishers.py | a82c864a751cce3b0db185a9d280e3d23904e9f03d6bf4846f75f02f28dc0bcf |
| jan01_publishers.csv | bb2fd3c446b44084c43be38631ef0574c45377c2b0047b3a3e47e9015c26addf |

## Next comparison

Before the first January 1 start, check whether the already preserved native files contain verifiable Day-0 and Week 8 moneyline records for the same five games. Preserve both selections where present, identities, release labels, cutoffs, independent receipt evidence and hashes. Record any missing source explicitly. Compare forecast coverage and timing only. Keep outcomes sealed, skip retrospective enrollment and leave the preregistered totals protocol unchanged.
