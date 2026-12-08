# S24 — Recovered historical signal-to-cash match (2026-12-06)

## Result

Recovered the user-supplied Nov. 25 research workbook and matched it to the earlier NCAAFB Betsheet chat and the reconciled account export. The chat records two late-season, research-only model signals before wager placement; the source workbook supplies their model EV, Full Kelly, segment/tier and status fields. The reconciled export confirms the exact same game contract and price and its settlement.

This completes D4 (reconstruct missing pre-wager attribution) for the primary historical ticket as a **shared research-signal match**. Both models named the same selection, so the local scorecard shows their per-signal outcomes for comparison while counting one actual ticket once. This establishes a temporal and contract match; it does not establish causal reliance on either model or production authorization. Private ticket-level data and the source workbook remain local.

The updated local v14 workbook adds a `Recovered signal match` tab and revises the historical cash audit. Its 50 Dec. 5 score rows are byte-for-byte unchanged from the previous complete export; no Dec. 5 row receives historical cash. The cash cohort total and the separate control wager are unchanged.

## Verification

- Focused NCAAFB/display/SP+ suite: 59 passed, zero skipped.
- Required `NCAAFB_20261102` R13 golden replay with `--require-execution`: passed; all eight outputs `IDENTICAL`.
- Full unit discovery: 219 passed, one unrelated NCAABB golden fixture skipped because its separately archived external feature inputs are unavailable.
- Workbook readback: 8 tabs; two signal rows share one ticket; 50 current score rows match the prior workbook exactly; cash status and wager audit show the shared research-only match.
- No frozen model, scoring authority, tier, calibration, production authorization or Plan B research changed.

## Plan position

Formal remediation progress is **26/52 (50.0%)**: A 3/11, B 3/7, C 6/10, D 5/9, E 1/6, F 8/9.

Completed IDs: A1–A3; B1, B2, B4; C1–C6; D1, D2, D4, D5, D9; E1; F1–F8.

Remaining IDs: A4–A11; B3, B5–B7; C7–C10; D3, D6–D8; E2–E6; F9.

The current Dec. 5 scorecard remains research-only. Certified SP+ EV, Adjusted Kelly and current-board score-row cash P&L remain unpopulated. F9 remains open because repeated execution on saved data does not authenticate the original board, quote times or point-in-time features. PR #29 remains draft/open/unmerged; no model promotion or merge was performed.
