# December 21 NHL Plan A | Individual game recovery and shadow validation

Night of December 21 Central, manual recovery of the 23:00 assignment. Task nhl-plan-a-individual|2026-12-21|pr99|a3-a5. Parent 58920c44dfbf1c1b1c88dd33877a286bdbc1e482 on [#99](https://github.com/jbergmann56/sports-betting/pull/99). Continue the [night plan](2026-12-21-nhl-plan-a-individual-night.md) and [consolidated evidence](2026-12-21-nhl-plan-a-consolidated.md). Both scheduled 23:00 reports carried the same Grand Salami result despite different task IDs. Credit the individual opening record on GitHub only. This separate recovery covers the following analysis.

## A3.11 | Five pregame pairs

The [#80 native ledger](https://github.com/jbergmann56/sports-betting/blob/21a5dd1e36f8e7c96a5e83d965ad638986827429/docs/research/results/2026-12-21-nhl-native-first-pairs.json) matches all 35 canonical probability vectors in each private December 21 JSON, including release, matchup, market, selection and numeric line. The archived Day-0 label maps to the historical Day-0 Champion label. The second edition at 16:27 UTC adds no independent game. Verified both source hashes, pregame feature and history hashes, 584 earlier finals through December 20, five Week 12 feature records and the 16:04:29.373357 UTC first snapshot. Five of five were saved before scheduled and actual starts. No certified quote time follows from file storage.

Use [#80 official evidence](https://github.com/jbergmann56/sports-betting/tree/21a5dd1e36f8e7c96a5e83d965ad638986827429/docs/research/decisions) as of its 04:12 UTC scoreboard, December 22. The December 21 wsh-tor-start and first-final-ml-pl records and December 22 eastern-starts, columbus-philadelphia-final, utah-vancouver-start and vegas-start-stl-final records supply the start minutes and dispositions. The [frozen audit](../results/2026-12-21-nhl-plan-a-individual-dec21.json) keeps 2026020588 and 2026020589 pending at this cutoff. Reconcile later official evidence in an additive record.

All five qualify for the ordered totals timing check. Four carry 6.5, Columbus at Philadelphia carries 6.0 with a possible push. Keep the Day-0 OU V1 / V15 Conditional Count V6 ordered window through January 17 and the 6.5 window through February 14 sealed. No early totals test. Preserve scheduled time for the separate GS eligibility rule.

## A3.12 | Three confirmed results, one partial date

Test whether Day-0 or matched external ML forecasts improve over Week 8 Structural on the exact same games. Use away ML and signed away PL including overtime. Score one event per game per market. Binary Brier is squared probability error. Log loss uses natural logs. Lower is better. The lead is the Legacy SegmentChampion research release for Week 8+, with original Day-0 V1 releases dated October 25. PuckCast observed at 15:08 UTC and MomentumNHL at 08:00 UTC are identified by the frozen game-day files. Publisher binaries are unknown. PuckCast's earlier edition has identical probabilities and gets no second vote.

| Market | Forecast | Brier | Log loss | Difference vs Week 8 in log loss after omitting one game |
|---|---|---:|---:|---:|
| ML | Week 8 | .285105 | .767943 | reference |
| ML | Day-0 | .277019 | .750339 | −.047690 to +.005240 |
| ML | PuckCast | .271170 | .735506 | −.086152 to +.047985 |
| ML | MomentumNHL | .241169 | .674979 | −.175419 to +.056371 |
| PL | Week 8 | .229171 | .649138 | reference |
| PL | Day-0 | .217410 | .623514 | −.034669 to −.008353 |

All three away sides won outright and covered. Each ML difference reverses under a single omission. The puck-line sign holds within this partial date. This is the same evidence as #80, with a new paired sensitivity analysis. Do not combine this partial date with the 88-game historical panel or infer a promotion.

## A4 | Does the frozen posterior improve prediction?

[Previous replay](2026-12-21-nhl-shadow-recovery.md) recovered NHL_POSTERIOR_JOINT_KELLY_SHADOW_RESEARCH_V1_20261029. The original fit used 14 games on October 27–28. No updating or tuning here. Compare the issued posterior with its own V15_JOINT_ANCHORED_RESEARCH base and same-market Day-0 V1. This October joint research anchor is distinct from V15 Conditional Count. No change to Week 8 or production.

The October 29 shadow was registered 18:43:35 UTC ahead of the first 23:00 UTC start. Its 14 selected contracts on 10 of 11 games derive from the original anchor screen. Columbus at Carolina had no selected row. Independently matched the preserved final scores in the history file to the NHL results feed for October 29–31, using only away and home final goals. All 24 match. No overlap with the fit. The table uses summed three-outcome Brier and natural log loss, retaining pushes. This Brier definition is twice binary Brier on half lines.

| Issued October 29 | Outcomes | Mean issued win | Day-0 log loss | Anchor log loss | Issued log loss | Issued Brier |
|---|---:|---:|---:|---:|---:|---:|
| Puck line −1.5 | 3 of 10 | .36192 | .615993 | .623935 | .619320 | .426554 |
| Under 6.5 | 1 of 4 | .57660 | .682012 | .753423 | .764318 | .570839 |

Both issued contrasts against the anchor can reverse when one game is omitted. The original 2,500 simulated worlds approximate the distribution. Integrating the same fixed Laplace posterior changes win probabilities by 0.90 percentage points on average and up to 2.36 points. On the identical ten puck lines the log-loss difference changes from −.004615 to +.002251. The small apparent gain is sensitive to simulation error. Preserve the original issued values unchanged.

### Retrospective sensitivity across all games

Use the frozen game inputs from October 29, 30 and 31 (11, 3 and 10 games). Only the 14 selected rows above were issued posterior forecasts. The following diagnostic reconstructs the fixed distribution after outcomes were known. It includes those ten games. Each market uses 24 games, with one home ML, listed −1.5 side and Under per game.

| Market | Day-0 log loss | Anchor | Integrated | Integrated minus anchor, omit a date |
|---|---:|---:|---:|---:|
| ML | .595217 | .606141 | .611495 | +.003994 to +.007629 |
| PL | .629857 | .627983 | .629595 | −.002761 to +.008939 |
| Total | .748282 | .820452 | .833725 | +.005697 to +.024966 |

The posterior lowers push-status loss from .098836 to .090319 and raises conditional direction loss from .721616 to .743405. No pushes occurred. At 6.0 (14 games) direction loss rises from .694724 to .721062. At 6.5 (nine) it rises from .753941 to .780697. Only one game has 5.5. There is no reliable calibration estimate by tier.

For dependence, integrate the product of exact final-score probabilities under one common parameter draw per date, compared with multiplying separately integrated game probabilities. Total negative log likelihood across three dates is 88.67044 shared, 88.96719 independent and 88.79233 anchor. The shared model improves on the anchor only on October 29. Three dates cannot establish cross-game dependence, drawdown or growth. No portfolio approval, certified market timing or exposure evidence was recovered. Leave Adjusted Kelly unavailable.

## Reproduction and next action

- [A3 script](../../../scripts/research/nhl_plan_a_individual_dec21_20261221.py) accepts the five files listed in FILES from the pinned #80 commit, with their original names in one folder. The JSON is under docs/research/results and CSVs under docs/research/reproduction/nhl-2026-12-04. Evaluate with evaluate(*inputs(folder)). Inputs and outputs are frozen at the stated cutoff.
- [A4 panel](../results/2026-12-21-nhl-plan-a-individual-shadow-panel.json) records SHA-256 pins for five private archives, forecast ledgers, features, freeze records, history and shadow outputs. Extract original V15 joint and Day-0 pairs by date, teams, market, line and side. Derive regulation rates with the [recovered code](../results/2026-12-21-nhl-shadow-replay.json), per-game mean, normalized home ML probability, frozen tie regression and empty-net parameters. All 144 sides matched win and push probabilities within 1.81e-11. Final arrays use away then home.
- [A4 script](../../../scripts/research/nhl_plan_a_individual_shadow_20261221.py) evaluates analyze(read_panel()) with NumPy, using 11-node Gauss-Hermite quadrature per dimension and prior scale 1. Tilt the final score grid by home win, two-goal margin and standardized total, normalizing each draw. [Results](../results/2026-12-21-nhl-plan-a-individual-shadow-results.json) move by less than 4e-9 at order 15. [Tests](../../../scripts/research/test_nhl_plan_a_individual_20261221.py) and the scoped prior suite passed locally, 55 tests. SHA-256 for A3 result b43263d82f8df3bf0548e795283ef463cce91691d6d47d8e3526a1934e82b57a, panel b06724870c0ca4e9947879abe1d1720169b0b7ef92c04d3d1459569ce5c129e1, A4 result b469002e5926ddcad868a57f2fdae639542ec6621102851c88076eadc3bd3170.
- A1/A2 remain with [#94](https://github.com/jbergmann56/sports-betting/commit/567fc16764d933e41361210b95753b180c41cb45). Its synthetic timing check adds no authenticated paired dates. A3 next checks the two outstanding finals, preserving all IDs and both sealed windows. A4 requires genuine independent portfolio evidence and original sign-off. A5 awaits a dated v0.1 registry and eligible matched prices. Additional historical game quotes alone cannot validate it. No production, cash, tier or model-role change.
