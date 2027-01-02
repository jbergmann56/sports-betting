# NHL archive editions — what changed at the same capture?

December 29, 2026, 3:15–3:21 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 393d01636d29aa1739c0ad0b229c999fd8ead9c7, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Three additional game-market combinations passed their structural timing and line checks at earlier captures.** This brings the archive-wide count to 360 across 189 games. Forty games have all three markets together in at least one response, up from 38 in the [original selection](2026-12-29-nhl-selected-market-provenance.md). These are sensitivity counts across times. The original selection remains 357 across 189 games. Zero forecasts qualify for v0.1 replay.

## Evidence and comparison rules

Reviewed the [Gambling cleanup and model progress chats plus archived NHL Model](2026-12-29-nhl-original-training-sources.md). Kept workbook price contracts separate from original structural contracts and subsequent multi-book repairs. Used the original [market ledger](../reproduction/nhl-2026-12-04/selected_market_provenance.csv), SHA-256 531df201fb37b68933a05bc342ba65a29109bb82073ebd78350a4f28aab20058, and [eight archive ledgers](2026-12-29-nhl-alternate-bovada-editions.md). The historical dates run October 20, 2022 through June 4, 2025. Development and previously inspected 2025 test labels are retained. No scores or forecast outcomes enter the comparison.

Reopened all 39 retained Bovada responses. Verified hashes, individual replay requests and completions, capture timestamps, official IDs and teams, game-level main markets, event, market, outcome and price IDs, lines and both American prices. The 218 selected boards and 46 earlier boards contain 792 two-sided observations, 1,584 individual sides. The six sides from the separate postponed Chicago–Buffalo listing remain excluded. No sportsbook substitution, interpolation, new historical field fill or prospective enrollment.

- Keep original cutoffs, before the first scheduled start on a complete date and before the individual scheduled game on partial dates. All captures must also precede book start. Preserve the separate book start and NHL schedule.
- Check team history using the full previous end minute at each capture. Use the original league strength timing test for each edition, including its 12-hour start screen in the selected audit and 24-hour screen in the alternate audit. Structural totals have a separate check without the league strength dependency. Of 46 earlier boards, 36 passed both timing screens, eight lacked completed team history and two lacked league results. Three passed the common screen only at their later selected capture.
- Count distinct game and market once when asking whether any edition matched. Require all simultaneous matches to share game, capture, response hash and event. Keep every capture in the detailed ledger. The first and last observed matches do not establish uninterrupted availability between them. No price was chosen based on a later result.
- Checked market, outcome and price object fields for all 1,584 included sides. They contain no independent price issue time. The event-level lastModified value and Wayback capture remain separate. Neither establishes issuance of a model forecast.

## Distinct games and markets

| Market | Selected structural | Structural at any capture | Common timing at any capture | Exact price and timing at any capture |
|---|---:|---:|---:|---:|
| ML | 175 | 175 | 175 | 0 |
| PL | 104 | 106 | 106 | 0 |
| OU | 78 | 79 | 65 | 12 |
| Total | 357 | 360 | 346 | 12 |

Among 218 games, 186 have one retained board, 21 have two, eight have three and three have four. The number of games with zero, one, two or three simultaneous structural matches at their best-covered capture is 29, 58, 91 and 40 respectively. The 40 games with three matches break down as five in 2022–23, 21 in 2023–24 and 14 in 2024–25. No additional physical games entered the inventory.

| Additional structural coverage | NHL ID | Earlier matching capture UTC | Earlier vs selected |
|---|---|---|---|
| Winnipeg at Edmonton, October 9, 2024 | 2024020008 | October 7, 18:11:30 | Total 6.5 vs 6 |
| Colorado at Vegas, October 9, 2024 | 2024020010 | October 7, 18:11:30 and October 9, 13:40:22 | Home −1.5 vs +1.5 |
| Dallas at Nashville, October 10, 2024 | 2024020017 | October 9, 13:40:22 | Home −1.5 vs +1.5 |

The first two games have all three markets at the earlier capture. Dallas at Nashville has ML and PL together. Its earlier price-specific total matches the workbook at 6, while the structural target is 6.5.

## Where joining by game alone fails

There are 20 timing-qualified exact price observations across 12 totals games. Seven games appear in both the price and structural totals groups if time is ignored. **Only six match both in a single capture**, across nine observations. Calgary at Vancouver on October 9, 2024 (2024020009, workbook row 2602) accounts for the difference.

| UTC capture | Total | Over / Under | Structural match | Workbook price match |
|---|---:|---|---|---|
| October 7, 18:11:30 | 6 | −115 / −105 | No | Yes |
| October 9, 13:40:22 | 6.5 | −103 / −117 | Yes | No |
| October 9, 18:11:16 | 6.5 | +102 / −122 | Yes | No |

Of the 138 earlier market observations versus their selected counterparts, 74 had changed prices at the same line, ten changed line and 54 had identical terms. Of those 54, 43 retained all IDs, nine had different price IDs, and two changed bookmaker event. Matching prices alone cannot authenticate a quote. The 12 price-specific matches must remain separate from the structural count.

## Reproduction and decision

Run [edition_market_provenance.py](../reproduction/nhl-2026-12-04/edition_market_provenance.py) with the private Gambling/outputs directory as its sole argument. The selected rows reproduce all original fields exactly. [Four independent tests](../reproduction/nhl-2026-12-04/test_edition_market_provenance.py) passed with `python -m unittest test_edition_market_provenance -v`, checking both side identities, the timing-qualified exact rows, simultaneous game coverage, false joins and malformed evidence.

| Artifact | SHA-256 |
|---|---|
| [792 observations](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) | c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb |
| [654 unique game-markets](../reproduction/nhl-2026-12-04/edition_market_markets.csv) | 16a1116c6751b4f1dc47406b6018431183211004aa6925e6006c2887e6b3a997 |
| [218 physical games](../reproduction/nhl-2026-12-04/edition_market_games.csv) | 6d058aed91bc2bd5af9a417326a836b1dfa11667c00656d46a4c3b450b14ea2e |

No statistical performance tests, profitability estimates, tiers or sizing apply to this coverage audit. Preserve all releases and authorizations. Frozen v0.1 still needs the dated original full rules, endpoint and missing-value treatment, dispatch order and independently timed forecast evidence. No replay or dependent discovery. The [3:15 a.m. pregame check](2026-12-29-nhl-prospective-watch.md) added zero native pairs and kept outcomes sealed. Next use the [fixed recency protocol](2026-12-29-nhl-count-recency-protocol.md) for the independent scoring study.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 187 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures.
