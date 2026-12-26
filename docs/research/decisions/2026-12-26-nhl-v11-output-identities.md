# Content identity of eight completed V11 attempts

Base 2622392465e93762fc6e1a7ee6d44675a7c3320c. Reassembled the daily receipt, its pinned audit.json, and the same-directory scored/day0_all.csv and scored/v15_all.csv for each successful archived attempt in the [receipt ledger](2026-12-26-nhl-v11-native-receipt-chronology.md). In a read-only SQLite transaction, join by run_id and exact stage path, require the audit digest to match the receipt, and verify all four files against the SHA-256 of their source chunks in ordinal order. The linked per-model CSVs are path-matched and independently digest-verified. The [output identity fixture](../results/2026-12-26-nhl-v11-output-identities.csv) records all eight checks. Seven distinct forecast file pairs remain. Both successful December 14 attempts contain identical per-model CSVs. This resolves the analytical duplication despite the unknown delivered attempt.

| Edition comparison | Rows per edition | Same contract and model | Different recorded odds text | Both win probabilities available | Changed win probability |
|---|---:|---:|---:|---:|---:|
| Dec 16 Day-0 file | 48 | 44 | 40 | 30 | 28 |
| Dec 16 V15 file | 8 | 6 | 6 | 6 | 6 |
| Dec 17 Day-0 file | 96 | 92 | 76 | 62 | 50 |
| Dec 17 V15 file | 16 | 16 | 14 | 16 | 14 |

For each of the two refreshed dates, compare the delivered-labeled and superseded-labeled registrations in each file family. Require a unique key of game ID, market, selection, line, model version and model name within each file. Compare win probabilities numerically at absolute tolerance 1e-10 only when both exist. Odds comparisons use the stored strings. Counts are model/contract rows and include opposing sides. No outcomes, stakes or cash fields were used. Eight completed attempts and three failed attempts are accounted for; the latter were excluded from the output analysis. The Dec 16–17 editions have materially different forecasts and cannot be exchanged when comparing performance. A timestamped delivery tying an edition to each game's pregame cutoff is still needed. No registry, tier, sizing or production change. All 34 scoped NHL research tests passed.
