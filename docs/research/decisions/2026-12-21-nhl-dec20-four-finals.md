# December 20 prospective forecasts through four finals

December 21, 01:45 UTC run, PR #80 base 5dadd74. Detroit beat Tampa Bay 4–1 and Dallas beat Winnipeg 5–3. Grade all four OFF games; Los Angeles at Buffalo was OVER and the other four LIVE, outside the frozen FINAL/OFF rule. Preserve each original publisher forecast. The [official NHL response](https://api-web.nhle.com/v1/score/2026-12-20?refresh=0145) retrieved 01:45:31.153042 UTC is retained privately under Gambling/outputs/NHL_DEC20_GAMEDAY_0816/score_dec21_0145_check.json, SHA-256 b4dae832bdc2e570b59a3f7c1ec4f8e70298ed936b893c429e5cc52a0069a2ba. Run the [frozen grade](2026-12-20-nhl-ott-chi-prospective-grade.md) against this body and average unrounded scores by method. It checks all nine IDs, and both ordered teams and starts on every admitted final. Day-ahead PuckCast was frozen December 19; game-day PuckCast and MomentumNHL at 08:16 UTC on December 20, before first play. The linked grade identifies four immutable Git inputs. Exact publisher binaries unverified.

| Home moneyline forecast | Mean binary Brier | Mean natural log loss |
|---|---:|---:|
| PuckCast day-ahead | .233667 | .658855 |
| PuckCast game-day | .211500 | .615059 |
| MomentumNHL game-day | .210864 | .612620 |
| Neutral | .250000 | .693147 |

PuckCast game-day minus day-ahead Brier was −.077527 on Detroit and +.008560 on Dallas. Across all four games revisions helped twice and hurt twice, with mean Brier change −.022167. Each game contributes once.

| Total goals, identical three-game set | MAE | Mean forecast minus actual |
|---|---:|---:|
| MomentumNHL | 1.0067 | +.3600 |
| PuckCast | 1.5667 | +.0333 |
| Prior-slate mean (57/9) | 1.1111 | +.6667 |

Dallas–Winnipeg lacked a pregame PuckCast goal projection. On all four finals, MomentumNHL MAE is 1.3150 and signed error −.2900; the benchmark gives 1.2500 and +.0833. The Dallas projection was 5.76 vs eight goals. One date and an incomplete slate cannot support a date-clustered interval or a model-ranking decision. No selection, fitting, multiplicity test or authority change. Next grade the five outstanding games only after official final status. Verification: frozen grading code, independent full-precision aggregation and python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
