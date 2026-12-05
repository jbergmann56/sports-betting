# NFL — model and bet-sheet authority

**Archived source:** `legacy_models/nfl/`  
**Working scope:** NFL calibrated champion/segments and challengers  
**Current certification:** historical reference only for any newly generalized adapter. No new production `gambling/models/nfl/` adapter is certified by this reorganization.

## Required model audit

Audit original spread, moneyline and totals regime mapping, calibration, REV2-CAL replay, source feature timing and wager eligibility.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Plan A and Plan B — November 29, 2026

[Plan B — NFL Model Research and Calibration](../research/nfl/PLAN_B.md) is the separate research workstream. Its [source index](../research/nfl/SOURCE_INDEX.json) pins the existing NFL adapter, operational-checkpoint and shared-modeldata branches and records which external research objects remain unimported. These are pointers to open workstreams, not assertions that their code is merged into this branch.

Plan A continues operational scoring and bet-sheet delivery under its recorded release authority. A validated Plan B improvement receives a new versioned release before separately approved integration. This registration changes no model probability, tier, Kelly allocation, frozen prediction or actual cash P&L.

Priority 1 now has a [research admission protocol](../research/nfl/PROSPECTIVE_COHORT.md) and [evidence inventory](../research/nfl/2026-12-03-cohort-inventory.json) on the draft branch. These do not certify a current paired cohort or operational scorer.


## Plan B priority 1 follow-up — December 4, 2026

A research-only modeldata manifest preflight now checks the proposed immutable
export's identity, release, hash, probability, outcome-link and chronology
contract. It does not admit a real cohort or change Plan A. NFL-B01 remains
pending until the export and independent source evidence are reconciled.

    
The preflight also rejects cross-manifest identity mismatches, missing explicit
source/feature verification, and outcome evidence observed before kickoff.


## Plan B priority 7 source boundary — December 4, 2026

The legacy REV1 joint-Kelly reference is evidence of a positional input
boundary, not a corrected or authoritative optimizer. The exact recovered
checkpoint source remains external and unavailable. The research guard and
original results remain unchanged.


## Plan B priority 10 follow-up — December 4, 2026

A research-only nfelo boundary now validates source hashes, publication
chronology, quote fields, duplicate IDs, and paired internal forecast identity.
No nfelo export or performance result is present; NFL-B10 remains pending.


## Plan B priority 2 follow-up — December 4, 2026

A research-only calibration boundary now validates release identity,
probability coherence, source hashes, training/feature cutoffs, outcome
chronology, and duplicate observations. No calibration result or probability
change is present; NFL-B02 remains Partial.


## Plan B priority 3 follow-up — December 4, 2026

A research-only integer-spread push boundary now rejects half-point lines,
unverified push evidence, invalid hashes, unregistered releases, duplicate
observations, and look-ahead chronology. No push calibration result is present;
NFL-B03 remains a Promising candidate only.


## Plan B priority 4 follow-up — December 4, 2026

A research-only integer-total push boundary now rejects half-point totals,
unverified push evidence, invalid hashes, unregistered releases, duplicate
observations, and look-ahead chronology. No push calibration result is present;
NFL-B04 remains Unresolved.


## NFL-B06 constrained projection V1 — December 4, 2026

Research candidate NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204
preserves frozen physical support and prior push/tie masses while jointly
projecting three decisive targets. All 974 archived games solve; seven targeted
tests pass locally. Mean losses improve over the old independent-calibration
output but still trail the market-only control. This is retrospective research,
with no refit, prospective games, release registration, original forecast
changes, allocation or promotion. See the [experiment review](../research/nfl/2026-12-04-target-projection-review.md).


## NFL-B06 fixed projection across three branches — December 4, 2026

The unchanged V1 projection was evaluated on independent-calibration,
market-adjusted and market-only branches: 974 shared games, 2,922 branch/game
projections and 8,766 projected game/market outputs. All solve. Projected
market-adjusted log losses remain worse than projected market-only, and all
three paired difference intervals include zero. Ten targeted projection/pairing
tests pass locally. See [the full review](../research/nfl/2026-12-04-projected-branches-review.md).
No original forecast, registry, tier, Kelly allocation, operational scoring or
actual cash P&L changed; promotion remains unsupported.


## NFL V1 loss attribution — December 4, 2026

The unchanged projection was rerun with a diagnostic callback. All prior
probability metrics reproduce within 1e-14 across 974 games. Push/no-push
prediction explains 99.86% of the independent spread log-loss improvement.
Conditional win/loss gains are small; stronger-model effects are mixed. Fifteen
targeted tests pass locally. See [the diagnostic](../research/nfl/2026-12-04-loss-decomposition-review.md).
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
[the audit](../research/nfl/2026-12-04-push-calibration-review.md). Twenty-one tests
pass locally. This is descriptive research; no fitted calibrator, model
promotion, operational probability, tier, allocation or actual cash P&L change.


## NFL-B01/B13 archived provenance inventory — December 4, 2026

Four archived SQLite copies were inspected read-only and rehashed. Each has
19 quote/game candidates with both Champion/Challenger role labels across six
game keys; no candidate retains complete vectors for both original roles.
Newer Plan A source-admission and archive code were reviewed at pinned commit
800ecae3f22f3451da087fe7efc9576bb8c68dce. They do not supply an admitted internal
paired cohort. [Full review](../research/nfl/2026-12-04-prospective-evidence-review.md)
records exact scope and gaps. Three new tests pass locally. No live shared-store
query, modeldata import, model change, performance result or cash-P&L change.


## Plan B B07 recovered optimizer and research candidate — December 4, 2026

The exact CP47 optimizer/audit archive is recovered and verified. Both identity
defects reproduce despite seven passing original tests. A separate keyed
research optimizer passes eleven mathematical regressions and preserves the
correctly aligned objective. See the [full review](../research/nfl/2026-12-04-kelly-defect-review.md).
This does not patch the frozen optimizer or authorize Adjusted Kelly. Physical
scenario/exposure integration, predictive calibration and independent validation
remain required. No release, probability, tier, real allocation or Plan A change.


## Plan B physical scenarios and dependence — December 4, 2026

The research-only physical score/contract/exposure adapter passes thirteen
integration/scoring cases. The unchanged projected branches were audited over
974 games: 2,922 branch/game and 8,766 pair comparisons. Marginal scores are
preserved. Spread/ML dependence improves market-branch joint scores; tiny joint
probabilities cause total-pair tail failures. See the
[full analysis](../research/nfl/2026-12-04-scenario-dependence-review.md).
No live exposure, sizing, model refit, authority or operational change. B06/B09
remain pending overall; prior-support versus projection tail attribution is next.
