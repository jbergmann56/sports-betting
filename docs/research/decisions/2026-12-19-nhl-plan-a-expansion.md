# NHL Plan A | December 19, 2026 | Eight additional finals

**Decision.** Retain all frozen authorities. No implementation, tier, price, sizing or role change. A1/A2 manual chronology and robustness remain complete. The dependence check, A3 matched forecast extension and A4 reference optimizer diagnostics below are complete for this cut. Certification and A5 remain open. This extends the [opening record](2026-12-19-nhl-plan-a-night.md) in draft #99.

## A3 | Expand the same forecasts and contracts

The [reduced fixture](../results/2026-12-19-nhl-plan-a-expansion-input.json) uses the [eight-final NHL scoreboard transcription](https://github.com/jbergmann56/sports-betting/blob/906b27242fde91d392e8b8a37bb4d38ff9dfe079/docs/research/decisions/2026-12-20-nhl-external-eight-finals.md) as of December 20 at 03:08 UTC, cross-checked against the NHL schedule feed at 04:34 UTC. The fixture repeats the source report's official snapshot hash. The raw response was unavailable for independent hashing. Join by slate date and unique ordered teams to the nine official IDs. Board times are eight minutes later than scheduled starts. The new run started at 15:47:44 UTC before the first scheduled game at 17:00 UTC. All four runs use strictly earlier history and matching releases. Manual quote observation times remain unverified. SJS at VAN has no outcome in this cut. No live scores used.

[Scores and data pins](../results/2026-12-19-nhl-plan-a-expansion.json) retain the 147 earlier observations from December 11–13 and append 56 scored rows from December 19 for 29 physical games. Each market uses one canonical side per game, away ML, away PL or Over. Push is a separate outcome. Means below are sums of squared errors across three states and natural log loss. Lower is better. Differences are relative to Day-0 on identical games.

| Market | Model | Brier | Log loss | Δ Brier | Δ log loss |
|---|---|---:|---:|---:|---:|
| ML | Day-0 | .447639 | .636674 | | |
| ML | Week 8 | .447575 | .636555 | −.000064 | −.000119 |
| PL | Day-0 | .442799 | .633763 | | |
| PL | Week 8 | .438129 | .629339 | −.004670 | −.004424 |
| OU | Day-0 | .553036 | .889214 | | |
| OU | Week 8 | .552931 | .842568 | −.000105 | −.046646 |
| OU | V15 | .533615 | .822332 | −.019421 | −.066883 |

The Week 8 ML lead was −.009621 / −.010258 through December 13. It nearly disappears. Appending each possible result separately for the pending half-lines and ML leaves Week 8 PL and V15 OU ahead on both scores. The ML ranking and Week 8 OU Brier direction depend on the result. Endpoints are sensitivity calculations only.

**Why the totals metrics change.** ANA at TOR landed on 7. Day-0 assigned .02096 to the push and V15 .14297. Excluding that game leaves a log-loss difference of −.000706. Excluding both pushes, while retaining original three-state probabilities, gives −.004650 Brier and +.013506 log loss over 27 games. Excluding the two 7.0 contracts gives −.004737 and +.001743. V15 Δ log loss by line is −.02724 at 5.5 (3 games), +.02908 at 6 (12), −.01835 at 6.5 (12) and −.99333 at 7 (2).

A separate likelihood decomposition scores whether a push occurred on every game, then scores the chosen side conditional on a decision by dividing its probability by 1 minus push probability. This removes the penalty for predicting a push on decided games. The identity below is exact to rounding.

| Model | Push vs decision loss, 29 | Conditional side loss, 27 | Combined per game |
|---|---:|---:|---:|
| Day-0 | .254215 | .682036 | .889214 |
| Week 8 | .199874 | .690301 | .842568 |
| V15 | .201646 | .666662 | .822332 |

Combined loss equals column two plus 27/29 times column three. About 79% of V15's gain comes from push status. The remaining advantage on conditional direction merits prospective replication. Week 8 has worse conditional direction than Day-0. No retrospective recalibration.

All estimates are exploratory. The JSON includes forecast vs observed frequencies, date exclusions and 10,000 paired whole-date resamples with game weights, seed 20261219. Four dates cannot establish season persistence or support multiplicity-adjusted selection. The nominal V15 Δ Brier interval is [−.04134, −.00513] and the log-loss interval is [−.27632, +.00013].

## External comparisons and strength weighting

Publisher projections were preserved in [12d5c86](https://github.com/jbergmann56/sports-betting/tree/12d5c8661edc844d51e94488046bdea213ad7edd/docs/research/reproduction/nhl-2026-12-04) before first puck. These are observed forecasts. Publisher binary identities remain unverified. Binary home-win Brier here is half the two-outcome summed Brier above. No price or source-model inference.

| Predictor | Binary Brier, 8 | Log loss, 8 | Total goal MAE, 7 |
|---|---:|---:|---:|
| MomentumNHL | .224921 | .641864 | 1.39286 |
| PuckCast | .242283 | .676257 | 1.61429 |
| Day-0 | .243304 | .677489 | — |
| Week 8 | .255815 | .703984 | — |
| V15 | — | — | 1.28246 |

STL at WSH lacks a PuckCast score projection and is excluded for all three goal forecasts. A score projection does not identify puck-line or totals probabilities.

Replayed all 575 pregame rating pairs from a prior weight of five games with previous-date updates only. Prior ratings are centered. Maximum absolute discrepancy was below 1e−12. The 566 completed games through December 18 feed the chronological replay. On 242 completed games from November 17 through December 19, compare the home minus away strength component alone to goal margin, with no fitted home intercept. MAE was 2.10009 current, 2.09790 prior, 2.10793 with 14-day decay, 2.09954 with 28-day decay and 2.09200 with an equal blend of current and prior. The five-week paired 95% interval for blend minus current is [−.02875, +.01752].

All 30 frozen V15 goal means reproduced exactly. Changing only the two SRS features with all other features fixed gave a best exploratory 14-day Δ Brier / log loss of about −.00015 / −.00015. Every date-bootstrap interval for these perturbations spans zero. No weights were fitted or selected.

## A1/A2 | Grand Salami

Linked all 581 game IDs to 78 manual dates. Dates, game counts and final total goals reconcile throughout. Only 66 Day-0 line sums agree with the manual source. Raw totals are complete on 73 dates and agree on 64. Zero dates pass the [paired price protocol](../plans/2026-12-04-nhl-grand-salami-paired-cohort.md).

Kept the 2024–25 performance holdout separate. On the remaining 539 games across 73 dates, define each error as goals minus the V13 Day-0 structural forecast. Divide the sum of squared daily sums of errors by the sum of individual squared errors. The ratio is 1.0130, with a nominal 95% interval of [0.7754, 1.3141] resampling 32 ISO weeks. Season-end 2021/22/23 ratios are .8885, 1.0686 and .5345 from 13, 55 and 5 dates. A ratio of one corresponds to zero net cross-product. Shared bias and offsets between positive and negative associations limit interpretation. These retrospective errors cannot establish V15 independence or justify a variance adjustment.

On the three complete December slates, actual totals were 25, 76 and 24. Independent Poisson V15 summed means scored .408249 / .601117 versus .412632 / .605340 for Poisson centered on the sum of posted game lines. V15 won one of three dates. Both methods grade against the same recorded GS total on each date. December 19 remains ungraded. Same-book direct and constituent quotes observed within five minutes before the first game remain necessary for priced comparisons.

## A4 and A5 | Recovery disposition

The [previously identified V15 reference implementation](2026-12-06-nhl-adjusted-kelly-method-recovery.md) passed seven synthetic net-return cases including single, push, duplicate, losing, independent, opposing and unequal pairs. It rejected six missing or malformed inputs. Duplicate exposure reproduced the single optimum in aggregate. The largest concavity-based bound on the remaining log-growth gap was below 0.000002. We checked row and column permutation for the unequal pair. These are numerical checks only. The original approved solver, approval evidence and a historical non-null reference portfolio remain unverified. Joint posterior uncertainty, game dependence and chronological growth and drawdown still require validation.

Six retrieved registry files reduce to two distinct totals definitions. V4 has four rows and V13 has three. The later structural segmentation study and evidence report also lack the unchanged v0.1 export. No substitution, holdout selection, new tier or return claim. Resume only with exact registry provenance and eligible market data, then run the locked chronology, clustered and multiple-comparison controls.

## Verification and next evidence

Run the [analysis](../../../scripts/research/nhl_plan_a_dec19_expansion.py) from the private directory containing the seven input files named in the output pins. It checks SHA-256 before model deserialization and before evaluating the reviewed historical solver. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and joblib 1.5.3. Two runs with OPENBLAS_NUM_THREADS=1 produced byte-identical output. [Reduced replay tests](../../../scripts/research/test_nhl_plan_a_dec19_expansion.py) use only repository data.

```sh
# From the repository
python -m unittest discover -s scripts/research -p 'test_nhl*.py' -q
python -m unittest discover -s tests -p 'test_nhl*.py' -q
# With REPO set to the absolute checkout, from the private input directory
OPENBLAS_NUM_THREADS=1 python "$REPO/scripts/research/nhl_plan_a_dec19_expansion.py" > replay.json
cmp replay.json "$REPO/docs/research/results/2026-12-19-nhl-plan-a-expansion.json"
```

Nine research tests and 243 NHL repository tests passed. The full repository suite was still running at this checkpoint.

| Artifact | SHA-256 |
|---|---|
| Analysis | 50817a601525756a504d624b8d9d9c552c8bacf3ee57f5dff8d519b8fd58ae01 |
| Tests | cd0bc900597ae9ddcc18ba130ec65ed4bcebd349d5e8b1048bc198f725786538 |
| Reduced fixture | 364e6f4af3cc93b5b4b0ad77307df0582df4308fa241f3c6820e02e10d06deb2 |
| Output | 0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580 |
| External ML | 967a13e65d76f146ba1dec79ae3ae4786ea36615129afde09357279faf7177b2 |
| External projections | 024e021a5c133223764ec15613d5937d3f518cb15845dac649d3bdfc11600676 |
| Later V4 | 5fbca3a6d8a2a91469a684ed2e73e18f46433c7e3549a78036ba39026477b4b9 |
| Later V13 | c549605d8c6f3c3bfccd103ae72572eeeef8c87c7da42472f00381845ca24b24 |

Next verify official final 2026020575, append its seven frozen observations in a new version, complete the December 19 GS comparison and repeat on independent dates. Prioritize prospective push calibration at 6 and 7 with separate conditional-side scores. No parameter changes proposed.
