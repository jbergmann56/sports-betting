# Week12 shared ML/totals probability-contract projection — 2026-12-05

## Objective and hypothesis

Continue draft PR #26 from head `66ee0ab9fe798a933b98488c50a5b9bc9e98cbf5`, after reading VERIFICATION_LEDGER_EVALUATOR.md, current PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md. Resume the implemented spread contract plus completed [ML/totals source inventory](ML_TOTAL_COMPONENT_INVENTORY_20261205.md); do not repeat source discovery, outcome verification or model fitting.

Hypothesis: mirrored source roles can be projected into one shared-component record per game/market/side, preserving exact estimates and original policy labels, without creating independent challenger forecasts or filling unsupported sides.

**Result:** 244 research records over the same61 games; five supported ML estimates, two supported half-point totals estimates and237 unsupported sides. All seven selected probabilities match the archived side outputs exactly. Original Pass/Lean labels and research-only authorization are retained. No scorer or statistical model runs.

## Exact sources, population and inclusion rules

Use the five-file original frozen Week12 bundle documented by [the spread adapter](PROBABILITY_CONTRACT_ADAPTER_20261205.md), including the checksum-pinned freeze manifest, frozen61 source, historical dependency table, parameter audit and saved Shadow output. Also use GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip, persistent ID libfile_5d1408a5ee8081919992fa996312cf98, SHA-256 d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf.

From archive prefix `NCAAFB_20261117_134423Z_WEEK12_RESEARCH/`, read ALL_SIDES_BOTH_MODELS.csv, DUAL_MODEL_SCORES.csv, ALL_QUOTES_TODAY_AND_FUTURE.csv, QUOTE_METADATA.json and PUBLISHED_SRS_GATES.json. [acceptance.json](evidence/20261205_shared_component_contract/acceptance.json) records exact source hashes and generated-output checksum.

Join the fixed61 GameIDs and original distinct Bovada EventIDs. Include both Moneyline sides and both Total sides for all61 games, regardless of probability availability, original tier or EV. Deduplicate only the two source roles representing the same shared component. Five games outside the fixed61 remain outside this projection; no outcome-dependent exclusion is added.

Require complete side/role coverage in the input, exact embedded strategy-row identity, source checksum references, quote prices/lines and matching role probabilities/tiers. Missing, duplicated or conflicting side-role inputs fail explicitly. Original frozen/project artifacts are never rewritten.

## Model family, identity and timing

| Component | Source identifier | Role treatment |
|---|---|---|
| Shared W8+ ML | EXISTING-W8PLUS-ML-UNCHANGED | One SHARED_COMPONENT, preserving both original role identifiers |
| Existing OU research | EXISTING-OU-RESEARCH-UNCHANGED | One SHARED_COMPONENT, preserving both original role identifiers |

The source challenger labels explicitly say no distinct ML/totals challenger was adopted. model_identity_status=SOURCE_DECLARED_COMPONENT_NOT_NEW_RELEASE_CERTIFICATION makes the identity boundary explicit. These are copied source component IDs, not newly certified releases. Frozen Champion/Challenger/Shadow spread identities and authorities are unchanged.

adapter_version=NCAAFB-W12-SHARED-COMPONENT-ADAPTER-v1; scorer_version=ARCHIVED_OUTPUT_COPY. The script imports the earlier adapter's parsing/hash/vector helpers and original bundle loader, not a scoring formula.

Quote time remains Nov17 13:44:23.846721 UTC; original score-write time remains Nov17 13:48:06.485673 UTC. The SRS batch observed_utc claim is Nov17 13:48:05.640556 UTC, retained as LOCAL_BATCH_CLAIM_NOT_PER_PAGE_CAPTURE. Exact feature_cutoff_utc stays null with the raw declared cutoff and explicit unverified timing state. The recorded SRS observation follows the quote by approximately222 seconds; no price-persistence certification is added.

Source quote IDs are copied and labeled ARCHIVED_QUOTE_KEY_NATIVE_MARKET_STATUS_UNVERIFIED. UTC kickoff ordering is preserved. All records remain EXPLORATORY, UNREVIEWED and wager_authorized=false.

## Method and comparison baseline

Implementation: [ncaafb_week12_shared_component_contract.py](../../../scripts/research/ncaafb_week12_shared_component_contract.py). Standard library only, reusing the prior research adapter's helpers.

For each fixed game, market and side:
1. Require both archived CHAMPION and CHALLENGER role rows.
2. Reject any disagreement in probability, tier, quote, timing, original authorization or embedded strategy data.
3. Verify model identifiers reflect the source shared component and its no-distinct-challenger alias.
4. Compare exact source identity and prices/lines, and retain original selected-side support.
5. Emit one shared record with source_roles and source_model_identifiers containing both original labels.

The baseline is the exact saved source probability and per-side policy state. ML selected estimates are copied into p_win, with p_push=0 for the two-way winner representation and p_loss=1-p_win. Unselected/opposite sides are not populated by complements.

