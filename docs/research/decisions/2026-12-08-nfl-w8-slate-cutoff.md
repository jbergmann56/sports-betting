# Decision: NFL W8 challenger scored on slate-cutoff features

- **Status:** APPROVED 2026-12-08 by Berg (Jeremy Bergmann), in the chat instruction that started the NFL bet-sheet migration: "The W8 challenger moves to the slate-cutoff features (new release, old W8 kept as a comparison column). Use this message as my dated approval." The same plan records it as decision 1 in `claude/2026-12-08-nfl-betsheet-migration-plan.md`, section 3.
- **Registry:** migration `0014_nfl_w8_slate_cutoff.sql`.
- **Code:**
  - `gambling/models/nfl/rev2_legacy.py`: `CHALLENGER_SLATE`.
  - `gambling/pipeline/nfl.py`: `RUN_MAPPINGS`, `SHEET_RELEASES`, manifest keys.
- **Tests:** `tests/test_nfl_slate_cutoff.py` (`RegistryTests`, `RunMappingTests`, `ChatGptAuthorityParityTests`).
- **Follows:** `2026-12-08-nfl-rev2-cal-slate-cutoff.md`. That record left this question open ("W8 challenger on slate features. ... needs a separate dated approval") and kept W8 on the frozen features. This record settles it and supersedes its decision item 3.

## Decision

1. **New release `NFL_W8_FULL_SLOPE_SLATE_20261208`.**
   - Role: CHALLENGER, `scoring_authority = 0`, `wagering_authorized = 0`, the same flags as the release it replaces.
   - Effective 2026-12-08 18:00 UTC, the same instant as the champion change in migration 0013.
   - Same frozen W8 full-slope files as `NFL_W8_FULL_SLOPE_20261026`. Its artifact rows are copied from that release (identical location, role and SHA-256).
   - The only change is the feature boundary: the target week's first gameday, as for the champion. **No refit.**
2. **`NFL_W8_FULL_SLOPE_20261026` moves to SHADOW** (no scoring authority, not wagered).
   - It stays on the sheet as a labelled comparison column.
   - Its history before 2026-12-08 is unchanged. Attribution by quote time still shows it as CHALLENGER for earlier quotes.
3. **Pipeline mapping (`gambling.pipeline.nfl/2`).** Each run of the frozen scorer records both of its column groups:

| Feature cutoff | `champion` column | `challenger` column |
|---|---|---|
| `SLATE_BOUNDARY` | `NFL_REV2_CAL_SLATE_20261208` (CHAMPION) | `NFL_W8_FULL_SLOPE_SLATE_20261208` (CHALLENGER) |
| `FROZEN_ASOF_FALLBACK` | `NFL_REV2_CAL_20261024` (SHADOW) | `NFL_W8_FULL_SLOPE_20261026` (SHADOW) |

4. **NFL bet sizing is unchanged.** Same Kelly fraction and caps the REV2-CAL champion carried. This change touches no sizing code and no sizing parameters. The W8 challenger has no wagering authority, so it never sizes a wager.

## Parity evidence (2026-12-08)

- **ChatGPT Authority V1, challenger selections on slate features:** Week 11 3/3, Nov 17 3/3, Nov 18 3/3, Week 12 7/7. That is 16 of 16 selections matching exactly, with calibrated probability compared within 1e-12.
- **Checked through the pipeline's own code path.** `test_challenger_slate_release_reproduces_chatgpt_through_the_pipeline_mapping` runs the slate scorer, then adapts the sheet with `RUN_MAPPINGS[SLATE_BOUNDARY]`. It finds each of the 16 selections under `NFL_W8_FULL_SLOPE_SLATE_20261208`, with role CHALLENGER.
- **Frozen comparison.** The archived Week 10 run is still reproduced exactly by the frozen run, and its challenger columns are recorded under the SHADOW release.

## Not changed

- Champion release, its role and its flags (migration 0013).
- Scoring files, coefficients, calibration and tier rules.
- Bet sizing code and parameters.
- Any model refit or promotion. W8 remains a challenger with no authority.

## Implementation receipt

`sync receipt` needs a receipt for `NFL_W8_FULL_SLOPE_SLATE_20261208` with this record as `approval_ref`, once the implementation commit is on `main`. The challenger holds no scoring authority, so `sync reconcile` does not require one. It is recorded for traceability.
