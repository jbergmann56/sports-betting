# NFL consolidation — weekly calibration cohort and look-back contract audit

2026-12-11 CT. Follow-up to the strict attribution seal-gate decision in PR #73. Status: source-level independent research validation; proposed implementation receipt for Claude, no change to production.

## Executed review

PR #73 remains draft/open; the main-branch linker blob is unchanged, so the seal issue is not resolved. Reopened weekly_report.py, sheet_links.py, retro_nfl.py, NFL adapter, model base, common sheet writer, contract and existing tests. Executed synthetic arithmetic and aggregation counterexamples; no actual account data or local database used. These findings concern calibration/reporting, not the frozen scoring or settlement arithmetic.

### G1. Match expected and realized P&L populations

weekly_report._segment_rows increments bets, stake, realized P&L and W/L/P for all settled links in a group, but increments expected P&L, prob_bets and predicted sums only if p_win_scored and ev_placed exist. The existing prob_bets reveals incompleteness, but the report does not provide the corresponding realized P&L, stake or W/L/P for that probability-covered subset.

Synthetic example (USD, no real tickets): one $100 ticket with realized +90.91 and expected +5.00, another $100 ticket realized -100 and expectation unavailable. All-ticket actual = -9.09; expected on the first ticket = +5.00. Naive actual-minus-expected = -14.09; correct matched-cohort residual = +85.91. The difference is $100 solely from coverage, and the sign reverses. The current output can support total realized cash but not a direct comparison of these totals with model expectations when coverage is incomplete.

Acceptance: keep all-ticket cash metrics unchanged; append for each week/to-date group the expectation-covered ticket count, stake, realized P&L, W/L/P, expected P&L, and residual on exactly the same ticket IDs. Expose uncovered count/stake/P&L separately; unknown probabilities do not become zero. Add a manifest coverage statement. Incomplete all-ticket expectation must be explicit. Verify the synthetic values above, full coverage, zero coverage, mixed price and pushes. Deduplicate on ticket ID within each release/market/segment; use primary links for cross-release cash totals. Do not use retrospective classifications to backfill original probabilities. For game dependence, evaluate calibration uncertainty at game/week cluster level using original prediction rows rather than treating duplicate tickets as independent games.

### G2. Conditional versus unconditional expectations

The NFL adapter uses binary_probability_row with CONDITIONAL_DECISIVE for push-possible lines; unconditional p_win/p_push are null in such rows. The strict linker reads only unconditional fields, so it correctly leaves expected cash unavailable on these native conditional rows. However, its ev_at_price helper treats a missing p_push as zero when p_win is non-null; protect against malformed/unverified rows. retro_nfl.evaluate_ticket directly computes binary conditional EV using champion_p, without a probability-basis field. It is not unconditional expected cash on integer lines. Also, its p/ev are for the model-selected side even when same_side is false; qualifies is correctly false then, but these numbers must not be relabelled as probabilities of the actual opposite-side ticket.

Synthetic reference: -110, P(win|decisive)=0.55, conditional EV=5.00%. With an independently established push probability of 0.08, unconditional EV=4.60%; expected on hypothetical $100 is $4.60. With unknown push, expected cash is null. The conditional value is still usable for conditional calibration against decisive outcomes only. For the mathematical opposite at -110, conditional EV=-14.0909%, not +5%; the complement is not a native model signal.

Acceptance: carry probability basis and separate decisive probability, unconditional P(win/loss/push), price-based conditional EV and unconditional EV; null with reason when missing. Compare conditional P to decisive-only outcomes on a separate cohort, and unconditional probabilities to all settlements on a separate cohort. Do not authorize a complement. Preserve raw prior frozen scores. Verify half-point, integer/push, unknown push, opposite side and moneyline refund semantics. The generic push_possible helper treats two-way moneyline as never push; this conflicts with potential NFL tie refunds. Before making any unconditional moneyline expectation assertion, verify the applicable exact bookmaker settlement rule and the release's probability semantics; no silent conversion, refit or model-authority change.

### G3. NFL look-back does not yet conform to common release/segment keys

retro_nfl.summarize emits overlapping aggregate keys: lab|ALL|ALL|ALL, lab|market|tier|ALL, lab|market|tier|week. weekly_report._lookback_rows exports parts[0] literally as release_id and joins parts[2:] into segment. For one synthetic qualifying ticket on Week 14 Spread A this produces three rows with the same underlying ticket, release_id slate_champion, and segments ALL|ALL, A|ALL, A|14. Adding the rows would count three bets instead of one. This is not an error if views are deliberately distinct, but the export does not identify window and aggregation level separately or use canonical registry release IDs. The retro summary itself only supplies n/stake/pnl; the expected P&L and calibration fields read by the weekly exporter are absent. NFL retro tickets lack the common sheet writer's release_id/retro_tier/retro_status/settled_utc schema. Do not plug the NFL report directly into the NBA-shaped _retro helper.

Acceptance: explicit aggregation_level, report window and cutoff (settlement-date CT for weekly reports; NFL game week is a separate dimension); canonical IDs NFL_REV2_CAL_SLATE_20261208 and NFL_REV2_CAL_20261024 with retrospective_champion and retrospective_shadow, respectively. Preserve old labels as lineage; non-additive rollups clearly marked. Normalize retrospective ticket records to the common schema with settlement time, selected side, taken line/price, qualification and probability basis; no duplication or false linkage. Compute matched cohort metrics only when evidence supports them; retain unavailable rows/reasons. Confirm retrospective_shadow and unused derived_complement are correct; neither creates original-prebet evidence. Real report adoption requires validated private accounts and sealed-run fixtures.

## Next gate and evidence

Operational owner implements G1–G3 together with prior seal fix, in the existing weekly reporter and NFL writer; no new parallel runtime. Confirm the exact same archived model rows (release, quote, tier, probabilities, EV, Kelly, authorization) after changes. Test original-vs-retrospective cohort conservation, price differences, multi-release overlap, Monday-Sunday CT boundary and account-coverage gaps. Report all real-account metrics privately. Run C5 and scheduled-watch certification only after receipt of actual sealed run and database evidence.

Inspected Git blob SHA-1 pins (GitHub source identities, not local SHA-256 file receipts):
- gambling/accounts/weekly_report.py 525491650a17db3f32bbbed1c66fe68fd3dd26df
- gambling/accounts/sheet_links.py 4221dd472cf1c4d220ead0f690b017b0ca457567
- gambling/performance/retro_nfl.py cddacccef4548b78c454a8801bf5251d0ace9892
- gambling/models/nfl/rev2_legacy.py f2c327f34245318acb71099b6ca0658194f7dfad
- gambling/models/base.py 6e760d1412a3e6e562ceb3a73f04e4eb558387ab
- gambling/betsheets/v1_common.py 9b3b37b204c6cbae08fc48458f8fa9d676319a94
- gambling/betsheets/contract.py 0c1da7de56672a0f6324326d0a45680d1b6add45
- tests/test_weekly_report.py 67f90f20a9cac6676dfdf1c60a4f576cb7b61a53
- tests/test_sheet_links.py 82a536b9134ca20172ab402de416fbbe7e3b7744

No application code, frozen scores, model parameters, release roles, wager authorization, accounts or database changed. Synthetic results are mathematical counterexamples based on inspected functions, not a run of the Python application or evidence of real-ticket incidence. No test-suite pass claimed.
