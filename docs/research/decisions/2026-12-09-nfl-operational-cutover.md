# NFL operational cutover to `python -m gambling daily NFL --week` (migration F7)

**Status:** APPROVED 2026-12-08 (22:55-23:35 CT) by Berg (Jeremy Bergmann). Prepared 2026-12-09 UTC by Claude Code (operational owner).
Nothing below changes a model.
**Scope:** which code produces the NFL bet sheet. **No model change:** `NFL_REV2_CAL_SLATE_20261208` stays CHAMPION
(migration 0013), `NFL_W8_FULL_SLOPE_SLATE_20261208` CHALLENGER (migration 0014, never wager-authorized), the two older
releases SHADOW comparison columns. **NFL bet sizing is unchanged** (same Kelly fraction and caps the REV2-CAL champion
carried); no sizing code or parameter was touched in F0 to F6.

## What cuts over

| Before | After |
|---|---|
| ChatGPT NFL Betsheet Authority V1 (`nfl_run_betsheet.py`, `run_r8.sh`), the CP64 research release (PR #19) and chat sheets | `python -m gambling daily NFL --week N --capture <quotes.csv>` (Bovada capture) or `--board FILE --as-of UTC` (pasted board), writing `betsheet.csv` and `betsheet_v1.*` |

After cutover the ChatGPT NFL sheet is research comparison only; the app's `betsheet_run_v1` is the operational sheet.

## Evidence

| Phase | Result |
|---|---|
| F0 | Live DB backed up (verified SHA-256) before migration 0014. Registry at migration 14. Slate champion and slate W8 challenger have receipts `APPROVED_DEPLOYED`, parity EXACT. `sync reconcile`: no issues. |
| F2 | Week runner and board intake (capture CSV, ChatGPT long-quotes CSV, pasted pipe table, JSON). Freshness labels, start-time source and conflicts recorded; games started at quote time stay on the sheet as UNSCORED with blank prices. |
| F3 | `betsheet_run_v1` for NFL: contract validation clean; stable column order; slate rows carry the stale counterpart as `nfl_comparison_*`; cash P&L and open exposure from the accounts DB, NFL-scoped. Shared writer code (`gambling/betsheets/v1_common.py`) is the same code the NBA writer uses; NBA tests unchanged. |
| F5 | Dual run against all four ChatGPT Authority V1 boards (Week 11, Week 12, Nov 17, Nov 18): every champion and challenger selection, tier and probability matches exactly (tolerance 1e-12), through the pipeline at v1-row level. `tests/test_nfl_v1.py::DualRunTests`. |
| F4 | Retrospective re-score of the 92 settled NFL tickets (`retro-nfl-20261208`, class `RETROSPECTIVE_CURRENT_AUTHORITY`, not pre-bet evidence). 71 are pregame single full-game tickets; 54 are determinable (Spread, Total). The slate champion would have recommended 8 of them (stake $309.24, P&L -$109.17); the stale champion 13 (stake $327.00, P&L -$221.09). 17 Moneyline tickets are UNDETERMINED: the frozen rule reads both prices and the spread and no captured board exists before placement. |
| F6 | nfelo external baseline: pinned-commit public file, URL, retrieval time and SHA-256 recorded; Moneyline and exact-line Spread only, totals unsupported; labelled `EXTERNAL_BASELINE_NOT_AUTHORIZED`; no tier or sizing reads it; a run without it carries `NOT_SUPPLIED`. |

Tests: 508 run on Python 3.13, OK (5 skipped).

### Differences from ChatGPT that are not model differences

| Difference | Class |
|---|---|
| ChatGPT runs the W8 challenger on the Week-10 stale features; here it uses slate-cutoff features (approved 2026-12-08), the stale W8 stays as SHADOW | research-only |
| Push proxy, segment archive and paper P&L, joint scenarios, `historical_policy_tier` are not ported | research-only (not requested) |
| `betsheet_run_v1` has one row per quoted side and release; ChatGPT lists the selected side only | presentation |

## Not yet shown (blocking nothing, but open)

- **F1 live Week 14 sheet.** Needs a Bovada NFL capture from Berg's machine (`python -m gambling fetch --sports NFL`); the
  cloud workspace and the device VM cannot reach Bovada. The runner is tested end to end on the recorded boards.
- **Moneyline retro** needs captured boards; start capturing NFL boards each week.
- **Adjusted Kelly** stays shadow only (not certified), as for the other sports.

## PR #19 (NFL checkpoint, CP64)

Recommended: do not merge it. Its useful parts are already folded in (capture intake in F2; wager attribution through the
strict pre-bet links in F3/F4; nfelo in F6). Close it as superseded after this record is approved. Berg decides.

## Approval

Cutover takes effect when Berg records approval (date and wording) below; Claude then records the receipt for the
champion pinned to the merged commit, runs `sync reconcile` (must be clean), and updates `IMPLEMENTATION_PLAN.md`.
Rollback: previous commit; the legacy `run_nfl_daily` path still writes `betsheet.csv`.

- Berg approval: **approved 2026-12-08 (CT)**, answered "Approve" to "Do you approve the NFL cutover record ... as written?" in the Claude session that ran F0 to F7. Effective once `nfl-f7` is merged into `main` with a merge commit. PR #19: Berg chose "Close as superseded"; close it after the merge.
