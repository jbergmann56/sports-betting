# Week12–Week13 supported-population and timing readiness — 2026-12-06

## Objective and hypothesis
Continue draft PR #26 at `a116f0256739a886fc604a8966e4c91cf373d6ce`, after reading VERIFICATION_LEDGER_EVALUATOR.md, latest PLAN_B.md and the probability output contract. The prior projections are complete; this run compares their supported populations and chronology prerequisites, without repeating scorers, finals verification, ledger integration or artifact discovery.

Hypothesis: identical frozen model identities may have sufficient shared, timestamp-supported contracts across Week12/13 for a multiweek comparison. **Finding:** Shadow has111 supported game entries, but only two selected same-side contracts support all three identified spread models (one per week). No game passes independent timing readiness; multiweek OOS/prospective performance remains blocked.

## Exact sources, population and inclusion/exclusion
Use the exact derived outputs linked to the original saved project artifacts:
- Week12 spread JSONL: SHA-256 `8ff508b57ed7c117c93e91e7bc21fb369ebd0ee64be5400ece22f8e1ebc5c678`, pinned in [the committed acceptance receipt](evidence/20261205_probability_contract/acceptance.json).
- Week12 shared-component JSONL: SHA-256 `8d825941dc4bdeba678fc181f618566a2db7e3f29beca4caa2f2acb3aa4df8b6`, pinned in [its acceptance receipt](evidence/20261205_shared_component_contract/acceptance.json).
- Six committed Week13 per-model CSVs, pinned by [the Week13 summary](evidence/20261206_week13_contract/summary.json): shadow, champion, challenger1, challenger2, moneyline and totals. All eight exact hashes are in [new results.json](evidence/20261206_multiweek_readiness/results.json) and the checker.

The exact retained Week12 ordered output matches its GitHub receipt; an older differently ordered local copy is not substituted. Original sources remain recoverable as documented by the [Week12 spread](PROBABILITY_CONTRACT_ADAPTER_20261205.md), [shared-component](SHARED_COMPONENT_CONTRACT_20261205.md) and [Week13](WEEK13_PROBABILITY_CONTRACT_20261206.md) audits. No source is declared unavailable after Git-only search.

Include all732 Week12 and828 Week13 records, including negative EV, Pass, conditional-only, missing-quote and missing-release rows. Week12's denominator is the fixed61-game freeze, not the original wider66-game board; Week13's denominator is its69-game roster, not only50 quoted games. Shared ML/totals roles were already deduplicated; do not create another model from their mirrored role labels.

Group physical games by the original Week12 event ID or Week13 distinct derived roster key. Four null-provider-ID Week13 games stay separate. Known provider IDs have zero cross-week overlap;130 is the sum of roster game entries, including four unresolved numeric crosswalks, not a claim of130 independently timed observations.

## Model family, release and cutoff
Use release identity, not display-label equality:
- Shadow: NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119.
- Champion: NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028.
- Challenger1: FROZEN-CONTINUOUS-v1-20261023, retaining the prior provisional source mapping.
- SharedML: EXISTING-W8PLUS-ML-UNCHANGED.
- SharedTotals: EXISTING-OU-RESEARCH-UNCHANGED.
- Challenger2: unidentified with null release; no independently recovered model is inferred.

Week12 quotes are Nov17,2026 13:44:23.846721 UTC; original source score times and Shadow's Nov19 freeze are preserved by their adapters. Exact Week12 feature_cutoff_utc remains null, despite the declared completed-Week11/Nov15 cutoff. A freeze timestamp is not independent certification of feature observation or untouched holdout chronology.

Week13 quote, feature-cutoff and score timestamps remain null. The prior audit found workbook/header-versus-board event-clock conflicts on all50 quoted games and feature/board event-clock differences on31; those starts remain unresolved in its projection. The adapter comparison does not repair them. Historical762 training/142 holdout feature timestamps and original generation remain unresolved after prior saved-source recovery.

## Method and baseline
[The readiness checker](../../../scripts/research/ncaafb_multiweek_readiness.py) verifies all eight input hashes before parsing and uses only the standard library. It runs no adapters, model mathematics, probability fit, outcome join, network request or database operation.

Normalize CSV blanks to null and identify each family from its release ID. Require the complete six-family/two-side game grid; validate supported vectors, explicit unsupported nulls, finite values and zero authorization. Unknown release identities, duplicate model-side rows, missing sides and known cross-week event overlaps require review rather than silently increasing the sample.

For the three identified spread models, intersect supported exact (game,market,selection,line,price) tuples within each week's source snapshot. Opposite sides and different prices are different contracts; neither is an independent additional game. Inclusion of the unidentified Challenger2 yields an empty common supported population.

Count timestamp presence only on supported records. Complete timestamp metadata is necessary but not sufficient: the checker never upgrades records to independently timed merely because fields are populated. No independent timing attestations are provided by these fixed inputs, so zero games are admitted by this audit. Probability support and original betting eligibility remain separate.

The baseline is the two adapters' existing coverage and support states. This is not a comparison of probability accuracy or betting performance.

## Quantitative results

