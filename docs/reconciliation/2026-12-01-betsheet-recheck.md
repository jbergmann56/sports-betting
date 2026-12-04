# December 1 NBA board recheck — 09:32 CT

This report compares the recovered December 1 morning board with the existing frozen Plan A runtime. It keeps the contemporaneous replay separate from later retrospective evidence.

## Contemporaneous retrospective

- Input board: `NBA-Plan-A-Dec01/bovada-dec01-0932.json`, SHA-256 `ada65de25eeedf0a93d771993093fb810e04655ec22d47eeb1e68bafaf6cb2b2`.
- Quote cutoff: December 1, 2026 09:32 CT = `2026-12-01T15:32:00Z`.
- History: the pinned Nov. 30 snapshot, SHA-256 `e061df1161e00d98dd81230c65a208f8549c71efcccb4b8c3648636fa0ccf161`. No December 1 final or later forecast was used.
- Workbook: `data/daily/nba-history-20261203/dec01-point-time-retrospective/NBA_BETSHEET_2026-12-01_20261204T043454.xlsx`, SHA-256 `d3fad05b33fe24910e30ab3da74bee7d9849a112dcbea5d28bbe39c722ca148c`.
- Output: 85 scored rows, seven complete games, 48 quoted prices, six Clippers prices blocked by the split identity, one positive-EV research-only row (Chicago moneyline, challenger, +265, +23.490522%), and zero production qualifiers.
- Strict cash: two market aggregates (Spread −$20, Total −$90), no release/market/tier groups because both exact-linked wagers lack their recorded original frozen tier. Per-bet model cash remains unavailable under the user's confirmed wager-tier rule.
- Point-in-time exposure: the account export covers the cutoff; zero open NBA tickets and $0 risk. The two latest $6 of open risk were placed at 15:42 CT, after this board.

The original workbook file named `NBA_BETSHEET_2026-12-01.xlsx` was not found in the searched project and Gambling directories, so its full row-level baseline cannot be independently hashed. The prior conversation supplied the original positive signals as MEM +4.5 R4 at +2.056962% and GSW −4.5 R3 at +0.296891%. In the reproducible frozen replay those corresponding rows are MEM +4.5 R4 at −3.414212% and GSW −4.5 R3 at −0.373332%, both Pass/research-only under the current full-market display. These original values remain labeled as user-supplied baseline claims, not reconstructed data.

## Separate identity-repaired research replay

An append-only derived copy replaced the 17 rows using ESPN's `LA Clippers` label with the existing `Los Angeles Clippers` identity. It was scored only as a later retrospective research run:

- Derived history SHA-256 `6ebfdd9dad74864a00600d9ed38fca551a7b20ca07da307b82c15809fde12518`.
- 97 rows, eight complete games, no blocked games, zero tier mismatches, zero production qualifiers.
- It adds 12 Clippers market-side rows; none is positive EV. Across the 85 common rows, 28 broad-EV values move by at most `0.0000581889` per unit (0.00581889 percentage points); no original tier changes.
- This does not rewrite the frozen history, change the original morning run, or authorize a Clippers wager. A generalized identity reconciliation still requires an explicit reviewed migration and remains open.

## Provenance boundary

The Dec. 1 finals were imported after the morning cutoff and are used only for later settlement/reconciliation evidence. The Dec. 1 morning score uses the Nov. 30 history snapshot exactly. Later Dunks & Threes page values, the Forecast Card comparison, and any other post-cutoff source are excluded from the original morning EV.
