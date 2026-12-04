# NFL-B01 prospective cohort admission — December 4, 2026

## Decision

Keep NFL-B01 Pending. The required immutable modeldata export and
independent source evidence are unavailable in this repository run, so no real
Champion/Challenger cohort is admitted and no performance result is computed.

Add a research-only export preflight and synthetic tests. This is a safe
repository contract for the next data handoff; it is not a prospective cohort,
a score replay, a calibration result, or a model release.

## Evidence and blocker

The shared repository schema identifies the join path through
game_key, quote_id, release_id, quote captures, settlements, and official
results. The schema review does not provide every required admission field:
immutable feature/input availability, per-quote payload hashes, bookmaker
receipt provenance, unconditional win/push/loss probabilities, and a
reconciled outcome evidence manifest remain missing or unverified.

The preflight validates the proposed manifest shape and chronology, but it
cannot authenticate external bytes, query the user's local SQLite store, or
turn existing conditional/binary probabilities into unconditional values.
The existing source-limited inventory therefore remains a blocker, not a
cohort.

## Changes made

- Added research/nfl/modeldata_manifest.py, which fails closed on missing
  identities, release mismatches, missing hashes, invalid probability basis,
  unresolved manifest links, and look-ahead chronology.
- Added synthetic tests covering a passing contract, missing evidence, future
  timestamps, unapproved releases, duplicate identities, and non-mutation.
- Repaired the protocol and decision records so they contain actual text rather
  than a placeholder value.

These changes do not touch operational scoring, original model results,
probabilities, tiers, Kelly allocations, releases, or actual cash P&L.

## Next step

Obtain and pin the immutable export from gambling/modeldata, independently
reconcile source and final-result evidence, run the preflight, then pass only
the admitted rows to the existing research admission audit. Keep the PR draft
and do not promote anything until the evidence and checks are complete.

    
## Linkage and temporal guard

The follow-up preflight now rejects cross-manifest game, quote, market, side,
line, and price mismatches, requires explicit source/feature verification
flags, and rejects an outcome observed before kickoff. Synthetic tests cover
these boundaries. NFL-B01 remains Pending because no real export was supplied.
