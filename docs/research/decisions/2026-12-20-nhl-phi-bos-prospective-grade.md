# Second December 20 prospective grade

20:38 UTC, PR #80 base 3a05a3a. Philadelphia beat Boston 4–1, official game 2026020576. The [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-20?refresh=2038) showed two finals and seven future games. Use the [previous grade's executable reproduction and pinned forecasts](2026-12-20-nhl-ott-chi-prospective-grade.md) with private NHL_DEC20_GAMEDAY_0816/score_2038_check.json, retrieved at 20:38:41 UTC, SHA-256 a7698946c084c8ecc8ad97d055b30ed3791d09a3e01bd9bace0a3e802616f456. Game IDs, ordered teams and starts matched. PuckCast day-ahead was frozen December 19 and both game-day forecasts before first puck at 08:16 UTC December 20. Publisher binaries unverified.

| Forecast | PHI–BOS Brier / log loss | Two-game mean Brier / log loss |
|---|---:|---:|
| PuckCast day-ahead | .29801 / .78944 | .21089 / .61150 |
| PuckCast game-day | .25523 / .70360 | .20103 / .59341 |
| MomentumNHL | .22753 / .64817 | .17123 / .53109 |
| Neutral | .25000 / .69315 | .25000 / .69315 |

The PuckCast revision improved Philadelphia's Brier by .04278 after worsening Ottawa's by .02308. Across two games the mean paired change was −.00985. The Philadelphia–Boston total forecasts were 6.07 MomentumNHL, 6.10 PuckCast and 6.33333 prior-day mean. Two-game MAEs were 1.02, 1.70 and 1.00 goals respectively, and mean signed errors +.05, −.60 and +.33333. One date cannot supply between-date uncertainty. No tuning, multiplicity inference, authority or sizing changes. Continue grading the locked slate as official finals arrive.

Verification: executed the linked grading code on the new source and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