Both actual totals estimates occur on half-point lines, so p_push=0 is representable for integer game totals. Copy the54/99 scalar and retain its unvalidated source basis. The selected Under records remain LEAN and unauthorized. Integer totals in the validation fixtures retain archived_probability, leave win/push/loss null, and report PUSH_PROBABILITY_UNAVAILABLE. Because a generic archived scalar is not necessarily labeled conditional by its source, the adapter does not invent a p_win_given_decisive interpretation.

The source rule is not executed or re-fitted. No EV, Kelly, allocation or cash result is computed.

## Quantitative results and policy separation

| Shared component | Records | Supported three-way | Unsupported |
|---|---:|---:|---:|
| W8+ ML | 122 | 5 | 117 |
| OU research | 122 | 2 | 120 |
| Total | 244 | 7 | 237 |

The input has488 mirrored role-side records; output244 avoids duplicate component confirmation. Neither count is the independent-game sample size, which remains61.

| Output policy status | Records | Meaning |
|---|---:|---|
| PASS | 237 | Original per-side source tier retained; probability unsupported |
| LEAN | 2 | Existing selected Under research tier, not wagering authorization |
| BLOCKED | 5 | Original selected ML A-existing tier retained separately; new-date authorization unavailable |
| Wager authorized | 0 | No output can authorize a wager |

| Acceptance check | Result |
|---|---:|
| Maximum selected-probability copy error | 0.0 |
| Distinct independent challenger components created | 0 |
| Unknown exact feature cutoffs preserved | 244/244 |
| New outcomes joined | 0 |
| New shared-component unit tests | 14 passed |
| Combined spread + shared unit tests | 28 passed |
| Corrupted original archive/manifest/frozen source checks | 3 rejected |
| Full output replay | Byte-identical |
| Chronological ordering | Verified |

Together with the unchanged spread adapter, the two projections cover732 unique records over the same61 games:131 supported three-way records and601 explicit unsupported records. This includes four spread labels (one unidentified) plus two shared components. It does not represent732 independent forecasts or add any independent game to the evidence.

## Missing-state and settlement semantics

Unsupported records have null p_win/p_push/p_loss and precise reasons. The adapter preserves the source scalar and basis separately when a probability component is missing; no0.50, zero-EV or assumed-loss filler is used.

The output describes the immutable pregame snapshot. settlement_status=UNSETTLED with PREGAME_SNAPSHOT_NO_OUTCOME_JOIN and null actual_outcome/settled_at_utc does not claim the actual games are unfinished. Existing verified finals remain separate and untouched. Any later outcome comparison must consume the existing verified ledger without repeating source verification.

Original source action labels, tiers and the two original role identifiers remain available for attribution. SHARED_COMPONENT is a research provenance role, not a new model authorization.

## Uncertainty, calibration and limitations

This is deterministic contract projection, not new predictive-performance or calibration evidence. No new Brier/log loss, calibration slope/intercept, ROI, cash P&L or sizing result is reported. All estimates remain selective and exploratory. ML's published-SRS gate timing, historical feature generation and quote persistence are unresolved; the totals54/99 scalar remains unvalidated research.

SUPPORTED means the archived estimate has a complete representable probability vector on this side/line. It does not certify its calibration, feature chronology or eligibility. Original mirrored roles are not independent confirmation. The adapter is pinned to one fixed archive/cohort, not a generalized live pipeline or comprehensive full-population model.

The existing Week12 spread interval including zero gain is unchanged. The earlier wider-board seven-game ML evaluation is not replaced by a new performance result here.

## Decision impact and next task

The fixed61 research contract now has implemented spread and shared ML/totals projections. This completes that limited representation subtask. B3/B4/B5/B8 remain Partial overall; broad model coverage, historical backfill, chronology and prospective validation remain open. B6 sizing and B7 promotion remain Pending.

Next safe research step: compare the five selected ML and two half-point totals estimates to paired no-vig market baselines using the already verified Week12 finals ledger. Keep each selected population explicit, use one observation per physical contract/game rather than duplicated roles/opposite sides, preserve unsupported rows, and report the small-sample limitations. This does not require re-verifying finals, changing models or claiming new prospective evidence.

No operational scorer, original source, model coefficient, tier, eligibility gate, sizing rule, betsheet authority, release registry, modeldata or actual-account record changes.

## Reproduction and verification

Place the five frozen bundle files plus the pinned rolling ZIP in SRC:

```sh
python3 scripts/research/ncaafb_week12_shared_component_contract.py --source-dir SRC --out new_shared_records.jsonl
python3 -m unittest discover -s tests -p 'test_ncaafb_week12*contract.py' -v
```

The adapter refuses to overwrite its output. New synthetic tests cover role deduplication, exact binary copy, no out-of-domain complements, half-point Lean totals, integer push uncertainty, mirrored-role conflicts, price/identity conflicts, duplicate/missing roles, unexpected authorization, unknown timing/settlement, unsupported quarter lines and nonfinite probabilities. External checks validate exact seven-value copy,244-record coverage, null cutoffs, zero authorization, chronological and deterministic replay, three corrupted-source rejections and732 unique combined record IDs. Aggregate evidence and synthetic tests are committed; derived full record exports stay outside frozen originals.

GitHub documentation/regression/frozen-history checks are inspected separately for the new commit. No modeldata import/receipt, actual cash P&L inference or wager occurs.
