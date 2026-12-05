# Model authority registry and migration controls

## Current repository evidence

The existing SQLite migration files `0004_model_registry.sql` and `0005_seed_model_registry.sql` register **18 historical releases**, map **29 legacy aliases**, and attribute the **10,173 archived score rows**. The `model_predictions` view deduplicates 858 shared NCAAFB component observations without altering the original `model_scores` rows. These are results documented in the current branch; a fresh automated audit is required when promoting to `main`.

**Do not assume all archived releases can score current games.** `PARTIAL` and `ARTIFACTS_MISSING` releases are historical evidence only until new validated adapters reproduce frozen outputs. NHL Day-0 research and archived challenger scores are not automatically production-authorized.

## Immutable identities

`event_id` → `quote_id` → `score_observation_id` → `release_id` → optional `recommendation_id` → `wager_id` → `transaction_id` → `settlement_id`.

Attribution records must retain both `original_prebet_release_id/tier/authorization` and any separately versioned `retrospective_release_id/tier`; never overwrite either when scoring versions change.

For each new model release document: sport, market, source artifact SHA256, data cutoff, feature values/time, fit/train/holdout boundary, probability calibration, tier policy, pricing source and time, EV and Kelly methodology, original authorization, frozen parity, and out-of-sample assessment.

## Source and audit commands

```bash
python -m gambling models list
python -m gambling models attribution
python -m gambling models verify
python -m gambling audit
python -m unittest discover -s tests -v
```

Track missing artifacts, exceptions, and any observed discrepancy under the corresponding sport document. A command in this document is a required verification step, not evidence that it has already passed.

## NFL research admission (draft Plan B)

The [prospective cohort protocol](research/nfl/PROSPECTIVE_COHORT.md) names frozen research comparison releases and a review gate for original pregame forecasts. The standalone admission code has no scoring or release-registration authority. A future validated candidate needs a distinct immutable release and the existing parity, documentation and promotion controls above; the currently recorded release registry is unchanged.


## NFL-B06 constrained projection V1 — December 4, 2026

Research candidate NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204
preserves frozen physical support and prior push/tie masses while jointly
projecting three decisive targets. All 974 archived games solve; seven targeted
tests pass locally. Mean losses improve over the old independent-calibration
output but still trail the market-only control. This is retrospective research,
with no refit, prospective games, release registration, original forecast
changes, allocation or promotion. See the [experiment review](research/nfl/2026-12-04-target-projection-review.md).


## NFL-B06 fixed projection across three branches — December 4, 2026

The unchanged V1 projection was evaluated on independent-calibration,
market-adjusted and market-only branches: 974 shared games, 2,922 branch/game
projections and 8,766 projected game/market outputs. All solve. Projected
market-adjusted log losses remain worse than projected market-only, and all
three paired difference intervals include zero. Ten targeted projection/pairing
tests pass locally. See [the full review](research/nfl/2026-12-04-projected-branches-review.md).
No original forecast, registry, tier, Kelly allocation, operational scoring or
actual cash P&L changed; promotion remains unsupported.


## NFL V1 loss attribution — December 4, 2026

The unchanged projection was rerun with a diagnostic callback. All prior
probability metrics reproduce within 1e-14 across 974 games. Push/no-push
prediction explains 99.86% of the independent spread log-loss improvement.
Conditional win/loss gains are small; stronger-model effects are mixed. Fifteen
targeted tests pass locally. See [the diagnostic](research/nfl/2026-12-04-loss-decomposition-review.md).
No original forecast, release, tier, allocation, operational scorer or actual
cash P&L changed. Next audit eligible integer-line push and moneyline tie
calibration before proposing any probability adjustment.


## NFL eligible push/tie audit — December 4, 2026

The unchanged three-branch probabilities were audited on 457 integer spreads,
410 integer totals and 974 moneylines. Half-point spread/total markets remain
separate zero-push controls. Observed rates are 24/457, 10/410 and 2/974.
Projected market-adjusted mean rates are 4.250%, 2.824% and 0.539%; all lie within
descriptive observed-rate intervals. Earlier-season frequency comparisons,
fixed reliability bins and proper-loss uncertainty are recorded in
[the audit](research/nfl/2026-12-04-push-calibration-review.md). Twenty-one tests
pass locally. This is descriptive research; no fitted calibrator, model
promotion, operational probability, tier, allocation or actual cash P&L change.


## NFL-B01/B13 archived provenance inventory — December 4, 2026

Four archived SQLite copies were inspected read-only and rehashed. Each has
19 quote/game candidates with both Champion/Challenger role labels across six
game keys; no candidate retains complete vectors for both original roles.
Newer Plan A source-admission and archive code were reviewed at pinned commit
800ecae3f22f3451da087fe7efc9576bb8c68dce. They do not supply an admitted internal
paired cohort. [Full review](research/nfl/2026-12-04-prospective-evidence-review.md)
records exact scope and gaps. Three new tests pass locally. No live shared-store
query, modeldata import, model change, performance result or cash-P&L change.
