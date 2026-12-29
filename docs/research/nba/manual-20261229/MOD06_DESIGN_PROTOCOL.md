**Current resolution — 12/29/2026, 07:00:24 Central:** the executor recovered after the recorded interruption. Exact GitHub bytes were copied and hash-verified before execution; all four bounded repeat outputs matched prior authorities. Byte-exact post-publication repeat is now **VERIFIED**, with no new games/control credit. Earlier failed-to-return probes remain historical, not retroactive passes. [Recovery evidence](https://github.com/jbergmann56/sports-betting/blob/1b5425df67469fb6600b05f3ddb0ebd2d83cbb7b/docs/research/nba/manual-20261229/EXACT_BYTE_RECOVERY_REVIEW.md).

# MOD-06 development-only threshold research design

**Specification and engineering substep only. Empirical MOD-06 remains Pending.** This manual follow-up comes after the [night20261228 close](https://github.com/jbergmann56/sports-betting/blob/1f11f18b12adb00a0d2583f70d52afbdc71177f3/docs/research/nba/night-20261228/CLOSE_0600.md). It creates no scheduled-slot or game credit. The [pre-analysis plan](MOD06_DESIGN_PLAN.md) preceded implementation. No optimizer was implemented or run.

## Objective and baseline

Check whether a proposed threshold experiment separates fitting, development selection and final evaluation. The frozen **EV > 0** rule is the baseline. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030, R3 NBA_AUTHORITATIVE_R3_20261029 and V3 NBA_V3_FULL_MARKET_20261122 remain fixed and separate. A threshold chosen after examining returns is a selected strategy requiring independent evaluation; it does not become an original frozen-model rule.

The existing [paper study](../manual-20261228/PAPER_RETURN_REVIEW.md) used 89 December 15–27 games, 1,096 matched market rows and 42 positive-EV qualifiers. Six separate portfolios contained 4–14 contracts; all day-bootstrap intervals included zero. Broad V3 moneyline and totals had no qualifiers, so they do not have zero-return empirical samples. These are prior findings, not new calculations or cash results.

## Evidence required before an actual search

1. Original source bytes and release/parameter identity; executed training and selection chronology; per-game out-of-fold or nested development forecasts. Full-fit calibration-ledger predictions cannot substitute.
2. Authenticated pregame prices, lines, sides and as-of records; physical game identities; win/push/loss probability basis; settlement rules and exclusions. References and PASS flags alone do not authenticate a source.
3. Complete declared development coverage, including unpriced games. Group markets, sides and repeated captures by physical game.
4. A finite grid, objective and tie rule locked before selection-outcome access for this experiment. A retrospective lock cannot become original pregame evidence.
5. Independent evaluation membership and a locked rule. Reserved 2024/25 data cannot train or select. The existing December 29–January 25 prospective window remains fixed EV > 0 research and cannot be repurposed by this design for selection or evaluation of a new threshold.

Prior [coverage evidence](../manual-20261228/NESTED_POPULATION_REVIEW.md) shows 2,498/6,276 development games priced (39.80%) and 356/1,321 reserved games (26.95%), with no priced 2023/24 games. Matching candidate nested counts of 1,523 spread and 1,502 under observations is not recovery of original nested predictions. Those records were not rescanned.

No new trusted-time requirement or arbitrary minimum sample size is introduced. Structural validity cannot overcome missing authentication.

## Design of a future eligible experiment

Declare fit, development-selection and final-evaluation memberships using canonical date/away/home keys. Require disjoint game keys and strictly increasing date boundaries. Verify actual fold-level disjointness against original execution records before searching. Self-declared population labels are not proof of membership.

Freeze a finite nonnegative EV grid including zero. The synthetic grid [0, .01, .02] is illustrative only, not an approved search grid or recommendation. Strict EV > threshold preserves the zero-threshold baseline. The proposed fixed objective is development OOF paper ROI at hypothetical $100 risk per contract. Pushes return risk and net zero but remain in the risk denominator. Keep release, probability basis and market portfolios separate.

Use the lowest threshold to break ties. No selected contracts means unavailable ROI, not zero ROI or a winner. A future optimizer must preserve every candidate result, the zero-rule comparison, sample sizes, coverage and selection effects. Nested or outer evaluation must isolate threshold selection. Bootstrapping a selected rule does not by itself correct data snooping.

Final evaluation uses only the prelocked rule and original inclusion/settlement rules. Report eligible paired comparisons, date/season coverage, probability calibration, whole-date/week uncertainty and stability. Broad V3 probabilities conditional on decisive outcomes require push handling distinct from structural home-win probabilities. No current fitting, optimization, calibration refit, stake change or promotion is authorized here.

## Implementation boundaries

The [validator](../../../../scripts/research/nba_threshold_design_contract.py) checks a strict JSON design schema, exact frozen releases, finite unique ordered grid with zero, canonical game keys, disjoint chronological phases, development-only fit/selection, exclusion of the protected window, fixed policy and nonempty evidence-reference fields. It rejects extra outcomes, caller PASS flags and eligibility claims.

Required fields: schema, releases, threshold_grid, policy, games, phases and evidence_references. Evidence-reference roles are original_execution, oof_predictions, quote_provenance and selection_lock.

**The references are unresolved strings.** The validator does not authenticate bytes, inspect actual fitting or selection clocks, prove fold-level OOF membership, check quote availability, or create an actual immutable selection lock. It cannot replace upstream authentication or the existing admission flow.

A passing result always reports:

- DESIGN_STRUCTURALLY_VALID_NOT_AUTHENTICATED
- actual_threshold_search_eligible = False
- source_authentication_performed = False
- original_execution_verified = False
- thresholds_selected = 0

## Validation and reproduction

The final changed source passed **33 synthetic groups: one structurally valid but unauthenticated design and 32 rejection cases**. Three fictional keys occupy one fit, one selection and one evaluation phase; none are NBA observations.

Cases cover releases, grid values, schemas, overlapping phases, reserved/prospective use, chronology, duplicates, objectives, tie rules, push denominators, portfolio pooling, full-fit substitution, forged flags and outcomes. No previously completed suite ran.

    python scripts/research/nba_threshold_design_contract.py --controls

Code commit: faf3b9248613ed3e7bae455ec0a9887be9ae230d. A repeat using a GitHub-derived cache matched the complete parsed result. That cache contained one additional trailing LF; a byte-exact GitHub-file repeat is unverified. GitHub-byte SHA256: 0fbaaf82efcf0884d5dcaf8ceccdb5922819b6196e798b070aff198498ce95bb; executed-cache SHA256: 54adeedc4836592a9917057f4b53dad64762e221eef34e0f0de451cd7a7c270a. The repeat is reproducibility, not 33 more groups. See [results](MOD06_DESIGN_RESULTS.json) at 1734ba08c07bddf5c406310a44a2558f5b00d759.

## Decision and next task

The design substep is complete. **MOD-06 remains Pending:** no authenticated development OOF/priced cohort was admitted and no threshold comparison ran. Actual evidence remains 158 unique retrospective captures (65 + 89 + 4, unpooled), 2,632 historical pairs separately, and zero certified untouched pairs. No new error, calibration, return, ROI or cash metric is available from this iteration.

The next MOD-06 implementation step requires verified original OOF schemas/bytes and pregame quote evidence before an adapter or optimizer. Do not substitute the full-fit ledger, retest unchanged fixtures, or optimize reviewed cohorts. MOD-01 original execution and genuine prospective admission remain first priority. Frozen R3/R4/V3, Plan A, registry, runtime, capture, tiers and sizing remain unchanged.


## Source-byte correction after executor disconnection

[Verified correction](https://github.com/jbergmann56/sports-betting/blob/13168c651905536baddad6f3c0e4c22a36a9c9e5/docs/research/nba/manual-20261229/SOURCE_BYTE_TRANSPORT_CORRECTION.md) distinguishes exact GitHub bytes from the executed cache's one extra trailing LF. Completed result objects are unchanged; byte-exact execution remains unverified. The executor subsequently reported offline, and a brief connection probe yielded no result. No post-disconnection local analysis or retry pass is claimed. On recovery restore exact fetched bytes/hash and repeat only these newly affected checks, justified by this byte-identity finding. Do not rerun old cohorts or count tests/games again.


## Dated recovery resolution

The recovery above closes REC-01 only. Original fit/selection/nested/availability and actual prospective gates remain open; all39formalstatuses and sample counts are unchanged. The old newline-cache checksums/blocked attempts remain evidence of what happened then. No programmatic goal stop was issued; external recovery restored meaningful work. Do not repeat the now verified bounded checks without another changed input or new failure.
