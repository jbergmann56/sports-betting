# Decision: NFL champion scored on slate-cutoff features

- **Status:** APPROVED 2026-12-08 by Berg. He chose "Corrected as champion" when asked how to settle the two NFL champion numbers.
- **Registry:** migration `0013_nfl_rev2_cal_slate_cutoff.sql`.
- **Code:**
  - `gambling/models/nfl/live.py`: `feature_cutoff`, `CUTOFF_SLATE`.
  - `gambling/models/nfl/rev2_legacy.py`: `CHAMPION_SLATE`, `adapt_dual_sheet(mapping=...)`.
  - `gambling/pipeline/nfl.py`: pipeline `gambling.pipeline.nfl/2`.
- **Tests:** `tests/test_nfl_slate_cutoff.py`; fixture `tests/fixtures/chatgpt_nfl_authority_v1/`.
- **Update 2026-12-08 (later):** decision item 3 and the first "Open" item below are settled by `2026-12-08-nfl-w8-slate-cutoff.md` (Berg approved moving W8 to slate features; migration 0014).

## Problem

Three implementations of the NFL champion (REV2-CAL) produced two different numbers for the same board:

| Implementation | Feature boundary |
|---|---|
| Registry release `NFL_REV2_CAL_20261024` and the repo week driver (archived `score.py`) | 2026-10-27 (stale) |
| ChatGPT NFL Authority V1 (`nfl_run_betsheet.py`, `nfl_feature_cutoff.prepare`) | first gameday of the target week |
| ChatGPT Plan A / CP64 (PR #19) | first gameday of the target week |

The archived `score.py` passes `reconstruction.team_features` only completed games. The latest weekly snapshot looks for the next week's first gameday among those games. It finds none, so it falls back to `reconstruction.ASOF = 2026-10-27`. Every week since then has been scored on features through Week 7.

- **Week 12:** the four snapshots used 121, 136, 150 and **107** games. The corrected last snapshot uses 163 games.
- **Week 14:** 107 of 193 completed games used. SRS was off by a median of 2.54 points and up to 5.54.

## Decision

1. **New release `NFL_REV2_CAL_SLATE_20261208`.**
   - Role: CHAMPION, with scoring authority and wagering authorized, the same flags as the release it replaces.
   - Effective 2026-12-08 18:00 UTC.
   - Same frozen files as `NFL_REV2_CAL_20261024`: coefficients, calibration, tier rules and the archived `score.py`. Its artifact rows are copied from that release.
   - The only change is the feature call. The target week's schedule rows are appended with NaN scores, so the snapshot boundary is the week's first gameday.
   - **No refit.**
2. **`NFL_REV2_CAL_20261024` moves to SHADOW** (no scoring authority, not wagered).
   - It stays on the sheet as the labelled stale comparison column.
   - Its history before 2026-12-08 is unchanged; attribution by quote time still shows it as champion for earlier quotes.
3. **`NFL_W8_FULL_SLOPE_20261026` (challenger) is unchanged.** It still runs on the frozen features, as registered.
   - ChatGPT's Authority V1 runs it on slate features.
   - Moving it was not part of this approval and is an open question below.

The pipeline runs the frozen scorer twice per slate, once per cutoff:
- `dual_model_bet_sheet.csv` is the slate run.
- `dual_model_bet_sheet_frozen_asof_fallback.csv` is the comparison run.

The manifest records both driver and sheet hashes.

## Parity evidence (2026-12-08)

- **ChatGPT's own outputs.** Its Authority V1 runner was re-run from the backup ZIP. The `ledger.csv` for all four replays matched `authority_validation/output_hashes.json`: `replay11`, `nov17_replay`, `nov18_replay`, `replay12`.
- **Week 12 features.** Team features from our slate driver match ChatGPT's `team_features.json` to 3.6e-15 (floating-point noise). The frozen fallback differs by up to 7.70.
- **Champion and challenger markets.** Selection, tier and calibrated probability compared within 1e-12:

| Board | Champion markets | Slate mismatches | Frozen mismatches | Challenger selections (slate) |
|---|---|---|---|---|
| Week 11 | 36 | 0 | 17 | 3/3 |
| Nov 17 | 33 | 0 | 16 | 3/3 |
| Nov 18 | 39 | 0 | 17 | 3/3 |
| Week 12 | 33 | 0 | 12 | 7/7 |

- **Archive reproduction.** The archived Week 10 run is still reproduced exactly by the frozen comparison run (`tests/test_pipeline_nfl.py`).

## Open

- **W8 challenger on slate features.** This would make it match ChatGPT. It needs a separate dated approval, because it changes a registered release's inputs.
- **Implementation receipt.** `sync receipt` needs one for `NFL_REV2_CAL_SLATE_20261208`, with this decision as `approval_ref`, once the commit is on `main`.
- **Retrospective attribution.** NFL attribution under the slate champion has not been run. Settled NFL tickets: 92 tickets, $2,577.33 staked, −$642.82 P&L.
