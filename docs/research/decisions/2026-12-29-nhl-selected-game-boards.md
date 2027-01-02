# Historical NHL game boards for 218 recovered games

The [selected-side ledger](../reproduction/nhl-2026-12-04/selected_game_boards.csv) provides one six-sided board per official game across 47 dates. It contains 654 two-sided ML/PL/OU markets and 1,308 individual quotes from 35 distinct retained bookmaker responses. There are 21 games in 2022–23, 93 in 2023–24 and 104 in 2024–25. These are previously recovered quotes consolidated into one analysis input.

For the 168 games on 30 complete dates, the selection follows the latest complete edition before the first scheduled game on the league date. The other 50 games, on 17 partial dates, use the latest complete edition before the individual scheduled start. The population, actual selection cutoff and scheduled start appear on every row. Preserve those distinctions in market-relative analysis. Each game has exactly one home/away pair for moneyline and puck line and one Over/Under pair. All six rows share a source URL, event, archive clock and response hash.

Base 563e967. Run [selected_game_boards.py](../reproduction/nhl-2026-12-04/selected_game_boards.py) with the private Gambling/outputs directory as its argument. The existing raw verifier validated each selected price, handicap, orientation, market status, event and outcome/price IDs against the retained response bytes. An independent comparison to the prior complete-date ledger matched all 1,008 sides on receipt, IDs, line and price. The remaining 300 side rows come from the partial-date population. All 34 scoped NHL research tests passed.

This ledger supplies historical market evidence. The dated v0.1 dispatch and pre-quote forecast issuance evidence are still required for frozen replay. No results, forecast probabilities, returns or model tiers enter the ledger.
