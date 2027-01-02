# NHL Grand Salami — prospective manifest gate

**Night:** December 20, 2026 CT  
**Checkpoint:** 05:00 CST, December 21  
**Plan item:** P2 prospective paired cohort  
**Classification:** synthetic protocol validation; no market or outcome evidence  
**Authority effect:** none

## Objective and hypothesis

Verify that the registered paired-cohort intake fails closed when official identity, full-slate coverage, same-book matching, direct/constituent side pairs, settlement rule, original capture chronology, or feature cutoff evidence is incomplete. The hypothesis is that concurrent defects must all remain visible rather than allowing an incomplete manifest to qualify after the first passing check.

The baseline is one internally complete three-game synthetic manifest. It is not a real NHL slate and carries dummy prices only to exercise required-field logic. The registered primary cohort remains the real-data comparison baseline and still has zero admitted dates.

## Sources, population and exclusions

- Protocol: `docs/research/plans/2026-12-04-nhl-grand-salami-paired-cohort.md`.
- Earlier timing control: `scripts/research/nhl_gs_paired_cohort_audit_20261219.py`, which already tests the inclusive 300-second boundary.
- New manifest gate: `scripts/research/nhl_gs_protocol_manifest_gate_20261221.py`.
- Population: 13 synthetic cases—one complete control and 12 single/compound mutations.
- Included gates: stable official IDs, exact schedule membership, direct GS Over/Under pair, explicit rule, one constituent Over/Under pair per official game, common book, valid original timestamps, strict pre-puck timing, five-minute capture span, and strict pre-puck feature cutoff.
- Excluded: real quotes, outcomes, model probabilities, calibration, accounts, wagers, EV, returns, tiers and sizing.

No frozen model is executed. The model/release population is therefore unavailable by design; this test validates intake controls only. It does not alter V11, V13, V14, V15, Day-0, or any authority record.

## Method and results

Each mutation is validated independently and a compound identity/book/cutoff case verifies that the gate accumulates blockers instead of short-circuiting. The control uses three unique numeric official IDs, complete same-book pairs, an explicit tie-refund rule, a feature cutoff before puck, and captures spanning three minutes.

| Manifest check | Result |
|---|---:|
| Total synthetic cases | 13 |
| Complete controls admitted | 1/1 |
| Mutants rejected | 12/12 |
| Mutants retaining every expected blocker | 12/12 |
| Real prices used | 0 |
| Outcomes used | 0 |
| Prospective dates added | 0 |

The rejected cases cover missing or duplicate schedule identity, missing direct or constituent sides, missing rule, mixed books, missing capture time, capture at first puck, a stale capture span, feature cutoff at first puck, and a compound three-defect manifest. The compound case retained all three expected reasons: incomplete official membership, book mismatch and invalid feature cutoff.

## Uncertainty, limitations and decision

This is deterministic synthetic validation, not a statistical sample. It shows that the encoded gate rejects specified bad manifests; it does not prove external capture adapters, schedules, books or raw responses are correct. The exact five-minute boundary had already been tested and was not re-audited as a new empirical result. No calibration, Brier/log loss, EV, ROI, CLV, Kelly, return, cash P&L or prospective model comparison is available.

**Decision:** P2 intake controls advance, but the real prospective cohort remains empty. The missing evidence is unchanged: a complete official future slate with stable IDs, authenticated same-book direct and constituent pairs, original per-quote timestamps within the registered window, explicit direct-market rules, and an immutable pre-outcome feature/score manifest. No model, release, tier, stake, wager, production or operational synchronization decision is supported.

## Verification

Four focused tests pass. The generated JSON is deterministic and records all 13 cases and zero real evidence rows.

- `scripts/research/test_nhl_gs_protocol_manifest_gate_20261221.py`
- `docs/research/results/2026-12-21-nhl-gs-protocol-manifest-gate.json`
