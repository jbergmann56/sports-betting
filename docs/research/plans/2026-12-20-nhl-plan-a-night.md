# NHL Plan A | Night of December 20, 2026 CT

Night identity is the December 20, 2026 America/Chicago 22:00 start and remains fixed through the 06:00 close. This record reconstructs the opening at the first committed Plan A checkpoint available on PR #30. Earlier hourly Plan A checkpoints for this night are not present on the branch and are marked missing rather than inferred.

Authoritative sources are `docs/research/decisions/2026-11-29-nhl-plan-a.md`, `ROADMAP.md`, the Plan A package index and current scope restrictions. The operational roadmap remains unchanged.

## Fixed plan

1. **A3.10 probability cohort extension.** Test whether Week 8 or totals V15 has a stable proper-score advantage over the same-market Day-0 baseline. Baseline: 80 games/11 dates. Eligible data: independently preserved pregame probabilities, pinned releases/cutoffs and official outcomes. Method: paired Brier/log loss, whole-date bootstrap and leave-one-date-out stability. Promotion requires stable uncertainty evidence; expected deliverable is a reproducible research result and decision.
2. **Grand Salami dependence/chronology.** Continue only with verified immutable inputs and do not repeat completed dependence audits. Pricing requires contemporaneous eligible GS quotes.
3. **Segments/tiers.** Advance only with immutable registry definitions, quote-linked rows and chronology. Current historical pricing gaps remain BLOCKED.
4. **Adjusted Kelly.** Preserve the recovered log-growth objective and later optimizer lead, but do not certify sizing without the original approval/solver, calibrated joint posterior generator, dependence assumptions, verified prices and exposure/drawdown evidence.
5. **External baselines.** Compare PuckCast or MomentumNHL only on exact matched verified forecasts and official outcomes.

## Restrictions

Research scripts, small results, plans and decisions only. Exclude Plan F, actual-store integration, data imports, application and daily-betsheet work. Preserve frozen releases, authorizations, source evidence and current betsheet behavior. No wagers, cash-P&L inference, model promotion, or production probability/tier/Kelly changes. Pricing-dependent results remain BLOCKED.

## Completed before this checkpoint

- Historical audits, frozen authority recovery, Grand Salami proxy/dependence work, registry searches and partial Adjusted Kelly recovery recorded in the active plan and ROADMAP.
- Frozen 80-game/11-date Day-0 versus Week 8/V15 probability baseline.

## Remaining

- Score the eligible December 20 cohort and test the locked paired uncertainty gates.
- Continue GS, registry/tier, external-baseline and Adjusted Kelly work only when their missing evidence becomes available.
- Reconcile the night at 06:00 and count verified work once.

## Standing reporting contract

Every run reports objective/hypothesis; exact sources, hashes, dates, samples and exclusions; release and feature/quote chronology; method and baseline; numerical findings; uncertainty and missing evidence; evidence class; changes, tests and links; and full plan status, blockers and next task. Unavailable metrics are explicit and private wagering/account data remain excluded.

## 04:00 CST checkpoint | A3.10 December 20 cohort

The independently preserved export SHA-256 `1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927` was saved 14,674.081326 seconds before the first represented start and declares no same-day results in its feature history. It covers 8/9 official games, 144 input rows, 112 supported rows and 56 canonical forecasts. Ottawa at Chicago, unsupported V15 ML/PL and all price/account fields are excluded.

Official NHL outcomes verify all eight represented finals. After augmentation to 88 games/12 dates, every paired whole-date interval crosses zero:

| Comparison | Brier delta [95%] | Log-loss delta [95%] |
|---|---:|---:|
| ML Week 8 - Day-0 | -0.007686 [-0.017205,+0.004037] | -0.008443 [-0.018820,+0.004648] |
| PL Week 8 - Day-0 | -0.005938 [-0.013072,+0.001660] | -0.005672 [-0.013425,+0.002732] |
| OU Week 8 - Day-0 | -0.001749 [-0.019309,+0.015135] | -0.018211 [-0.078265,+0.021970] |
| OU V15 - Day-0 | +0.000211 [-0.015122,+0.016104] | -0.016948 [-0.075168,+0.014697] |

Decision: add the eligible probability cohort, retain every frozen role and keep Plan A active. Pricing, EV/ROI/CLV, tier, Kelly, promotion and cash evidence remain unavailable. Two tests pass and a normalized rerun exactly matches the result object.

Next: seek a new eligible independently preserved cohort; if absent, advance only independent verified GS, registry/tier or original Adjusted Kelly evidence without repeating completed audits.
