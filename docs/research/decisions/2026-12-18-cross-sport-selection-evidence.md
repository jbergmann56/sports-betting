# Prospective model selection and settlement evidence

18 December 2026 • All sports • READY_FOR_IMPLEMENTATION • Research only

Base `895bb76ae4a3e09e01b4620641457542437c1560`. This check complements the account linker described in [the attribution spec](../../betsheets/attribution-spec.md). Keep its historical per-release views. A historical signal match answers whether the model covered a ticket. To establish which forecast the user selected requires additional evidence.

## What to preserve

1. Keep each native Bovada sheet and its independently retained archive hash. Use UTC with offsets for order, Chicago date for board indexing, signed lines and explicit event IDs. Compare every release separately. Preserve role, availability, action, tier and quoted price. The forecast digest covers the release, original row, quote, score, run and seal. Missing push mass blocks unconditional EV.
2. Capture a distinct decision with forecast digest, role and original authorization, nonce, UTC, mode, exposure in cents, as-of time and digest of the exposure snapshot. Unknown exposure and zero exposure differ. Retain its digest with an independent timestamp before placement. The ticket number does not exist yet.
3. On receipt, retain the explicit ticket-to-decision association. Verify pregame chronology and the same event, side, market and signed line. Never infer a user's choice from ranking, time proximity or agreement across releases. Paper selections have no ticket or cash. A selected research release stays research.
4. On every passed account snapshot, use reconciled single tickets and settlement transaction IDs. Preserve risk, price and net cents. Exact duplicates collapse. Open records can become settled. Block conflicting corrections until the source supplies an authoritative replacement snapshot. Keep rejected evidence visible. Never infer settlements from scores.
5. Use accepted odds to compute EV as win probability times net payout per dollar less loss probability. A push returns risk. A price change invalidates the original sizing at that price. Preserve missing, zero and shadow values. A changed line requires its own forecast. These diagnostics cannot authorize a wager.

## Executable acceptance reference

See [the reference functions](../../../scripts/research/selection_evidence/reconciliation.py) and [synthetic examples](../../../scripts/research/selection_evidence/test_reconciliation.py). Use Python 3.11+ with IANA timezone data. From the root run

```
python -m unittest discover -s scripts/research/selection_evidence -v
```

22 tests passed in isolation on Python 3.12.16. The end-to-end fixture uses artificial identifiers, prices, times, exposure and receipts. The signed-line, reversed-clock, missing-anchor, stale-price, ambiguity, authorization, paper-only, duplicate, refund, open-settlement and quarantine cases are deterministic. No performance hypothesis or new model is under test. No refit, holdout estimate or promotion applies. The full application suite and operational cutover are pending with the runtime owner.

The analysis function `audit_snapshot` accepts sealed CSV bytes, retained hashes, reconciled single-ticket records, decisions, independent retention times and explicit receipt bindings. It assumes the calling system has verified the provenance of these inputs. Local checksums alone cannot authenticate the clock or the bettor's intent. An inconsistent seal order remains comparison-only. A broken hash quarantines the evidence batch and retains valid cash. No database writes or scheduler. Private sources and account results remain outside Git.

## Acceptance and rollback

The operational owner should call the equivalent checks on approved snapshots, retain immutable decision and exposure receipts, and archive an implementation receipt per the handoff protocol. Test first with a paper decision. Verify cent parity and zero inferred choices on prior data. Demonstrate a pre-start captured paper decision, a changed-price simulated receipt and repeated account import without duplicate cash. If chronology, identity or cash checks fail, keep model attribution disabled and retain the current account report. No change to historical data, production releases, tiering, Kelly policy, deployment or application roadmap.
