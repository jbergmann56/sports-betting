# Decision: NCAAFB 2026 postseason champion by user override

- **Status:** APPROVED 2026-12-25 23:19 CT by Berg (Jeremy Bergmann), in chat: "use the postseason model as champion and regular season model as challenger". Asked whether he meant NCAAFB, where the postseason model exists but its Dec 20 review kept it in research, he answered "NCAAFB: promote it anyway".
- **Effective:** 2026-12-26 05:19 UTC, for rows scored at or after that time. Not back-dated.
- **Registry:** migration `0017_ncaafb_postseason_champion_override.sql`.
- **Sheet:** `gambling/betsheets/ncaafb/model_comparison.py` (`OVERRIDE_UTC`, `POSTSEASON_ROLES`, `role`, `overridden`), `master_sheet.py`, `morning_view.py`.
- **Tests:** `tests/test_ncaafb_postseason_override.py`.

## Decision

1. **Champion:** `NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220`, moneyline only, for the 2026 postseason (bowls and the CFP through 2027-01-25).
   - It is registered with its four sealed files pinned: receipt `9965e048…`, parameters `ffd560d6…`, forward `2a216c8b…`, excluded `ec2d2de5…`. All four match the sealed receipt on the PC (checked 2026-12-25).
   - Status row: CHAMPION, scoring authority 1, wagering authorized 1, evidence `USER_CONFIRMED`.
2. **Challengers:** the regular-season releases `NCAAFB_SPREAD_PP_V2_20261028` (spread) and `NCAAFB_ML_W8PLUS_RULE` (moneyline rule). Each gets a CHALLENGER row (scoring authority 0, wagering 0) with the same effective time.
3. **History preserved.** The 2026-10-28 champion rows are kept, so earlier quotes still resolve to them. The sealed study's receipt still reads `production: NO`. This registry row and the sheet override are the separate, later authorization record (rule 4).
4. **No model change.** No refit, tier, threshold or probability change:
   - The postseason model has no tiers. Its positive-EV moneyline rows show "Production-qualified (user override 2026-12-25)", and non-positive rows show "Pass".
   - Regular-season rows scored after the override show "Challenger (user override 2026-12-25)", even where the R13 record flags them production.
   - **Sizing:** Adjusted Kelly is unavailable ("no validated sizing for the postseason champion"). Full Kelly is shown. The ledger's research `adjusted_kelly = 0.0` is not rewritten; the board shows it as unavailable for champion rows.
   - The Model Comparison column names keep the release identities ("Postseason challenger EV"), so earlier workbooks and the new one stay comparable.
5. **Scope ends with the 2026 postseason.** A 2027 regular season needs a new decision.

## Evidence against, recorded at approval

From `2026-12-20-ncaafb-postseason-challenger.md`, which kept the model in research:
- **2023–25 retrospective test (119 games):** win Brier .244088 vs R1 .243390, and log loss .680003 vs .678505. Both are slightly worse.
- **December sample (8 finals):** the market beat it on margin error (10.56 vs 11.45), Brier (.158667 vs .165687) and log loss (.485101 vs .504255).
- **Extreme disagreement:** UTSA at Air Force is 52.04% for UTSA, against 24.23% no-vig. Bowl opt-outs and injuries are not in the features, and the original availability snapshots were not recovered.
- **Forecast coverage:** only the 31 sealed first-appearance games (4 excluded as repeat postseason appearances). Games beyond that cohort are not priced.

## Deployment

The change reaches the PC with the next `apply_betsheet_update.ps1`. Migration 0017 is applied when the scheduled runs first open `gambling.sqlite` after the deploy (`gambling.db.connect` applies pending migrations). The NCAAFB daily runs after that show the new roles.
