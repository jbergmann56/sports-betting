# December 20 prospective publisher comparison, final

Scheduled December 21, 03:53 UTC. PR #80 base 6c42e84. Colorado beat Seattle 5–4. All nine scheduled games now qualify under the frozen FINAL/OFF rule. The [official response](https://api-web.nhle.com/v1/score/2026-12-20?refresh=0353) was retrieved at 03:53:37.619836 UTC, SHA-256 e2df95136df7691c453a502126a77ea9ce805b25e5c5bd032cc5cd1a9f0cd67f, preserved privately as NHL_DEC20_GAMEDAY_0816/score_dec21_0353_check.json. The [nine final scores](../reproduction/nhl-2026-12-04/dec20_official_finals.csv) retain IDs, start times, ordered teams and source status.

The [original grade and four Git input pins](2026-12-20-nhl-ott-chi-prospective-grade.md) reproduce the per-game scores against this response. Day-ahead PuckCast was captured December 19. Game-day PuckCast and MomentumNHL were captured December 20 at 08:16 UTC before the first scheduled start. Publisher binaries unverified. No refit, revised forecast substitution or new selection.

| Nine paired moneylines | Binary Brier | Natural log loss |
|---|---:|---:|
| PuckCast day-ahead | .221234 | .632067 |
| PuckCast game-day | .197144 | .583491 |
| MomentumNHL game-day | .203838 | .596466 |
| Neutral | .250000 | .693147 |

Revisions improved six games and worsened three. Mean game-day minus early change was −.024090 Brier and −.048576 log loss. Each physical game contributes once. On the eight games with both goal projections, MAE / mean signed error was 1.28125 / −.08375 for MomentumNHL, 1.55000 / −.22500 for PuckCast and 1.25000 / +.08333 for the fixed prior-slate mean of 57/9. Dallas–Winnipeg lacked a PuckCast projection. Across all nine MomentumNHL forecasts MAE was 1.38778 versus 1.29630 for the benchmark; signed errors were −.32333 and −.11111 respectively. One calendar block yields no between-date uncertainty interval. No multiple-testing inference, promotion or sizing decision. Next collect the explicitly game-day December 21 snapshot before the first scheduled start and repeat on the separately frozen early ledger.

Verification: executed the original grader, verified all nine matched identities and final states, aggregated the underlying full-precision probabilities, and ran python -m unittest discover -s scripts/research -p "test_nhl*.py" -q (30 passed).
