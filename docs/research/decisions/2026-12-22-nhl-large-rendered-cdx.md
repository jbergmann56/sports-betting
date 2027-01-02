# Raw-response recovery check for the four largest display-complete dates

At 06:29 UTC December 22, base f5e40d48b6cdd605f2dd3d1b389aa5e0e9170d74. Select every [display-complete date](2026-12-22-nhl-rendered-slate-screen.md) with at least ten scheduled games. Query the Internet Archive CDX for HTTP 200 captures of www.bovada.lv/services/sports/event/* in the 96 hours immediately preceding each first official start. Each boundary excludes the start itself. The [receipts](../results/2026-12-22-nhl-large-rendered-cdx.json) retain the exact queries, response contents, raw hashes and retrieval instants. Private bytes are in Gambling/outputs/NHL_MAR25_CDX_20261222T062859Z.

| Date | Scheduled games | Index records | Relevant pregame NHL main-market responses identified |
|---|---:|---:|---:|
| 2023-03-25 | 15 | 2 | 0 |
| 2023-03-28 | 10 | 4 | 0 |
| 2024-12-10 | 11 | 37 | 0 |
| 2025-03-15 | 11 | 0 | 0 |

The March 25 Common Crawl NHL page showed all 15 games in one HTML capture at 13:12:49 UTC, before the first start at 17:00. Both indexed service URLs were college basketball. March 28 yielded basketball coupons and a player-props schedule. December 10 included a multisport live-only URL, other-sport coupons and player-props schedules. March 15 returned an empty JSON array. These are bounded index searches. They leave the original HTML side identifiers unresolved and do not establish the absence of other archived hosts or paths. The verified historical cohort stays at 218 games and 30 complete dates. No new bookmaker body, quote, or model outcome was admitted.

Reproduce by filtering rendered_slate_screen.csv on empty missing_game_ids and scheduled_games >= 10. Derive the earliest start from historical_market_recovery_index.csv. Submit the four exact receipt URLs and compare with the preserved original responses. To locate the March 25 HTML, match timestamp 20230325131249 in cc_nhl_warc_manifest.csv and cc_nhl_schedule_audit.csv. No holdout, performance or multiple-testing conclusion applies. All 34 scoped NHL research tests passed via unittest discovery in scripts/research with test_nhl*.py. Next search other independently indexed bookmaker endpoint variants for these cutoff windows. The dated v0.1 registry remains outstanding.

The accessible Drive dated-filename check found no new December 22 native NHL export. All eleven prospective Day-0/V15 pairs remain pending.
