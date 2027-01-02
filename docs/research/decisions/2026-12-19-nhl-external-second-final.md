# December 19 paired publisher cohort through the Florida final

Scheduled run 20:58 UTC. Open PR #80 base d59e4157ab57495a9ad0a146a6c8493fd8346101. The second official final was Calgary 1 at Florida 4, game 2026020568. Both displayed pregame forecasts favored Florida. PuckCast assigned .6630 and MomentumNHL .6490. Their respective binary Brier / natural-log losses were .113569 / .410980 and .123201 / .432323. Both overestimated the five-goal total, by 1.10 and 1.34 goals respectively.

| Publisher | Games | Mean Brier | Mean log loss | Mean absolute total error | Mean signed total error |
|---|---:|---:|---:|---:|---:|
| PuckCast | 2 | .125642 | .437382 | 1.25 | −.15 |
| MomentumNHL | 2 | .133043 | .453569 | .85 | +.49 |
| Neutral ML baseline | 2 | .250000 | .693147 | | |

The earlier Boston at New Jersey final reproduced. Each physical game contributes one paired home win probability and one paired total-goal projection. Utah at Edmonton was live; six games were future. The first two finals come from one calendar date. There is no week-level uncertainty interval or multiplicity-adjusted inference. Exact publisher binary identities remain unverified. No Day-0 comparison, model selection, or changes to authorization. Grade remaining finals under the previously fixed rules and report the full cohort once complete.

## Reproduction

The [pinned grading procedure](2026-12-19-nhl-external-grading-check.md) at 9aedb28 reads the pre-start forecasts frozen at 12d5c86. GitHub receipts and source ledger identities were verified in the [first-final report](2026-12-19-nhl-external-first-final.md). Pass the private Gambling outputs snapshot NHL_MOMENTUM_20261219_1552/score_2058_check.json to the grader. The [NHL score feed](https://api-web.nhle.com/v1/score/2026-12-19) returned this response at 20:58:23 UTC, SHA-256 de763fa5ac16553f21296baf250a35a26be18e616e0d2b22f9cd971c822663b5. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.
