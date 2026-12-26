# NBA Plan B • December 26, 2026 at midnight Central

Night of December 25, ID 20261225. [Plan](PLAN.md) unchanged. Resumed [11 PM](CHECKPOINT_2300.md) at dc3cbadd27e7998c99e18b040ee35247e63984f2 with both checks passing. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N25-02 • November 6 forecast recovery

The earliest paired batch by recorded capture time, FIVE_SPORT_20261106_AFTERNOON_V1, had nine ledger keys and 27 paired markets. The hypothesis was that both original exports could be recovered and linked to the same recorded pregame board. The [protocol](RECOVERY_PROTOCOL_0000.md) at fef518d69f7916938b7057ebb48051fc6108ea8f followed filename and hash inventory and preceded row-level analysis.

Recovered FIVE_SPORT_SCORING_SNAPSHOT_20261106.zip, version 0 of the saved source referenced in [the ledger inventory](OBSERVED_SCORE_METADATA_2300.json), 1,860,793 bytes, SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef. The manifest records creation November 6 at 22:22:37.463924 UTC. Exact hashes map R3_challenger/forecasts.csv to scoring/nba_r3_full.csv and production/forecasts.csv to scoring/nba_r4_full.csv. Both match the prior database pins. The [aggregate](NOV06_RECOVERY_0000.json) contains individual digests for these, quotes/nba_game_lines.csv, report/manifest.json and scripts/score_nba_current.py.

Include all forecast rows and all NBA board entries. Match date in America/Chicago, exact away and home strings, then market. Require distinct board event IDs and one row per market per lane. No aliases, outcome or performance filtering. No exclusions. Only selected identity and time fields were analyzed. Archived code was read as text. No account, raw feed or other sport analysis.

| Measure | R3 | R4 baseline |
|---|---:|---:|
| Matched November 6 games | 9 | 9 |
| Moneyline / spread / total | 9 / 9 / 9 | 9 / 9 / 9 |
| Freeze UTC on November 6 | 22:11:53.081143 | 22:11:50.257752 |
| Capture to freeze, seconds | 431.92–887.13 | 429.10–884.31 |
| Freeze to scheduled start, minutes | 108.12–288.12 | 108.16–288.16 |
| Capture ≤ freeze < start | 27/27 | 27/27 |
| USER_BOVADA_UNTIMESTAMPED | 27/27 | 27/27 |

Eight board entries were captured at 21:57:05.950647 UTC, one at 22:04:41.160960 UTC. All nine were marked pregame and non-live. Scheduled starts range from November 7 00:00 to 03:00 UTC. R3 froze 2.823391 seconds after R4. The recorded labels are NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030.

## Decision and remaining evidence

Both exports are recovered and the recorded order is consistent for all 54 rows. The archived adapter builds scorer inputs from date, game, teams and market values, omitting capture times. A separate board match cannot authenticate the exact prices consumed or original clock. No feature snapshot, executable package or NBA_R4_history_through_20261105.csv is present. The script references that history for both lanes and an October 30 to November 5 results extension. The filename and script alone cannot verify the feature cutoff, prior-game counts, first-ten coverage or release identity.

Zero new games admitted or evaluated. No new MAE, RMSE, calibration, Brier, log loss, uncertainty interval, prospective evidence, returns, Kelly or actual cash P&L. The [prior comparison](../night-20261221/CLOSE_0600.md) remains 56 retrospective games across separate 17, 28 and 11 game samples, 336 forecast values and 3,136 features. Certified untouched OOS remains zero. Preserve NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. No promotion, merge, operational scoring, tier, role or sizing changes.

## Reproduction and handoff

Run validate(path) from [the audit function](../../../../scripts/research/nba_nov06_source_audit.py) on the pinned private ZIP. Serialize the return with sorted keys, indent 2 and trailing newline. Code commit 9f467e55d8a931bf812f2d0fd31e449adce65b4b, SHA-256 fae7ead1f11811c172bebcb5929d45bbd91f4d8252780b44d1d21522936a5488. JSON commit dbe4879aab0c396cfbffc37c4f3f2f2d0eba28fd, SHA-256 ece602f39173a4857f3b5375c5788ccfffa06864b09b49cab65fa618cac73902.

Replay and serialized output matched. Offset-equivalent equality passed. All ten synthetic invalid cases were rejected, covering duplicate events, matchups and markets, missing market, wrong team or label, live board, naive time, freeze before capture and freeze at tip. The archive hash stayed unchanged. Cross-checks matched ledger batch, game count, combined rows, pairs and both lane counts and hashes.

- N25-01 catalog done. N25-04 ledger search done for this step.
- N25-02 partial. Next inspect the manifest's NBA_R4 package pointer for original scoring code, coefficients, correction data and base history against frozen hashes. Locate the exact through-November-5 extension separately. Keep reconstructed and original history distinct.
- N25-03 awaits input and release checks before preregistered replay. N25-05 awaits the close. All three checkpoints through midnight are recorded.
- MOD-01 in progress and FEAT-01 partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Original fit and selection provenance, historical clocks, early-season counts, 33 exact-key gaps and original provider receipts for 47 bridge records remain open. No user action needed for the next lead.
