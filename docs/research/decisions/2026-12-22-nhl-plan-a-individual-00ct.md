# NHL Plan A individual games | 00 CT checkpoint

Report key `nhl-plan-a-individual|2026-12-21|PR99|00-CT`. Research only. This record extends the December 21 night plan on draft PR #99. It changes no model release, role, tier, sizing rule, authorization, runtime, database or betsheet.

## Pinned routing and scope

| Source | Verified head | Use |
|---|---|---|
| PR #99 | parent `be3b064c4c928f353aa5e68e3e071edb9c23ed8f` | Assigned A3-A5 record |
| PR #80 | `f34100aee3272efb40b952aec398f81396439f85` | Read-only independent finals, paired fixture and forensic evidence |
| PR #94 | `567fc16764d933e41361210b95753b180c41cb45` | Read-only status only. No aggregate result is counted here. |

The assigned branch remained `research/nhl-plan-a-20261219`. PR #99 was open and draft. The latest #80 commit concerns ten missing pre-2023 moneylines and adds no December 21 outcome or overlapping sample.

## Objective and hypothesis

Complete A3.11 and the five-game A3.12 comparison after games 2026020588 and 2026020589 reach official finals. The working hypothesis was that the lower Day-0 loss versus Week 8 Structural observed in the three-game interim panel would remain after the two western games and would no longer reverse when any one game was omitted.

Baseline and release identities remain Week 8 Structural `Legacy SegmentChampion (research)` for Week 8+, Day-0 V1 as comparator, and V15 Conditional Count V6 only for game totals. Native features excluded December 21 and the first snapshot was frozen at 2026-12-21T16:04:29.373357Z. External ML editions were matched pregame by official game ID, ordered opponents and scheduled start. Publisher binary release identities remain unavailable.

## Eligible population and method

Five distinct physical games from December 21, 2026 supplied one away-side moneyline and puck-line event for each native model. External publishers supplied moneyline only. The complete fixture has 30 scored rows. Binary Brier is `(p-y)^2`; natural log loss is `-log(p)` for a realized event and `-log(1-p)` otherwise. Each game receives equal weight. Omission sensitivity recomputes the model-minus-Week-8 mean log-loss difference after removing each physical game in turn.

Official finals resolve Utah 1 at Vancouver 5 and Carolina 1 at Vegas 4, both in regulation. Utah and Carolina lost the away moneyline and failed to cover -1.5. Both games settled Under 6.5. Across all five enrolled totals, the 6.0 group has one Over and no push; the 6.5 group has one Over, three Unders and no push. These settlements are recorded separately from conditional direction. The fixed Day-0 versus V15 totals studies remain sealed through their preregistered endpoints.

## Five-game results

Lower loss is better. Negative differences favor the listed comparator over Week 8.

| Market | Forecast | Games | Brier | Log loss | Log-loss difference vs Week 8 | Omit-one range |
|---|---|---:|---:|---:|---:|---:|
| ML | Week 8 Structural | 5 | 0.369908 | 0.952497 | reference | — |
| ML | Day-0 | 5 | 0.339870 | 0.881228 | -0.071268 | [-0.099728, -0.031488] |
| ML | PuckCast | 5 | 0.334820 | 0.868502 | -0.083995 | [-0.123742, -0.038289] |
| ML | MomentumNHL | 5 | 0.304842 | 0.806625 | -0.145872 | [-0.200327, -0.084432] |
| PL | Week 8 Structural | 5 | 0.222126 | 0.635617 | reference | — |
| PL | Day-0 | 5 | 0.205051 | 0.599829 | -0.035789 | [-0.042852, -0.029633] |

The three-game interim Day-0 ML difference could reverse under a single omission. With all five finals it remains negative for every omission. The same is true for both external ML comparisons. Day-0's puck-line advantage also remains negative for every omission.

This improves within-date robustness. It does not provide independent replication because every observation comes from one schedule date. No between-date interval, multiple-testing claim, pricing inference or promotion follows. Do not combine these five games with the 88-game mixed historical panel as an additional independent date or with overlapping #80 sample counts.

## A4 and A5 gates

- A4 remains unchanged. The October 29 shadow posterior was reproduced and retrospectively evaluated in the prior PR #99 record. Original approval, exposure state, market timing and independent validation remain missing. Production Adjusted Kelly stays unavailable.
- A5 remains unchanged. PR #80 has 34 structural price-edition comparisons across 28 game/market pairs and ten exact totals-price matches, but the workbook captures have unknown times. Its latest direct-repair check also recovers zero of ten missing pre-2023 moneylines. Independently dated v0.1 dispatch rules and eligible matched original prices remain absent. The original holdout stays sealed.

## Evidence and validation

The machine-readable result is [2026-12-22-nhl-plan-a-individual-00ct.json](../results/2026-12-22-nhl-plan-a-individual-00ct.json), SHA-256 `321f8073157704940b41af7f8a142acc1f5043b80a4cf8190b489b4cdae186fa`. Its source pins include:

- native first-pair ledger SHA-256 `b0a31662dae69995021bd18612700a0d4b2ffec0364bc14fe27f530e3c16c662`
- native export SHA-256 `90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6`
- feature SHA-256 `30a6b50b851259d262892834217d98b2cce8f00ee6e6e7771eae0806e7efae31`
- history SHA-256 `c50b39b5cf13cd30bd9f8a934bb7d783d73f44e99f5397900aaf92aee99b3f6d`
- final official scoreboard snapshot SHA-256 `c29c2563b7f4b2cdb5a54b85a9230a69d5c7210fa18149e968d5f3728b04cc3b`

The 30 frozen rows, all reported means and all 20 omit-one contrasts were deterministically recomputed from the PR #80 fixture. No application or database test was run. CI status belongs to the new PR #99 commit and is reported separately after remote readback.

## Current plan status and next step

| Item | Status | Next evidence gate |
|---|---|---|
| A3.11 December 21 enrollment and finals | Complete for 5 of 5 games | Keep totals endpoint sealed |
| A3.12 ML/PL comparison | Complete descriptive one-date panel | Add a new independent eligible date, never duplicate #80 |
| A4 Adjusted Kelly recovery | Blocked after research replay | Original approval, exposure, timing and independent validation |
| A5 segment validation | Blocked | Independently dated v0.1 rules and eligible matched prices |

Next check #80 for a genuinely new eligible pregame pair or independently timestamped source evidence. If neither exists, preserve the gates and avoid another overlapping test. The parity target for any later application handoff is exact release, game, market, line, snapshot and probability identity against this frozen record. Claude owns any implementation. No application change is proposed here.
