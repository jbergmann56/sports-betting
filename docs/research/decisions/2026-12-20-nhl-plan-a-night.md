# NHL Plan A overnight analysis — December 20, 2026

Night identified by the 22:00 America/Chicago start on December 20, 2026. This record preserves one plan through the 06:00 close on December 21. The authoritative Plan A record remains [2026-11-29-nhl-plan-a.md](2026-11-29-nhl-plan-a.md). The operational ROADMAP is read-only and unchanged.

## Approved scope and guardrails

Research only under `docs/research/` and `scripts/research/`. Preserve all frozen releases, source evidence, prior authorizations and daily betsheet behavior. Exclude Plan F, actual-store integration, daily betsheet changes, data imports and application changes. Do not use the Odds API. Do not place wagers, infer actual cash P&L, promote a model, change production probability, tier or Kelly behavior, or certify pricing-dependent results without eligible historical prices. PuckCast or MomentumNHL comparisons require matched verified forecasts and official outcomes.

## Opening checkpoint

Latest verified PR #99 head is `66d9f2d40e5091ab741f5073bf648354b32c074e`. Research path guard and repository contracts passed. The completed baseline covers 80 games on 11 dates from December 2–8, 11–13 and 19. It contains Day-0 Champion, Week 8 Structural and V15 totals forecasts with pinned source hashes and official outcomes. No new authority decision is supported.

Completed before this night:

- A3 market-separated 80-game comparison and 74 decided-total conditional comparison.
- A3 fixed 6.0-line push and direction attribution on 36 games.
- A3 December 12 early/late matched-vintage comparison.
- A3 line-specific 6.0, 6.5 and 7.0 diagnostics.
- A1/A2 independent Grand Salami proxy and chronology checks already recorded.
- A4 historical policy description recovered. Exact approved joint solver and non-null reference portfolio remain missing.
- A5 segment and tier work remains blocked on the frozen v0.1 registry and eligible historical prices.

## Tonight's numbered priorities

### A3.10 — Disjoint December 20 eligibility and market scoring

**Hypothesis.** A December 20 archive can extend the 80-game comparison only if it was frozen before the first included start, uses feature history ending before December 20, identifies the same frozen releases, maps one forecast per official game and market, and can be joined to official final outcomes without ambiguity.

**Baseline.** The 80-game mean summed three-state scores are:

| Market and model | Brier | Natural log loss |
|---|---:|---:|
| ML Day-0 | 0.423962 | 0.614027 |
| ML Week 8 | 0.415617 | 0.604739 |
| PL Day-0 | 0.483333 | 0.676167 |
| PL Week 8 | 0.476511 | 0.669400 |
| OU Day-0 | 0.558334 | 0.869081 |
| OU Week 8 | 0.555394 | 0.846096 |
| OU V15 | 0.558469 | 0.848865 |

The 74 decided totals have conditional Over/Under Brier of 0.247892 for Day-0, 0.248465 for Week 8 and 0.249748 for V15. The 36-game 6.0-line cohort has outcomes 19 Over, 5 Push and 12 Under.

**Eligible data.** One timestamped December 20 pregame archive with SHA-256, frozen release identifiers, event IDs, scheduled starts, feature cutoffs and complete probability triples. Official NHL finals must match each event ID. Use one pregame vintage. Exclude duplicates, rows with same-day feature history, missing or post-start issuance, partial games, live results, unmatched outcomes and any pricing-dependent fields.

**Validation method.** Verify archive hash, internal row counts, probability sums, release identifiers, feature cutoffs, event identity and issuance chronology. Match official finals by game ID. Score ML, PL and OU separately with summed three-state Brier and natural log loss. Score conditional Over/Under on decided totals. Report line-specific push and direction diagnostics. Compare with the fixed 80-game baseline and use paired date bootstrap and leave-date-out checks when the augmented sample is eligible.

**Decision criteria.** Add the cohort only after every inclusion gate passes. Treat any result as retrospective descriptive evidence unless the forecast was independently preserved before the first start. Do not support promotion unless a disjoint, adequately sized chronological gate and uncertainty criterion are met. Pricing, return, CLV and cash metrics remain unavailable.

**Expected deliverables.** An eligibility receipt, pinned result JSON, research-only replay script and tests, market comparison table, uncertainty statement and checkpoint update.

### A3.11 — Chronology stability fallback

**Hypothesis.** Any apparent Week 8 or V15 advantage should retain its direction across non-overlapping early and late date blocks rather than depend on one narrow period.

**Eligible data.** Only the existing 80-game pinned cohort if A3.10 cannot be scored. Preserve each original archive vintage and outcome. Do not re-estimate forecasts.

**Validation method.** Predeclare contiguous early and late date blocks, report sample sizes, market-separated deltas and date-clustered uncertainty. Compare against the overall 80-game baseline.

**Decision criteria.** A stable sign is descriptive support only. A sign reversal, wide interval or sparse block retains the incumbent and carries the gate forward.

**Expected deliverables.** Pinned split definition, per-market table, replay tests and documented limitation.

### A1/A2 — Grand Salami dependence and chronology

Advance only if an independently frozen same-time slate, exact historical ledger or original spread checkpoint is verified. Keep prior completed audits unchanged. Do not convert a single-slate aggregate into a dependence claim.

### A4 — Adjusted Kelly recovery

Advance only with the exact originally approved solver, approval evidence, dependency version and non-null reference portfolio. Do not certify sizing on incomplete evidence.

### A5 — Segment and tier research

Advance only with the frozen v0.1 registry and eligible historical prices. Retain BLOCKED status for ROI, CLV, Kelly and tier claims.

## Run cadence and reporting

Each hourly run resumes this plan, executes the highest-priority eligible unfinished item, records exact sources, hashes, releases, chronology, population, exclusions, methods, numerical findings, uncertainty, evidence class, tests, links, blockers and next action. Changes to the plan are labelled. The 06:00 close reconciles each item once.

## 22:00 opening status

- Completed this run: latest verified checkpoint, scope rules and ROADMAP were read. This plan was recorded before the December 20 evidence gate.
- In progress: A3.10 archive eligibility.
- Blocked: pricing-dependent metrics, A4 exact solver evidence and A5 registry/price evidence.
- Next action: inspect the pinned December 20 export, verify chronology and releases, then obtain official finals only for matching event IDs.
