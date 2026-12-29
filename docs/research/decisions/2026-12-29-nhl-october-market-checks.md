# October 2024 independent market checks

December 28, 2026, 11:13–11:20 p.m. Central. PR #80 base 92b289f5818b4e951efd37b20f944164a0459b3b. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

All 16 scheduled games on October 14, 15 and 23 have a published Dimers preview card. Twelve games have workbook pairs in all three markets. The independent cards agree on all twelve puck-line directions and total lines, but **zero of twelve puck-line pairs and zero of twelve totals pairs match both prices**. One moneyline pair agrees, Philadelphia at Washington. The [article](https://www.dimers.com/nhl/news/philadelphia-flyers-vs-washington-capitals-prediction-nhl-ac-october-23-2024) carries an update five minutes after the scheduled start. None of the 16 games gains a verified Bovada board or an issued native forecast from this comparison.

| League date | Games | Card time before start | Both card and article times before start | Workbook PL pairs | Workbook pairs with both clocks before start |
|---|---:|---:|---:|---:|---:|
| October 14 | 6 | 6 | 5 | 3 | 2 |
| October 15 | 9 | 7 | 5 | 8 | 5 |
| October 23 | 1 | 1 | 0 | 1 | 0 |
| Total | 16 | 14 | 10 | 12 | 7 |

These times are publisher labels. Retrieval occurred in December 2026. The independent pages show best available prices with no verified common bookmaker, bookmaker event ID or market-side quote IDs. Use the [secondary comparison ledger](../reproduction/nhl-2026-12-04/october_preview_cards.csv) only to trace published terms. It stores the publisher match ID, article update, probability card update, retrieval time, full-page hash and source URL separately. The quotes come from the card. Article tables sometimes differ from their cards. For example, the [Chicago–Calgary card](https://www.dimers.com/nhl/news/chicago-blackhawks-vs-calgary-flames-prediction-nhl-ac-october-15-2024) displays Chicago +1.5 at −189 and Calgary −1.5 at +162. The workbook copied −163 and +137 from reversed moneyline cells. [Workbook source audit](2026-12-29-nhl-workbook-market-origins.md)

## Can the worksheet formula establish a missing handicap?

The workbook assigns the away side +1.5 for moneyline odds of −110 or greater, otherwise −1.5. Replaying the rule on 218 separate, raw-verified Bovada boards yielded 214 agreements and four disagreements. The away price −112 occurred with both handicap signs. Even an exact moneyline match cannot establish a missing puck-line direction.

| Game | Date | Away ML | Formula | Observed away PL |
|---|---|---:|---:|---:|
| 2023030113 FLA at TBL | 2024-04-25 | −110 | +1.5 | −1.5 |
| 2024020010 COL at VGK | 2024-10-09 | −110 | +1.5 | −1.5 |
| 2024020708 WSH at OTT | 2025-01-16 | −112 | −1.5 | +1.5 |
| 2024021289 LAK at EDM | 2025-04-14 | −110 | +1.5 | −1.5 |

The [218-board replay](../reproduction/nhl-2026-12-04/selected_game_boards.py) matched all 1,308 saved sides, using 35 retained responses. The [test](../reproduction/nhl-2026-12-04/test_october_preview_cards.py) aligns away ML and PL by capture, event ID and response hash before testing the formula. These are descriptive checks on a selected sample from 47 dates. No outcome tests, confidence intervals, model selection, return estimates or new tiers apply.

## Archive coverage and reproduction

Six [Wayback index searches and one publisher request](../reproduction/nhl-2026-12-04/october_board_search.json) are recorded with individual receipts. The main Bovada event index returned 30 entries through October 9 and the separate services host returned 65 through October 8. No later event response surfaced for the targeted dates. Five hockey page hits were unrelated to regular-season NHL games. The four retained broad October multisport JSON responses in Gambling/outputs/NHL_WAYBACK_COUPON_RECOVERY covered NHL event starts only through October 13 UTC. SportsbookReview returned HTTP 403 for the October 15 point-spread request. The existing [all-edition ledger](../reproduction/nhl-2026-12-04/historical_market_reference_all_editions.csv) supplies no target board.

Run python october_preview_cards.py with Gambling/outputs/NHL_OCT_BOARD_CHECK_20261229T0514Z and NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip as arguments. The [extractor](../reproduction/nhl-2026-12-04/october_preview_cards.py) checks the [archive pin](../results/2026-12-22-nhl-segment-archive-identity.json), publisher team order, schedule date, source hash and displayed prices by side. Two executions matched the 16-row LF-normalized ledger SHA-256 8e5cc8bfabbd0efb6d621e6d54ffa25c81548ffd05e03f76621df983a538baa8. Python unittest discovery passed 18 reproduction tests (test_*.py) and 34 tests under scripts/research (test_nhl*.py).

Keep the workbook fields as originally recorded. The historical v0.1 replay and discovery still require the dated original rules, dispatch order and pre-quote forecast evidence. No native outcomes were graded. Next examine the original source history for dated market receipts on games where the formula demonstrably fails.
