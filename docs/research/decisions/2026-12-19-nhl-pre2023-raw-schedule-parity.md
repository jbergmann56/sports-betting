# Pre-2023 quote records, official starts and original missing cells

Base a3735d42cd11b1014171579a7155060e677b4f3f. Extended the offline raw-body check to the earlier 20-game cohort and tied its recorded pregame lead times to both official club schedule copies for every game. The [verification driver](../reproduction/nhl-2026-12-04/pre2023_quote_lineage.py) accepts the private NHL_WAYBACK_COUPON_RECOVERY cache as its argument. It uses the committed earlier-side ledger, zipped official club schedules, official gap-result index and separate observed Under record at the stated base.

All 120 sides (six distinct main-market sides per game) reconciled to four raw response hashes. Three responses required gzip decompression. The full-game market, outcome status, team-side orientation, original event/market/outcome/price IDs, line and American price checks passed. All 20 games appeared in the home and away club schedules with matching ordered teams and UTC starts. Captures preceded both the book and league starts; the official lead ranged from 680 to 100,328 seconds.

Only game 2021020191 intersects the original 1,009-game gap cohort. Its separately documented Bovada Under 5.5 at −120 matches the exact raw-backed row. The unknown original workbook price remains missing. This rerun adds zero original-cell fills and zero new games. It establishes offline source reproducibility for the earlier cohort independently of the 203 games in the target three seasons.

The driver passed against retained bodies, and all 30 NHL research tests passed. Broader-suite exceptions remain previously recorded. No model outcomes, profitability, holdout or tiers entered this audit. The original frozen v0.1 payload and its freeze identity remain outstanding.