| Coverage | Week12 | Week13 | Combined roster entries |
|---|---:|---:|---:|
|Physical game entries |61 |69 |130 |
|Games with at least one saved side price |61 |50 |111 |
|Contract-grid records |732 |828 |1,560 |
|Supported three-way/binary side records |131 |103 |234 |
|Unsupported side records |601 |725 |1,326 |
|Conditional-only records within unsupported |2 |1 |3 |
|Null-provider-ID games |0 |4 |4 |
|Verified independent timing-ready games admitted |0 |0 |0 |

The234 supported side records are not234 independent games. Conditional-only counts exclude values also retained on supported half-point records. In Week12, the two integer spread conditional estimates are retained; Week13 adds one conditional integer total. They cannot join a three-way comparison by borrowing push probability.

| Family/component | W12 supported sides / games | W13 supported sides / games | Combined supported game entries |
|---|---:|---:|---:|
|Shadow |122 /61 |100 /50 |111 |
|Champion |1 /1 |1 /1 |2 |
|Challenger1 |1 /1 |1 /1 |2 |
|Challenger2, unidentified |0 /0 |0 /0 |0 |
|SharedML |5 /5 |1 /1 |6 |
|SharedTotals |2 /2 |0 /0 |2 |

Counts across families overlap; do not sum the last column into independent games. ML/totals have no distinct supported challenger in either projection. Their shared source identifiers do not create an independent comparison baseline.

### Exact common supported spread contracts

| Week | Physical matchup / event | Side and line | Saved price | Models with three-way support |
|---|---|---|---:|---|
|Week12 |Iowa State @ Central Florida,401856869 |AWAY +2.5 |-110 |Champion, Challenger1, Shadow |
|Week13 |LSU @ Arkansas,401856758 |HOME +14.5 |-115 |Champion, Challenger1, Shadow |

This is one selected contract per week, two physical game entries total. It is not broad Champion-vs-Shadow coverage and does not authorize an outcome-pooled test. The four-model intersection including Challenger2 is zero in both weeks. The conditional Tennessee spread is excluded from this three-category intersection because its own push probability is unavailable, not because of its result.

### Timestamp gates on supported side records

| Required metadata | W12 present, of131 | W13 present, of103 |
|---|---:|---:|
|Resolved saved kickoff |131 |0 |
|Exact saved quote timestamp |131 |0 |
|Saved score/freeze timestamp |131 |0 |
|Exact independently verified feature cutoff field |0 |0 |
|All four timestamp fields populated |0 |0 |

Field presence does not certify price persistence, independent source timing, historical training chronology, or true OOS status. Week12's build occurs136.965 seconds after its saved quote; contemporaneous availability remains unverified. Week13's100 exactly replayed Shadow vectors remain useful numerical evidence without supplying a verified capture-to-feature sequence.

The [results artifact](evidence/20261206_multiweek_readiness/results.json) lists every game key, provider ID where present, supported families, side counts, unsupported reasons and exact common contracts. This provides a fixed candidate population for later evidence recovery without changing source support.

## Uncertainty, calibration and limitations
These are deterministic descriptive counts and readiness gates. No outcomes are loaded, so no new Brier/log loss, calibration slope/intercept, bootstrap interval, ROI, cash P&L, drawdown or predictive-superiority claim follows. Existing Week12 full-cohort results and uncertainty are unchanged. Two selected common contracts cannot establish broad comparative performance, even if their timing later clears.

Week12 and Week13 are different source populations with different missingness. Supported means representable archived probability, not an approved or validated estimate. Unknown timing is not evidence of leakage, but it prevents independent chronology/OOS certification. Numeric provider IDs for four games and event-time serialization remain unresolved. A collection of derived artifacts is not a source-observation receipt.

## Decision impact and next task
The planned multiweek coverage/readiness inventory is complete; it does not complete multiweek statistical validation. B2/B5/B8 remain Partial, B6 sizing Pending and B7 promotion Pending. All1560 records remain unauthorized; original source tiers, eligibility, sizing, frozen models and operational betsheet authority remain unchanged. No wagers, source refresh, actual cash P&L or modeldata import/receipt.

Next safe chronology task: inspect raw XLSX cell types/styles and retained source schedule/event-time fields behind the Week13 six-hour offset and31 feature-clock discrepancies. Identify whether each discrepancy is serialization, timezone labeling or a placeholder, preserving both original values and unresolved states. Compare retained artifact bytes; do not silently repair them or claim that resolving a scheduled kickoff proves quote/feature observation timing. Native quote-capture and feature execution receipts are still required before admitting prospective performance.

## Reproduction and acceptance
Use the exact saved Week12 outputs matching the receipts, plus the committed Week13 CSV directory:
```sh
python3 scripts/research/ncaafb_multiweek_readiness.py --week12-spread W12_SPREAD.jsonl --week12-shared W12_SHARED.jsonl --week13-dir docs/research/ncaafb/evidence/20261206_week13_contract --out new_readiness.json
python3 -m unittest discover -s tests -p 'test_ncaafb_*.py'
```
Output uses exclusive create. Twelve new tests,89 combined local research tests, deterministic complete output and eight independently altered-input rejections pass. Tests distinguish sides from games, exact price-specific common contracts, missing Challenger2, conditional-only estimates, metadata presence versus independent timing, blank/null fields, distinct null-ID roster keys, duplicate/missing grid rows, cross-week overlaps, invalid vectors, unknown releases/authorization and checksum rejection before parsing. Original projection hashes remain unchanged. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
