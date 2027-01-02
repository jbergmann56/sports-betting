# December 26 forecast review

December 28, 2026. Research base 62fc1788c9acc932d91ab997c851b818080eb578. All eleven scheduled starts have passed.

## External moneyline

PuckCast favored the winner in 8/11 games. Mean home-win Brier was 0.22071 versus 0.25000 for a fixed 50% forecast. Mean natural log loss was 0.63197 versus 0.69315. This is one slate. It supports a descriptive comparison only. The fixed benchmark represents equal team probabilities. No matched pregame bookmaker calibration or native ML comparison is established here.

The [pregame enrollment receipt](2026-12-26-nhl-puckcast-pregame-enrollment.md) froze both sides before play. The [official NHL final scoreboard](https://api-web.nhle.com/v1/score/2026-12-26) was saved at 2026-12-28T15:16:11.829444+00:00, SHA-256 caff613c386175763c0505644b09ae23c8ca3cff29152492da0e8444a2699770. The [raw response](../reproduction/nhl-2026-12-04/nhl_score_20261226_final.json) and [per-game grades](../reproduction/nhl-2026-12-04/puckcast_dec26_ml_graded.csv) are included. To reproduce, join the enrolled forecast ledger to finals by NHL ID, verify both teams and scheduled start, then set y to 1 for a home win and 0 otherwise. Average (p_home - y) squared and the negative natural logarithm of the probability assigned to the winner. All 11 games matched once and had a final winner.

## Native totals

The December 26 pregame check recorded zero verified pairs. The December 28 follow-up found no eligible December 26 Day-0 OU V1 and V15 Conditional Count V6 pair in the dated NHL output directories or the reviewed betsheet conversation. In the local Gambling snapshot at outputs/NFL_phase8_20261226T161743Z/private/gambling.sqlite there were zero NHL pipeline rows for that slate, zero NHL model runs with either ISO or compact slate date in the ID, and zero NHL score rows with either date pattern in the game key. The live SQLite file required journal recovery and could not be safely copied with available disk space. These are bounded searches. All 11 December 26 native comparisons are UNSCORED. The last verified enrollment count is five pairs from December 21.

## Decision and next run

Keep the v0.1 replay blocked. Retain existing model authority. Continue collecting paired native forecasts with issue-time evidence before each start through January 17. Admit a recovered December 26 artifact only if its original pregame timestamp, model releases, game and total line can be verified. Report native coverage and missing forecasts on each run.

Validation command

    python -m unittest discover -s scripts/research -p 'test_nhl*.py' -q

All 34 tests passed.
