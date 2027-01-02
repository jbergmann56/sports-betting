# December 21 overnight pregame totals check

At 19:43:26 UTC, the official NHL feed identified all four remaining games as FUT. Joining those IDs to the [immutable first-pair ledger](../results/2026-12-21-nhl-native-first-pairs.json) confirms the Day-0 OU V1 and V15 Conditional Count V6 forecasts were on PR #80 while each game was still pregame. The source capture was at 16:04:29 UTC with 584 prior finals through December 20. Source, feature and schedule hashes are in the ledger. Base commit 739c2dd.

| Game ID | Away at home | UTC start Dec 22 | Total | Over, Day-0 / V15 | Push, Day-0 / V15 |
|---|---|---|---:|---:|---:|
| 2026020586 | STL at FLA | 00:00 | 6.5 | 47.81% / 43.78% | 0 / 0 |
| 2026020587 | CBJ at PHI | 00:00 | 6 | 46.28% / 42.78% | 10.91% / 16.00% |
| 2026020588 | UTA at VAN | 02:00 | 6.5 | 48.90% / 42.82% | 0 / 0 |
| 2026020589 | CAR at VGK | 03:00 | 6.5 | 47.81% / 43.09% | 0 / 0 |

[Official game states](https://api-web.nhle.com/v1/score/2026-12-21?refresh=1944) preserved in private Gambling/outputs/NHL_DEC21_STATUS_1943/score.json, SHA-256 e1e57622be9a10286e2ee2062b812bfc5967b54537058ec9a34b30c0dc5ddf69. WSH at TOR was live. Five pairs are archived overall, four confirmed here against contemporaneous future-game status. No final games at this check. Exact starts and settlements remain to be reconciled. No interim scoring, uncertainty estimates or promotion decision. Price timing remains unverified.

Overnight follow-up every 30 minutes through the 07:30 UTC window on Dec 22. Preserve official start and final evidence, continue independent Plan A work, and report each run in the thread with verification and PR sync. Apply the [registered single fixed-window comparison](2026-12-20-nhl-prospective-ordered-totals.md) after January 17. Verification at this check: python -m unittest discover -s scripts/research -p "test_nhl*.py" -q passed 32 tests.
