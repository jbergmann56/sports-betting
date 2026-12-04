# NHL — model and bet-sheet authority

**Archived source:** `legacy_models/nhl_day0/`  
**Working scope:** NHL Day-0 source; later versions require explicit authority reconciliation  
**Current certification:** historical reference only for any newly generalized adapter. No new production `gambling/models/nhl/` adapter is certified by this reorganization.

## Required model audit

Distinguish sides/totals/Grand Salami; verify ties-refund semantics where market rules apply, V14/V13 authority, Day-0 restrictions and research-only classifications.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Grand Salami research continuation (2026-12-03)

The [research plan](../research/plans/2026-12-03-nhl-grand-salami.md) and [source index](../research/nhl-grand-salami-source-index.json) pin the recovered V14/V13 evidence, legal-settlement challengers, matched V15 clone comparison, operational Grand Salami code and shared modeldata dependencies. PR #23 merged into `sport/nhl`, while shared-data PRs #21/#22 remain open; none is integrated into this `main` snapshot. This documentation link does not change the frozen V11 scorer, tier or wager authorization. Actual operational shared-store import/readback, exact historical V15 forecasts, an independent original spread checkpoint and prospective paired direct quotes remain research gates.
