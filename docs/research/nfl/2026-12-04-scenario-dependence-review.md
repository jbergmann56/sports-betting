# NFL B06/B07/B09 — physical scenarios and same-game dependence

Recorded December 4, 2026 (America/Chicago). Starting commit:
8d057cca825134c334cbba983816393f4d6416e4, research/nfl-plan-b-20261129, PR #28.

## Result and decision

Physical-score scenarios now connect contract settlement and explicitly supplied
research exposure to the keyed Kelly candidate. Thirteen integration/scoring
tests pass. The same adapter was applied to all 974 archived games across three
unchanged projected branches, producing 2,922 branch/game cases and 8,766 pair
evaluations. This is retrospective model analysis, not just synthetic testing.

For market-adjusted spread/moneyline, physical dependence improves joint log
loss by 0.322588 versus the product of the same marginal probabilities, with
exploratory 95% interval [-0.354964, -0.286090]. The improvement appears in all
six seasons. Spread/total instead worsens by 0.148796, interval
[0.062772, 0.244196], with nine very-low-probability observations accounting for
essentially the entire penalty. Moneyline/total does not demonstrate improvement.

Decision: keep the joint distribution and optimizer research only. Physical
coherence and a working optimizer are insufficient for validated portfolio
sizing. Next diagnose whether the zero/tiny probabilities originate in the
empirical support, target projection, or both, before defining any tail repair.
No forecasts were refitted, new stakes calculated or original records changed.

## Objective and hypotheses

1. Can physical home/away score states generate consistent spread, moneyline,
   total and existing-exposure returns without positional ambiguity?
2. Holding every single-market probability fixed, how does the physical joint
   distribution score compared with assuming independent market settlements?
3. Do joint-scoring results persist across seasons and numerical probability
   floors, and how much do rare-event probabilities contribute?

The comparison tests same-game dependence, not new marginal predictive alpha.
A product distribution can preserve every individual probability while putting
mass on impossible combinations: for example, a home favorite cannot cover its
negative spread and lose the moneyline in the same physical game.

## Data, model identity and exclusions

Use the four immutable source objects already pinned by
research/nfl/evaluate_target_projection.py:
- nfl_calibration_v2.py;
- results/WALK_FORWARD_ALL_CONTRACTS.csv;
- results/OUTER_FITS.json;
- results/PREGAME_FEATURES.csv.

All four SHA256 values are verified before and after execution and recorded in
2026-12-04-scenario-dependence-results.json. The 70,718-row ledger SHA256 remains
0c2d933eaf4755aba772460373e0aaf079aa24893f3b0b1c06a7f65cc5c042a9.
Reference marginal metrics are the nine projected branch/market results in
2026-12-04-projected-branches-results.json at the starting commit; reference
coverage and uniqueness are checked.

Population: 974 identical regular-season archived test games from 2020–2025,
with 151/165/163/166/165/164 games by season. Preserve the original expanding-
season fits, training populations, bandwidths and prior-season tie estimates.
Branches are NFL_CALIBRATION_V2, NFL_MARKET_ADJUSTED_V1 and NFL_MARKET_ONLY_V1,
all passed through the unchanged
NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204 transformation.

Only the exact archived Home spread, Home moneyline and Over total contracts
are used in the historical comparison. Prices, sides and lines are preserved
and matched. Opposite-side settlement is covered in integration fixtures;
historical opposite-side prices are not invented. Exclude other model
families, 2026 observations, additional markets and any account data.

No new point-in-time feature availability or bookmaker receipt is authenticated.
Historical lines may be closing and features may have been revised. The seasons
were already inspected in earlier research. These are not untouched holdouts
for choosing a new projection or tail-calibration method.

## Physical scenario and exposure integration

research/nfl/physical_scenarios.py implements
NFL_PHYSICAL_SCORE_SCENARIOS_V1_RESEARCH_20261204.

Inputs are game-keyed lists of (home score, away score, probability), explicit
contract definitions, selected candidate IDs and explicit existing positions.
Repeated physical score pairs are pooled with their probability mass; empirical
mirroring is not counted as additional independent games. Scenario IDs hash
the run identity and sorted physical outcomes. A separate scenario-set hash
records probability support, contract definitions, selection and positions.

Settlement is derived from that same score pair for every contract:
moneyline uses margin, spread uses side-specific margin plus line, total uses
total minus line with Over/Under direction. Wins receive the original American-
odds net payout, losses -1 and refunds zero. Exposure is the sum of each
explicit position's fraction times its own contract return in the same state,
including contracts not selected for new consideration.

