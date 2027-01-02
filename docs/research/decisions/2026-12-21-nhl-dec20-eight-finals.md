# December 20 publisher comparison through eight finals

December 21 at 02:49 UTC, PR #80 base a244f8c. Four new finals: Buffalo 5–2 Los Angeles, Nashville 3–2 New Jersey, Islanders 4–3 Rangers, Edmonton 3–2 Anaheim. Seattle–Colorado remained live and was excluded. The [official score response](https://api-web.nhle.com/v1/score/2026-12-20?refresh=0249) was captured at 02:49:36.487591 UTC; private NHL_DEC20_GAMEDAY_0816/score_dec21_0249_check.json SHA-256 62a6e2f3c64ec9888e942945168fe63153bbe9d4c50e4de3489345cbff65294b. Run the [pinned grading block](2026-12-20-nhl-ott-chi-prospective-grade.md) on this response and average unrounded scores. It verifies identity, teams and starts against the four frozen ledgers. PuckCast early capture December 19; both game-day publishers December 20 before first play. Exact publisher binary versions unavailable.

| Forecast | Home ML Brier | Home ML log loss |
|---|---:|---:|
| PuckCast day-ahead | .240392 | .673319 |
| PuckCast game-day | .213486 | .619177 |
| MomentumNHL | .221061 | .633892 |
| Neutral | .250000 | .693147 |

One home outcome per game. Revisions improved five of eight Brier scores; mean game-day minus early −.026906. On the ninth game the frozen home probabilities are .7423 and .7393. Adding either possible squared-error difference to eight times the current mean difference and dividing by nine gives −.024090 if Colorado wins or −.023423 if Seattle wins. These are bounds, with no final score assigned.

| Total goals, seven common forecasts | MAE | Signed error |
|---|---:|---:|
| MomentumNHL | 1.1071 | +.2614 |
| PuckCast | 1.4000 | +.1143 |
| Prior-day 57/9 goals | 1.0476 | +.4762 |

Dallas–Winnipeg had no PuckCast goal projection. Across eight available MomentumNHL forecasts its MAE was 1.24875 and signed error −.05125, versus 1.12500 and +.20833 for the baseline. Single partially completed calendar date; no between-date uncertainty interval, selection or multiple testing. This prospective publisher comparison supplies no production or sizing decision. Next verify the last game when official and close the predeclared slate. Verification: executed the pinned scorer and independently aggregated at full precision; all 30 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
