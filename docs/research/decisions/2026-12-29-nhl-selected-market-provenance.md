# Which of the 654 original NHL market pairs have replay evidence?

December 29, 2026, 3:08–3:14 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base e645cd3e9503dee1fa803d81b403af802a66477c. Paired [model comparison and verification](2026-12-29-nhl-count-tie-market-results.md).

**Zero verified v0.1 replay entries.** The new [market ledger](../reproduction/nhl-2026-12-04/selected_market_provenance.csv) joins all 654 paired markets across 218 games to their exact capture and retrieval receipts. All remain blocked on the original dated v0.1 rule payload, including boundary, missing-value and dispatch conventions, and on dated evidence that the forecast existed at the quote. The archive capture records bookmaker availability. Its later retrieval and retrospective model recovery do not date a forecast.

## Verification and timing

Reopened all 35 selected Bovada response bodies. Joined both opposing sides on game, historical capture, response digest and market ID. Verified 1,308 selection and price records against the [original boards](2026-12-29-nhl-selected-game-boards.md), then joined the original URL, capture and digest to successful archive replays. All 35 had HTTP 200, requested and effective replay URLs in agreement, and matching expected and returned SHA-256. Excluded failed attempts and nonselected responses. Request and retrieval timestamps refer to each verified replay. The original October 2022 through June 2025 quote population, event IDs, side IDs, prices, deadlines and team orientation remain unchanged.

The original outcome tracks use home ML, home PL and Over. A match requires the correct side and line. Common timing requires both team histories and all applicable [league strength inputs](2026-12-29-nhl-league-srs-clock.md). [Structural OU](2026-12-29-nhl-structural-totals-replay.md) does not require the same league-wide inputs. Price-specific eligibility additionally checks the line and both prices for the [separate price tracks](2026-12-29-nhl-all-price-track-reconciliation.md). None of these screens establishes issuance or authority.

| Market | Pairs | Side and line | Also team clocks | Also league clock | Own structural requirements | Exact price pair | Exact plus timing |
|---|---:|---:|---:|---:|---:|---:|---:|
| ML | 218 | 218 | 206 | 175 | 175 | 0 | 0 |
| PL | 218 | 135 | 125 | 104 | 104 | 0 | 0 |
| OU | 218 | 83 | 78 | 64 | 78 | 10 | 4 |
| Total | 654 | 436 | 409 | 343 | 357 | 10 | 4 |

| Season | Games | Structural ML | PL | OU | Games with any | Games with all three |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 21 | 12 | 9 | 10 | 15 | 5 |
| 2023–24 | 93 | 73 | 41 | 41 | 83 | 21 |
| 2024–25 | 104 | 90 | 54 | 27 | 91 | 12 |
| Total | 218 | 175 | 104 | 78 | 189 | 38 |

The 357 structural matches comprise 59 games with one market, 92 with two, and 38 with all three. The other 29 games have none. Of 28 available price tracks, ten have exact pairs and four also clear timing. Those four are totals for 2024020005, 2024020007, 2024020019 and 2024020020. Only 2024020020 also matches the structural totals contract. Do not count these as four more independent observations. Retain [alternative editions](2026-12-29-nhl-alternate-bovada-editions.md) separately.

## Reproduction

From the [research directory](../reproduction/nhl-2026-12-04/selected_market_provenance.py) run `python selected_market_provenance.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` with the private cache. Two identical runs yielded SHA-256 531df201fb37b68933a05bc342ba65a29109bb82073ebd78350a4f28aab20058. The script pins all nine input ledgers. [Three tests](../reproduction/nhl-2026-12-04/test_selected_market_provenance.py) passed with `python -m unittest test_selected_market_provenance -v`, including changed evidence, missing sides and nonadditive counts. No probabilities, outcome tests, P&L or promotion enter this evidence ledger.
