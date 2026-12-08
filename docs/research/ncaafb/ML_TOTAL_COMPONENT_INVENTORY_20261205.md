# Week12 moneyline and totals component inventory — 2026-12-05

## Objective and hypothesis

Continue from draft PR #26 head `a2134b2fb070e9158ea03c1a2edab58f7cc02ffd`, after reading VERIFICATION_LEDGER_EVALUATOR.md and current PLAN_B.md. The previous spread adapter is complete for its fixed cohort. This task inventories exact archived moneyline/totals outputs for the same probability contract, without repeating finals verification, outcome scoring or ledger integration.

Hypothesis: the authenticated Nov17 source archive contains identifiable selected-side estimates and exact quotes sufficient to define a research-only component projection, while preserving shared-model identity and unsupported sides.

**Finding:** the frozen61 cohort contains five selected ML estimates and two selected totals estimates. Champion/Challenger columns mirror the same shared components and provide no independent challenger confirmation. Both totals are half-point lines, so a three-way representation can have p_push=0 without inventing a push model. All values remain exploratory and unauthorized; calibration and chronology limitations persist.

## Exact sources, population and inclusion/exclusion

Persistent archive: GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip, libfile_5d1408a5ee8081919992fa996312cf98, SHA-256 d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf.

Archive member prefix: `NCAAFB_20261117_134423Z_WEEK12_RESEARCH/`. Inspected:
- DUAL_MODEL_SCORES.csv: 198 game/market strategy rows, three markets across 66 games.
- ALL_SIDES_BOTH_MODELS.csv: 792 role/market/side rows across those 66 games.
- ALL_QUOTES_TODAY_AND_FUTURE.csv: 66 quoted games.
- QUOTE_METADATA.json, RAW_BOVADA.json and PUBLISHED_SRS_GATES.json.
- scorer/score_both.py and UNCHANGED_RELEASE_REGISTRY.json.

Cohort selector: the original hash-verified NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv (libfile_940e7fc113308191ab28389072680782), already used by the spread adapter. Join its exact GameID/EventID pairs and home/away identities. No EV, outcome or retrospective price selection is added. Five original board games outside that fixed cohort are excluded; no new missing-data filter is introduced.

Full archive/member hashes, per-estimate values and all counts are in [inventory.json](evidence/20261205_ml_total_inventory/inventory.json). Raw sources remain outside Git. No account/P&L fields are used.

| Population | Games | ML selected numeric estimates | Totals selected numeric estimates |
|---|---:|---:|---:|
| Original Nov17 board | 66 | 7 | 2 |
| Frozen61 adapter cohort | 61 | 5 | 2 |
| Original board outside frozen61 | 5 | 2 | 0 |

Earlier seven-game ML diagnostics used the wider original board. The five-game count here describes a different, fixed subset; it does not invalidate or replace that historical diagnostic.

## Model family, identity and timing

Source-declared ML component ID: `EXISTING-W8PLUS-ML-UNCHANGED`. Source challenger label explicitly says `SHARED-ML-COMPONENT; no distinct ML challenger adopted`.

Source-declared totals component ID: `EXISTING-OU-RESEARCH-UNCHANGED`. Its challenger label explicitly says `SHARED-OU-RESEARCH; no distinct current total challenger adopted`.

These source identifiers must be preserved as shared component labels, not promoted into newly certified releases or relabeled as independent Champion/Challenger models. Frozen spread Champion, Continuous Challenger and Shadow V3 authority remain unchanged. The release registry limits its archived production date scope through Nov14; Week12 outputs are research extensions.

The quote capture is Nov17 13:44:23.846721 UTC. The retained book Date header is Tue, 17 Nov 2026 13:44:23 GMT. The source endpoint is the direct Bovada event-API URL retained in QUOTE_METADATA.json and the quote table.

The SRS gate JSON declares one batch observed_utc of Nov17 13:48:05.640556 UTC, **221.793835 seconds after the saved quote**. This is a local batch-observation claim with indexed primary SportsReference URLs; it is not a separately authenticated publication/capture time for each page. The original score-write time is Nov17 13:48:06.485673 UTC. Quote availability during the gap is not independently certified.

Declared feature cutoff remains completed FBS-v-FBS regular-season games through Week11/Nov15. Exact feature_cutoff_utc stays unresolved. Do not substitute the SRS observation claim for a universal historical feature cutoff.

## Method and comparison baseline

Read-only archive inspection and deterministic source-consistency checks, using standard-library CSV/JSON parsing. No original entry point or writer runs, and no model is fit.

For every frozen-cohort Moneyline/Total side-role record:
1. Verify its source_sha256 equals the exact DUAL_MODEL_SCORES.csv checksum.
2. Parse source_row_json and compare it exactly to the corresponding GameID/market strategy row.
3. Check exact event/team identity and quote time against the fixed cohort/quote table.
4. Compare side-specific prices and totals lines to the quote table.
5. Verify numeric estimates appear only on the original selected side and both roles mirror the same probability/tier.

