# NFL-B10 nfelo benchmark boundary — December 4, 2026

## Decision

Keep NFL-B10 Pending. No committed nfelo benchmark export or independently
authenticated source rows were available in this repository run. Add only a
research-only input boundary and synthetic tests.

The boundary checks source identity, row hashes, publication and availability
times, pregame chronology, quoted line/odds presence, duplicate IDs, and
optional paired internal forecast identities. It computes no accuracy,
calibration, EV, profitability, or model comparison.

## Evidence boundary

Checkpoint materials describe prior nfelo limitations, including incomplete
paired internal probabilities, unsupported totals, line mismatches, kickoff
mismatches, and unverified price-effective timestamps. Those notes are research
evidence and do not substitute for the missing source export.

A row with valid external provenance is still not a Champion/Challenger
comparison unless the internal forecast release and quote identity are also
present. No benchmark row is admitted from this run.

## Decision constraints

Original model results and releases remain unchanged. No operational scoring,
probabilities, tiers, Kelly values, cash P&L, or promotion decision changes.
The next evidence required is a pinned nfelo export plus paired internal
forecast records and independently reconciled final outcomes.
