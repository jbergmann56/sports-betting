# NCAAFB research probability output contract

**Status:** Research specification, not an operational model release.

**Purpose:** Record a probability estimate for every supported market side independently of whether a betting policy permits a wager. A model may produce a valid estimate and the eligibility policy may still return `PASS`, `LEAN`, `NO_BET` or `BLOCKED`. A missing model estimate is an explicit coverage state, never a 0.50 substitute.

## Separation of responsibilities

```mermaid
flowchart LR
    A["Event + quote snapshot"] --> B["Model probability estimate"]
    B --> C["Eligibility policy"]
    C --> D["Display / authorization"]
    B --> E["Research scoring"]
```

The model layer answers: “What probability does this release assign to this market side at this quote?” The eligibility layer answers: “Given that estimate, price, tier and policy, may this row be wager-authorized?” Research scoring consumes the estimate whether or not the policy permits a bet.

## Record schema

Each probability record should contain these groups.

| Group | Required fields | Meaning |
|---|---|---|
| Identity | `probability_record_id`, `event_id`, `sport`, `market`, `selection`, `line` | Stable identity for one model estimate on one quoted side |
| Event timing | `start_time_utc`, `quote_as_of_utc`, `score_as_of_utc` | Game time, market snapshot time and feature cutoff; unknown stays null with a reason |
| Quote | `quote_id`, `bookmaker`, `american_price`, `implied_break_even`, `line_source` | Exact price/line used by the estimate and later EV calculation |
| Model identity | `model_family`, `model_release_id`, `model_role`, `scorer_version` | Champion, Challenger 1/2, Shadow or research identity; never infer identity from a column label |
| Inputs | `input_bundle_id`, `input_hash`, `feature_cutoff_utc`, `input_status` | Reproducible feature source and timing |
| Probability | `p_win`, `p_push`, `p_loss`, `probability_status`, `probability_reason` | Three-outcome probability where the market supports a push; binary markets may use `p_push=0` |
| Eligibility | `eligibility_status`, `eligibility_reason`, `original_tier`, `wager_authorized` | Separate policy result; never used to imply missing probability |
| Research state | `research_state`, `approval_state`, `comparison_cohort_id` | Exploratory, scored, blocked, promoted; review/promotion state |
| Settlement | `settlement_status`, `actual_outcome`, `settled_at_utc` | Added only after a verified final result; preserve `WIN`, `PUSH`, `LOSS`, `UNSETTLED` |

## Probability rules

- Every supported model-market-side row gets a record, including negative EV, `Pass`, `Lean` and blocked eligibility outcomes.
- `p_win`, `p_push` and `p_loss` are numeric values in [0, 1] when `probability_status=SUPPORTED`; their sum must be 1 within a documented tolerance.
- For a binary market, set `p_push=0` and document why. For integer spread/total markets where a tie refunds, estimate push probability explicitly when the scorer supports it.
- If required inputs or model artifacts are missing, use `probability_status=UNSUPPORTED` or `UNSCORED` and a precise reason such as `MISSING_FEATURE_BUNDLE`, `MISSING_RELEASE_ARTIFACT`, `QUOTE_TIME_UNKNOWN` or `OUTSIDE_MODEL_DOMAIN`.
- Never encode unsupported as `p=0.5`, `Pass`, a loss, or a zero-EV record.
- Eligibility is not probability coverage. `eligibility_status=PASS` does not imply the estimate is validated, and `eligibility_status=NO_BET` does not invalidate a supported estimate.
- Record one row per side, not only the selected or recommended side. Preserve the opposite side when the model supports it.
- Keep the quote and feature cutoff separate. A scheduled kickoff timestamp is not a quote capture timestamp.

## Eligibility state vocabulary

| Field | Allowed values | Interpretation |
|---|---|---|
| `probability_status` | `SUPPORTED`, `UNSUPPORTED`, `UNSCORED` | Whether the model emitted a usable estimate |
| `eligibility_status` | `PASS`, `LEAN`, `NO_BET`, `BLOCKED` | Policy result, independent of probability support |
| `research_state` | `EXPLORATORY`, `SCORED`, `PROSPECTIVE`, `PROMOTION_CANDIDATE` | Evidence stage |
| `approval_state` | `UNREVIEWED`, `REVIEWED`, `APPROVED_OPERATIONAL` | Authorization boundary; operational approval requires explicit review |

