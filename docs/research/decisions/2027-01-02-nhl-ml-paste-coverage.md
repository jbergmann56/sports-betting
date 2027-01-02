# Can December 20 and 21 support a timed Bovada comparison?

**All 13 games have two pasted moneyline prices. Zero have verified bookmaker receipts in the searched sources.** The pasted boards establish when prices appeared in chat. The source URL, response body, bookmaker event ID, market and side IDs, and quote retrieval times are missing. Bookmaker attribution remains unverified. Keep all 13 comparisons BLOCKED for a Bovada benchmark.

## Chronology

Followed the [13-game plan](2027-01-02-nhl-ml-timing-weights.md#next-step) on January 2, 2027, 10:01–10:05 Central, PR #80 base 42c961a0c2f98d2e1c5f85d3070343aec6c3941d. Read the original user messages in [Create NHL Betsheet](https://chatgpt.com/c/6b26a6aa-1ce0-83e8-aa2f-40bc6f443993). Matched date and ordered full team names, requiring exactly one pair immediately above the over/under rows. Excluded the separate December 21 Grand Salami follow-up. Ottawa at Chicago lacks a paired native forecast and December 19 lacks verified native completion. The [ledger](../reproduction/nhl-2026-12-04/ml_paste_coverage.csv) keeps chat fields separate from the blank bookmaker fields.

| December 2026 | Games | Latest publisher receipt UTC | User message UTC | Native preservation UTC | Message to preservation |
|---|---:|---|---|---|---:|
| 20 | 8 | 08:16:59.622 | 13:49:00.187 | 13:55:25.919 | 385.732 s |
| 21 | 5 | 15:08:06.326 | 15:59:14.298 | 16:04:29.373 | 315.075 s |

All PuckCast GAME_DAY and MomentumNHL nhl-poisson-v2.2 records precede the relevant message. Both Day-0 NHL-ML-DAY0-V1-2026-10-25 and Week 8 Legacy SegmentChampion research records were preserved after the message and before scheduled start. These facts establish neither price availability when forecasts were issued nor model fitting cutoffs. The [native cohort](2026-12-21-nhl-dec20-native-external-ml.md) and [source audit](2027-01-01-nhl-side-audit.md#evidence-and-gaps) retain their original limitations. No results were required.

## Source search

- The read-only SQLite snapshot in the [run log](2026-12-29-nhl-prospective-watch.md#january-2-native-pair-freeze) contains 118 NHL event rows, latest start November 29 UTC, and 236 NHL Moneyline quote rows. No NHL event starts between December 20 00:00 UTC and December 22 12:00 UTC. Neither date has an NHL model run or dated folder in the local or Drive daily archive.
- Searched .meta.json paths containing NHL or a December 19–22 date, including compact forms. Checked 352 under local data, 385 in Gambling, 347 in Drive run_archive and zero in Downloads. No matching Bovada hockey response metadata with a December 18–22 receipt was found. Counts include synchronized copies. This search does not rule out differently named or inaccessible archives.
- Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Rechecked both V3 hashes and 6,551 unique IDs, with 5,153 development and 1,398 historical validation games. No historical master price, later rebuild or aggregate model was substituted.
- The exercise measures provenance only. No model fit, outcome comparison, hypothesis tests, clustering, confidence intervals, tier, sizing or P&L inference. Holdout outcomes stay sealed.

## Reproduction

Private evidence under Gambling/outputs/NHL_WINDOW_CHECK_20270102T155837Z. The two original message bodies remain private. Their IDs and UTF-8 digests are in the ledger. Use the pinned input in the reproduction directory with the following commands.

~~~powershell
python -m unittest -q test_ml_paste_coverage test_jan02_native
python -c "from pathlib import Path; import ml_paste_coverage as m; m.reproduce(Path.home()/'Documents/ChatGPT/Gambling/outputs')"
~~~

| Artifact | SHA-256 |
|---|---|
| market_messages.json | 7972ec3ffa882950228de71e43c2e1be535320925d990e877427c0011c7db8a9 |
| market_search.json | 60550feb11af7bfc4c56a14e4a6442885079b1db11d607b9365e474dfbff46cb |
| [Parser](../reproduction/nhl-2026-12-04/ml_paste_coverage.py) | 8588b99ea66994b7c75e66d86ea1282e198d0bdcb340431e035587a3119ec921 |
| [Checks](../reproduction/nhl-2026-12-04/test_ml_paste_coverage.py) | 0cb25a2997a5adfa863fa0acd3cf7537b4d5149b67c33cc16d54ba42ac10b9d5 |
| ml_paste_coverage.csv | cabf30078dd8947e28f26d9f4bd38310c8dd9b2c405710dad99e221010b1625f |

## Next step

Use the January 2 native capture for a separate pregame moneyline coverage audit. Match the preserved forecasts and both original bookmaker sides to the 14 league fixtures. Check publisher timing and edition before comparison. Do not grade any January results.
