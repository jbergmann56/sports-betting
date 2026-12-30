# Shared bet-sheet output contract

For NBA, use the [same sealed run and renderer](nba-shared.md) for Claude and Codex, including price comparison and full exports.

## NFL full and inline delivery

Use [one verified NFL run](nfl-inline-layout.md) for both presentations. Keep the full scheduled exports. The scheduled compact companion and on-demand chat board share one renderer, the original release and the same account evidence. A companion error must be visible and retried against that exact run. Never regenerate model values to resolve a display disagreement.

## NCAABB shared publication • December 26, 2026

For [both entry profiles](../sports/ncaabb.md#shared-daily-and-manual-betsheet--december-26-2026), read ledger.json once per delivery. Use inline.html and master_betsheet_pos_ev.csv or .xlsx in that same publication. Capture writes at the run root and manual research under publication/. Retain full exports separately. The ledger retains every unavailable, blocked, unevaluated and nonpositive row. The master positive subset preserves the first 24 standard columns plus sport fields and separate tracked windows. Verify the delivery hashes before consumption.

The [shared table](all-sports-inline.md) and master use original linked settlement counts and net P&L. The [tracked period](tracked-cash.md) opens September 19 CT or the first verified September 20 CT boundary for the documented missing day. Unsupported periods remain blank. Report four complete weeks independently. Comparisons from an explicitly supplied retrospective review are labeled research, excluded from verified totals. No conversion creates ticket status, sizing or model permission. The older December 23 entry below describes the initial implementation.

## NCAABB live daily sheet · December 23, 2026

`python -m gambling daily NCAABB` writes the shared contract-v2 sheet through `assemble`. It has every quoted side × the V4 champion, in the same columns as NHL, without cash columns. Preparer blocks keep their reason (`PREPARER_BLOCKED: …`).
- **Pregame basis:** the latest quote time in the capture, recorded in the manifest `pregame_check`.
- **Unpriced market:** keeps null EV and Kelly; it never gets a zero or an assumed price.

The standard 24-column tab and cash windows are still open. See [NCAABB](../sports/ncaabb.md#live-daily-pipeline--python--m-gambling-daily-ncaabb-2026-12-23).

## NCAABB daily candidate · December 21, 2026

The [season 2027 research command](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) preserves the shared eight-column display and complete workbook. Require a completed daily.json receipt with matching output hashes and cash revision before using a delivery. Keep missing quotes, blocked inputs, unevaluated V4 complements and scored nonpositive totals separate. Display T-Rank comparisons independently. Unverified V4 prices carry zero adjusted Kelly on scored rows. V5 adjusted Kelly remains unavailable. The official intake path cannot authorize scores. No replay changes original links, cash or release status.

## Optional NCAABB retrospective comparison · December 21, 2026

For the owner's explicitly requested research comparison, the History menu switches the last two cells and cash sorting together. The initial comparison view uses similar historical tickets with positive retrospective EV for that model, the same market and side, and matching spread line sign or moneyline price sign. Totals use Over or Under. This comparison crosses season stages and is labeled separately. Retrospective segment requires a nonempty identical segment and the same season stage. Verified original restores the original release-attributed values. The verified-only default remains unchanged without an explicit comparison manifest.

Retain all original columns in Excel, JSON and the positive CSV. Append two four-field comparison groups in Excel and the CSV. The JSON comparison array follows allContracts order. No comparison appears on an unscored or blocked contract. The optional display uses the same eight visible columns. Other sports do not supply cashViews and remain unchanged.

## NCAABB manual research export · December 21, 2026

The [manual workflow](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) produces the [eight-column view](all-sports-inline.md), positive CSV, full Excel and JSON from a single revision. A separate manifest binds the files. The blocked view opens all contracts with reasons in details. A scored board opens positive EV. Full workbooks retain both spread sides and prices, missing pairs, original timestamps, tip source, independent moneyline comparisons, attribution coverage and provenance. The explicit partial-year option labels its actual start and preserves the separate calendar check.

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session.

The [shared eight-column betsheet](all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules. Each inline table saves and resets its filters independently by root ID.

For the [NFL Phase 11 projection](nfl-inline-layout.md), keep eight columns. Show role and status under the model, original segment count and P&L per bet in expanded details, and only evidence-backed amounts in the two cash windows.

The [NFL ticket companion](nfl-positions.md) is a private read-only view outside the eight-column inline board. Timestamp every exposure snapshot, preserve unknown states outside verified coverage and count gross risk once per ticket. Separate duplicate imports from distinct positions.

The [NFL performance dashboard](nfl-performance.md) is a separate private settlement report. Keep the eight-column in-chat view unchanged. Account totals count primary tickets once. Label repeated model views explicitly and never sum them across releases.

The [NFL history overlay](nfl-inline-layout.md#phase-12-price-history) adds transition labels and expandable evidence without adding columns, changing existing filters or updating sealed exports. Other sports retain their own evidence rules.

For NFL v4, [retrospective ticket views](../sports/nfl.md) live outside the sealed run and retain its original authority and signal history.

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

Account settlement facts stay on a separate cash worksheet. Placement-to-settlement accounting may use only a unique exact shared sportsbook wallet reference with matching risk; retain wallet deltas by fund type and the resulting wallet net separately from model rows. Without an explicit verified ticket-to-prediction link, model attribution and current-board cash P&L remain blank or blocked.

The positive-only interactive payload must expose the selected signal's own EV and EV basis beside Champion/Challenger comparison values, original source action, current score status/reason, model authorization, and coverage reasons for unavailable historical cash/paper fields. Its CSV projection, JSON payload, and Excel inline-display sheet must agree on the displayed signal rows; the all-record ledger remains separately available.

## Preservation and display requirements

Store **every** scored market-side row, including positive/zero/negative EV, `Pass`, `Lean`, blocked and unscorable rows. A `Pass` is an evaluated eligibility decision; missing inputs are `UNSCORED` or `BLOCKED`, never silently omitted. Render sportsbook lines and model values exactly at each original quote/score time. Ties/pushes refund when the applicable Bovada market rule says so; distinguish settle outcomes from probabilities.

Default chronological order is scheduled start (Central Time) then sport/event/market/side. The positive-EV in-chat summary is a **view**; Excel/CSV exports must include all records, full/adjusted Kelly when computable, original tier, model, statuses and source identities. A challenger or outside-model comparison is shown only if it has a real sourced/reproducible value; never fabricate an outside forecast.

For the NFL manual workflow, the interactive positive-EV view also carries the board status and numerical EV coverage by model role. An empty positive view can represent a blocked or partly scored board.

For manually pasted NFL odds, a matchup/date/time that does not resolve to exactly one scheduled event remains in the all-contract audit with blank official event identity and kickoff, plus `BLOCKED` status and a reason. It must not be dropped or attached to a nearby/different scheduled event. A schedule match without independent kickoff verification is also blocked from scoring.

For NFL, a chat receipt or processing time is separate from the time the lines were read. A receipt alone leaves the quote time blank, freshness `HISTORICAL_OR_UNVERIFIED`, and scoring blocked with `MISSING_PREGAME_RECEIPT`. A user-supplied read time describes a manual observation only. A different capture can corroborate the kickoff without supplying a time, price or bookmaker quote ID for that observation. Preserve previously sealed runs and document corrections separately.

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

### NHL V11 pasted-board compatibility view (draft)

The native V11 output is a separate research compatibility view, not a normalized shared-schema replacement. Inline Betsheet is the chronologically sorted positive-EV view; Inline All Scored retains every row, including Pass, Lean, unavailable, zero and negative EV. Grand Salami retains all supplied sides, with market-side actual P&L distinguished from model attribution. Baseline EV, Full/Adjusted Kelly, actual dollars, paper units, counts, cutoffs, original tier and source status remain alongside each applicable row. Blank values stay blank. The strict pasted-board adapter requires all attested games and complete paired main markets; partial-board handling and live quote certification remain separate gates.

NHL V11 partial mode conserves every expected model-side slot for the attested schedule and every supplied GS side. Missing/incomplete games are explicitly blocked with known prices preserved, no inferred line or model output, and no eligibility. The positive-EV view excludes blocked rows. Grand Salami is blocked, not rescaled, when slate coverage is incomplete. This is a conservative fallback until within-game market dependency parity is independently verified.

For NHL V11 partial mode, independently supported Day-0 pairs may replace blocked slots using the frozen scorer's original functions. The derived output distinguishes recovered research rows from native rows and remaining blocked records, retains source provenance and original tiers, and may include exact saved external EV and historical segment aggregates. No implied substitute market or price is allowed. Other incomplete-game models and aggregate slate markets remain blocked unless independently validated.

NHL standalone output acceptance separates verified scoring from Excel delivery. Retry uses only manifest-pinned accepted CSVs, receipts and diagnostics; no re-scoring, quote refresh or database access. A failed renderer retains the full score ledger and records a separate delivery error. Never present a missing or failed workbook as complete. A previously accepted research snapshot is not a current quote solely because the workbook is regenerated.

The NHL aggregate feed adapter may recover six Grand Salami sides from the exact selected raw captured event only when dated official-time settlement rules, schedule membership attestation, valid paired prices/lines and pregame freshness are documented. Unrecognized rule schemas or incomplete aggregate pairs remain blocked in source audit; valid captured contracts with incomplete individual slate coverage remain explicitly blocked in the all-row output. A synthetic feed replay does not certify live source semantics.

The recovered V14 original Grand Salami empirical totals method is a historical replay diagnostic only: its residual-equality mass can be nonzero on half-goal contracts, where pushes are impossible. Do not emit it as an accepted settlement probability or operational EV/Kelly record. Preserve the existing frozen V11 research outputs pending a separately evaluated and reviewed coherent distribution.

NHL workbook delivery now requires a 35-field standardized output schema, row identity uniqueness and chronological primary views. The all-row and positive/GS views are verified cell-by-cell against the accepted CSV (numeric tolerance only for spreadsheet storage precision); blanks must stay blank and blocked forecast fields must be empty. No derived replacement Kelly or missing baseline. Real archived retry produced 18 sheets and independently passed 10,010 primary-view cell checks. Diagnostic tabs retain structural checks; no full diagnostic-cell parity claim.

NHL complete archived one-command acceptance passed (240 records, 43 positives, 18 sheets, 10,220 primary-view cells, byte-identical native scoring reference). Partial scoring produced byte-identical 240-row derived ledger and independently retried Excel successfully (10,010 cells); outer execution timeout interrupted the initial renderer. Each new delivery attempt persists started.json before invoking renderer; no final receipt means incomplete, never certified as delivered. Neither archive run establishes live quote availability.


## Interactive in-chat betsheet standard (user approved 2026-11-29)

Applies to every sport. Default view includes every calculated positive-EV model signal, including provisional/research, with verified and provisional evidence distinguished. Show All and model-specific filters with counts, a confirmed-new-only toggle, and sorting by scheduled Central Time (default), EV, historical actual P&L, or paper P&L. Unknown prior comparison is not confirmed new. Show displayed signal count, unique physical contract count (event/market/selection/line, independent of release), and arithmetic mean EV of displayed signals; no implied portfolio EV. Include time, selection/line, exact model release and role, original tier, EV, Full Kelly, Adjusted Kelly, actual historical segment P&L, actual P&L per bet, primary baseline EV (instead of paper P&L units in chat), evidence/status and change status. Keep source timestamps and odds in complete exports; nulls display as dash, not zero. Separate actual and paper results, report their cutoff and attribution; do not sum overlapping cohorts. All-row Excel/CSV remain unfiltered. Grand Salami supplied paired markets score independently of absent unrelated spread quotes when full-slate and frozen model dependencies are met; missing quotes remain unavailable, not Pass. No new authorization or model changes. This is an approved presentation specification, not a claim of implemented UI or replay parity.

Revision approved 2026-11-29: show primary baseline EV in chat even when unavailable; retain paper P&L units in complete exports. NHL primary PuckCast, secondary MomentumNHL; NBA Dunks & Threes with Hoops comparison; NCAABB T-Rank. Other sports use only established sourced baselines. Compare identical Bovada contract, price and settlement semantics; missing forecast or unsupported market stays null. Sorting by baseline EV may be offered; nulls last.

NHL copied Grand Salami header supports the original six-side layout and exact four-side layout with spread heading but no spread quotes (ML and totals paired). Do not require an unrelated spread or synthesize an unoffered contract. Complete attested schedule remains mandatory for aggregate scoring; partial slate blocks only the supplied aggregate sides. Implementation tests pending CI at this revision.

### ChatGPT manual sportsbook intake scope (2026-11-29)

User decision: sportsbook lines are always pasted by the user when operating through ChatGPT, including NHL Grand Salami. Automated Bovada and Grand Salami retrieval are excluded from ChatGPT acceptance requirements and deferred to the standalone scoring application. Earlier live sportsbook capture milestones are superseded for this interface only; retain existing capture code and manual intake validation. Automated official schedules, completed results and external forecast baselines remain in scope. Continue partial-slate delivery acceptance, baseline ingestion, modeldata integration and reproducibility; no statistical calibration or model promotion.


## Completed-result evidence (2026-12-03)

Official completed-result captures are supporting provenance for historical reconciliation only. They do not add or alter bet-sheet columns, EV/Kelly calculations, model tiers, bet status, authorization, or wager/account records. A result import must retain the raw-response hash, capture timestamp, source URL, and per-game evidence while preserving all previously recorded quote and score rows.
### Single-release markets and one-sided rules (2026-11-25, NCAAFB)

A market may have one shared release instead of a champion/challenger pair. NCAAFB moneyline and totals are such components, used by both spread configurations; the adapter asserts that both configurations' columns are identical before emitting one row per side. Rules that evaluate only one side emit `NOT_EVALUATED_BY_MODEL` for the other side, with the rule as reason (`RULE_EVALUATES_UNDERDOG_ONLY`, `RULE_EVALUATES_UNDER_ONLY`, `RULE_EVALUATES_HIGHER_SLOPE_SIDE_ONLY`). A rule that evaluated its side and passed is `EVALUATED` with the recorded reason.

### Registered releases without artifacts (2026-11-25, NBA R3)

A release that is registered for the sport but whose artifacts are missing still gets one row per quote. These rows have `model_status=BLOCKED`, a reason that starts with `ARTIFACTS_MISSING`, and no probability. The champion/challenger view therefore shows the missing challenger explicitly. No stand-in probability is ever reconstructed for it.

### NHL V11 offline compatibility output (2026-11-28, draft)

The V11 store-only runtime is a frozen saved-board compatibility path, not yet an implementation of the common v2 sheet schema. Its native all-scored CSV/Excel output must preserve every row, original model/tier, full and adjusted Kelly where available, external baseline EV, separate actual-dollar and paper-unit historical segment P&L, and Grand Salami rows with their research status. The runtime's source pins do not confer model release or wagering authority. A future normalized adapter must map release IDs and quote IDs explicitly, retain native values/provenance, and verify all-row parity before replacing this output. See [NHL V11 source authority](../model-data/nhl-v11-authority.md).

For the draft NHL compatibility path, a run using a modeldata research checkpoint emits a separate modeldata_state_pin.json receipt containing the exact source digest. Existing native V11 output hashes are not rewritten. An explicit research checkpoint is required unless the caller chooses an isolated compatible state file; no implicit latest selection or account fallback is permitted.

### Recorded eligibility flags (2026-11-25, NCAABB)

When a release records its own pre-bet eligibility decision (NCAABB V4 `stake_eligible`), `action_class` follows that flag: eligible means QUALIFIED. The model's tier label stays in `original_tier` and may differ (V4 marks some "Lean" rows eligible). The adapter never re-tiers. A difference between flag and label is documented in the sport file for review.

### Project-wide interactive ChatGPT presentation (2026-11-29)

User preference: use an interactive positive-EV table for NBA, NCAABB, NCAAFB, NFL and NHL. Default to All models, with model/release filters (Champion, Challenger, research or external baseline as applicable), counts derived from displayed rows, and an optional new-signals-only checkbox (off by default). Retain chronological Central Time ordering, odds, original tier, EV, Full Kelly, Adjusted Kelly when supplied, supported external baseline EV and new/existing labels. Distinguish conditional EV, unverified quote timing and research-only authorization; distinguish unavailable Adjusted Kelly from zero authorized stake. Keep all rows in Excel/CSV. UI filtering never changes model eligibility, data, settlement or authorization. This is a ChatGPT presentation preference, not an application implementation claim.
For an NBA manual board with a split Clippers history identity, Current Lines retains every affected quote with the status `BLOCKED_SPLIT_TEAM_IDENTITY`. Other matchups can still be scored.

Manual NBA boards may show historical reconciled cash totals and cash per bet. Market aggregates appear in P&L Summary. Scored rows receive cash attribution only with strict pre-bet release, market, and tier evidence. The earliest board quote time bounds the eligible settlements.

For an NBA cash segment, the account link must have the cleanser's exact-contract-and-price grade, its quote time must match the linked score at recorded millisecond precision, and its recorded original frozen tier must agree with the linked production-authorized score. Missing tier or a moved-price link leaves model cash P&L unavailable; market-level ledger amounts remain separate.

The manual NBA workbook status and run manifest identify ESPN-checked history or an offline snapshot. An unresolved or conflicting required result blocks the operational scoring run.

Open exposure is displayed only when a complete separate-account export window covers the board quote time. Reconstruct the open set from each NBA ticket's recorded placement and settlement times at that cutoff, including tickets now settled and excluding tickets placed later. A missing placement time that could affect the open set is `UNKNOWN_TICKET_TIME`; an uncovered cutoff is `UNKNOWN_COVERAGE`. Neither status substitutes zero.

## betsheet_run_v1 row contract (N2, 2026-12-07)

Implemented in `gambling/betsheets/contract.py`; tested in `tests/test_betsheet_contract_v1.py`. It is a **row contract only**: no scorer, tier, release authority or writer output changed, and no sport writes v1 files yet (single writer is N4). Plan and results: `docs/migration/NBA_RUNTIME_MIGRATION_PLAN_2026-12-07.md` §8.

**Columns.** `V1_COLUMNS` = the 54 shared columns (unchanged order) + 18 additive columns + a sport-prefixed extension (`nba_*`, 34 columns). Additions: `start_time_status` (`KNOWN` / `UNKNOWN_NOT_SUPPLIED`; an unknown start time is never filled in), `snapshot_label`, `evidence_category`, `verification_status`, `contract_id`, `adjusted_kelly_exposure_status`, `source_history_sha256_16`, `source_quotes_sha256_16` (the runtime stores 16-character prefixes) and the research overlay below.

**One row per (quoted side × release).** The row key is `(quote_id, model_release_id)`. A runtime workbook holds up to two rows for that key (an original-tier row and a broad-market research row); v1 merges them into one, so a contract is never counted twice. `validate_v1` reports duplicate keys.

**D1 — not evaluated is not Pass.** A side the frozen rule never evaluated keeps `model_status=NOT_EVALUATED_BY_MODEL`, `original_tier=NONE`, and no `p_*`, `ev`, `full_kelly` or `adjusted_kelly`. The runtime's `Pass` for such a side is a V3 broad-research label and lands in `research_tier`. The validator rejects a not-evaluated row with a tier or pricing.

**D2 — one Adjusted Kelly vocabulary.** `adjusted_kelly_certification` ∈ `PORTFOLIO_CERTIFIED`, `LEGACY_NOT_PORTFOLIO_CERTIFIED`, `RELEASE_METHOD_AS_RECORDED`. `adjusted_kelly_exposure_status` ∈ `OPEN_EXPOSURE_NOT_SUPPLIED`, `OPEN_EXPOSURE_APPLIED`, `UNKNOWN_TICKET_TIME`, `UNKNOWN_COVERAGE` (the account-export coverage rules above). A non-null Adjusted Kelly needs both; the runtime's free-text status is parsed into them and an unrecognized text is refused, not guessed. `SHADOW_ONLY` is not a v1 value.

**D3 — research probability is not a model probability.** The runtime's broad V3 probability goes in `research_p_win`, `research_p_push`, `research_p_loss`, `research_p_win_given_decisive`, `research_ev`, `research_full_kelly`, `research_tier`, with `research_probability_source` (`BROAD_V3_CALIBRATED`), `research_release_id` and `research_authorization=RESEARCH_ONLY_NOT_AUTHORIZED`. These never feed `original_tier`, `status`, stake or the frozen `p_*`/`ev`/`full_kelly` columns. They are separate from the `derived_*` complement columns, which by decision 3 carry no EV or Kelly.

**Positive-EV view.** A filter over the same rows (`positive_ev_view`): a row is shown once, labelled `ev_signal_basis` = `ORIGINAL_MODEL` when the frozen `ev` is positive, else `RESEARCH_BROAD_V3` when only `research_ev` is. This implements the 2026-11-29 standard (research signals shown and labelled) without the runtime's double listing.

**NBA merge.** `merge_nba_runtime(daily_rows, runtime_rows)` takes core columns from the daily sheet and the research and extension columns from the runtime rows. It raises `ContractError` when the runtime's original-tier row disagrees with the daily sheet (tier, probabilities, EV, Kelly, Adjusted Kelly), when the two paths disagree on whether the frozen rule evaluated a side, on an event-id mismatch (a synthetic `MANUAL:` id from a pasted board is exempt), or when any runtime row has no daily counterpart. Rows match on game, market, side, release, line and odds, so a pasted board without price IDs matches too. `RUNTIME_COLUMN_MAP` assigns each of the 66 runtime columns one destination (core, research, extension, key, check, split by row class, structural or derived); a test fails when a runtime column has none.

**Limits.** The runtime CSV marks a not-evaluated side only through its `Reason` text (`NOT_EVALUATED_REASON` in `nba_fullmarket.py`, pinned by a test) and does not say which rule skipped it, so the daily sheet remains the source of `status_reason`. `model_signal`, `model_action` and `action_class` exist only on the daily path. N4 builds v1 directly from adapter rows so neither is needed from a runtime CSV.

### v1 additions for N3-N5 (2026-12-07)

| Column | Meaning |
|---|---|
| `run_id` | Daily run folder id |
| `source_kind` | `USER_PASTED` / `PUBLIC_FEED_CAPTURE` / `ARCHIVED_CAPTURE` |
| `quote_freshness` | `CAPTURE_TIMESTAMPED`; `USER_ASSERTED_PREGAME` (pasted, as-of before a known tip); `HISTORICAL_OR_UNVERIFIED` (pasted, tip unknown) |
| `start_time_source` | `BOVADA_CAPTURE`, `BOARD`, `ESPN_SCOREBOARD (<capture>)`, or `UNKNOWN_NOT_SUPPLIED` |
| `board_sha256` | SHA-256 of the raw supplied board (stored in the run folder) |
| `cash_pnl`, `cash_stake`, `cash_n_bets`, `cash_pnl_per_bet` | Accounts database only, strict pre-bet release/market/tier links; null otherwise |
| `cash_coverage` | Always filled: evidence basis and coverage, or the reason the cash values are null |
| `open_exposure_status`, `open_exposure_count`, `open_exposure_risk` | Count/risk only when `COVERED` (accounts export covers the quote time) |

Validator additions: vocabulary of `source_kind` and `quote_freshness`; cash values require `cash_coverage`; exposure counts require `COVERED`.

## NFL recovery checkpoint (draft only)

The provisional exporter stages all model-contract records plus a positive research-proxy view. Proxy values must not be relabeled as release-authorized EV. Missing nfelo, Adjusted Kelly and account attribution remain null; a signal row identifies the model used for Kelly. See `docs/handoff/NFL_RECOVERY_CHECKPOINT_2026-11-28.md`. The production contract above is unchanged.

The daily run writes a standalone interactive HTML view alongside the JSON and optional Excel. It provides Model, Market and Tier filters, a sort selector and a reset. The interactive positive-EV view defaults to descending EV with missing values last for numeric sorts. The NCAAFB daily projection can display other models' EV for the same priced contract, including negative EV and separately labelled conditional EV (given a decisive result). The complete Excel export retains the original ledger fields, the numeric comparison columns, and any source-provided missing reasons.



Complete NCAAFB exports use case-insensitively unique headers so common
CSV readers can import them without rejecting the file. Compact display fields
remain Tier, EV, Segment, and Market; parallel source fields use model_tier,
model_ev, model_segment, and model_market. Values are preserved separately
even when they happen to match.

### NHL CLI entry point (2026-12-08)

`python -m gambling nhl <tool>` dispatches to the existing NHL bet-sheet modules without changing their inputs, outputs or the scored-market contract. See [docs/sports/nhl.md](../sports/nhl.md).

### NCAABB read-only cash export (2026-12-07)

`gambling/betsheets/ncaabb/cash_reference.py` exports settled NCAABB cash from the accounts database (schema 4) without writing to it. It checks the source hash, backup, DQ run, market controls and integer cents. Cash is assigned to a model segment only when the original score, the pregame quote and the ticket placement time are all verified in order; other cash stays unattributed. Outputs are account data and stay outside Git. It changes no model, tier, EV or authorization.

## master_betsheet_pos_ev (NBA, user requested 2026-12-08)

Every NBA run also writes `master_betsheet_pos_ev.csv` and `.xlsx` (`gambling/pipeline/nba_master.py`): a presentation of the `betsheet_run_v1` positive-EV view, never a separate computation. Columns: Date, Time CT, Selection, Model, Segment, EV, D&T EV, Hoops EV, Cash P&L (look-back), P&L/Bet (look-back), Full Kelly, Adj. Kelly, Qualification. Highest EV first within a date.

- Frozen-model signals show the model's EV, Full and Adjusted Kelly. Research-only signals show the research EV and Full Kelly, and no Adjusted Kelly.
- `Qualified` only for `PRODUCTION_QUALIFIED`; everything else is `Research`.
- Cash columns are the look-back (`cash_retro_*`, RETROSPECTIVE_CURRENT_AUTHORITY) figures for the row's release, market and tier, labelled in the header; they are not results of following the picks and are never mixed with strict pre-bet cash, which stays in `betsheet_v1`. They change only when the retro report is regenerated. Missing values show as a dash, never zero.
- No bet-status column (user, 2026-12-08): nothing can be attributed to a row until a wager is placed.
- The file covers one run's slate; it does not accumulate across dates.

### NBA authoritative fields (2026-12-08)

The NBA daily sheet follows `docs/betsheets/nba-authoritative-fields.md` (adopted by the user 2026-12-08), shared by Claude and ChatGPT. It supersedes the 2026-12-08 `master_betsheet_pos_ev` choices recorded above where they differ: Bet Status is restored as the actual wager status from the ledger (not attribution); actual pre-bet cash and look-back research cash are separate columns; Qualification uses Production-qualified / Challenger / Research / Shadow / Pass; Signal Status adds REMOVED. Bovada lines: the morning run captures them (user decision 2026-12-09, superseding the 2026-12-08 manual-only rule); a pasted board can replace the capture.

### Bet-sheet standard (2026-12-09)

The NBA sheet is the standard for every sport's migration: `docs/betsheets/betsheet-standard.md` (one sheet per run, short-sheet columns, research once under its layer, Adjusted Kelly with basis, three statuses, archive and reproduction, weekly account P&L).

### NFL interactive candidate · December 18, 2026

Use the [NFL weekly review](../sports/nfl.md) for comparisons. Keep the short sheet and all-row V1 export. The additional interactive HTML exposes model probability and basis, odds, segment cash per bet and sample size, prior line, price and EV, nfelo values and availability, qualification, signal and bet status. Positive EV is the default. Filtered counts use contract IDs within the current capture. No display operation changes eligibility or the stored rows.

### NFL week pipeline v4 · December 18, 2026

- Each NFL V1 row, including excluded rows, gets a stable `contract_id`. The NFL prefix and SHA-256 identify the bookmaker, event, market, side, selection-oriented line and American price. Numeric formatting differences do not change the ID. Release ID, bookmaker quote ID and quote timestamp remain separate. Compare releases by contract within a capture. Track price movement across runs by event, market, side and release.
- The manifest records both `positive_ev_rows` and `positive_ev_contracts`. Removed rows stay visible but are excluded from active counts and mean EV. The HTML summary uses the filtered model rows and separate conditional and unconditional means. The default order follows the V1 chronological order.
- The standard first 24 short-sheet columns keep their order. The appended fields include Odds, Contract ID, Full Kelly Basis, Release Adjusted Kelly and nfelo EV Basis. The standard Adjusted Kelly display may show the explicitly uncalibrated quarter-Kelly shadow. Release Adjusted Kelly and V1 `adjusted_kelly` remain empty when unavailable. A conditional EV has no assumed tie rate. The external binary moneyline estimate is provisional and carries no scoring authority.
- Challenger and shadow positive actions retain their roles. A champion moneyline with unknown tie probability and a qualifying frozen action receives `QUALIFIED_NOT_WAGER_AUTHORIZED`, displayed as Research. Original authority and action fields stay intact. See the [NFL reporting specification](../sports/nfl.md).

### NFL short sheet and run archive (2026-12-10)

The NFL short sheet adds `P&L Current To` after Historical Bet Count, as the bet-sheet standard requires. NFL run folders are sealed and can be reproduced from their stored inputs. No `betsheet_run_v1` column changed.

## NFL standalone tools entry point (2026-12-10)

`python -m gambling nfl <tool>` is routing only over the existing NFL tool modules (see `docs/sports/nfl.md`). The `betsheet_run_v1` contract, columns and statuses are unchanged.

## NHL archived run pins (2026-12-11)

NHL archived V11 runs are pinned as research runs, never as live runs, and never include account data. Pinning proves byte integrity only; scoring authority and wagering stay with the releases' registry status (V11 is a CHALLENGER with none).

Recovered NHL runs (2026-12-11) are pinned with model-only score ledgers: account P&L columns are dropped before storage and only their names are recorded. Recovered runs are labelled RECOVERED_NOT_ORIGINAL and are never replay evidence.

The NHL overnight rehearsal (2026-12-13) never runs at the same time as a bet-sheet task (it waits for the NBA and NFL tasks) and never writes the live database.

## NBA market coverage and presentation — 2026-12-18

NBA inserts American Odds after Selection on the short sheet. Render the
[NBA inline view](nba-inline-layout.md) in chat from the same master rows.
The full native model still requires six sides. A partial market pair can only
populate the research fields. It carries no native tier or adjusted sizing.

### Intraday NBA comparisons (December 18, 2026)

The noon and 5 PM refresh uses the same sheet writer with a prior sealed public-feed
snapshot per slate. Match event, market, side and model release, requiring team agreement.
Changes show the source timestamps, quote IDs, line and price separately. EV deltas are
percentage points only within the same basis. The movement file retains both model views
and must not be counted as unique opportunities. Missing evidence means unknown.
The [morning certification](../operations/morning-routine.md) has its own log.

For [NBA chat delivery](nba-inline-layout.md), keep the shared eight columns across single and combined dates. Exclude started games from active intraday rows and preserve the original snapshot and event exclusions for audit.

NBA [closing-line observations](../operations/nba-clv.md) are an audit supplement. Keep their probability changes and point moves out of model EV, the eight-column display, authorization and cash.

### NCAAFB 2026 postseason research

The [postseason refresh](../sports/ncaafb.md#december-2026-postseason-research-refresh)
shows kickoff in Central time, matchup on totals, signed price and a separate
Score column. Game coverage counts unique offered sides and model rows separately.
`SCORED_EV` includes zero and negative EV. `SCORED_CONDITIONAL_EV` excludes
pushes and remains outside the unconditional positive view.
`EVALUATED_NO_PROBABILITY` means a rule was checked and passed without a
forecast. `UNSCORED` preserves the blocking reason. Missing SP+ and
unreconciled cash fields stay blank. The positive view confers no authorization.

The SP+ unverified tab is a comparison restricted to confirmed moneylines.
The Changes tab compares the most recent prior completed live refresh with
the current one by bookmaker event, market, side and model. A new or removed
event has a separate change label. Market moves in the summary count each
side once even when multiple models share its line. The positive view always
uses the internal model's unconditional EV.

Paper results select the last eligible pregame observation per ESPN game,
side, market and model. Score and quote must predate kickoff. Conditional
predictions use decisive games in a separate segment. Paper performance
counts physical games separately, shows win Brier, flat units and ROI,
and reports the mean single-contract return times the supplied Kelly fraction.
A missing adjustment remains blank. Neither flat units nor the Kelly
diagnostics describe actual wagers.

The Account only tab gives reconciled pregame main-market singleton ticket
totals. Locked and unlocked cash are separated from bonus wallet changes.
Model P&L fields require reviewed source links. Repeated segment aggregates
on a sheet must never be added together. Keep workbooks, JSON, logs, CSV
and analysis reports private.

### NCAAFB morning comparison

The combined daily ledger preserves all ten R13 records per listing and adds
one row per phase per side for spread, moneyline and total. The resulting
22 base rows describe six contracts per game. Verified post-seal sheets add
two postseason challenger moneyline rows per listing. Each comparison column requires
the same quote identity and price. An original pass remains a pass even if
one of the research releases scores the contract. Unsupported inputs remain
unscored. Positive EV counts signals separately from distinct market sides.

The shared eight-column view opens on Positive EV and includes All rows,
model filters and expandable probability, status and quote details.
The combined workbook includes full and adjusted Kelly and separate Phase 6,
Phase 7 and (when included) Postseason challenger EV columns. Movement for each phase uses only its own previous
daily ledger. Parent paper and account reports retain their original scope.
No cash data is transferred to a new model. The nested receipt pins the
parent, releases, implementation and output hashes.

### NCAAFB postseason challenger context

The morning combined sheet shows one research outlook per listed game in
the expandable Postseason challenger section, in each matchup's details,
in the workbook tab of that name, in `complete_export.json` reports and in
`postseason_challenger.csv`. The section covers all listings independently
of positive-EV filters. Show frozen away win probability, its home complement
and the projected away minus home score. Blocked games have blank numbers
and a reason. The nested receipt records the study hash and coverage.
For boards selected after verification and sealing, add both full-game
moneylines to the same eight-column view. Preserve each original record.
Only the two-way win forecast supports pricing. Do not use projected margin
as a cover probability or project totals. Track movement within release,
market, game and side. Blocked records show a reason and blank pricing.
Missing study or pre-seal selection retains the original 22-row layout.

## NBA linked cash · candidate /5

An outdated link run blocks linked NBA cash until relinked. Keep values blank and show the coverage reason. Preserve settlement separately. See [NBA attribution verification](../reconciliation/2026-12-21-nba-p0-verification.md).

### Primary NCAAFB output · December 21, 2026

Fresh morning runs publish the combined interactive board, workbook, positive
CSV, coverage, display exports and analysis report at the top of the run.
Use `primary_receipt.json` to confirm publication and verify the files.
The eight-column board retains its Positive EV default. Count strictly
positive unconditional EV rows by model and market. Deduplicate by event,
market and side for distinct selections, and by event for games. Report
the intersection of Phase 6 and Phase 7 selections separately. Count priced challenger moneylines under Postseason challenger. Exclude
game outlooks, conditional estimates and missing EV from signal counts.

The original ledger `all.csv` and `run_receipt.json` stay at the root for
tracking and grading. Their scope is R13 only. The sealed R13 reference views
live in `original_r13/`. The combined ledger is `daily_betsheet/all.csv`.
The nested receipt pins its parent and the primary receipt pins both.
Prior outputs, model eligibility, EV, Kelly, account data and score history
remain unchanged. A separate historical export must use a fresh directory.

## NCAABB running account history

A configured export verifies current sources at export time. Its only cash cohort is frozen V4 version, market and exact structural segment with an explicit verified original link. Distinct settled references are counted once per cohort. Repeated board rows may overlap. Empty and unsupported periods stay null. Coverage of the four completed Monday–Sunday Chicago weeks and the calendar year is tested independently. Only the latter requires continuous coverage beginning January 1. Neither a live ticket nor a void, challenger signal or price-only match contributes.

## NBA cash windows · December 21, 2026

The NBA private delivery extension carries independent 4W and YTD ticket counts, net dollars and coverage metadata. Scoring records exclude the `nba_cash_` fields. Preserve the original model columns and the eight-column display. See [NBA window rules](../reconciliation/2026-12-21-nba-cash-windows.md).

### NCAAFB shared publication

The scheduled and on-demand combined views use one run. The master positive
CSV is copied to the run root alongside the unmodified positive ledger.
Use the master projection for Bet Status, Signal Status, Qualification,
Model Role and portfolio sizing basis. Historical cohort coverage alone
cannot identify a placed ticket. The first 24 master columns are unchanged.
The added Three-model ML consensus flag identifies the selected model rows.
The combined workbook, all and positive CSV paths remain stable. Two
additional current files are NCAAFB_master_betsheet_pos_ev_current.csv and
NCAAFB_three_model_moneylines_current.csv. Publish current copies only after
primary receipt validation. Consult the current manifest for per-file status.

### NCAAFB three-model moneyline consensus

The optional View entry uses the same eight visible columns, chronology,
details, role and status filters as Positive EV. Its membership is computed
before display filtering. Retain exactly three original model signals on
each qualifying moneyline. The [NCAAFB specification](../sports/ncaafb.md)
defines the common quote and frozen release requirements. No average EV,
new probability, promotion, new ticket attribution or new stake is implied.

The combined and primary receipts include `consensus_selections` and hashes
for the separate HTML and CSV. The primary publisher checks membership
against the sealed all-record ledger. Existing archives without the view
remain readable. Other sports keep their existing view choices.

### NCAAFB moneyline rule (`ml_rule`)

Input: a Bovada board (`board_input.json` or paste-board CSV) and an R13-schema schedule. Output: one JSON row per full-game price pair with status `SCORED`, `NOT_MODEL_SELECTED`, `UNSCORED_SRS_GATE` or `UNSCORED_MISSING_PRICE`, `gate_version`, `adjusted_kelly` null with status `UNAVAILABLE`, `production` `NO`. A favorite with no engine rating is never filled from another source.
## NCAAFB cash cells (2026-12-22)

The NCAAFB inline view fills `four` and `year` only from verified original pre-bet cohort links (release, market, segment) through the shared window rules; every other state is a dash with its status. See `docs/betsheets/attribution-spec.md`.

NCAAFB cash cells show a YTD figure for `VERIFIED_TRACKED` as well as `VERIFIED`; the YTD start date is in the coverage text.

## NCAAFB workbook cash datapoints (2026-12-22)

`standardized_betsheet.xlsx` carries the shared window columns (`4W bets`, `4W P&L ($)`, `YTD bets`, `YTD P&L ($)`,
`4W coverage`, `YTD coverage`) next to Adj. Kelly on every record sheet, stored as numbers (blank = no verified link or
unsupported coverage, never zero). `Hist. P&L` and `$/Bet` repeat the YTD cell when the status is
`VERIFIED_PREBET_LINK_WINDOWS`. Two sheets are added: `Account cash` (one line per release, market and segment cohort:
bets, P&L, status and window dates, cutoff, import, link run) and `Cash link coverage` (NCAAFB tickets by attribution
class and reason from the link run). Overlapping cohorts are never added.

## NCAAFB Model Comparison and SP+ Benchmark sheets (2026-12-22)

The daily workbook adds `Model Comparison` (one row per priced contract; each model role's EV, conditional EV and
status or reason; agreement) and `SP+ Benchmark` (moneylines; published SP+ probability, margin, status and source beside
native p_win and the difference). Values are copied from ledger rows; blanks are not zero; SP+ remains unverified external
evidence. See `docs/handoff/NCAAFB_ARTIFACT_RECONCILIATION_2026-12-22.md`.

SRS roles (2026-12-22): internal SRS is the moneyline gate input; published SRS is a comparison check only.



### NHL date-scoped and partial delivery

The NHL manual runner publishes a manifest-bound data-readiness report independently of display and Excel delivery. Missing optional evidence is not a zero value or certification. In explicitly requested partial-update mode, started games remain unpriced blocked records, and incomplete slate coverage blocks Grand Salami. Unquoted and started games are distinguished. Mixed-date intake requires explicit canonical slate dates; history cutoffs and external forecast inputs are bound separately per slate. Combined display identity includes the Central slate date, and source manifests and row counts must reconcile before CSV/JSON delivery. Combined Excel uses the same native field formatting plus a date column and separate date-readiness evidence; workbook cells are validated against accepted rows before exclusive publication. Retries do not rescore or rewrite accepted source receipts. Actual cash P&L remains dollars, missing Adjusted Kelly remains unavailable, and no model promotion or wager authorization follows from this delivery contract. Offline acceptance does not establish live price freshness, full historical coverage or actual ledger completeness.

### NHL official schedule evidence sources (2026-12-22)

NHL schedule evidence for the pasted-board runner may come from the official score endpoint (`/v1/score/{date}`, source `NHL official score API`) or the official schedule endpoint (`/v1/schedule/{date}`, `gameWeek` schema, source `NHL official schedule API`). Either source is verified byte-for-byte against its saved `official_raw.json` before scoring; any other source stays caller-attested. Captures send browser request headers. Row contract, scoring and authorization are unchanged.

### `_current` copies for external tools (2026-12-22)

Every new sheet is also copied, unchanged, to `data/daily/<SPORT>/<SPORT>_betsheet_pos_ev_current.*` and `<SPORT>_betsheet_all_current.*` (NCAAFB: `NCAAFB_betsheet_current.xlsx` and the two CSVs), with `<SPORT>_current.json` naming the source run and hashes. Columns are exactly the run's own sheet files; the copies add nothing and are not evidence. See `docs/operations/morning-routine.md`.

## NCAAFB standard short sheet (2026-12-22)

The NCAAFB daily workbook now carries `master_betsheet_pos_ev` (also `master_betsheet_pos_ev.csv` in the run folder): columns 1-24 of
`betsheet-standard` section 2 in order, then NCAAFB additions (P(win/push/loss), line, odds, conditional EV, quote and score times, 4W cash).
Baseline = published SP+ (moneyline, unverified), Adjusted Kelly = dash with basis (joint optimizer not recovered), Qualification, Bet Status
(linked tickets by event, market and side) and Signal Status (against the previous sealed run) are separate fields; the look-back columns are
dashes with the reason printed under the table.

### NHL short sheet (2026-12-23)

NHL now writes `master_betsheet_pos_ev` with the standard columns 1-24 (external baseline PuckCast) and NHL additions after column 24, plus `betsheet_v1.csv`. See `docs/sports/nhl.md` (C).

- NHL: `python -m gambling nhl morning` (A, 2026-12-23) produces the master sheet and `_current` copies on the shared schedule. It is research-only (CHALLENGER, $0).
- NHL actual cash (columns 12–15) and Bet Status (20) come from the shared linker (/7) and `cash_windows`, from sealed `nhl morning` runs only (D, 2026-12-23).

NCAAFB scheduled run order (2026-12-24): finals fetch, capture and score (stop on failed capture), then ingest. No change to scoring or the sheet.

NCAAFB run folders are sealed after publish (2026-12-24); no change to scoring or sheet content.
- NHL `nhl morning` ends as `NO_GAMES` (exit 0) on days with no games on the official schedule; nothing is scored or recorded (2026-12-24).

NCAAFB run reproduction (2026-12-25): `python -m gambling reproduce <run folder>` re-runs the frozen R13 worker on a stored run and compares features, frozen rows and the `all.csv` model values within 1e-9. `bowls.run_frozen` takes the feature cutoff as an optional argument (default unchanged). No change to scoring or sheet content.

NCAAFB refresh records `refresh_error.txt` in the run folder when primary publication fails (2026-12-25).

NCAAFB postseason roles (2026-12-25): rows scored from 2026-12-26 05:19 UTC take their role from `model_comparison.role(row)`. The W8 postseason model is "Postseason champion" (Production) and the regular-season models are challengers; earlier rows keep `ROLES`. Qualification, Model Role and Adjusted Kelly Basis follow; sealed ledger fields are never rewritten.

## NBA ESPN BPI extension fields · December 26, 2026

`NBA_EXTENSION_COLUMNS` gains `nba_espn_bpi_ev` and `nba_espn_bpi_status`. Their runtime columns `ESPN BPI EV` / `ESPN BPI Status` are optional: they are listed in `nba_fullmarket.OPTIONAL` and mapped in `contract.OPTIONAL_RUNTIME_COLUMN_MAP` (kind `ext`), not in the 66-column `ORDER`/`RUNTIME_COLUMN_MAP`. Only runs that look for an ESPN BPI capture write them; scheduled `daily NBA` runs do this by default. The archived golden runs keep their 66 full-market columns byte for byte. When the columns are absent, the v1 fields are null and `nba_v1` fills the status with `NOT_SUPPLIED: no ESPN BPI capture taken before this run`. A specific status (`UNAVAILABLE…` or `SUPPLIED_UNCERTIFIED…`) is kept as written. `validate_v1` rejects a BPI EV without a status. They are an outside comparison like `nba_dunks_threes_*`: no core field, tier, authorization or Kelly value depends on them. Source and chronology are in `docs/sports/nba.md`, "ESPN BPI EV".

### NCAABB capture comparisons • December 26

The [daily workflow](../../gambling/betsheets/ncaabb_operational/DAILY_WORKFLOW.md) accepts a reviewed, pinned comparison bundle. Both assistants read the same sealed rows. Preserve eight inline columns and the master positive set. Show capture comparisons in details and a separate research worksheet. No evidence means no comparison.

NCAAFB master_betsheet_pos_ev lists signals positive in the previous run and not positive now as Signal Status REMOVED, values from the change record, other columns dashed (2026-12-26).

NHL shared-capture intake (2026-12-26): a Bovada event whose own status is `U` (the normal pregame state on the feed) is accepted alongside `O`; any other event status stays refused. No column, field or row-status contract changes. See `docs/sports/nhl.md`.
- NHL: one projection (`board.project`) feeds the master workbook and the eight-column inline board. Each delivery is sealed under `board/<revision>/receipt.json` and verified before display. From Week 8 (2026-12-20) the display roles put Week 8 Structural first; original roles, tiers and authorization are kept (2026-12-26).
- NHL intake: shared-parser "duplicate main market" warnings for composite alternate or prop ids are not ambiguity when every kept quote has a numeric market id. Any other warning still blocks the event (2026-12-26).

NHL partial-slate refresh (2026-12-28, owner decision): a 4:30 PM run whose official schedule is a partial update scores only the games still pregame. The excluded games, `slate_mode` (`FULL` or `PARTIAL`) and an explicit `NO_ELIGIBLE_PREGAME_GAMES` receipt are recorded. Grand Salami is never freshly scored on a partial slate. Columns and row statuses are unchanged (`BLOCKED_GAME_ALREADY_STARTED` already existed). See `docs/sports/nhl.md`.

## Cash-history freshness gate (all sports) · December 28, 2026

Every cash column in every sport and format comes through `signal_links` (NBA, NHL, NFL, NCAAFB) or `verified_cash.add_cash` (NCAABB). Both now apply `gambling.accounts.freshness`. When a newer backup or weekly export shows the database is stale (`STALE_DATABASE`), or the database disagrees with the latest valid export (`RECONCILIATION_MISMATCH`), the cash values are withheld and every 4W/YTD status shows that reason. Scores, EV, Kelly and authorization are unaffected. The CSV, Excel, HTML, JSON, inline and current copies all read the same sealed rows, so they inherit the same status. Each run's receipt goes to `data/reports/cash_receipts/` and stays out of the sealed folder. Details and the status table: `docs/betsheets/tracked-cash.md`.

Publication check (all sports, 2026-12-28): every `_current` publish is followed by `gambling.ops.verify_publication`. It reads the published files themselves and checks the pointer, the hashes against the pointer, sealed run and Drive, that the all-rows workbook equals its CSV on every cash column, that cash columns are present, and that the sheet's import and link run match the receipt. A locked copy is labelled with its age. Drive defaults apply only on Windows. Results go to `data/daily/_status/publication_<SPORT>.json`. See `docs/operations/morning-routine.md`.

Fixes from the first unattended runs (2026-12-29):
- **NCAABB cash columns.** The shared writer now appends NCAABB's verified-cash columns to the published sheet; before, only NBA's extra cash columns were written.
- **NHL V11 output.** Frozen V11 CSVs are read as UTF-8, then cp1252 (`gambling/betsheets/nhl/v11_text.py`).
- **Run names.** `gambling.ops.run_identity` resolves an NBA board's slate folder and NHL's `capture/scored` to their run.