The adapter rejects invalid physical scores/mass, duplicate identities,
unsupported lines/sides, unknown exposure contracts and insolvent existing
states. None means unknown exposure; an empty list explicitly requests a
zero-exposure experiment. Multiple games require an explicit independence
assumption and have a state-count limit. That option implements an assumption;
it does not validate cross-game independence.

The adapter's output feeds the existing keyed optimizer in synthetic fixtures.
Tests cover one-game refunded analytical optimum with existing exposure,
two-game exact symmetric optimum, both sides/all three markets, an unselected
exposure contract, permutation invariance, repeated-score pooling and failure
cases. Identity hashes provide reproducibility, not source authentication.

The historical dependence audit uses explicit empty exposure and does not call
the optimizer. Zero exposure there is a diagnostic assumption, not observed
account holdings. No actual-position adapter or account DB query was performed.

## Joint scoring method

For each physical distribution, build a 3x3 settlement table for each pair:
Spread/Moneyline, Spread/Total and Moneyline/Total. Cells are win/push/loss
combinations, with refund rules preserved.

Compare the physical table with the outer product of its own row/column
marginals. Both forecasts therefore have exactly the same single-market
probabilities. Grade the observed archived settlement pair using joint log loss
and nine-category Brier score. Negative differences favor the physical table.

Also record model-implied net-return correlation, total variation from the
independence table, and product mass on impossible spread/moneyline combinations.
The latter uses all possible integer-margin sign regions, not an arbitrary
bounded score grid.

Primary log scores use the prior numerical floor of 1e-9. All games remain in
the score; zero/tiny probabilities are not dropped. Additional 1e-6 and 1e-12
floors are sensitivity diagnostics, not fitted probabilities or adopted repairs.

Intervals use 2,000 paired bootstrap draws of the same 65 season/week blocks,
seed 20261204. They are exploratory, not multiplicity-adjusted, and exclude
model fitting/selection uncertainty.

## Quantitative results

Every row below contains 974 games. Delta is physical joint minus independent.
Brier columns use nine joint categories.

| Branch | Market pair | Mean log-loss delta | Exploratory 95% interval | Brier delta | Floor-affected rows |
|---|---|---:|---|---:|---:|
| calibration | Moneyline / Total | 0.026261 | [-0.005047, 0.069384] | 0.000788 | 2 |
| calibration | Spread / Moneyline | 0.352783 | [0.082934, 0.677838] | -0.082997 | 34 |
| calibration | Spread / Total | 0.135314 | [0.052773, 0.227786] | 0.000588 | 8 |
| market | Moneyline / Total | 0.040577 | [-0.004009, 0.096038] | -0.000097 | 3 |
| market | Spread / Moneyline | -0.322588 | [-0.354964, -0.286090] | -0.104647 | 0 |
| market | Spread / Total | 0.148796 | [0.062772, 0.244196] | 0.000988 | 9 |
| market_only | Moneyline / Total | 0.040519 | [-0.004031, 0.096147] | -0.000157 | 3 |
| market_only | Spread / Moneyline | -0.325358 | [-0.357355, -0.290407] | -0.104879 | 0 |
| market_only | Spread / Total | 0.149374 | [0.064018, 0.245871] | 0.001138 | 9 |

The adapter preserves marginal probabilities within 2.23e-16 and reproduces all
nine prior single-market log-loss means within 1.12e-16. Across the 2,922 cases,
the pooled physical support has 339–894 states. Physical spread/moneyline
distributions put zero mass on the logically impossible regions.

Market-adjusted spread/moneyline has mean modeled return correlation 0.711632.
Its independence comparator assigns an average 18.2241% probability to impossible
spread/moneyline combinations; market-only assigns 18.2475%, independent
calibration 21.9055%. These are model-implied masses, not observed frequencies.

Market-adjusted spread/moneyline improves joint log loss in every test season,
with seasonal differences ranging from -0.376652 to -0.256641. Its result is
unchanged across the three numerical floors because no scored row is floored.
Market-only has a similar, slightly larger mean gain. This is evidence that
same-game dependence matters here, not evidence of a new market-adjusted edge.

## Rare-event diagnosis and sensitivity

The stronger branches reveal a joint-tail weakness that marginal scores missed.

