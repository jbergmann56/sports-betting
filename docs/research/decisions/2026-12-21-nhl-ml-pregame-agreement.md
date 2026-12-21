# December 21 moneyline forecast agreement

At 20:43 UTC, compare Day-0 ML V1 (2026-10-25) and Week 8 Structural (Legacy SegmentChampion research) with the published PuckCast game-day and MomentumNHL forecasts on the entire five-game league slate. Source cutoff for the native model is December 21 exclusive. Publishers have archived pregame editions but no verified binary identity. The comparison uses only frozen probabilities. Washington at Toronto was live at the time of analysis.

| Away win probability (%) | Day-0 | Week 8 | PuckCast | MomentumNHL |
|---|---:|---:|---:|---:|
| WSH at TOR | 60.66 | 63.29 | 61.98 | 58.90 |
| STL at FLA | 34.78 | 32.65 | 39.61 | 48.30 |
| CBJ at PHI | 49.91 | 48.33 | 44.84 | 46.40 |
| UTA at VAN | 68.91 | 75.31 | 67.76 | 67.10 |
| CAR at VGK | 62.72 | 65.35 | 63.36 | 59.20 |

Join the ML away-side rows from results/2026-12-21-nhl-native-first-pairs.json to reproduction/nhl-2026-12-04/{puckcast_dec21_gameday_ml,momentum_dec21_pregame}.csv by official ID, checking both opponent order and UTC start. Each game contributes once. Average the absolute difference of unrounded away win probabilities over all five games. Day-0 differs from PuckCast by 2.603 percentage points on average and MomentumNHL by 4.823. For Week 8 the corresponding differences are 4.262 and 7.268. All four have the same favorite in five of five. One date and zero settled games at check. This descriptive agreement audit has no chronological fitting split, sampling interval or multiplicity-tested winner. No performance, market-edge, cash P&L or authorization decision follows.

SHA-256 for the three input files in the order listed above: b0a31662dae69995021bd18612700a0d4b2ffec0364bc14fe27f530e3c16c662, a5c303a2f9f59d6401dc2279528ecbee6cda27517e1d4871c9f5ebd50fbd4509, 577f63cd060af6d6a9c26ffca6179a096cd0a2343c9f2ed08c4d44f4231982be. The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2043) retrieved 20:43:15 UTC identified 0585 live and 0586–0589 future. Private capture Gambling/outputs/NHL_DEC21_STATUS_2043/score.json SHA-256 d04ef14f71f34ed7aea8d39a48b96dd6720c24131ae1c40bc890652be54b6f13. Four later Day-0 OU V1/V15 V6 pairs remain preserved pregame. One of five actual starts reconciled. Next match official finals for ML scoring and keep the registered totals comparison deferred through its fixed window.

Base 2c62856. Verified all five ID, team and time joins, computed the table and paired differences, and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (32 passed).
