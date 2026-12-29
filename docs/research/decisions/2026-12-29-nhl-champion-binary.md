# The saved NHL model contains the six-track registry

December 29, 2026. Companion to the [October sensitivity report](2026-12-29-nhl-oct27-influence-results.md). **The stored champion groups agree with all 156 published entries. This identifies the earlier research model. The October 7 v0.1 dispatch is still missing.**

## Direct evidence

The [earlier audit](2026-12-29-nhl-champion-registry-lineage.md) reconciled the CSV, selection records, training counts and fallback paths. The new [static reader](../reproduction/nhl-2026-12-04/champion_binary_audit.py) compares them with the actual serialized group records in NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip and NHL_MODEL_CURRENT_AUTHORITATIVE.zip. Both have the same 604,960-byte member nhl_segment_champion_challengers.pkl, SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Checked both package manifests and verified the referenced master table, schedule and script hashes.

Read all 50,618 instructions as data, without loading the saved classes, calling constructors or running a scorer. The stored manifest equals the separate JSON. The top-level objects are the six track models, five base-model years from 2021 to 2025, and the manifest. Each track has a SegmentChampion, OffsetLinear and GradientResidual entry. Verified the champion state and challenger class names. This audit does not verify fitted challenger parameters.

| Track | Schema | Fit games | Groups | Below 50 |
|---|---:|---:|---:|---:|
| ML outcome | 1 | 5,153 | 33 | 5 |
| ML price | 0 | 2,644 | 30 | 9 |
| PL outcome | 0 | 5,153 | 16 | 5 |
| PL price | 0 | 2,641 | 29 | 8 |
| OU outcome | 0 | 5,153 | 13 | 2 |
| OU price | 0 | 1,570 | 35 | 23 |

[Track audit](../reproduction/nhl-2026-12-04/champion_binary_tracks.csv) · [All groups](../reproduction/nhl-2026-12-04/champion_binary_groups.csv). Populations overlap across tracks. Verified field order, hierarchy, support, number of seasons, parent and child counts, wins and residuals. Every published shift equals the stored shift rounded to ten significant digits. The largest absolute difference was below 4 × 10⁻¹¹. Verified each group's weighted average with its parent using weight 100 and each root from its children. All 52 low-count entries remain distinct from the 51 observed fallback decisions in the prior audit.

## Why the replay stays blocked

The model manifest records zero independent 2024 market validation games. The [October 7 proposals](2026-12-22-nhl-original-chat-rule-evidence.md) include a back-to-back and recent-form composite for puck lines and a two-of-three consensus for Overs. The six fitted hierarchies use different fields. The saved model has no separate dispatch object for those proposals. None of six [targeted markers](../reproduction/nhl-2026-12-04/champion_binary_markers.csv) occurred in the 336 literal strings or raw bytes. That finding is specific to this member. It cannot exclude another edition, alternate naming or logic stored externally.

Revisited messages 13efdc6f and 5be6b662 and the [Gambling source map](2026-12-29-nhl-original-training-sources.md). The title search in Drive for the named composites, router, prospective and October scoring packages yielded no matches. Rechecked the SQLite registration inventory of 2,043 objects and 16 new or changed local files in the scope of the [October 29 search](2026-12-29-nhl-oct29-forecast-results.md) since 19:19:30 UTC. No new dispatch or ledger match. These searches cannot establish nonexistence.

Keep the v0.1 replay, dependent discovery and research tiers blocked until the original definitions, precedence, missing-value handling, and independently timed model and quote evidence are established. No legacy segment was applied and no outcome was evaluated by group. [Next check the stored base training years](2026-12-29-nhl-base-training-protocol.md).
