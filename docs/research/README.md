# Research decision and implementation evidence

This area is the durable interface between ChatGPT model evaluation and Claude Code implementation.

- `decisions/`: ChatGPT research proposals, user approval, dataset SHA256, frozen comparison specification.
- `implementations/`: Claude PR/commit hashes, implementation summary, exact tests and outcomes.
- `docs/handoff/RESEARCH_CHANGE_REQUEST_TEMPLATE.md`: template for a research proposal.
- `docs/handoff/RESEARCH_TO_DEVELOPMENT.md`: end-to-end collaboration protocol.

Only small human-readable specifications and safe test fixtures should be committed. Do not store actual betting-account exports, credentials, personal finance details, raw unrestricted data or unverified reports in Git.

A discussion is never evidence that a model was promoted. The model registry and historical status history establish past scoring/authorization, and approved implementations record new release IDs.

## Latest NHL Plan A checkpoint

The [December 19 market-calibration checkpoint](decisions/2026-12-19-nhl-plan-a-market-calibration.md)
scores 21 matched December 11–13 pregame forecasts against independently
verified official NHL outcomes. It compares Day-0 and Week 8 separately for
moneyline, puck line, and totals and includes V15 for totals. The evidence is
retrospective and small-sample; no model, tier, scoring, or sizing change is
authorized. The pinned [result JSON](results/2026-12-19-nhl-plan-a-market-calibration.json)
and [research scorer](../../scripts/research/nhl_plan_a_market_calibration.py)
provide the exact source hashes, observations, metrics, and replay checks.
