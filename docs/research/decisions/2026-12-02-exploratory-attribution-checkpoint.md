# December 2, 2026 — Cross-sport exploratory betsheet attribution checkpoint

**Decision:** Continue research reconciliation; **do not promote or revoke model authority and do not change Kelly or selection eligibility**. Source: private authoritative Bovada December 1 P&L snapshot and dated private betsheet files. No private account data copied into Git.

## Evidence verified in this checkpoint

- **All recent $1 settled tickets:** 37, **-$6.25** actual cash (not all verified as betsheet-origin). Current-season actual realized cash remains the primary performance metric.
- **Five exact archived contract/price matched $1 tickets**: two NBA Over totals shown by R3/R4 as positive-EV **Pass** (combined +$1.82); one NHL Over scored by Week 8 Structural **Lean** (+$0.93); two NCAA basketball home spreads shown by V4 **Lean**, V5 **Pass** (combined -$1.00). Total **five tickets, +$1.75 cash**. These score files were saved before bet placement; quote-as-of timestamps and production authorization remain unverified.
- **Ten November 28 NCAA basketball $1 tickets** matched display selection and line on a saved positive-EV betsheet (no independently verified price match): V4 **Lean**, **-$3.23** total. EV bands from displayed V4 estimates: six EV 0-1% **-$4.09**; three EV 1-3% **-$0.09**; one EV >=3% **+$0.95**. V5 positive on just one of ten contracts. These are *selection-level display matches*, not original certified score-price matches.
- **Five additional NHL $1 ML/puck-line tickets** match betsheet selections but **not exact saved prices**: **-$0.49 combined**. Keep in separate selection-only confidence tier; archived model status may be Pass or nonpositive.
- **Classification to date:** exact-price 5 tickets +$1.75; selection-level 15 tickets -$3.72; residual 17 tickets -$4.28. These non-overlapping buckets sum to 37 tickets -$6.25. All 20 linked tickets have only betsheet-presence evidence, not user-attested wager origin. Avoid calling them proven betsheet strategy wagers.
- **NHL Week 8 Over high-stake check:** previous strict 27 archived exact-price tickets -$153.59 on $443.06 risk. Distinct from the $1 exploratory cohort; overlapping tickets must be identified by unique wager ID before aggregation. Multiple wagers on one game require game-clustered sensitivity tests.
- **NHL November 27 score archive missing** in the reviewed Library; don't synthesize an earlier model score from a later quote.

## Statistical/implementation interpretation

Current-season cash P&L determines segment performance authority only after **30 distinct decisive actual tickets in an identical versioned sport/market/direction/tier/structural segment** and positive realized P&L. Tickets may match multiple models for comparison, but cash must be counted once in portfolio performance. Segment bet count 30 does not imply 30 independent games; report game clustering. A tiny positive modeled EV or a research-only positive-EV Pass/Lean is not a production recommendation.

Required next steps: recover exact originals for the remaining 17 $1 tickets, verify price timestamps for 15 selection-level candidates, reconcile the complete Dec 1 settled ledger, preserve current-model retro fallback separately, and produce rolling current-season segment P&L and external-baseline same-contract comparisons. This is research documentation; no code tests, replay certification, model releases, or authority changes were performed.
