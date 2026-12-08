# NBA research authority and continuation index

As of November 29, 2026. The user designated [jbergmann56/sports-betting](https://github.com/jbergmann56/sports-betting) as the authoritative source for all NBA model work. ChatGPT and Claude contribute to this same project. Conversation exports support research; they are not competing current registries.

- [Plan B](PLAN_B.md): the separate, non-blocking 39-task research/calibration workstream. Plan A retains operational daily scoring.
- [NBA operational specification](../../sports/nba.md): reviewed integration requirements.
- [Source catalog](source-catalog.json): 526 accessible NBA-named saved artifacts, connected by stable identifiers. Inventory does not mean imported.
- [Feature compatibility decision](../decisions/2026-11-29-nba-feature-compatibility.md): exact source and scope of the latest 8,909-game research checkpoint.
- [MOD-01 checkpoint 1](checkpoint-1/README.md): safe summary of the retrospective frozen R3/R4 structural diagnostic; OOS and profitability remain open.

## Authority boundaries

| Subject | Authority |
| --- | --- |
| Integrated implementation | Reviewed main commit and release registry |
| Pending implementation | Named branch and exact commit, pending review |
| Research plan and decisions | Plan B, this index and dated research decisions |
| Model inputs, research datasets, frozen snapshots | Existing gambling/modeldata versioned store |
| Original observations and original model authority | Immutable quote/score/release records |
| Actual cash wagers, settlements and P&L | Separate reconciled accounts SQLite |

SQLite runs locally. Consistent backups may go to OneDrive; the working database never runs in a synced folder. Imports reconcile files found, new objects, duplicates, conflicts, missing dependencies and checksums. Importing/publishing data does not promote models. Raw inputs and personal accounts stay outside this public Git repository.

## Pinned implementation references

These inspected branch snapshots are not all merged into main. Documenting a branch does not promote its code or model authority.

| Work | Branch | Commit |
| --- | --- | --- |
| Baseline for this documentation PR | main | 734d44c7dd7b53d16e43cccc682628e4361a6f34 |
| Frozen R4 adapter and complete board | sport/nba | a074c817ffe30b136d055565a93b39ba694cf5a4 |
| R3 recovery, V3 full-market and portable runtime | feature/nba-r3-consolidated | 864ea463087fd8d39549ef945d6482cbc689cc49 |
| Existing modeldata implementation | feature/core-model-data-sqlite | e72911d6d102b9062394819bd0ac107a74eb1c67 |
| Cross-sport synchronization gates | feature/core-authoritative-dataset-sync | 0a8809199fb5ae359ffdc7c60ea1844411191e9c |

The consolidated branch contains `gambling/models/nba/r3_legacy.py`, `r4_legacy.py`, `fullmarket.py`, `gambling/pipeline/nba_runtime.py`, frozen R3/R4 artifacts, V3 configuration, migration 0010 and NBA golden fixtures. This updates knowledge of artifact availability relative to older main-branch text. Reviewed integration and model authorization remain separate.

## Source reconciliation

The catalog inventories accessible files with NBA in their names: releases, research, calibration, sizing, chronology and betsheets, including duplicate exports. It excludes unrelated fuzzy matches. Generic filenames or inaccessible chat attachments are not exhaustively covered. Distinct source IDs remain distinct; matching names are not proof of identical bytes.

Every entry starts CATALOGED_NOT_IMPORTED. Most contents are not materialized or checksummed. Modified dates do not establish authority. The latest feature package alone was verified against all 12 internal manifest members. Safe summary evidence is committed here; full raw feature rows, original ZIPs and database bytes remain outside Git.

This catalog feeds the existing modeldata reconciliation process. It is not a new ingestion system or a claim of completed migration. Resolve the newest reviewed decision and pinned modeldata version before research. Do not overwrite newer ledgers with older exports.

[Validation commands and actual results](VALIDATION_20261129.md).
