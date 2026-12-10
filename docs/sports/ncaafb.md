# NCAAFB — model and bet-sheet authority

**Archived source:** `legacy_models/ncaafb/authority.json; legacy_models/ncaafb/score_both.py`  
**Working scope:** NCAAFB point-in-time SRS and market-specific authority  
**Current certification:** frozen-replay adapter `gambling/models/ncaafb/w8plus_legacy.py` reproduces the archived Nov 2 (Week 10) output exactly (golden `NCAAFB_20261102`). It covers that archived board only; new weeks need the live inputs listed below.

## Frozen Week 8+ adapter (2026-11-25)

| Market | Release | Registry role / wagering | Side the rule evaluates |
|---|---|---|---|
| Spread | `NCAAFB_SPREAD_PP_V2_20261028` | CHAMPION / authorized (provisional, Health "Watch") | Higher-slope team; eligible if underdog and \|Z\| ≥ 1.243 |
| Spread | `NCAAFB_SPREAD_CONTINUOUS_V1_20261023` | CHALLENGER / not authorized | Same |
| Moneyline | `NCAAFB_ML_W8PLUS_RULE` (shared by both configurations; asserted identical) | CHAMPION / authorized | Underdog in the +250..400, total 45..55 regime |
| Total | `NCAAFB_OU_RESEARCH` (shared; asserted identical) | RESEARCH / zero allocation | Under when PFPA − total ≤ −5 |

- **What runs:** the unchanged `build_features.py` and `score_both.py` (hash-pinned), on the archived inputs (hash-checked against the fixture manifest).
- **Quotes:** built from the archived raw Bovada coupon response, with outcome price IDs as `quote_id`. Every price the scorer read from `quoted_lines.csv` must equal the raw outcome.
- **Sides the rule never looks at:** `NOT_EVALUATED_BY_MODEL`. Where the line is mirrored, the shared sheet shows a labelled `DERIVED_COMPLEMENT`, never eligible.
- **Probability basis:** P(win | decisive), per the authority's conditional-decisive settlements. Half-point spreads and the moneyline are unconditional with P(push)=0. Integer spreads and totals (11.0, 3.0, 17.0, 72.0, 55.0 on Nov 2) are `CONDITIONAL_SCORED` with push UNKNOWN (PR #4 decision 4). EV and Full Kelly use the conditional formulas, which equal the scorer's `max(0,(p(1+b)−1)/b)`.
- **Tiers to action classes, as recorded:** B+/B provisional and A existing → QUALIFIED; Lean → LEAN; Pass and B descriptive → PASS. The status comes from the registry at quote time. Only the PP-V2 champion and the ML rule can be PRODUCTION_QUALIFIED; continuous V1 is QUALIFIED_NOT_WAGER_AUTHORIZED.
- **Unscored rows:** the UAB SRS-gate row is UNSCORED ("current published UAB SRS not recovered; stale 4-3 source not substituted"). The scorer's hypothetical probability stays in the diagnostics, never in `p_win`.
- **Adjusted Kelly:**
  - Spread and ML: null, "Joint sizing not run; current exposure not reconciled". The authority's joint expected-log optimizer was not run for this board, and no stand-in is computed.
  - OU: 0 (zero normal allocation), passed through as recorded.

**Nov 2 sheet:** 496 rows (62 games × 8 side-release pairs).
- Six rows are PRODUCTION_QUALIFIED: Texas State +6.5 (B+ provisional) and the five A existing moneyline underdogs (Akron, Arkansas, Marshall, Northern Illinois, UTEP).
- Six continuous-V1 spreads are QUALIFIED_NOT_WAGER_AUTHORIZED.
- Two OU Unders are LEAN.
- One row (UAB gate) is UNSCORED.

Regression sheet: `tests/fixtures/betsheets/NCAAFB_20261102_betsheet.csv` (SHA-256 `d03ae32d…`).

PRODUCTION_QUALIFIED records the original pre-bet authorization as registered. It is not a recommendation to bet, and this app places no wagers.

**Parser refactor (2026-11-25, NCAABB PR):** the Bovada coupon parsing moved to the shared `gambling/core/bovada.py`. `quotes_from_bovada` keeps its signature, and the NCAAFB regression sheet is byte-identical.

**Reference:** the user database holds NCAAFB `model_scores` for Nov 6–10 but none for Nov 2, so the fixture's archived output is the reference. Reconciling the Nov 9/10 `PROJECT_RULES` / `ALL_QUOTES` batches against this adapter is a follow-up.

## Required model audit

Reconstruct and freeze release versions, check past-season SRS, ML underdog segmentation, spread restrictions, OU blockers and missing week-one inputs.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

The daily output provides `all_records_display.html` for the complete interactive ledger, with an All records / Positive EV control. `chat_display.html` continues to present the positive-EV summary. Both are derived from `all.csv`; the view does not change scoring authority.

