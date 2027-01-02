# Three recorded moneyline choices depended on the 2020–21 season to reach 50 games

December 29, 2026 from 4:19:01 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head bbeda7c00c9fab097c16d764b92473287eea6f16. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The four source exclusions left every previously supported group at or above 50 games. Removing a whole season had a different effect.** Three of 37 historical moneyline records used an early-season group with home prices of −250 or shorter. Without 2020–21 its support falls from 98 to 44 games. No individual date or week took a group used for any of the 108 historical test records below 50. This describes the older research model's sample sizes. It does not establish forecast accuracy or justify a threshold change.

## What we could verify

Revisited the [Gambling training conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Matched both October 6 archive copies, the six-track master, the archived grouping script, the [original hierarchy](2026-12-29-nhl-champion-registry-lineage.md) and the [price source audit](2026-12-29-nhl-workbook-duplicate-results.md). Applied the [source protocol](2026-12-29-nhl-price-support-protocol.md) and then fixed the [calendar protocol](2026-12-29-nhl-price-block-protocol.md) before the block checks.

- The 2020–21 and 2021–22 seasons supplied earlier history. The 2022–23 selection records used fits through 2021–22. All 902 original group labels and support counts matched, including 14 totals pushes excluded from subsequent training.
- **2023–24 had zero eligible price records in these tracks.** It provides no independent forward comparison. The 2024–25 test was previously inspected and includes 108 price records on 59 games, including five totals pushes. We checked the recorded assignments and counts using fits through 2023–24. Nothing was reassigned.
- The archived specifications reproduced every count and number of seasons for 94 price groups. Parent and child groups overlap. The reconstruction groups each eligible physical game once at each depth. The earlier years have source rows and aggregate controls, without a separate exported member list for every historical cell. Only the original push exclusion was used for membership. No target fitting, prediction generation, scoring or holdout evaluation.

## Source sensitivity

The [four scenarios](../reproduction/nhl-2026-12-04/price_group_support_summary.csv) separately omit conflicting eligible rows in the same market, exact repeated full-price pairs selected for both games, non-exact selected workbook identities, and the union. Under the union, 79 market observations across 37 games were omitted. No historical source was changed. An exact counterpart remained eligible when only its unselected duplicate had a shifted date.

| Market | Training before | Conflicts | Repeated | Non-exact | After union | Groups below 50 before and after | Test records with reduced support | Smallest used count after union |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Moneyline | 2,644 | 14 | 10 | 6 | 2,614 | 9/30 | 34/37 | 93 |
| Puck line | 2,641 | 7 | 10 | 5 | 2,619 | 8/29 | 12/12 | 185 |
| Totals | 1,570 | 12 | 10 | 5 | 1,543 | 23/35 | 59/59 | 346 |

Of the [94 groups](../reproduction/nhl-2026-12-04/price_group_support_groups.csv), 40 were already below 50. The combined exclusion changed 45 group counts. No group lost an entire season or crossed the threshold. Support decreased for [105 of 108 test records](../reproduction/nhl-2026-12-04/price_group_support_records.csv), touching all 59 distinct games. The smallest previously qualifying group still had 53 games. See [excluded observations](../reproduction/nhl-2026-12-04/price_group_support_flags.csv) and [season counts](../reproduction/nhl-2026-12-04/price_group_support_years.csv).

## Calendar sensitivity

For each of the 54 groups with at least 50 games, remove each occupied league date, Monday–Sunday week or season individually. Count each group once if any deletion takes it below 50. These are overlapping historical groups, not independent tests. The [full results](../reproduction/nhl-2026-12-04/price_calendar_groups.csv) include the number of deletions that cross the boundary and the equivalent number of evenly represented weeks, calculated as total games squared divided by the sum of squared weekly counts.

| Market | Qualifying groups | Vulnerable to one date | Vulnerable to one week | Vulnerable to one season | One season after source exclusions | Exposed test records |
|---|---:|---:|---:|---:|---:|---:|
| Moneyline | 21 | 0 | 3 | 7 | 8 | 3 |
| Puck line | 21 | 0 | 1 | 7 | 8 | 0 |
| Totals | 12 | 0 | 1 | 9 | 9 | 0 |

[Five groups depended on one or more particular weeks](../reproduction/nhl-2026-12-04/price_calendar_summary.csv). The playoff moneyline group for −100 through −149 home favorites held 53 games over ten weeks. Removing its busiest week leaves 40. None of those five groups was used by the recorded 2024–25 price tests. Six of the twelve qualifying totals groups draw on just one season.

[Three exposed records](../reproduction/nhl-2026-12-04/price_calendar_exposures.csv) cover San Jose at Dallas on October 15, San Jose at Winnipeg and Anaheim at Colorado on October 18, 2024. Each uses the weeks 1–7 home favorite group at −250 or shorter. Its 98 games split as follows.

| Season | Workbook | Unspecified closing archive | Total | After union |
|---|---:|---:|---:|---:|
| 2020–21 | 42 | 12 | 54 | 53 |
| 2021–22 | 16 | 1 | 17 | 17 |
| 2022–23 | 27 | 0 | 27 | 23 |
| 2023–24 | 0 | 0 | 0 | 0 |

To reproduce, filter [the moneyline groups](../reproduction/nhl-2026-12-04/price_group_support_groups.csv) to that exact group and union. Join its original game IDs from `verify_track("ML", load(Path.home()))` to ML_source in the [source ledger](../reproduction/nhl-2026-12-04/workbook_duplicate_games.csv). After union exclusions, deleting 2020–21 leaves 40 of 93. The same three games are affected. No alternate group or revised decision was calculated. Next [test source dependence and independent quote support](2026-12-29-nhl-price-origin-protocol.md).

## Limits, watch and verification

SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The [registry inventory](../reproduction/nhl-2026-12-04/market_coverage_registry.csv) covers 2,043 objects and 3,901 payloads. Only the older generator matched. Targeted Drive search returned the known November 23 workbook. The cross-assistant replay branch at d84053c2 had no matching registry path. The October 7 v0.1 boundaries, endpoints, missing-input rules, precedence, dispatcher and verified issuance remain unresolved. Keep v0.1 replay and discovery blocked. No new verified quotes, probability changes, tier changes, sizing, P&L or application changes. [Prospective watch](2026-12-29-nhl-prospective-watch.md) confirmed all 11 December 29 pairs still pregame at 4:19:17 p.m. Central. First starts remain 6 p.m. Outcomes sealed.

From the research directory run `python workbook_duplicate_audit.py`, the [registry verifier](2026-12-29-nhl-champion-registry-lineage.md), `python price_group_support.py` and `python price_calendar_blocks.py`. The [source verifier](../reproduction/nhl-2026-12-04/price_group_support.py) first rejected a 63-character transcription of the protocol hash. Corrected it against the committed file. All five source reports and all three [calendar reports](../reproduction/nhl-2026-12-04/price_calendar_blocks.py) reproduced twice, including the write-once runs. Earlier five source ledgers and four registry reports matched. Independently reconciled 376 group scenarios, 79 exclusions and 432 fixed record comparisons.

- Source protocol SHA-256 de0637e68beeeffc6b13df32e0705be4ff309caf1fb214de00b60e9b84ba8ebe. Calendar protocol d883cc159655a96e0be07bdcbb6f632938cf5ad5aa58f7fb6974b00ec39ec798.
- Original archive cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Authority archive 4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255. Base efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b.
- `python -m unittest test_price_group_support test_workbook_duplicate_audit test_champion_registry_lineage -q` passed 32. `python -m unittest test_price_calendar_blocks test_price_group_support -q` passed 20 with overlap. Seven market coverage checks, four pre-2023 and eleven run-pin tests passed.

| Output | SHA-256 |
|---|---|
| Source summary | a1f54db65ab1bc041475923d00d6660ce81e877a055d66696203df7a72482dea |
| Group detail | a0bb03bb224ed018cf28154fc7ea8e39fa4882e08060fdcafb3281bd42684fae |
| Years | 4b1a5aac126dc2261fdc23742bc9f289c689b9fae4395196abb9f746ae8c9519 |
| Test records | ec047f6cbface7b916a27de8866827b7083e061e6cd828bc7c9378d499655562 |
| Flags | 9bd8a2913c3ac42b202db37f420657b92a7b1d7155fce950bf74813dc304766f |
| Calendar groups | 3e7aa529dcd03feb207e52a6c4e9897be14a9db2f30ea0d8561a048b647fb50d |
| Calendar summary | d3f671084f697f78b752a81c5cf582264f438afc9b4675f0dd88ec8c9f488973 |
| Calendar exposures | a5e8878511b4ca0f204308c2c3142e1bab9d7f140ffb38952ea2efdbb82fb9d4 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 835 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. All 564 calendar scenarios matched an independent ISO-week tabulation. Verification completed at 4:26:46 p.m. Central.
