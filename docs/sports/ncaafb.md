# NCAAFB — model and bet-sheet authority

**Archived source:** `legacy_models/ncaafb/authority.json; legacy_models/ncaafb/score_both.py`  
**Working scope:** NCAAFB point-in-time SRS and market-specific authority  
**Current certification:** historical reference only for any newly generalized adapter. No new production `gambling/models/ncaafb/` adapter is certified by this reorganization.

## Required model audit

Reconstruct and freeze release versions, check past-season SRS, ML underdog segmentation, spread restrictions, OU blockers and missing week-one inputs.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Separate statistical research workstream

[Plan B](../research/ncaafb/PLAN_B.md) contains seasonal/postseason segmentation, spread, moneyline, totals, validation and new portfolio methodology research, including B8 comprehensive probability coverage with betting eligibility represented separately. Conference championship evaluation is first. These investigations do not block betsheet development or change frozen model authority. Recovery of the original optimizer remains an operational source-recovery task, separate from B6.

The first read-only probability/eligibility audit shows that the verified Week 12 archive restricts saved estimates to strategy-gated subsets. A separate Week 13 replay has broad Shadow V3 coverage, while a read-only Continuous V1 formula extension scores worse than a simple 50% baseline outside its gate. Quote timestamps remain unknown, features are reconstructed, and Shadow freeze CSVs are missing from Git; the [audit](../research/ncaafb/PROBABILITY_ELIGIBILITY_AUDIT_20261203.md) records both cohorts and limits. The same replay provides only one overlapping spread side across Champion V2, Continuous V1 and Shadow V3; all three estimates lost. It has one ML probability and no unconditional totals probability. These research-only findings do not change model authority. The first read-only conference championship coverage inventory is [documented here](../research/ncaafb/CHAMPIONSHIP_COVERAGE_20261129.md). It identifies 10 candidates in a supplied 2023 snapshot but no quote- and feature-complete games eligible for model comparison. No production or frozen model behavior changed.


## Research-only probability contract

The B8 workstream uses [PROBABILITY_OUTPUT_CONTRACT.md](../research/ncaafb/PROBABILITY_OUTPUT_CONTRACT.md) to record model probabilities independently from betting eligibility. This contract is research-only and does not certify a production scorer or change the frozen authority.
## Research feature implementation acceptance

The [recovered 2026 feature audit](../research/ncaafb/FEATURE_IMPLEMENTATION_AUDIT_20261204.md) reproduces 307 archived feature rows and validates current/future-result invariance in five scenarios. scripts/research/ncaafb_feature_implementation_audit.py is an external-data, read-only acceptance verifier; it executes only the checksum-pinned source function definition, not the source package entry point. It does not produce operational model probabilities or alter betsheet support. Historical training timestamps and broader multiweek validation remain open.

## Week 13 research source audit

The [Week 13 source audit](../research/ncaafb/WEEK13_SOURCE_AUDIT_20261204.md) reproduces 100 Shadow sides on 50 games exactly from saved quotes/slopes and frozen V3 mathematics. scripts/research/ncaafb_week13_shadow_source_audit.py is an external-data acceptance verifier only. It does not refresh quotes, fit a model, settle games or change operational authority. Quote and feature timing remain uncertified; the 19 roster games outside the saved quote board retain explicit missing states. No verified prospective sample expansion follows.

## Research probability-contract projection

[The fixed Week12 spread adapter](../research/ncaafb/PROBABILITY_CONTRACT_ADAPTER_20261205.md) projects immutable saved estimates only. scripts/research/ncaafb_week12_probability_contract.py emits explicit probability-support and eligibility states, preserves both Shadow sides, and leaves unknown exact feature cutoffs null. Conditional integer-line probabilities remain separate from unconditional win/push/loss fields. The source graph, models, operational scorer, tiers and authorization are unchanged. This is not a live scoring adapter or model promotion.

## Research shared ML/totals contract

[The shared-component adapter](../research/ncaafb/SHARED_COMPONENT_CONTRACT_20261205.md) copies fixed Week12 ML/totals estimates into 244 research records, with mirrored-role deduplication and explicit missing components. scripts/research/ncaafb_week12_shared_component_contract.py reuses the spread adapter's validation helpers, does not invoke a scorer, and cannot authorize a wager. Shared component labels are source provenance, not new independent challengers or operational releases. Original tiers, sizing and quote/feature timing limitations remain unchanged.