The NCAAFB interactive ledger also surfaces available Champion, Challenger,
Shadow V3, Shared ML, and Shared PFPA EV side by side, with conditional EV
clearly separated from unconditional EV. Empty values remain unavailable with
their source status reason; no comparison value is inferred.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Plan A daily research presentation

The R13 daily projection uses the frozen ledger contract plus available quote provenance to show model EV side by side. Negative comparisons are retained and conditional EV has a separate label. The complete Excel view includes all ledger records and a numeric baseline EV when supplied. Model scores, segments, tiers, Kelly eligibility, and cash attribution still come from the ledger. Week 90 postseason Champion scoring requires the original executable and calibration documented in the postseason recovery record.

The frozen R13 runtime can emit Full Kelly on an integer-line conditional EV row while its push probability is unknown. This is a conditional single-bet diagnostic under refunded pushes; the operational projection labels that basis without altering the archived number. Adjusted Kelly remains subject to the frozen release's own allocation authority.

The daily HTML uses the shared compact table presentation: default positive-EV chat view, separate all-record view, EV-first sorting, compact model/market/tier filters, and a null dash with provenance reasons. This only changes presentation of the frozen ledger.

The separate SP+ moneyline research EV field uses the normalized published side probability and that row's American price. It is displayed as retrospective and unverified, includes negative estimates, and does not populate certified baseline EV or alter any R13 value.

The interactive complete ledger displays the structural Segment field beside Model, Tier, and Status. A segment absent from the model's scored row remains unavailable; its status or explicit reason is available in the cell tooltip. Tier is never used as a segment substitute.

When EV or Full Kelly is null without a supplied reason, the display adapter preserves the null and uses the row's existing `status_reason` or `status`; when neither exists it records `NOT_SUPPLIED_BY_RELEASE`. When Adjusted Kelly is null without a supplied reason, it records `NOT_SUPPLIED_BY_RELEASE`. Release-provided values and reasons pass through unchanged.




The complete Excel/CSV/JSON export preserves display and source fields. To
remain importable by case-insensitive CSV readers, source tier, ev, segment,
and market fields use model_tier, model_ev, model_segment, and model_market;
none are dropped or substituted for their display counterparts.

## Chronology refresh and command group (2026-12-10)

`python -m gambling ncaafb <tool>` is the NCAAFB entry point:

| Tool | Module | Purpose |
|---|---|---|
| `chronology` | `gambling/betsheets/ncaafb/chronology.py` | New R13-schema season schedule from recorded ESPN observations (raw captures from `results fetch`, or a browser-observation TSV). Fills finals, applies provider kickoff corrections, resolves `LOCAL_REVIEW:` placeholders only on an exact season/week/team-ID/kickoff match, and appends regular-season FBS events. Skips FCS opponents and postseason games. Stops on any conflicting final, tie or identity mismatch. Never edits the base. Output is labelled `PROVISIONAL_SOURCE_DECLARED_NOT_AUTHENTICATED` |
| `score` | `gambling/betsheets/ncaafb/score_cli.py` | Pasted Bovada board → `ncaafb_daily.build_from_paste` → pinned R13 runtime → ledger, HTML/JSON, optional Excel. Every input is explicit; output stays `COMPLETE_RESEARCH_ONLY` / production `NO` |
| `r13` | `gambling/betsheets/ncaafb/r13_bridge.py` | Verify or run the checksum-pinned R13 archive directly |

The chronology is a feature input, not a certified chronology. R13's `cfb_features.compute` accepts the 2026-12-10 output in strict mode for Week 15 and agrees with an independent port of the frozen formula on all 387 Week 8–15 rows. Evidence and the open authority question (ML probabilities withheld by R13 versus the user's 2026-12-01 decision to keep the Oct 28 authority) are in `docs/operational/ncaafb-claude-cutover-20261210.md`. No model, tier, eligibility, sizing or authorization changed.

**User decisions 2026-12-10** ([record](../research/decisions/2026-12-10-ncaafb-ml-authority-and-workbook.md)):
- **D1:** the operational sheet follows the Oct 28 moneyline authority (A existing probability when the favorite's published SRS < 10). The R13 withheld-ML restriction is not adopted. Implementation is pending and is not a patch to R13.
- **D3:** the NCAAFB workbook follows the all-sport bet-sheet standard plus NCAAFB Model Comparison and SP+ Benchmark sheets.

## Moneyline rule scorer (2026-12-10)

`python -m gambling ncaafb ml --board BOARD.csv --srs-receipt SRS.csv --output OUT.json` scores the original W8+ moneyline rule (`NCAAFB_ML_W8PLUS_RULE`) as a separate release row beside R13, per decision D1. The favorite's published SRS must come from a receipt with source URL and observation time; a missing receipt row gives `UNSCORED_SRS_GATE`. Research only (`production: NO`); Adjusted Kelly unavailable. Not yet wired into the daily ledger or workbook. See the decision record.

`ncaafb ml --internal-srs INTERNAL.csv` (team,srs) adds a diagnostic engine-SRS tier and a disagreement flag beside the published-SRS result; it never fills a missing published SRS and never changes the scored row.
