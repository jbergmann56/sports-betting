# Shared bet-sheet output contract

Each sport owns its implementation under `gambling/betsheets/<sport>/` and its spec under `docs/sports/<sport>.md`. The consolidated display uses the same fixed row schema across sports but may add genuinely sport-specific diagnostic fields.

For NCAAFB, the interactive all-record view shows side-by-side Champion,
Challenger, Shadow V3, Shared ML, and Shared PFPA EV comparisons, with separate
explicitly labeled conditional EV columns. Certified SP+ EV and retrospective
SP+ ML EV remain separate fields. Missing comparison values stay blank and
carry their existing eligibility/status reason; negative and zero values remain
visible.

## Required record-level fields

- `event_id`, `sport`, `start_time_utc`, `start_time_ct`, home/away, `market`, `selection`, `line`, book price (American and implied break-even)
- `quote_id`, `bookmaker`, `quote_as_of_utc`, `score_as_of_utc`, source/price freshness and coverage
- `model_family`, `model_release_id`, `model_role` (champion/challenger/shadow/research), `original_tier`, `original_wager_authorized`
- model and market probabilities, no-vig market reference if defined, `EV`, `Full_Kelly`, `Adjusted_Kelly`, algorithm/version for adjustments, research/approval state
- `status`, `status_reason`, `new_vs_previous`; recommended stake only when actually authorized
- current-model retrospective tier as a separate optional field; actual wager/ticket/settlement fields only from reconciled receipts

## Preservation and display requirements

Store **every** scored market-side row, including positive/zero/negative EV, `Pass`, `Lean`, blocked and unscorable rows. A `Pass` is an evaluated eligibility decision; missing inputs are `UNSCORED` or `BLOCKED`, never silently omitted. Render sportsbook lines and model values exactly at each original quote/score time. Ties/pushes refund when the applicable Bovada market rule says so; distinguish settle outcomes from probabilities.

Default chronological order is scheduled start (Central Time) then sport/event/market/side. The positive-EV in-chat summary is a **view**; Excel/CSV exports must include all records, full/adjusted Kelly when computable, original tier, model, statuses and source identities. A challenger or outside-model comparison is shown only if it has a real sourced/reproducible value; never fabricate an outside forecast.

Complete NCAAFB exports use case-insensitively unique headers so CSV readers
such as Excel and PowerShell can import them without rejecting the file. The
compact presentation fields remain `Tier`, `EV`, `Segment`, and `Market`; the
parallel source fields are named `model_tier`, `model_ev`, `model_segment`, and
`model_market`. Values are preserved separately even when they happen to match.

The NCAAFB daily renderer also emits an interactive all-record view. It opens on every row and offers a positive-EV filter; the separate chat summary remains positive-EV only. Both views use the same scored ledger and retain missing-value reasons.

The NCAAFB interactive views use a compact, horizontally scrollable table with one row per model record, Model/Market/Tier filters, EV-first sorting, and a reset control. The table displays Model, Segment, Tier, and Status. An absent structural segment remains unavailable and its model status/reason appears on hover; no tier is substituted for a segment. Both HTML views embed the complete ledger so the view switch is truthful; the chat view opens on positive EV and the complete view opens on all records. The separate `chat_display.json` remains a positive-only summary. Null fields display as a dash with available reasons in cell tooltips.

Where an exact SP+ published probability, matchup, kickoff, and quote price are available but their point-in-time relationship is unverified, the UI may show separately named `published_spplus_ml_ev_research` with status `RETROSPECTIVE_UNVERIFIED`. It never fills certified `Baseline EV`; internal EV is kept distinct.

For R13 integer-line rows with conditional EV and unknown push probability, Full Kelly is a conditional single-bet diagnostic when supplied by the frozen scorer. The operational display and complete export label its basis explicitly; it is not a portfolio allocation. Adjusted Kelly remains exactly as supplied or withheld by the frozen release.

## Golden fixture requirements

For each sport pin at least one complete historical board before changing code. Test event count, all markets, unknown/unsuitable odds handling, model version/tier, quote timestamp, EV/Kelly arithmetic, ordering, all non-positive rows and null reasons. Use the November 11 frozen bet sheet as historical evidence, not as proof of newer feature implementation.

## Implemented contract v2 (2026-11-25)

Implemented in `gambling/models/base.py` (adapter rows), `gambling/scoring/pricing.py`, `gambling/scoring/sheet.py` and `gambling/betsheets/export.py`; tested in `tests/test_scoring_v2.py`. Column order is `gambling.scoring.sheet.COLUMNS`.

**One row per (quoted side × release).** Six sides per ordinary game (`complete_board` adds explicit `NOT_OFFERED` rows); a release with no adapter row for a quote yields `UNSCORED / NO_ADAPTER_ROW_FOR_QUOTE`; nothing is dropped.

