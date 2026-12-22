# NFL Phase 6 · December 21 Central outcome review

**Retain both releases.** The last two original forecasts can now be graded.
Phase 6 remains open. No same-contract comparison of the December champion
and challenger qualified. The two joint distributions below are separate
research candidates. Their performance cannot determine the release ranking.

## Original forecasts

The December 18 lock covers 22 original forecasts on 16 games across two
weeks. All 22 are decisive. The 11 remaining Week 15 forecasts are a
subset. The last two were New England spread and moneyline. ESPN event
401873139, the [NFL game page](https://www.nfl.com/games/patriots-at-chiefs-2026-reg-15)
and nflverse agreed on New England 23, Kansas City 20. Checked the pregame
identifiers, team order, kickoff and scores across all 21 physical games
in the combined original and joint populations. These sources may share
upstream data. All grades remain provisional pending corrections. No
corresponding official NFL result rows since December 10 in the SQL snapshot.

Scores below use the original decisive probabilities and proportional
two-sided market probabilities. Lower scores are better. Release roles
remain NFL_REV2_CAL_SLATE_20261208 champion and NFL_W8_FULL_SLOPE_SLATE_20261208
challenger. Conditional moneylines and original restrictions remain intact.

| Role and segment | Wins / n | Brier | Market | Log loss | Market |
|---|---:|---:|---:|---:|---:|
| Champion moneyline A | 0/2 | .068284 | .046581 | .302770 | .243018 |
| Champion spread A | 0/4 | .275947 | .258252 | .745087 | .709654 |
| Champion total B+ | 2/4 | .250203 | .250009 | .693553 | .693166 |
| Challenger underdog spread | 7/10 | .241524 | .249030 | .676190 | .691205 |
| Challenger large underdog moneyline | 1/2 | .333803 | .354906 | .896974 | .964623 |

The separate first-available nfelo comparison now covers five decisive
observations. Rechecked archived commit, input digest, retrieval before
forecast, original prices and outcome arithmetic. Brier scores in model,
nfelo and market order were .068284/.031311/.046581 for two champion
moneylines, .235571/.250000/.250117 for two challenger spreads and
.639156/.642082/.693671 for one challenger moneyline. These observations
do not increase the original sample.

## Frozen joint trial and sensitivity

All 15 locked games had supported outcomes. Mixed mean log loss was
2.125851 versus 2.144866 paired, a difference of −.019014. Removing each
game once gave differences from −.020580 to −.000042. Omitting the one
tie virtually removes the advantage. This is a post-outcome sensitivity
check. No refitting, weight changes or selection used these outcomes.

| Refund event | Count | Mixed Brier | Paired Brier | Historical prior |
|---|---:|---:|---:|---:|
| Tie | 1/15 | .066365 | .066413 | .066375 |
| Integer spread push | 0/4 | .002586 | .002607 | .003581 |
| Integer total push | 0/5 | .000648 | .000647 | .000438 |

One trial week and two original week clusters cannot support reliable
uncertainty estimates. All segment comparisons are descriptive. No
multiplicity-adjusted inference or deployment decision. Preserve Weeks
16–18 for independent evaluation.

## Reproduction and handoff

December 22 from 05:03 UTC, evaluation checkout 1c3f89b141a2367a383e0f66af3eea3edea7163e.
Through 20261222T001608Z, 29 public runs and 28 distinct captures yielded
948 repeated game-market observations, one opposite-side spread and zero
same-contract pairs. Manual, shadow and derived forecasts excluded.
Keep the [training gaps](2026-12-21-phase6-training.md) and
[paired export request](../decisions/2026-12-18-nfl-phase6-paired-export.md)
open. Require authenticated original forecasts with training cutoffs,
feature availability, versioned prices, applicable rules and independent
rare-event evidence. No change to Phase 5, deployment, sizing or authority.

Private NFL_phase6_20261218/check-20261222T050325Z holds the timestamped
receipts and analysis scripts. The commands below use the private root,
data directory and pinned grade file. Fetching again creates a new receipt.
The offline evaluation reproduced the grade. Rechecked inventories and
replays with check.py, scheduled source identities with verify.py, the
fixed trial with marginals.py and original and nfelo scores with complete.py.

    python -m scripts.research.nfl_phase6_grades PRIVATE --fetch
    python check.py PRIVATE DATA OUTPUT
    python run.py DATA
    python verify.py OUTPUT OUTPUT GRADE
    python marginals.py DATA PRIVATE OUTPUT
    python complete.py DATA GRADE PREGAME_IDS
    python -m unittest scripts.research.test_nfl_phase6_training scripts.research.test_nfl_phase6_overlap scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6 tests.test_nfl_phase6_grades tests.test_nfl_phase9 tests.test_nfl_phase10

All 50 tests passed at e1f4ba6 with GAMBLING_DATA_DIR set. The first
main-checkout suite skipped two private tests. All 40 passed on rerun
with the data directory set.

| Private evidence | SHA-256 |
|---|---|
| Week 15 grade | cead53e07c8943ef7c72af0aecc20a0b38f3c18c710989387191939910c1e4f6 |
| Verified games | 9a745941de2e949f91bb1ff9e1d7b9356e980d02fdc01fd5160e14217556f3bc |
| Calibration and sensitivity | ec04cedf122f6d1b1258d29c6d05566922f2f639bff7a624fc47a02590f53d82 |
| Refund analysis | 8322890c9b49dbf17ee4e561c6af0c4df4cd8b858bf2c85b5c5d3fde952ccfd9 |

### Private reproduction scripts

Verify these files in check-20261222T050325Z before replay. Use a fresh
destination for new results and preserve the original receipts. The
overlap check extends only the archived run count and observation cutoff.

| Script | SHA-256 |
|---|---|
| check.py | 4f82c58ee90fa461cce5b536c908ddef278ddf25c91d5af8daee604d09b754df |
| comparison.py | 8b094cdc216ee56aa716f458a2b9103ab571624047903d7f9a111adef83bfff4 |
| complete.py | 89b86df2ada3d3848151b8744e3bffd50c43344e247d429fdd8fe63bd018b306 |
| fresh.py | 82a3432039fdcf8357d534eaad65e3bacaa7188eb85d1670c9cf23967fd78140 |
| marginals.py | 0a4abd60c0f1211d68d418d9632f16d99233f87b7058dbf4fdff1eb4d67c0f80 |
| overlap.py | 3bf75c682d81b1a126bb7b0d37d806b2c76a1717ffbb74e88361ce6dddd84b3c |
| refresh.py | adb59feb2139bc6fc489c3342d45ee501bea111ec241035cc81d22344ccb229c |
| run.py | 1b7235eee3eb923521edb18d7699eaa78e909dde1b9f65ae0f1b43dec6587ceb |
| verify.py | a873dc6194597c12efce0dfe2c6c098fc5a666466aadacf6200dba776c4982ae |
