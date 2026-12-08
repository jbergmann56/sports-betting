# NFL-B01 prospective Champion/Challenger cohort protocol

Recorded December 4, 2026 (America/Chicago). This document defines a
research-only admission gate. It is not a prospective result, a model release,
a betting authorization, or a replacement for Plan A.

## Scope and frozen comparison

The nominated frozen research releases are:

- Champion: NFL_REV2_CAL_20261024
- Challenger: NFL_W8_FULL_SLOPE_20261026

The original forecast rows, source release IDs, quoted lines, prices, score
times, and any original authorization must remain unchanged. A research
candidate is compared using the same physical game, market, side, quote
identity, line, odds, and pregame time boundary. Historical reconstruction,
postgame retrieval, or a later quote cannot become prospective evidence.

## Required evidence bundle

A candidate export must contain an immutable export identity and audit cutoff,
then separate manifests for:

1. original model-score rows with release, role, quote, line, price, score time,
   kickoff, and unconditional p_win,p_push,p_loss;
2. per-forecast feature/input rows with feature cutoff, source availability,
   run-input identity, and source hash;
3. per-quote rows with quote capture time, bookmaker receipt time, request/source
   identity, per-quote payload hash, and source-file hash;
4. outcome rows linked to the physical game with independent final evidence,
   observation time, and correction identity.

The repository research.nfl.modeldata_manifest module performs a
machine-checkable preflight of these fields. It validates field presence,
approved release IDs, probability basis, hash syntax, row links, and chronology.
It does not authenticate the named bytes or query the shared database.

## Admission and leakage controls

A row is blocked when any required identity, hash, unconditional probability,
feature/receipt time, or outcome link is missing. The score and all feature,
quote, and source-availability times must precede kickoff; feature and source
availability must not follow score time. The audit cutoff is applied to
pregame evidence. Duplicate identities and release mismatches fail closed.

The preflight does not select positive-EV or wagered rows. Pass, negative-EV,
blocked, and unscorable rows remain represented in the audit. Outcomes are
linked only after the forecast admission boundary and are never used to select
or relabel forecasts.

## Current state and blocker

No immutable real export satisfying this contract was available on this run.
The preflight code and synthetic boundary tests are repository research only;
they do not fabricate or admit a prospective cohort. NFL-B01 therefore remains
Pending. The next required input is an independently pinned export from the
existing gambling/modeldata authority, plus independent outcome evidence.
Until reconciled, no chronological performance metric, tier/probability change,
Kelly allocation, model promotion, or Plan A integration is authorized.

    
## December 4 linkage guard

The preflight also requires explicit source/feature verification attestations,
consistent game/quote/market identities across manifests, and an outcome
observation at or after kickoff. These are fail-closed checks against
cross-row misjoins and outcome leakage; they do not authenticate external
bytes or admit a real cohort.