For the five populated ML rows, independently check the unchanged rule: paired-odds no-vig dog anchor, then logistic(logit(anchor)+0.10) under the saved favorite-SRS<10 gate. This is arithmetic parity, not a new fitted model or accuracy test. For the two totals rows, verify the saved fixed 54/99 value and half-point line.

The baselines are exact archived values, paired book prices and source identity. No final outcomes are joined.

## Quantitative results

| Check | Result |
|---|---:|
| Frozen-cohort side/role records checked | 488 |
| Embedded strategy rows matching | 488/488 |
| Side prices / offered totals lines matching | 488/488 |
| Unique selected component probability values | 7 |
| Duplicated role probability values | 14 |
| Distinct ML or totals challenger components | 0 |
| ML fixed-rule maximum absolute probability error | 0.0 |
| New outcomes / newly verified prospective games | 0 / 0 |

The 488 side/role records are 61 games × two markets × two sides × two mirrored roles, not 488 independent forecasts.

| Archived ML selection | No-vig anchor | Archived estimate | Original tier |
|---|---:|---:|---|
| Missouri State | 0.218094 | 0.235626 | A existing |
| Coastal Carolina | 0.225201 | 0.243127 | A existing |
| NC State | 0.239024 | 0.257685 | A existing |
| Troy | 0.259128 | 0.278784 | A existing |
| Utah State | 0.252217 | 0.271540 | A existing |

These are historical source values, not currently available betting offers or authorization.

| Totals matchup | Original side/line | Archived estimate | Original tier |
|---|---|---:|---|
| Houston–West Virginia | Under70.5 | 54/99 = 0.545455 | Lean |
| South Florida–Florida Atlantic | Under64.5 | 54/99 = 0.545455 | Lean |

Both totals end in .5; a completed game's integer total cannot push that line. Thus p_push=0 and p_loss=1-p_win can represent each archived estimate without borrowing another model's push probability. This does not validate the estimate or establish a newly verified 99-game calibration sample. At an integer total, the missing push component would remain explicit.

## Probability-contract mapping ready for implementation

The existing spread adapter is unchanged in this run. The inventory supports the following *planned* component projection:

| Shared component | Side-grid records | Representable three-way estimates | Unsupported sides |
|---|---:|---:|---:|
| ML, one shared component | 122 | 5 | 117 |
| Totals, one shared research component | 122 | 2 | 120 |
| Total planned addition | 244 | 7 | 237 |

Do not double the added records merely because the same source probability appears under both roles. Preserve both original-role provenance labels and their equality check, while emitting one shared component estimate.

ML can use p_push=0 for its two-way winner model; only selected-side estimates are supported. Totals uses p_push=0 only for these half-point contracts. Preserve original Pass, A existing and Lean strategy labels independently of support/authorization. Opposite sides and unselected regimes remain unsupported; no broad 1-p extension is authorized outside the recorded model domain.

Keep source-declared component identity, original quote/score timestamps, null exact feature cutoff, the raw declared cutoff, SRS timing limitations, EXPLORATORY state and wager_authorized=false. Probabilities may be representable without being validated or eligible.

## Uncertainty, calibration and limitations

This is descriptive source inventory and arithmetic verification, not an out-of-sample/prospective performance study. It provides no new Brier/log loss, calibration slope/intercept, ROI, cash P&L, Kelly or drawdown evidence. The five ML and two totals values come from selective regimes; they do not establish comprehensive market coverage.

The shared ML rule is market-anchored, and its published-SRS gate timing is not independently certified at the quote instant. The totals54/99 estimate is explicitly labeled unvalidated research by its source. Mirrored roles do not create independent model evidence. Feature/quote timing and original calibration-population chronology remain unresolved. Existing Week12 spread uncertainty is unchanged.

## Decision impact and next task

B3/B4/B8 advance only in input recovery, source consistency and contract-mapping readiness. Their statistical-validation tasks remain Partial; no model promotion or operational change follows. The fixed-cohort ML/totals inventory is complete and should not be repeated without new evidence.

Next unblocked step: implement the 244-record shared-component projection with tests for mirrored-role deduplication, selected-side boundaries, half-point versus integer totals, source identity and preserved timing/authorization. Reuse the existing research contract; do not duplicate operational scoring formulas or execute source scorers. Do not borrow a missing push estimate or infer a challenger release.

## Verification and reproduction

Two complete inventory runs produced byte-identical receipts. Assertions passed for exact cohort counts, 488 embedded-row/checksum and side-price matches, mirrored-role probabilities/tiers, seven unique selected values and fixed-rule ML parity. The source code and exact source hashes identify the compared rule; no new executable repository code is committed.

To reproduce, open the named archive members with zipfile, parse CSV rows, index DUAL_MODEL_SCORES by (GameID, Market), filter ALL_SIDES_BOTH_MODELS using the fixed61 GameIDs, and perform the listed exact checks. Treat Moneyline as source Market=ML when joining. Source Selection identifies a team for ML and Under for the two totals. Full per-value evidence is in the receipt.

No finals verification/ledger integration repeated, no actual cash P&L inferred, no modeldata import/receipt claimed, no frozen model/tier/eligibility/sizing altered, and no wager placed.
