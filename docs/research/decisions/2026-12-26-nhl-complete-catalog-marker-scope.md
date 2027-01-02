# Remaining two NHL catalog sources and archive identity

At base 2ed6f5eab84a3ff8df55d07a3c98ad9484d0a15f, checked the two source identities outside the [411-file search](2026-12-26-nhl-live-catalog-registry-search.md). They are the rebuilt 2025 game CSV and the 2021–25 out-of-sample pseudo-history CSV. Both carry the source sensitivity label CONTAINS_USER_OBSERVATION_FLAGS. The check compared bytes and searched for the historical identifiers without projecting any user-observation or outcome values.

| Source member | Bytes | SHA-256 |
|---|---:|---|
| NHL_DB_CLEAN_REBUILT_2025.csv | 4,878,675 | 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f |
| NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv | 6,730,287 | efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b |

Repeat the previous SQL selection with the sensitivity predicate removed. For the two additional results, reconstruct source chunks in ordinal order in one read-only transaction, check byte length and digest, and compare to the corresponding member after the ! separator in original_name. The archive matched its [previously pinned SHA-256](2026-12-22-nhl-original-thread-attachment.md). Both members were byte-identical to the SQLite copies. Each returned zero case-insensitive literal matches for the two composite prefixes and SEGMENT_ROUTER in UTF-8 and UTF-16 LE/BE.

All 413 selected source identities are now covered for this marker search. The sorted SHA-256 inventory with LF separators and trailing LF hashes to 2896045e762a641d2edb9d8677894452e22e9502d06a217f21ce2b5010abda36. A change to that inventory, a newly documented alias, or another original release source is needed to extend this search. This scope does not rule out differently named definitions. Historical replay still requires complete dated dispatch rules; discovery remains pending. No game or model was scored. All ten scoped registry audit tests passed.