## Selected shared-component outcome research

[The Week12 selected comparison](../research/ncaafb/SHARED_COMPONENT_OUTCOME_COMPARISON_20261205.md) joins five ML and two totals estimates to the existing verified finals ledger. scripts/research/ncaafb_week12_shared_component_outcomes.py is a descriptive evaluator with paired same-quote market baselines; it does not modify the ledger, source probabilities or operational scorer. ML point scores are slightly worse; totals has only two wins, insufficient for validation. Original rules and authorization remain unchanged.

## Spread-size research diagnostics

[The fixed61 size/line-type diagnostic](../research/ncaafb/SPREAD_SEGMENT_DIAGNOSTICS_20261205.md) retains one canonical away outcome per game and all pushes. scripts/research/ncaafb_week12_spread_segments.py copies saved Shadow estimates and executes only checksum-pinned original market distribution definitions; it does not fit parameters or run a source scorer. Bin gains are descriptive, pointwise and overlapping. Original selected-strategy tiers are metadata, not canonical-away authorization. No frozen model or operational policy changes.

## Integer-line push-count research

[The post-hoc fixed35 diagnostic](../research/ncaafb/PUSH_COUNT_DIAGNOSTIC_20261205.md) calculates an exact Poisson-binomial count distribution from pinned prior evidence. Independent P(at least4 pushes)=2.6624%, with central95% count range0–4; dependence and adaptive-selection limits prevent a recalibration conclusion. The research CLI does not call a scorer, fit a model or authorize a wager.

## Week13 identity-source supplement

[The four-matchup review](../research/ncaafb/WEEK13_IDENTITY_AUDIT_20261206.md) independently corroborates original November28 flex-game identities against school sources. Candidate numeric ESPN IDs remain unverified and separate from canonical null IDs; missing quotes/features and all original support/authorization states persist. No original source or operational scorer is changed.

## Week13 research probability contract

[The69-game projection](../research/ncaafb/WEEK13_PROBABILITY_CONTRACT_20261206.md) copies archived probabilities into explicit research records while retaining unsupported sides, original policy metadata and zero authorization. scripts/research/ncaafb_week13_probability_contract.py does not score, fit, settle or modify sources. Event-clock serialization conflicts and unknown exact quote/feature cutoffs remain explicit; no prospective validation is added.

## Multiweek support and timing readiness

[The Week12/13 inventory](../research/ncaafb/MULTIWEEK_READINESS_20261206.md) checks exact contract overlap and physical-game denominators using pinned projection outputs. Shadow has111 supported game entries, but only2 selected contracts support all3 identified spread models; independent timing readiness stays zero. scripts/research/ncaafb_multiweek_readiness.py does not load outcomes or score a model. Original eligibility and authorization remain separate.

## Week13 raw clock lineage

[The source audit](../research/ncaafb/WEEK13_CLOCK_LINEAGE_20261206.md) reads only raw workbook identity/clock cells and retained schedule timing fields. scripts/research/ncaafb_week13_clock_lineage.py identifies UTC-compatible numeric serials beneath the CT header and29 TBD plus2 non-TBD feature-clock discrepancies. This adds source explanations, not prospective evidence or repaired authoritative kickoff/feature cutoffs. Frozen models and original outputs stay unchanged.

## Week13 official scheduled-time supplement

[The two-game source review](../research/ncaafb/WEEK13_OFFICIAL_SCHEDULE_20261206.md) corroborates the board's November27 Air Force–New Mexico and November28 UMass–Bowling Green schedules against school pregame publications. It preserves timezone/publication caveats, old source clocks and unknown quote/feature observation times. No model probabilities or operational authority change.

## Week13 feature-value/normalization lineage

