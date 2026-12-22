# NHL Grand Salami night plan — December 21, 2026

**Scheduled slot:** 2026-12-21 22:00 through 2026-12-22 06:00 America/Chicago  
**Unique task key:** `nhl-gs|2026-12-21|pr94|a1-a2`  
**Assigned PR:** #94, `research/nhl-gs-recovery-20261218`  
**Verified opening HEAD:** `c6431cf93ec0b8881af2bff79560b5198762dbf4`  
**Read-only cross-checks:** #80 `56f26a94c30c7fd8962aa56588c4a3c7346ebe74`; #99 `2e4eb6309e3e46e4b15250faefe0e5741acbaa5a`

This record owns A1/A2 aggregate Grand Salami research only. Individual-game calibration, segments, portfolio work, betsheets, application code, databases, frozen roles and wagering authorization are excluded. Grand Salami work is not credited to the individual-game job.

## Opening state

Completed before this night:

- Registered paired-cohort protocol and fail-closed timing/membership/book/settlement controls.
- Four-date archived readiness audit: December 11, 12, 13 and 19; 30 games; zero eligible dates.
- December 20 candidate audit; zero eligible dates.
- December 21 coverage audit: five official games, stable IDs, two direct total sides, ten constituent total sides and an explicit supplied rule, but zero original quote timestamps and unverified same-book/direct-quote provenance; zero admission.
- October 25 spread chronology and official totals recovered; original book coverage, quote receipt and void terms remain missing, so settlement remains pending.
- Synthetic complete-manifest gate: 1/1 control admitted and 12/12 mutants rejected with all expected blockers retained.

Remaining:

- P0: authenticated operational receipt plus independent readback — blocked.
- P1: exact issued historical V15 ledger or original October 25 book receipt/coverage/timing/void rules — blocked.
- P2: first complete authenticated same-book direct/constituent slate inside the registered five-minute pre-puck window — zero eligible dates.
- P3/P4: descriptive fallback and robustness exist but are not promotion evidence.
- P5: decision/promotion gate is not eligible.

## Priorities

1. **Delta evidence intake.** Compare #94 after the December 20 close with the current #80/#99 heads. Admit only new A1/A2 evidence; do not repeat exhausted archive searches or count individual-game work.
2. **Direct paired evidence gate.** If a new direct Grand Salami source exists, validate official membership, stable IDs, direct and constituent side pairs, same-book identity, original per-quote times, five-minute alignment, explicit settlement rules and pre-outcome feature cutoff before viewing outcomes.
3. **Original evidence recovery.** If no new paired capture qualifies, inspect only newly surfaced immutable evidence for the exact issued V15 ledger or October 25 original receipt. Do not rebuild a retrospective substitute and call it exact.
4. **Protocol/decision update.** Record verified additions and exact blockers; keep prices, scoring and promotion unavailable when gates fail.
5. **Close reconciliation.** At 06:00 reconcile each priority, count overlapping dates once, flag missing runs and carry forward the precise next gate.

## Hypothesis, baseline and decision criteria

Hypothesis: the new December 21 slate improves structural coverage but remains ineligible because original quote provenance is absent. Baseline: zero eligible primary dates under the December 4 protocol. The primary study advances only if one complete slate passes every membership, identity, book, rule, timestamp and feature-cutoff gate. Exact V15 advances only if its original issued ledger, release identity, event joins and feature cutoffs are independently verified. The October 25 spread can be settled only with original book scope and void-rule evidence.

## Eligible data and validation

- Authoritative #94 plan, protocol, close and source index at the verified opening HEAD.
- #94 December 21 result `docs/research/results/2026-12-21-nhl-gs-slate-audit.json`, Git blob `d1ca222589e9c7643ec4d540b6d2efaaf786d81a`.
- #99 consolidated handoff, read-only, Git blob `a653cdf62829ae3db1aa3af60b6164fd9b357387`.
- #80 changes after handoff snapshot `739c2dd14b4d0377ac3067f015079de89d6b697d`, read-only; only A1/A2 evidence may enter.

Validate hashes, chronology and exact record identity. Reconcile by official game ID, aggregate market, line, release and forecast snapshot. Never add overlapping sample sizes. External comparisons require matched pregame forecasts and verified official finals. Pricing metrics require original eligible prices.

## Expected deliverables

- A dated delta-evidence result and decision record under `docs/research/`.
- Reproducible research-only validation under `scripts/research/` only if a new calculation is warranted.
- Source hashes, sample counts, classification, blockers, tests, commit/readback and CI state in every checkpoint.
- No application, database, betsheet, runtime, registry, role, tier, sizing or wagering changes.

## 22:00 opening action

Start priority 1 by enumerating changes after the previous #94 close and after #99's pinned #80 handoff. Classify each changed path as A1/A2 eligible or out of scope, verify the December 21 result against the registered gate fields, and record whether any new evidence can alter the zero-date primary baseline.

## 22:00 CST checkpoint | Priority 1 complete

The plan is unchanged. #94 added one five-file December 21 evidence package after the prior close. The new slate has five official games, two direct-total sides and ten constituent-total sides, complete official membership, stable IDs, prior-only features and a supplied rule. It has zero original quote times across all 12 required total sides, no independently authenticated direct quote or same-book identity, and no verifiable five-minute alignment. It is excluded before outcomes.

The combined coverage ledger is now five dates, 35 games, ten direct-total sides and 70 constituent-total sides, with zero eligible dates. #80's 15 newer commits/16 paths are individual-game or individual-market evidence and add zero A1/A2 sources. #99's one consolidation commit/11 paths add no independent A1/A2 source. No overlapping sample is counted.

Twelve assertions passed against the two pinned JSON inputs. See [decision](../decisions/2026-12-21-nhl-gs-night-delta.md) and [result](../results/2026-12-21-nhl-gs-night-delta.json). Prospective scoring, calibration and all pricing/return/sizing metrics remain unavailable. Next: wait for genuinely new original quote/receipt evidence; otherwise advance an independent P1 provenance check without repeating prior archive searches.
