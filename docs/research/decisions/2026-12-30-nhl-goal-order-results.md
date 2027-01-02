# Do V15 and the publishers rank games the same way?

December 30, 2026 · Started 4:12:06 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 918de3d61ded6698c4f9a61fd054c6ae140038cf, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Current plan and overnight summaries](nhl-plan-a-current-progress.md).

**When the total lines matched, V15 and PuckCast agreed on which game had the higher expected total in 14 of 27 comparisons. V15 and MomentumNHL agreed in 15.** The two publishers agreed in 18. On December 29 both publishers reversed V15’s ordering more often than they agreed with it at the same line. On December 30 each agreed with V15 in five of six comparisons. Two dates provide little evidence of a persistent pattern. No outcomes entered this study.

## Methods and evidence

Followed [the fixed ordering protocol](2026-12-30-nhl-goal-order-protocol.md) ae883e17cad256dda71ac6fab83e05589d3d39133b149edb806ed462120db39a. Reproduced the three [V15 input reports](2026-12-30-nhl-goal-v15-results.md) and checked their SHA-256 values against the prior commit, including [16 game records](../reproduction/nhl-2026-12-04/goal_v15_games.csv) aef06e980620e91599603e8e8e070d41eedcdaf23e86e5d0d731d0f82572869c. Retained all 11 games December 29 and five December 30. The [five December 21 pairs](../results/2026-12-21-nhl-native-first-pairs.json) remain enrolled but lack verified explicit means. No backfill.

Revisited [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The historical V6 fit includes 5,599 games ending 2022–25, including the 1,398 originally labeled holdout. None was used as a new test here. V15 Conditional Count OU V6 uses exclusive game-date cutoffs. Used game-day PuckCast v2.0.0 and the first MomentumNHL nhl-poisson-v2.2 forecast. Their training cutoffs are unknown. All receipts predate each slate’s first scheduled start. V15 was recorded later than both publishers on December 29 and earlier on December 30. Publisher inputs could differ. December 29 uses the native Bovada capture. December 30’s pasted lines lack bookmaker timestamps. The line grouping describes the enrolled contracts only.

Compare each unordered pair of different games on the same date at saved decimal precision. Count strict agreement if both means rank the same game higher. Subtract reversals from agreements and divide by all comparisons, including ties. This score runs from −1 to +1. Average daily scores with equal date weights separately. The PuckCast tie at 6.25 for San Jose at Calgary and St. Louis at Colorado accounts for both single ties in the table. No double ties.

## Results

| Lines | Forecasts | Agree | Reverse | Single tie | Pooled score | Dec 29 | Dec 30 | Equal date weight |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Equal | V15 / PuckCast | 14 | 12 | 1 | +0.074 | −0.095 | +0.667 | +0.286 |
| Equal | V15 / MomentumNHL | 15 | 12 | 0 | +0.111 | −0.048 | +0.667 | +0.310 |
| Equal | PuckCast / MomentumNHL | 18 | 8 | 1 | +0.370 | +0.381 | +0.333 | +0.357 |
| Different | V15 / PuckCast | 32 | 6 | 0 | +0.684 | +0.647 | +1.000 | +0.824 |
| Different | V15 / MomentumNHL | 28 | 10 | 0 | +0.474 | +0.588 | −0.500 | +0.044 |
| Different | PuckCast / MomentumNHL | 34 | 4 | 0 | +0.789 | +0.941 | −0.500 | +0.221 |

December 29 contributed 21 comparisons at equal lines and 34 at different lines. December 30 contributed six and four. Giving each date equal weight reduced the different-line V15 / MomentumNHL score from +0.474 to +0.044. All four December 30 comparisons across lines involved Washington at the Islanders, the only game at 6.0 that day.

### Sensitivity to omitting one game

Removed each game together with every comparison that used it. Omitting Edmonton at Boston or Seattle at Vancouver individually changed the pooled V15 / PuckCast score at equal lines from positive to negative. Ranges below are descriptive. Dropping Washington at the Islanders leaves no December 30 comparisons across lines. The three affected daily scores and their two-date averages are undefined. Retain the pooled scores and exclude only undefined values from these ranges.

| Lines | Forecasts | Pooled range | Equal date weight range |
|---|---|---:|---:|
| Equal | V15 / PuckCast | −0.042 to +0.227 | +0.119 to +0.452 |
| Equal | V15 / MomentumNHL | 0 to +0.364 | +0.143 to +0.476 |
| Equal | PuckCast / MomentumNHL | +0.227 to +0.458 | +0.024 to +0.690 |
| Different | V15 / PuckCast | +0.571 to +0.818 | +0.750 to +0.897 |
| Different | V15 / MomentumNHL | +0.286 to +0.588 | −0.206 to +0.127 |
| Different | PuckCast / MomentumNHL | +0.714 to +0.941 | −0.029 to +0.304 |

Comparisons overlap within 16 physical games and only two dates. No independent sample of 65, confidence intervals, multiple hypothesis tests, threshold selection, performance ranking, profitability or sizing conclusions. This extends the aggregate means comparison by showing game ordering. It cannot establish predictive accuracy or market advantage.

## Reproduce and continue

[Implementation](../reproduction/nhl-2026-12-04/goal_order.py) and [tests](../reproduction/nhl-2026-12-04/test_goal_order.py). CSV SHA-256 values use LF endings. Columns v, p and m denote V15, PuckCast and MomentumNHL. A positive sign means the first game had the higher total.

| Output | Rows | SHA-256 |
|---|---:|---|
| [Pairs and directions](../reproduction/nhl-2026-12-04/goal_order_pairs.csv) | 65 | e702b8f253edff684e9b7679dc8707e30c8471e769b10976a966e1f0ecdf8e2d |
| [Daily and pooled summaries](../reproduction/nhl-2026-12-04/goal_order_summary.csv) | 18 | 213d4642a06fef8f6141df483ea116f694e09b06c2372e362ffb1be3b935076e |
| [Single-game omissions and changes](../reproduction/nhl-2026-12-04/goal_order_omissions.csv) | 288 | 2a74971c3b729162c1c5cc02156da4497f3aa40f9f0116a4449066cb6ba367f6 |

[Live schedule checks and receipts](2026-12-29-nhl-prospective-watch.md). All 21 holdout pairs remain sealed. Verified the pinned 2,080-object registry audit and SQLite snapshot 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Original dispatch and historical issuance remain unresolved. Keep v0.1 and dependent discovery blocked. Leave Day-0, all authorizations, sizing and the daily app unchanged. Next [separate daily and individual-game errors in historical market comparisons](2026-12-30-nhl-count-market-dates-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private sources, these commands passed. Seven focused tests preceded saving the new outputs. Recomputed all 306 summary and omission rows separately by looping over game IDs with rational arithmetic, including the undefined cases. Counts matched exactly and defined scores matched to 1e−23.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python goal_v15.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data --save
python goal_order.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python -m unittest test_goal_order -q
python goal_order.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 982 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 4:16 a.m. Central.