| Branch/pair | Floor rows | Zero-probability observations | Contribution from non-floor rows | Contribution from floor rows | Full mean delta |
|---|---:|---:|---:|---:|---:|
| calibration Spread/ML | 34 | 1 | -0.322156 | +0.674939 | +0.352783 |
| market Spread/Total | 9 | 4 | -0.000909 | +0.149705 | +0.148796 |
| market ML/Total | 3 | 2 | -0.004754 | +0.045331 | +0.040577 |
| market_only Spread/Total | 9 | 5 | -0.000341 | +0.149715 | +0.149374 |

Contributions are divided by all 974 games and add to the full difference.
Post-outcome strata are diagnostic only; do not use them to exclude games or
construct a selection policy.

For calibration Spread/ML, log-loss deltas at floors 1e-6/1e-9/1e-12 are
+0.111650/+0.352783/+0.593916. For market Spread/Total they are
+0.084966/+0.148796/+0.212625. Signs persist, while magnitude depends materially
on the treatment of tiny probabilities. Raw zero probabilities imply infinite
unclipped log loss; the finite values are explicitly clipped scores.

Calibration Spread/ML improves bounded Brier score while worsening log loss:
rare severe overconfidence can be hidden by an average bounded score. Nearly
zero average return correlation for the total pairings also does not rule out
important joint-tail errors. The current audit identifies the probability/loss
failure; it has not attributed each zero to the prior support versus projection.
That is the next concrete model investigation.

## Verification and reproducibility

Local runtime: Python 3.12.16, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0.
Thirteen new integration/scoring tests pass. The tail-diagnostic extension
reproduces every primary mean difference exactly. Four source hashes match
before/after. All nine reference marginal means reproduce.

Run from the repository with the checksum-pinned private source root available:

    OPENBLAS_NUM_THREADS=1 python -m unittest discover -s research/nfl/tests -p test_physical_scenarios.py -v
    OPENBLAS_NUM_THREADS=1 python -m research.nfl.evaluate_scenario_dependence /path/to/NFL_CALIBRATION_RESEARCH_20261122 docs/research/nfl/2026-12-04-projected-branches-results.json /new/path/results.json

The existing research CI discovery includes these tests. Current-head checks
cover repository regression, frozen history and the combined scientific suite.
Private source data and game-level results are not committed; the JSON receipt
contains aggregate metrics, season stability and exact source identities.

## Full current plan

Original planning labels are preserved; completed substeps are explicit.

| ID | Workstream | Planning status | Current progress / next requirement |
|---|---|---|---|
| B01 | Prospective Champion/Challenger comparison | Pending | Current private snapshot and original receipts required |
| B02 | Market/segment calibration | Partial | Marginals reproduced; joint-tail calibration weakness now identified |
| B03 | Integer-spread pushes | Promising candidate | Descriptive 24/457 audit; replacement unvalidated |
| B04 | Integer-total pushes | Unresolved | Descriptive 10/410 audit; independent validation needed |
| B05 | Moneyline ties | Unresolved | Two ties / 974; independent calibration unsupported |
| B06 | Joint score/outcome distribution | Pending | Physical integration and dependence audit complete; trace joint tails next |
| B07 | Adjusted Kelly correction | Identified | Keyed candidate and physical integration tested; application adoption pending |
| B08 | Probability uncertainty/Kelly adjustment | Pending | Validated joint posterior uncertainty required |
| B09 | Same-game/cross-game exposure | Pending | Same-game retrospective audit complete; real exposure and cross-game validation outstanding |
| B10 | Comparative nfelo performance | Pending | Paired predictive benchmark outstanding |
| B11 | Features/alternative models | Ongoing | Independent validation design before further historical tuning |
| B12 | Tier/segment profitability | Pending | Archive recovered; independent validation before threshold changes |
| B13 | Walk-forward/prospective validation | Pending | Retrospective reconstruction complete; prospective evidence blocked |
| B14 | Promotion evaluation | Pending | Joint-tail failures and missing prospective evidence prevent recommendation |

## Next step and authority

Trace the scored zero/near-zero joint probabilities to immutable prior support
and V1 projection constraints without changing outputs. Then specify any tail-
support candidate and fitting/validation boundary in advance; do not choose a
smoothing constant by optimizing these already inspected outcomes.

B01/B13 still require the existing private current modeldata snapshot and
original quote/feature evidence. B08 and cross-game dependence remain separate
unresolved inputs. No source migration, probability refit, tier, release registry,
actual allocation, operational scorer, actual cash P&L or promotion changed.
