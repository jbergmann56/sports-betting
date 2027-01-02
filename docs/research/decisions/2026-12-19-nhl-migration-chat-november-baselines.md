# Migration-chat provenance and November external benchmark outcomes

Base f172f8fb472cec8b9893bba623668e1cad125745 on PR #80. Followed the source thread cited by the NHL Day-0 entry in the private SQLite registry. Paginated all 98 available turns of [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4), using up to 20,000 characters per message. A literal search of the returned message text for v0.1 and segment-router or frozen-segment-registry wording found v0.1 only in an NBA discussion. This scoped text search provides no original NHL rules or verifiable freeze identity.

Two distinct NHL benchmark packages were named. The November 17 comparison turn f72749a5-88d5-4d5e-bb38-48e8e09291fe links NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip and NHL_AUTHORITY_VS_MOMENTUM_PUCKCAST_BASELINES.xlsx. The update turn 233322ed-3207-43ed-84b6-e48d194e4e30 links NHL_FOUR_MODEL_BENCHMARK_UPDATED_2026-11-18.zip and NHL_4_MODEL_PERFORMANCE_UPDATED_NOV18.xlsx. Exact-name family searches in local and mounted paths and connected Drive returned no copies. The returned conversation text supplies links and historical claims, without verified workbook or ZIP bytes. The update explicitly reports different archived live and later schedule probabilities for one PuckCast matchup. A later schedule export cannot establish the forecast input used by the benchmark.

## Independent result reconciliation

The local December 18 results export (SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb) attributes these November dates to PlayerWon. Independently fetched the two dated NHL score responses. Compare the set of ordered away team, home team, away final goals and home final goals for each ledger date with official games in FINAL or OFF state.

| Benchmark date and baseline named by chat | Official finals | Exact matches | Combined goals | NHL response SHA-256 |
|---|---:|---:|---:|---|
| [November 14, MomentumNHL](https://api-web.nhle.com/v1/score/2026-11-14) | 14 | 14 | 85 | ead88d1dcacf95985a71a2704af4610a00fbc1cb5201698683dee376ce5f0385 |
| [November 17, PuckCast](https://api-web.nhle.com/v1/score/2026-11-17) | 11 | 11 | 80 | 2667e20749ff7e4eab4b89a1efd5069226a6585ee706337670de95c10e4602c4 |

All 25 physical game outcomes agree, with empty differences in both directions. The November 17 total also reproduces the 80 goals quoted by the update. The missing row-level native and external forecast snapshots, release identities, capture times and totals contracts preclude paired scoring. No historical chat metric was added to the validated model comparison. No fitting, uncertainty interval, tier, cash performance or promotion decision applies. The paired December external comparison remains at 28 games.

All 24 NHL research tests passed. Previously recorded wider-suite exceptions remain open. Next target the exact named benchmark artifacts in the ChatGPT file Library or original downloadable attachments. Confirm their contents and timestamps before any benchmark rerun.
