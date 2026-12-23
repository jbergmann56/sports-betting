# NCAAFB research handoff — reconciliation against the repository (2026-12-22)

Scope: the ChatGPT recovery of 2026-12-22 (five files, partial) against `main`. No model was refit, recalibrated,
re-tiered or promoted. Historical workbooks are evidence, not authority.

## Received-file status

| File (ChatGPT manifest) | Bytes | SHA-256 per ChatGPT | Received by Claude Code |
|---|---|---|---|
| NCAAFB_Plan_B_2026-12-21.md | 9,534 | 7e6d81dc…2b2788 | NOT RECEIVED — hash unverified |
| Claude_NCAAFB_Plan_A.md | 8,556 | c12a2ce9…eba45c9 | NOT RECEIVED — hash unverified |
| …WEEK13_SLOPE_Z_PARITY_PASSED.xlsx | 390,462 | 4fbe4023…d6b6f | NOT RECEIVED — hash unverified |
| …WEEK12_66_FINALS_RECOVERED.xlsx | 367,991 | c7e68b7c…aa23c68 | NOT RECEIVED — hash unverified |
| …EVENING_CURRENT_PNL.xlsx | 349,113 | ce08e5d3…b978 | NOT RECEIVED — hash unverified |

Only the text of the handoff report reached this session. The workbook parity checks (column-level diff against
`standardized_betsheet.xlsx`, P&L segment comparison) are blocked until the files are supplied.

## Capability reconciliation

| Item | Status | Evidence in repo |
|---|---|---|
| A. Model Comparison (Champion, Challenger, Shadow V3, ML rule, PFPA total, Phase 6, Phase 7, W8) | PARTIAL → implemented this change from ledger rows | Per-model EV and conditional-EV columns already in `All records`/`Moneyline consensus` (`ncaafb_daily.render_ledger`). New `ncaafb/model_comparison.py` adds a one-row-per-contract sheet with every role's EV, conditional EV and status/reason, agreement. Equivalence with the historical combined sheet is NOT demonstrated (original not available). |
| B. SP+ Benchmark | PARTIAL | `spplus_descriptive.py`, `spplus_normalize.py` match exact team and kickoff pairs and keep `NORMALIZED_UNVERIFIED` / `TIME_OR_FORECAST_MISMATCH`; `SP+ unverified` sheet exists; source captures `data/benchmarks/ncaafb/spplus_20261201_*`, `…20261205_*`. New `SP+ Benchmark` sheet separates SP+ from native p_win and shows differences. Published-SRS and SP+ raw archives for Weeks 12/13: MISSING. |
| C. Internal SRS | PARTIAL | Implementation in open PR #133 (`internal_srs.py`, `ml_rule.py`); not on `main`. Roles resolved below. |
| D. Adjusted Kelly / joint optimizer | BLOCKED | `docs/sports/ncaafb.md` (Adjusted Kelly null with reason "Joint sizing not run; current exposure not reconciled"). Not substituted. |
| E. Phase 6 / Phase 7 / W8 frozen releases | PRESENT (repo pins) | `scripts/research/ncaafb_p6.py` (`MODEL_SHA` pinned `916c1902…`), `ncaafb_p6_inputs.json`, `ncaafb_p7.py`, `morning_phases.CALIBRATION_SHA` (`a3b8ad75…`), `morning_challenger.py`. ChatGPT-side originals not recovered; repo pins are the authority. |
| F. Paper P&L / historical segments | PARTIAL | `Paper results`, `Paper performance` sheets; adapter's `paper_reference_*` cites `R13 evidence/paper_forward_segments.csv`, which is not in the repo. Paper stays separate from cash. |
| G. Postseason features | PARTIAL | `bowl_inputs.py`, `ncaafb_postseason_context.py`, review scripts. Pregame injury/opt-out snapshots: MISSING; none backfilled. |
| Cash 4W/YTD, coverage | PRESENT | PR #134, #137, #140. |

## SRS roles (resolved by Berg, 2026-12-22)

Internal SRS is the cutoff-10 moneyline gate input. Published SRS is a comparison only: it is used to check that the
internal calculation stays accurate (internal values reproduced within 1e-8 for Week 9; 16 of 17 Week 10/11 classifications
agreed, Auburn crossed the cutoff). A published value never gates a row. The ChatGPT handoff text that keeps published SRS
authoritative predates this decision and is superseded. PR #133 implements the internal-SRS gate and is still open, so `main`
still uses the published-SRS rule until it merges.

## Unresolved research list for ChatGPT

1. The five files themselves, byte-for-byte, so hashes can be verified.
2. Original combined Model Comparison and SP+ Benchmark source and column definitions.
3. Published-SRS and SP+ raw archives (Weeks 12/13) with retrieval timestamps and matching code.
4. Internal SRS executable and weekly tables; full cutoff-10 gate dataset.
5. Original joint Kelly optimizer, Champion posterior-uncertainty inputs, frozen parameters, sizing-parity evidence.
6. Phase 6/7/W8 original release files and replay receipts matching the repo pins.
7. `paper_forward_segments` and settled-game backing tables.
8. Bowl feature tables and pregame availability/injury/opt-out snapshots.
