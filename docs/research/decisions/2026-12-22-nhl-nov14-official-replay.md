# November 14 MomentumNHL and native forecast replay on official outcomes

December 22 at 06:02 UTC. PR #80 base a23737961eb4aa3013b385e760cd73ec3a6df438. The recovered November 17 benchmark includes 56 game/model rows for November 14. Match all 14 distinct ordered team pairs to official game IDs on the [NHL scoreboard](https://api-web.nhle.com/v1/score/2026-11-14?check=20261222T060240Z). All games were final and every archived winner and total agreed. No exclusions. The [receipt](../results/2026-12-22-nhl-nov14-official-replay.json) preserves three input digests, IDs and the unrounded metrics. Raw official response in private Gambling/outputs/NHL_NOV14_REPLAY_20261222T060240Z/score.json.

| Forecast | ML log loss | ML Brier | Totals log loss | Total goals MAE |
|---|---:|---:|---:|---:|
| Day-0 | .70092 | .25431 | .76242 | |
| V15 | | | .76876 | 2.511 |
| MomentumNHL | .69950 | .25353 | .80105 | 2.612 |
| Market reference | .70391 | .25572 | | |

Lower is better. The package constructs MomentumNHL totals probabilities with an independent Poisson calculation from published goal means. Its moneyline comparison uses displayed probabilities. The equal-probability ML reference has log loss .69315 and Brier .25000. One calendar date cannot estimate between-date uncertainty. These are archival reconstruction results, with no sequential testing, subgroup selection, holdout admission or promotion. The external ledger reports November 13 publication but a November 17 snapshot check. Contemporary freeze evidence remains necessary. Timing labels alone do not qualify any price for executable EV. Next seek an independently dated November 14 native or publisher forecast record; preserve the separate December prospective window.

Reproduce by filtering the hashed prediction ledger to November 14, asserting unique game/model keys and recomputing binary ML losses and three-way totals log loss using the saved line. Push is the middle outcome; total-goal MAE is absolute predicted mean minus realized total in magnitude. Average over 14 physical games for every available metric. All 34 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