## Example records

Supported estimate with ineligible price:

```json
{
  "probability_record_id": "evt-123:spread:away:+7.5:shadow-v3",
  "event_id": "evt-123",
  "market": "SPREAD",
  "selection": "AWAY",
  "line": 7.5,
  "model_family": "Shadow V3",
  "model_release_id": "SHADOW-V3-20261126",
  "model_role": "SHADOW",
  "p_win": 0.56,
  "p_push": 0.00,
  "p_loss": 0.44,
  "probability_status": "SUPPORTED",
  "eligibility_status": "NO_BET",
  "eligibility_reason": "EV_BELOW_THRESHOLD",
  "wager_authorized": false,
  "research_state": "EXPLORATORY",
  "approval_state": "UNREVIEWED"
}
```

Unsupported estimate with an explicit reason:

```json
{
  "probability_record_id": "evt-124:spread:home:-3.5:challenger-1",
  "event_id": "evt-124",
  "market": "SPREAD",
  "selection": "HOME",
  "line": -3.5,
  "model_family": "Continuous V1",
  "model_release_id": "FROZEN-CONTINUOUS-v1-20261023",
  "p_win": null,
  "p_push": null,
  "p_loss": null,
  "probability_status": "UNSUPPORTED",
  "probability_reason": "OUTSIDE_MODEL_DOMAIN",
  "eligibility_status": "BLOCKED",
  "eligibility_reason": "MODEL_GATE_NOT_MET",
  "wager_authorized": false,
  "research_state": "EXPLORATORY",
  "approval_state": "UNREVIEWED"
}
```

## Compatibility with the shared bet-sheet contract

This research contract maps to the existing shared output fields:

- `model_family`, `model_release_id`, `model_role`, `original_tier` preserve model identity and historical authorization.
- `p_win`, `p_push`, `p_loss` are the market-probability fields; no-vig market reference remains separate.
- `eligibility_status`, `eligibility_reason`, `wager_authorized` map to policy and authorization.
- `probability_status`, `probability_reason`, `input_status`, `research_state` explain missing or exploratory rows.
- `quote_as_of_utc` and `feature_cutoff_utc` remain distinct provenance fields.

This specification does not add columns to the daily betsheet, rewrite historical outputs, implement a scorer, or authorize a new release. The next implementation step is a research-only adapter/fixture that emits this schema for a frozen historical cohort and verifies coverage, probability sums and eligibility separation.

## Fixed-cohort spread implementation checkpoint — 2026-12-05

The [Week12 research adapter](PROBABILITY_CONTRACT_ADAPTER_20261205.md) now emits this contract for 61 archived games. It adds p_win_given_decisive as an explicitly separate optional field: when a selected integer-line model has no push calibration, the conditional value is retained while p_win/p_push/p_loss remain null with PUSH_PROBABILITY_UNAVAILABLE. Half-point lines legitimately have zero push probability. Do not borrow another model's push estimate or expand a selective gate to populate opposite-side values.

A declared feature cutoff is preserved as text alongside feature_cutoff_utc=null and a precise timing status. Derived local quote keys are labeled as derived rather than native market IDs. SUPPORTED refers to a representable archived probability vector; research state/authorization and timing limitations remain separate. The output is a pregame-snapshot projection with no outcome join. ML/totals projection and broader backfill remain open.

## Shared-component implementation checkpoint — 2026-12-05

The [Week12 shared projection](SHARED_COMPONENT_CONTRACT_20261205.md) emits one ML or totals component per game/side with model_role=SHARED_COMPONENT. Both original role identifiers are retained in source_roles/source_model_identifiers; mirrored source columns are not treated as independent forecasts. Source-declared component IDs are explicitly distinguished from new release certification. This role is research provenance only and does not change operational role/authority registries.

Selected two-way ML and half-point total estimates can have p_push=0. Unselected sides remain unsupported. For integer totals with an unqualified archived scalar and no push model, retain archived_probability and its raw basis; leave three-way fields null and do not invent a conditional interpretation. Original per-side tiers and authorization remain separate. The fixed61 spread/ML/totals projections are implemented; generalized backfill and broader probability-model coverage remain open.
