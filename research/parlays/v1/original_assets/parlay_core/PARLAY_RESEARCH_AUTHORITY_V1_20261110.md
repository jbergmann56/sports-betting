# Parlay Research Authority V1 — Frozen forward-validation cohort

**Status (November 10, 2026):** authoritative *research protocol and observation ledger*;
**parlay betting model remains challenger / unverified / sizing blocked**. The research
authority label says how observations must be collected and compared. It does **not**
promote the model to a verified wager generator or modify any sport champion.

## Scope and frozen sources

- Frozen cohort: November 10 NCAABB V4-through-2025 champion scores paired with
  the **12:11:49 p.m. CST** archived market snapshot (`2026-11-10T18:11:49Z`).
- Six distinct games; six observed archived single prices, 15 hypothetical pairs,
  20 hypothetical triples: **41 prospectively defined research observations**.
- All 35 multi-leg payout prices are **products of single-leg decimals**, **not
  verified Bovada parlay quotes**. We have **zero verified offered parlays**.
- All 41 records are **shadow observations**, with pending settlements, no
  recorded user tickets, and no approved adjusted joint Kelly sizes.
- Model/source fingerprints (SHA-256):
  - Quote audit JSON: `96677fa766d22909fe0748608382b6f17c9d5f4999a92786069b036f17ae7c72`
  - Champion source sheet: `531c9a44167b8a3839546780e11c6b34ee02099914f561df1646ee47686c9f6c`
  - Research optimizer: `d32d52e65a1df1978406391e3e1c4fa1711aba4eff2376c49bf19d8763713577`
  - Frozen ledger: `3eb4e8262299c0b10aa9df41379ae754d1d9252f1319243d1a63570e2361bda8`
- Ledger: `PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl`.

## Bonus objective, not a wagering authorization

| Input | Frozen setting | Unverified detail |
|---|---|---|
| Bankroll | $1,000 | Whether this is freely riskable money |
| Primary bonus B1 | $16,000 *remaining qualifying rollover* by Nov 18, 2026 | Exact cutoff hour, remaining vs original requirement, release value, qualifying markets and payout-credit rules |
| Secondary bonus B2 | $2,750 *remaining qualifying rollover* by Nov 24, 2026 | Same restrictions; whether B1 and B2 can stack |
| Assignment | B1 assumed for the full November 10 shadow cohort | Per-wager actual bonus allocation unverified |

The initial assumption of a full $16,000 *remaining* requirement requires
confirmation. Starting November 10, B1 would imply **$2,000/day** over eight
calendar-day intervals. That is **twice the $1,000 bankroll per day** in
qualifying stakes, not a return objective. Chasing the rollover could deplete
the bankroll before either deadline; a bonus cannot be counted as portfolio
growth before its actual release value and loss/forfeiture conditions are known.

## First frozen comparison (point-estimate, theoretical only)

| Portfolio hypothesis | Single-slate expected log growth | B1 expected credit | Status |
|---|---:|---:|---|
| Champion singles only | 0.009513036 | $294.56 | Research |
| Singles + 2/3-leg theoretical parlays | 0.009586863 | $264.58 | Research |
| Difference | +0.000073827 | $-29.98 | Neither material nor verified |

The inclusion of modelled parlays increased single-slate expected log growth
by only 0.000073827 but **reduced expected qualifying B1 credit by $29.98**
in this unconstrained illustrative optimization. No evidence here says
parlays accelerate this specific bonus. This comparison uses marginal-product
independence, point probabilities, and no valid bonus completion model.

## Prospective validation standard

1. **Frozen pregame opportunity set.** Capture all candidate singles and
   all eligible distinct-game 2/3-leg combinations at the same timestamp;
   preserve passes, stale lines, rejected pairs, and changed lines in the
   separate authoritative market/score ledger. Never alter the frozen
   snapshot after a result.
2. **Actual sportsbook offers.** Record market IDs, live eligible single
   quotes, actual combined parlay decimal price and time, selection and
   special-market restrictions, including complete/partial push repricing.
   Without book confirmation, keep the multi-leg case in hypothetical shadow.
3. **Outcome evidence.** Append separate postgame settlement events with
   event IDs and evidence (score/results, pushes, voids, repriced payouts),
   and distinguish observed virtual returns from *actual user-account wagers*.
4. **OOS comparison on the same opportunities.** Evaluate champion singles,
   matched-parlay additions, and mixtures using archived quotes available
   at the same decision time. Record per-slate realized P&L, log growth,
   turnover qualification, bonus release, drawdown/ruin, and missed-deadline
   rate. Account for reuse of correlated legs and for bookmaker combined odds.
5. **Posterior-aware joint portfolio risk.** Test probability calibration
   and dependence out of sample, cluster shared legs, carry probability
   uncertainty through simultaneous portfolio Kelly, and only label
   Adjusted Kelly when those inputs have been verified. Do not separately
   apply a blanket effective-sample-size haircut to an already-calibrated
   posterior (double-count risk).
6. **Promotion gate.** Require enough independent held-out settlement
   cohorts to establish credible *net* incremental growth and bonus
   completion advantage at real offered prices **without worse ruin risk**.
   No automatic promotion based on a handful of same-day parlays or merely
   hitting rollover. Retain the right to declare no parlay edge.

## Operational status

- **Champion sport models:** unchanged; all existing tier classifications preserved.
- **Research authority:** PARLAY_RESEARCH_V1_FROZEN_2026-11-10, active for
  collecting prospective shadow observations.
- **Betting authorization:** NOT APPROVED. Portfolio percentages above are
  illustrative optimizer outputs only, **not stake recommendations**.
- **Live source status:** frozen November 10 market snapshot; not a refreshed
  quote feed. Next sample must be acquired and independently timestamped.
- **Known excluded conflict:** opposing-side V4 champion signals for UT Martin
  at Arkansas State; still held for audit, not in this frozen eligible cohort.

Every additional cohort must have a new distinct source timestamp, signed
source fingerprint, complete eligible/rejected opportunity set, and later
append-only settlement records. Actual bonus statement and book payout fields
must be verified before interpreting any financial benefit.
