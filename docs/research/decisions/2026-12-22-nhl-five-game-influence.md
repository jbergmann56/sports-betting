# December 21 model comparison with each game omitted

07:18 UTC scheduled check, base 3e3595853a8b26466b6bcd1ff78a101cca98a426. The four requested Day-0 OU V1 / V15 Conditional Count V6 pairs were saved before puck drop and all five games on the league date have official finals. The registered totals study remains on its fixed reporting window. The new analysis asks whether the previously reported ML and PL differences survive omission of a single physical game.

| Market and comparator | Mean Brier difference vs Day-0 | Four-game range after dropping each game | Games with lower error than Day-0 |
|---|---:|---:|---:|
| ML MomentumNHL | -.03503 | -.05288 to -.00427 | 3/5 |
| ML PuckCast | -.00505 | -.01965 to +.00885 | 3/5 |
| ML Week 8 Structural | +.03004 | +.01448 to +.04256 | 1/5 |
| PL Week 8 Structural | +.01708 | +.01380 to +.02057 | 0/5 |

PuckCast's small full-slate advantage changes sign on omission of a game. MomentumNHL's lower mean and Week 8's higher mean persist through every omission. Day-0 scores better than Week 8 on all five individual puck lines. This one-date comparison is descriptive. There is no independent calendar-block confidence interval or multiplicity-adjusted significance claim.

Reproduce using the [30-row frozen score fixture](../results/2026-12-22-nhl-full-slate-paired-loss.csv), LF-normalized SHA-256 b9374e7a91833910d809c33010d1cdf608ba2b97ee78d950577ae4be1dbe056e. For each comparator, require the same five official IDs, away event, handicap and observed outcome as NHL-ML/PL-DAY0-V1-2026-10-25. Recompute squared probability error, compare to the stored Brier field and subtract Day-0 within each game. Average all five differences, then average the four remaining differences after each omission. Native features run through Dec 20, preceding the evaluation games. The [full-slate report](2026-12-22-nhl-full-slate-paired-loss.md) pins the native export and official final response. External publisher binary versions remain unknown. All paired observations were retained.

No model was fitted, no production or sizing decision changed, and the historical segment holdout remains sealed. The missing dated v0.1 dispatch still blocks its frozen replay. The December 22 Drive filename check returned the same two previously reviewed directories. Next compare future pregame releases on additional independent dates. Verification passed 34 scoped NHL research tests with python -m unittest discover -s scripts/research -p 'test_nhl*.py' -q.
