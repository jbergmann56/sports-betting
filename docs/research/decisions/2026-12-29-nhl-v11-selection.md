# Why the December V11 snapshots cannot replace full forecast files

December 29, 2026 · [Run, verification and Git base](2026-12-29-nhl-gs-window-results.md)

**The stored individual snapshots omit 520 of 630 rows.** Every retained row exactly matches a positive recorded internal EV row in its source file, including all fields and duplicate counts. This is a property of these five snapshots. It does not certify the EV or establish the rule for every edition. Among Day-0 and V15 totals they preserve one model on one side per game and zero complete pairs. Use the full per-model exports for historical comparisons.

| December date | Full rows | Saved | ML / PL / OU saved | Day-0 only / V15 only in saved totals | Full pairs |
|---|---:|---:|---|---|---:|
| 14 | 90 | 16 | 4 / 2 / 10 | 2 / 3 | 5 |
| 15 | 198 | 33 | 8 / 3 / 22 | 6 / 5 | 11 |
| 16 | 72 | 13 | 2 / 3 / 8 | 1 / 3 | 4 |
| 17 | 144 | 25 | 5 / 4 / 16 | 2 / 6 | 8 |
| 18 | 126 | 23 | 7 / 2 / 14 | 2 / 5 | 7 |
| Total | 630 | 110 | 26 / 14 / 70 | 13 / 22 | 35 |

The other 35 saved totals rows are Week 8 Structural. The full row count includes unscored entries. No missing score was interpreted as a pass. No odds were retrieved, EV recalculated or cash outcomes examined.

## Source identity

Read the project SQLite catalog in a query-only transaction. Restricted selection to the 452 registered files through December 29 at 13:13:54.025243 UTC, then verified all source chunks, byte counts and SHA-256 digests. The sorted digest list hashes to bd2337eaaae2d05c0ffb0ade04f4e831cf526007d106ac24ba2c51e70f9bdbaa. A registered native/state_snapshot/nhl.sqlite with SHA-256 c5f4fc0273920a826e18b1eb3d6f9f36e491ad1c76d9da329daa4d1aba5d8b9d contains snapshots through December 18. Compared only historical forecast tables against [four linked checkpoints](../reproduction/nhl-2026-12-04/v11_selection_chain.csv). The first contains the November 23 individual snapshot. Each of the next three carries the same six individual and four Grand Salami records through the cutoff. Counting repeated states as additional slates would multiply evidence.

[Run IDs, ingestion bounds and source hashes](../reproduction/nhl-2026-12-04/v11_selection_coverage.csv) · [Selected model for each game](../reproduction/nhl-2026-12-04/v11_selection_pairs.csv)

Matched the original [December edition identities](2026-12-26-nhl-v11-output-identities.md) to each historical snapshot by run ID, exact source path and digest. Both December 14 copies match. December 18 uses all_scored.csv. The other four use individual_scored.csv. For each model, game, side and total verified identical win, push, price and recorded EV fields against the per-model files. The 140 matching rows reproduce both ordered scores on all 35 games from the [December 26 analysis](2026-12-26-nhl-v11-retrospective-totals.md) to 1e−12 against the same hashed official schedule. Its V15 minus Day-0 estimate of +.002764 remains unchanged. These games were already included. No new validation sample.

Four GS snapshots for December 14–17 match all six rows of their corresponding grand_salami.csv exports. The IDs in the snapshot SHA column differ from the CSV digests. Preserve them separately. No December 18 GS snapshot in this source. Individual inputs are SAVED_INPUT_UNVERIFIED and GS contracts USER_PASTED_UNAUTHENTICATED. Ingestion times provide no independent bookmaker or forecast issuance receipt. [Next verify underlying contracts and distributions](2026-12-29-nhl-v11-gs-contract-protocol.md).

## Registry search

The [literal scan](../reproduction/nhl-2026-12-04/october_named_sources.csv) again produced zero matches for ten stems. A [broader search](../reproduction/nhl-2026-12-04/v11_selection_markers.csv) lowercased bytes and removed punctuation and other non-ASCII alphanumeric separators. This deliberately permissive screen can join adjacent columns. The sole W8PLUS file was the mixed November 12 export b6e7393f7419174f4b9124c8b5c1624a769792f1b4a7ac92d8e2c5a6a05dd0a2. All 124 matching rows were college football. All 11 earlypl files also contained adjacent early and playoff fields. The two poissontotal files contained descriptive renderer text. Generic week8 occurred in 136 files. None of these names authenticates the missing October 7 dispatcher. The search does not rule out other labels, compressed objects or unregistered files.

No v0.1, discovery, tier or release changes. No prospective outcomes. Reproduce with [v11_selection.py](../reproduction/nhl-2026-12-04/v11_selection.py) and the original local catalog and schedule.
