# NFL-B01/B13 prospective evidence inventory — December 4, 2026

## Result and scope

Four local archived SQLite snapshots were queried read-only and hashed before
and after inspection. None supplies an admissible paired prospective cohort
under the existing protocol. This is an archive-scoped result, not evidence
that no valid records exist in the current shared modeldata store or elsewhere.
No live shared-store query was performed and no performance metric computed.

The question was whether the recovered sources and newer operational checkpoint
contain original paired forecasts, unconditional probability vectors and linked
pregame quote/feature evidence. This investigation replaces a general missing-
export assumption with actual archived-row counts and specific missing fields.

## Local snapshot findings

| Snapshot label | NFL score rows | Distinct game keys | Both-role quote candidates | Paired game keys | Both-role complete embedded vectors |
|---|---:|---:|---:|---:|---:|
| refresh_early | 1,086 | 41 | 19 | 6 | 0 |
| refresh_merged | 1,086 | 41 | 19 | 6 | 0 |
| calibration_archive | 1,734 | 53 | 19 | 6 | 0 |
| coverage_archive | 1,806 | 53 | 19 | 6 | 0 |

These snapshots overlap and must not be pooled as independent observations.
They are archived copies, not newly synchronized operational databases. Full
byte identities and aggregate role/model counts are recorded in
2026-12-04-archived-provenance-inventory.json.

The richest inspected copy contains 426 CHAMPION and 426 CHALLENGER records.
Both roles have 342 populated score timestamps, leaving 84 absent for each.
Quote IDs are populated on 390 Champion records and only 41 Challenger records.
Only 19 quote/game identities carry both role labels, covering six game keys.
Role labels alone do not verify the nominated frozen release pair.

Inspect source_row_json rather than assuming the main score columns contain
everything. Search recognized p_win/p_push/p_loss and P win/P push/P loss forms,
including the explicit Full source record wrapper. This finds coherent vectors
in external and research records, but none in the CHAMPION/CHALLENGER records.
In coverage_archive, 148 external-baseline records and 216 research-challenger
records contain such vectors. They cannot substitute for the required original
internal paired forecasts. Syntactic coherence does not establish unconditional
basis or attribution to the nominated release.

## Evidence fields that remain unresolved

| Requirement | Inspected archive state | Consequence |
|---|---|---|
| Both original roles on the identical quote | 19 role-label candidate quotes | Candidates only, not admitted pairs |
| Complete original win/push/loss vectors | None retained for either original role | Do not invent push mass or relabel conditional probabilities |
| Registered release linkage | No release_id column or release registry table | Resolve version aliases using verified registry evidence |
| Quote receipt timestamp | No received_utc column | Capture time is not evidence of receipt time |
| Per-quote payload identity | Source-file hash exists; quote_payload_sha256 absent | Requires original source/quote reconciliation |
| Feature cutoff and availability | No corresponding core fields | Requires an immutable linked feature/input manifest |
| Shared modeldata run/input tables | No md_* tables in inspected copies | These are not the requested reconciled shared-store export |

The inventory does not alter the admission protocol or automatically admit
rows. Missing core fields could exist in other original companion sources;
the current shared-store export and linked receipts were not available here.
A targeted filename search for modeldata exports and NFL receipts found no
exact matching current export, only unrelated fuzzy supplemental results.
This limited search is not an exhaustive absence claim.

## Newer Plan A evidence reviewed

Pin PR #19 branch sport/nfl-checkpoint-20261128 at
800ecae3f22f3451da087fe7efc9576bb8c68dce for this review. The operational
workstream is separate and was not modified.

- NFL_CHECKPOINT59_CURRENT_SOURCE_ADMISSION.md documents 13 accepted future
  nfelo source games and one post-kickoff rejection, observed at
  2026-12-04T15:59:12Z. That is external-source admission, not a paired internal
  Champion/Challenger cohort, and the document reports no new genuine quote-
  level comparison or live full-runner certification.
- NFL_CHECKPOINT58_INTEGRATED_ACCEPTANCE.md describes archived replay tests and
  explicitly synthetic optional nfelo fixtures. Those fixtures must not be
  counted as real prospective evidence. Its reported 67 tests were not rerun
  by this inventory.
- NFL_CHECKPOINT62_RELEASE_INDEX.json has status
  RESEARCH_RELEASE_CANDIDATE_INDEX_ONLY and production_authority false. Its
  limitations include unavailable authenticated bookmaker receipts. An indexed
  source/package is not automatically an admitted forecast dataset. The index
  was read; this run did not download or execute its referenced packages.
- scoring_archive.py explicitly records prospective_certified false and
  bookmaker_observation_certified false. Registration distinguishes historical
  imports from runner execution with unverified local clocks. This is useful
  preservation infrastructure but does not itself authenticate observations.

These are code/document observations at a pinned commit. Their reported run
counts and external source data were not independently reexecuted in this run.

## Verification and decision

All four SQLite quick_check results are ok; before/after SHA256 values match.
Independent SQL counts reproduce the script's role and same-quote inventory.
Three new standard-library tests pass: read-only source-byte preservation and
role-pair rejection, nested-vector discovery without automatic certification,
and rejection of incomplete/invalid probability vectors. Repository CI also
runs existing regression and research suites. No accounts or wager tables were
queried. No live data import, scoring, allocation or cash-P&L change occurred.

B01 and B13 remain Pending for prospective evaluation. This step establishes
zero admitted pairs from the inspected archives only; it does not turn repeated
snapshots into a performance sample or claim a global zero cohort.

## Next action

Locate a current immutable export from the existing gambling/modeldata
authority and its original companion quote/feature receipts. Start with the
19 existing quote candidates as reconciliation leads, not as admitted records.
Resolve original releases, complete probabilities, quote observation/receipt,
feature availability and kickoff chronology before linking independent finals.
Use the existing manifest gate when a complete bundle is available. Do not
derive a prospective forecast from later results or substitute newer nfelo
observations for earlier quoted prices. If no current export can be accessed,
report that exact access/input blocker rather than claiming research progress
from another synthetic validation boundary.
