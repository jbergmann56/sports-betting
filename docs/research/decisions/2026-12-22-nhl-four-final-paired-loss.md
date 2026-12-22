# Four-final interim NHL moneyline and puck-line comparison

December 22, 05:35 UTC. PR base ddc4f50480bcbf944e70ac94f7c6f9b2177240fc. The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?check=20261222T053542Z) returned four OFF games and Carolina at Vegas in CRIT. Private raw snapshot Gambling/outputs/NHL_FINAL_20261222T053542Z/score.json SHA-256 cc9d4689bb8a451ca0c4d4beceb9401208efebb2d512ec0cc6a23f322ab74d64. Exclude the live game in every row. The [first native pairs](../results/2026-12-21-nhl-native-first-pairs.json) use history through December 20 and the 16:04 UTC December 21 export. See the [fifth start verification](2026-12-22-nhl-vegas-start-stl-final.md) for enrollment. External ML uses the archived December 21 PuckCast game-day and MomentumNHL editions matched by league ID, ordered opponents and scheduled start.

| Market | Forecast | Mean binary Brier | Mean log loss |
|---|---|---:|---:|
| ML | Day-0 Champion | 0.32649 | 0.85485 |
| ML | Week 8 Structural | 0.35562 | 0.92565 |
| PL | Day-0 Champion | 0.21979 | 0.62938 |
| PL | Week 8 Structural | 0.23616 | 0.66370 |
| ML | PuckCast | 0.31816 | 0.83462 |
| ML | MomentumNHL | 0.29344 | 0.78416 |

Each mean weights four distinct physical games equally. For the away win or cover outcome y and frozen probability p, average (p-y)^2 and minus the natural log of the probability assigned to the realized outcome. A neutral 0.5 reference gives 0.25000 and 0.69315 in both markets. The [per-game fixture](../results/2026-12-22-nhl-four-final-paired-loss.csv) preserves probabilities, outcomes and losses. These overlapping game-level forecasts comprise one schedule date. No calendar-block interval, model selection, multiplicity tests or independent segment holdout. Prices and cash records were outside this outcome comparison. The fixed-window totals contrast stays sealed. Next add the fifth official final, then report the complete slate. No change in authorization.

Verification: python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed 34 tests. The fixture generation checked 24 distinct game/market/forecast rows and four games per reported mean.