| `model_status` | Meaning | Probability fields |
|---|---|---|
| `SCORED` | Unconditional P(win/loss/push), sum 1 | `p_win`, `p_loss`, `p_push`; `push_probability_status` = `MODEL` or `ZERO_BY_LINE` |
| `CONDITIONAL_SCORED` | P(win \| decisive) only (decision 4, PR #4) | `p_win_given_decisive`; `p_push` null; `push_probability_status=UNKNOWN` |
| `EVALUATED` | Model assigned tier/action without a probability | none |
| `NOT_EVALUATED_BY_MODEL` | Quoted side the model did not evaluate; `original_tier=NONE` | none (see derived) |
| `UNSCORED` / `BLOCKED` | Missing inputs / failed gate, with reason | none |

A release that models a binary win probability is `SCORED` with `p_push=0` on half-point lines and two-way moneylines, and `CONDITIONAL_SCORED` on integer lines (`binary_probability_row`). The model's number is never altered.

**Derived complements (decision 3).** Only for `NOT_EVALUATED_BY_MODEL` sides whose opposite side has a model probability on the same market with a mirrored line (spread ±line, same total, moneyline). Unconditional: `derived_p_win = p_loss(selected)`, etc.; conditional: `derived_p_win_given_decisive = 1 − p`. `derived_probability_source=DERIVED_COMPLEMENT`. Derived rows get **no tier, EV, Kelly or eligibility**.

**Pricing.** `ev = b·p_win − p_loss` (`ev_basis=UNCONDITIONAL`) or `b·p − (1−p)` (`CONDITIONAL_DECISIVE`); `full_kelly = max(0,(b·p_win − p_loss)/(b·(p_win+p_loss)))` or the conditional single-bet diagnostic `max(0,(b·p − (1−p))/b)`. Negative-EV Kelly is `0.0`; absent values are null with `*_null_reason`. `legacy_ev` / `legacy_full_kelly` keep the frozen scorer's own numbers beside the recomputation.

**Adjusted Kelly.** Passed through only when the release computed it, with `adjusted_kelly_method` and `adjusted_kelly_certification` (`PORTFOLIO_CERTIFIED`, `LEGACY_NOT_PORTFOLIO_CERTIFIED`, `RELEASE_METHOD_AS_RECORDED`); otherwise null with `adjusted_kelly_null_reason` (default `NOT_SUPPLIED_BY_RELEASE`). Never computed by the shared layer, never zero-filled.

**Status (presentation only).** From the model's recorded `action_class` and registry authority at quote time: `PRODUCTION_QUALIFIED` (QUALIFIED + champion + wagering authorized), `QUALIFIED_NOT_WAGER_AUTHORIZED`, `RESEARCH_POSITIVE_EV`, `LEAN`, `PASS`, `EVALUATED_NO_ACTION`, `NOT_EVALUATED_BY_MODEL`, `UNSCORED`, `BLOCKED`, `QUOTE_NOT_OFFERED`. `original_tier`, `model_action` and `recorded_role` stay unchanged beside it.

**Exports.** CSV = every row. Excel: `All rows` (every row), `Champion vs Challenger` (same quote side, releases side by side), `Positive EV view` (labelled view; never includes derived complements), `Provenance & Legend`. `new_vs_previous` ∈ NEW / UNCHANGED / PRICE_CHANGED / LINE_CHANGED / STATUS_CHANGED / NO_PREVIOUS_SHEET.

**Sport implementations.** NFL: `gambling/betsheets/nfl.build_frozen_sheet` (archived boards); regression sheet `tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv`.

### Per-market releases (2026-11-25, NHL)

A sheet has one row per quoted side × each release **registered for that side's market**. Where champion and challenger differ by market (NHL: Day-0 ML/PL/OU champions with ML V3 / PL V1 / V15 challengers), the sport builder passes `assemble(..., market_releases={market: (champion, challenger)})`. A moneyline quote is therefore never paired with a puck-line release. Sports with one release pair across all markets (NFL) omit the argument, and their behaviour is unchanged. A release with no adapter row for one of its own market's quotes is still emitted, as `UNSCORED` / `NO_ADAPTER_ROW_FOR_QUOTE`.

When a release supplies its own push probability (NHL Day-0 totals on integer lines), the row is `SCORED` with `push_probability_status=MODEL`, and EV and Full Kelly use it. This is in contrast to `CONDITIONAL_SCORED` (push unknown).

### Single-release markets and one-sided rules (2026-11-25, NCAAFB)

A market may have one shared release instead of a champion/challenger pair. NCAAFB moneyline and totals are such components, used by both spread configurations; the adapter asserts that both configurations' columns are identical before emitting one row per side. Rules that evaluate only one side emit `NOT_EVALUATED_BY_MODEL` for the other side, with the rule as reason (`RULE_EVALUATES_UNDERDOG_ONLY`, `RULE_EVALUATES_UNDER_ONLY`, `RULE_EVALUATES_HIGHER_SLOPE_SIDE_ONLY`). A rule that evaluated its side and passed is `EVALUATED` with the recorded reason.

The daily run writes a standalone interactive HTML view alongside the JSON and optional Excel. It provides Model, Market and Tier filters, a sort selector and a reset. The interactive positive-EV view defaults to descending EV with missing values last for numeric sorts. The NCAAFB daily projection can display other models' EV for the same priced contract, including negative EV and separately labelled conditional EV (given a decisive result). The complete Excel export retains the original ledger fields, the numeric comparison columns, and any source-provided missing reasons.

