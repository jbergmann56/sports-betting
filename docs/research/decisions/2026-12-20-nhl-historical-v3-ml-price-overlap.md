# Historical moneyline forecast identity and quote comparison

December 20, 2026. PR #80 base 1689a50. This audit compares game identity and model-input prices without scoring outcomes. Its population is all 203 historical games in the verified Bovada selected-side ledger at ba5470f. The comparison source is the private NHL_ML_WALK_FORWARD_PREDICTIONS_2022_2025.csv from the nested V3 moneyline package, SHA-256 6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015.

| Season | Captured games | Unique exact game matches with SegmentChampion probability | Fit through season end | Archive role | Equal home price | Both prices equal |
|---|---:|---:|---:|---|---:|---:|
| 2022–23 | 21 | 21 | 2022 | Schema selection | 4 | 2 |
| 2023–24 | 90 | 89 | 2023 | Forward validation | 9 | 4 |
| 2024–25 | 92 | 92 | 2024 | Frozen final test | 11 | 4 |

Reproduce by selecting Moneyline in wayback_v4_selected_sides.csv, grouping by game_id and retaining both sides. Join the V3 file on game_id and assert each matching prediction ID is unique, date equals league_date and away_abbr and home_abbr agree in order. Count nonempty SegmentChampion_probability, group by evaluation_status and prediction_fit_through_season, then compare ml_home and ml_away numerically with the corresponding captured American prices (EVEN = +100). Chicago at Buffalo, January 18, 2024, ID 2023020691, has no matching V3 row.

202 of 203 games match by ID, date and ordered teams. Only ten of those have the same pair of numerical prices. Price equality alone cannot establish the same capture, and the delivered ledger lacks a per-row forecast generation timestamp. Its market-dependent probabilities therefore cannot be attributed to the verified Bovada captures on this evidence. The V3 season roles are historical designations; this comparison accessed no outcome values, selected no model or segment, and supplies no new holdout result. No PL or OU probability follows from the ML archive. The [existing manifest investigation](2026-12-03-nhl-authority-overlay-audit.md) documents V3 source and executable recovery limits. Frozen v0.1 recovery remains required before replay and discovery.

Verification: python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed all 30 tests.
