# NHL historical quote search: private SQLite source exclusion

**Research inventory only.** Read-only inspection on December 14, 2026 (America/Chicago) of `C:\Users\jberg\Documents\ChatGPT\Gambling\bovada_history.sqlite`, SHA-256 `6b01eebfde94bfe1051fe21b29edd9f20344e904e91cea684c9d578742c6982a`. This private database is not copied into Git. No account payload, quote or score row was exported.

The database has `snapshots`, `scores`, `decision_replays` and `workbook_audits` tables. The six `snapshots` rows have capture times from `2026-11-16T16:40:25Z` through `2026-11-24T20:07:32Z`. All six carry the same registry hash, `756b35ca50ae1f26d993eb57f374445c4f97f035f693e0f6b3a9f48bcf417e84`; none of their registry text contains `v0.1` (case-insensitive). This text check alone does not establish the full registry's identity.

Read-only JSON traversal of each snapshot's `feeds.NHL` payload counted distinct NHL event IDs with a `startTime` and `sport` of `HCKY` or `NHL`:

| Capture UTC date | NHL event IDs | Event start dates UTC |
|---|---:|---|
| Nov 16 | 0 | — |
| Nov 18 | 0 | — |
| Nov 20, 14:10 | 0 | — |
| Nov 20, 19:24 | 14 | Nov 21–22, 2026 |
| Nov 22 | 5 | Nov 22–23, 2026 |
| Nov 24 | 1 | Nov 25, 2026 |

This snapshot table supplies no observed NHL event in the requested 2022–23, 2023–24 or 2024–25 historical market seasons. It cannot fill their quote cohort or serve as the exact historical v0.1 registry. The `scores` and other tables were not used to infer bookmaker quote timing or market provenance. The current `data/history.sqlite` frozen operational boundary was separately rerun read-only: SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`; 558 NHL score rows, 494 linked to a quote, zero production-authorized, with `PASS=441`, `RESEARCH_POSITIVE_EV=21`, `UNSCORED=96`. That current boundary is not the missing historical replay.

**Decision:** continue seeking the original v0.1 export and provenance-complete older Bovada responses. No historical odds are backfilled from this database; NHL probability authority, tiers, Kelly, P&L and daily betsheet behavior remain unchanged.
Direct JSON inspection found one distinct registry payload across all six snapshots. Schema version 1, revision 2026-11-17.audit.1, lists exactly two NHL model entries. They identify Day-0 as champion and V15 as challenger. Both entries describe model roles and contain no executable segment definitions.