[The Nov24-to-Nov25 comparison](../research/ncaafb/WEEK13_FEATURE_LINEAGE_20261206.md) uses retained original feature outputs and reads the old writer as text. scripts/research/ncaafb_week13_feature_lineage.py does not fit ratings, execute source scripts or score a model. Raw slopes agree across65 IDs; the307+69 versus307+65 normalization population explains a small Z difference. Exact execution/cutoff timing and release normalization authority remain unverified; original outputs/eligibility stay unchanged.

## Frozen normalization source contract

[The source-contract audit](../research/ncaafb/NORMALIZATION_CONTRACT_AUDIT_20261206.md) identifies an expanding within-season Week8-through-target sample-SD denominator and stored-Z scorer inputs. It does not authorize either observed Week13 reference population or a fixed replacement scalar. No source/model execution, gate changes or operational promotion occurs.


## Research-only calibration diagnostic CLI

[The fixed26 calibration diagnostic](../research/ncaafb/CALIBRATION_DIAGNOSTICS_20261212.md) uses scripts/research/ncaafb_calibration_diagnostics.py with a checksum-pinned external original archive. It estimates diagnostic offsets/slopes and nominal likelihood intervals, retaining constant/separated deletion states. It emits aggregate JSON only, cannot authorize bets or stakes, and does not update frozen probabilities, tiers, eligibility, Kelly or modeldata. The accompanying7 focused tests cover analytic solutions, missing/invalid/separated states and source integrity. Diagnostic parameter fitting is separate from production model fitting or promotion.


## Research-only segment season diagnostic

[Original41 segment support/stability](../research/ncaafb/SEGMENT_SEASON_STABILITY_20261212.md) uses scripts/research/ncaafb_segment_stability.py. Both external source members are checksum-pinned; empirical rates, nominal binomial intervals, exploratory Fisher tests and season deletion are aggregate diagnostics only. The26 outer games remain a subset of41, not additive evidence. Six focused tests cover boundary/missing-group and source-integrity cases. This CLI cannot change segment boundaries, probabilities, tiers, eligibility, Kelly, wagers or modeldata.


## Research-only paired margin benchmark (2026-12-12)

The isolated [fixed61 margin evaluator](../research/ncaafb/PAIRED_MARGIN_20261212.md) compares saved SP+/market/Shadow point margins against the existing primary verification ledger,with checksum-pinned inputs and paired bootstrap intervals. Eight focused tests and external replay/corruption checks pass. All paired MAE/RMSE intervals include zero. Source timing remains unverified;this is not a live scorer,probability conversion,operational model or eligibility/sizing change. Frozen probabilities and original authorization remain unchanged.


## Research-only rounded SP+ ML benchmark (2026-12-12)

The isolated [fixed61 ML evaluator](../research/ncaafb/SPPLUS_ML_20261212.md) uses original published rounded SP+ home-win probabilities and paired archived no-vig ML prices across61 physical games,including Pass rows. Brier/log loss and paired intervals include explicit endpoint,clipping,rounding and clock-conflict sensitivity. Eight focused tests and external replay/corruption checks pass. Both paired loss-difference intervals include zero. No probability calibration,ML coverage expansion,eligibility,tiers,sizing or operational authority changes;historical timing remains unverified.


## Research-only fixed ML price bands (2026-12-12)

[Favorite-price reliability CLI](../research/ncaafb/ML_PRICE_BAND_DIAGNOSTICS_20261212.md) partitions original61 SP+/market ML forecasts into the previously recorded9/22/23/7-game bands,one canonical favorite observation per game. Broad nominal Wilson intervals and all8 paired proper-loss intervals do not support a cutoff or calibration change. Eight focused tests and external replay/corruption checks pass. No source,model,probability,eligibility,tier,sizing or operational authority changes;timing remains unverified and underdog loss views are dependent complements.


## PFPA source-definition audit (2026-12-13)

[Original PFPA and offense/defense coverage](../research/ncaafb/PFPA_SOURCE_INVENTORY_20261213.md) documents fixed equal-weight prior points-for/against averages,regular FBS/FBS W8+ feature domain and the existing selective Under research rule. Audited exports do not persist separate components/denominators. Integer totals remain conditional-only;Over has no legacy emitted probability. Definitions/coverage are research evidence,not a new release,calibration or eligibility/sizing change. Source assertions and exact repeat pass;original snapshots remain immutable.
